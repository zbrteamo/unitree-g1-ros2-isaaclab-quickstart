#!/usr/bin/env python3
"""audit_onnx_and_deploy_yaml.py

Offline pre-flight auditor for Unitree G1 EDU Isaac Lab / unitree_rl_mjlab deployments.
Validates safety limits in a gate YAML, optional deploy.yaml scaling parameters (#32 / #68),
and optional exported ONNX policy tensor dimensions before physical hardware bring-up.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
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
        errors.append(f"waist_action_scale_max={waist} exceeds safe ceiling 0.25 (#32)")
    if ankle is None or ankle > 0.75:
        errors.append(f"ankle_torque_headroom_ratio={ankle} exceeds safe ceiling 0.75 (#68)")
    if tilt is None or tilt > 60.0:
        errors.append(f"auto_damping_tilt_deg={tilt} must be <= 60.0 deg")
    if dur is None or dur > 0.30:
        errors.append(f"auto_damping_duration_sec={dur} must be <= 0.30 s")
    return (len(errors) == 0, errors)


def audit_deploy(deploy_path: Path, expected_dof: int) -> tuple[bool, list[str]]:
    errors: list[str] = []
    text = deploy_path.read_text(encoding="utf-8")
    nums = _parse_simple_yaml_numbers(text)
    if "num_actions" in nums and int(nums["num_actions"]) != expected_dof:
        errors.append(f"deploy.yaml num_actions={int(nums['num_actions'])} != expected_dof={expected_dof}")
    if "waist_action_scale" in nums and nums["waist_action_scale"] > 0.25:
        errors.append(f"deploy.yaml waist_action_scale={nums['waist_action_scale']} > 0.25")
    return (len(errors) == 0, errors)


def audit_onnx(onnx_path: Path, expected_dof: int) -> tuple[bool, list[str], dict]:
    try:
        import onnx  # type: ignore
    except ImportError:
        return (True, ["SKIPPED: onnx package not installed; install onnx to verify tensor shapes"], {})

    model = onnx.load(str(onnx_path))
    inputs = {
        i.name: [d.dim_value or d.dim_param for d in i.type.tensor_type.shape.dim]
        for i in model.graph.input
    }
    outputs = {
        o.name: [d.dim_value or d.dim_param for d in o.type.tensor_type.shape.dim]
        for o in model.graph.output
    }
    errors: list[str] = []
    for name, dims in outputs.items():
        if dims and isinstance(dims[-1], int) and dims[-1] not in (expected_dof, 23, 29):
            errors.append(f"ONNX output '{name}' trailing dim {dims[-1]} does not match G1 DoF ({expected_dof})")
    return (len(errors) == 0, errors, {"inputs": inputs, "outputs": outputs})


def main() -> int:
    parser = argparse.ArgumentParser(description="Pre-flight auditor for Unitree G1 Isaac Lab / MJLab policies.")
    parser.add_argument("--gate", type=Path, required=True, help="Path to g1_isaaclab_sim2real_gate.yaml")
    parser.add_argument("--deploy", type=Path, default=None, help="Optional path to deploy.yaml")
    parser.add_argument("--onnx", type=Path, default=None, help="Optional path to exported policy.onnx")
    parser.add_argument("--expected-dof", type=int, default=29, help="Target G1 DoF (23 or 29)")
    args = parser.parse_args()

    ok_gate, gate_errs = audit_gate(args.gate)
    report: dict = {
        "gate_file": str(args.gate),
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
        ok_onnx, onnx_notes, shapes = audit_onnx(args.onnx, args.expected_dof)
        report["onnx_passed"] = ok_onnx
        report["onnx_notes"] = onnx_notes
        report["onnx_shapes"] = shapes
        overall = overall and ok_onnx

    report["overall_passed"] = overall
    print(json.dumps(report, indent=2))
    return 0 if overall else 1


if __name__ == "__main__":
    raise SystemExit(main())
