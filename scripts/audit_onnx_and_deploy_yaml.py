#!/usr/bin/env python3
"""audit_onnx_and_deploy_yaml.py

Fail-closed offline pre-flight auditor for Unitree G1 EDU Isaac Lab / unitree_rl_mjlab deployments.
Validates required safety limits in a gate YAML, required fields & exact DoF in deploy.yaml
(#32 / #68), and exact ONNX policy output dimensions when --onnx is requested.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


def _parse_simple_yaml_numbers(text: str) -> dict[str, float]:
    out: dict[str, float] = {}
    for line in text.splitlines():
        clean = line.split("#", 1)[0].strip()
        m = re.match(r"^([A-Za-z0-9_]+)\s*:\s*([0-9]+(?:\.[0-9]+)?)$", clean)
        if m:
            out[m.group(1)] = float(m.group(2))
    return out


def audit_gate(gate_path: Path) -> tuple[bool, list[str]]:
    errors: list[str] = []
    nums = _parse_simple_yaml_numbers(gate_path.read_text(encoding="utf-8"))
    waist = nums.get("waist_action_scale_max")
    ankle = nums.get("ankle_torque_headroom_ratio")
    tilt = nums.get("auto_damping_tilt_deg")
    dur = nums.get("auto_damping_duration_sec")

    if waist is None or waist > 0.25:
        errors.append(f"waist_action_scale_max={waist} missing or exceeds safe ceiling 0.25 (#32)")
    if ankle is None or ankle > 0.75:
        errors.append(f"ankle_torque_headroom_ratio={ankle} missing or exceeds safe ceiling 0.75 (#68)")
    if tilt is None or tilt > 60.0:
        errors.append(f"auto_damping_tilt_deg={tilt} missing or must be <= 60.0 deg")
    if dur is None or dur > 0.30:
        errors.append(f"auto_damping_duration_sec={dur} missing or must be <= 0.30 s")
    return (len(errors) == 0, errors)


def audit_deploy(deploy_path: Path, expected_dof: int) -> tuple[bool, list[str]]:
    """Fail-closed validation of deploy.yaml: requires explicit num_actions and waist scale."""
    errors: list[str] = []
    text = deploy_path.read_text(encoding="utf-8")
    nums = _parse_simple_yaml_numbers(text)

    if "num_actions" not in nums:
        errors.append("deploy.yaml missing required field 'num_actions' (fail-closed against unrelated YAML)")
    elif int(nums["num_actions"]) != expected_dof:
        errors.append(
            f"deploy.yaml num_actions={int(nums['num_actions'])} does not match expected_dof={expected_dof}"
        )

    waist_key = "waist_action_scale" if "waist_action_scale" in nums else (
        "action_scale" if "action_scale" in nums else None
    )
    if waist_key is None:
        errors.append("deploy.yaml missing required field 'waist_action_scale' (or 'action_scale')")
    elif nums[waist_key] > 0.25:
        errors.append(f"deploy.yaml {waist_key}={nums[waist_key]} exceeds safe ceiling 0.25 (#32)")

    return (len(errors) == 0, errors)


def audit_onnx_shapes(inputs: dict[str, list], outputs: dict[str, list], expected_dof: int) -> tuple[bool, list[str]]:
    """Fail-closed shape check: requires non-empty inputs/outputs and exact trailing expected_dof."""
    errors: list[str] = []
    if not inputs:
        errors.append("ONNX model has no graph inputs")
    if not outputs:
        errors.append("ONNX model has no graph outputs")
    for name, dims in outputs.items():
        if not dims:
            errors.append(f"ONNX output '{name}' has empty tensor shape")
            continue
        trailing = dims[-1]
        if not isinstance(trailing, int):
            errors.append(f"ONNX output '{name}' trailing dim '{trailing}' is dynamic/non-integer; pin exact DoF {expected_dof}")
        elif trailing != expected_dof:
            errors.append(f"ONNX output '{name}' trailing dim {trailing} != expected_dof {expected_dof}")
    return (len(errors) == 0, errors)


def audit_onnx(onnx_path: Path, expected_dof: int) -> tuple[bool, list[str], dict]:
    """Fail-closed ONNX audit: if --onnx is requested, missing onnx dependency fails explicitly."""
    if not onnx_path.is_file():
        return (False, [f"ONNX file not found: {onnx_path}"], {})
    try:
        import onnx  # type: ignore
    except ImportError:
        return (
            False,
            ["FAIL-CLOSED: --onnx verification requested, but the 'onnx' package is not installed (pip install onnx)."],
            {},
        )

    model = onnx.load(str(onnx_path))
    inputs = {
        i.name: [d.dim_value if d.dim_value else d.dim_param for d in i.type.tensor_type.shape.dim]
        for i in model.graph.input
    }
    outputs = {
        o.name: [d.dim_value if d.dim_value else d.dim_param for d in o.type.tensor_type.shape.dim]
        for o in model.graph.output
    }
    ok, errors = audit_onnx_shapes(inputs, outputs, expected_dof)
    return (ok, errors, {"inputs": inputs, "outputs": outputs})


def main() -> int:
    parser = argparse.ArgumentParser(description="Fail-closed pre-flight auditor for Unitree G1 Isaac Lab / MJLab policies.")
    parser.add_argument("--gate", type=Path, required=True, help="Path to g1_isaaclab_sim2real_gate.yaml")
    parser.add_argument("--deploy", type=Path, default=None, help="Optional path to deploy.yaml")
    parser.add_argument("--onnx", type=Path, default=None, help="Optional path to exported policy.onnx")
    parser.add_argument("--expected-dof", type=int, default=29, help="Exact target G1 DoF (e.g., 23 or 29)")
    args = parser.parse_args()

    ok_gate, gate_errs = audit_gate(args.gate)
    report: dict = {
        "gate_file": str(args.gate),
        "expected_dof": args.expected_dof,
        "gate_passed": ok_gate,
        "gate_errors": gate_errs,
    }
    overall = ok_gate

    if args.deploy is not None:
        ok_dep, dep_errs = audit_deploy(args.deploy, args.expected_dof)
        report["deploy_passed"] = ok_dep
        report["deploy_errors"] = dep_errs
        overall = overall and ok_dep

    if args.onnx is not None:
        ok_onnx, onnx_errs, shapes = audit_onnx(args.onnx, args.expected_dof)
        report["onnx_passed"] = ok_onnx
        report["onnx_errors"] = onnx_errs
        report["onnx_shapes"] = shapes
        overall = overall and ok_onnx

    report["overall_passed"] = overall
    print(json.dumps(report, indent=2))
    return 0 if overall else 1


if __name__ == "__main__":
    raise SystemExit(main())
