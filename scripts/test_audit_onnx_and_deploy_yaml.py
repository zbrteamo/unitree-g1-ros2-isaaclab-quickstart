#!/usr/bin/env python3
"""Unit tests verifying fail-closed behavior of audit_onnx_and_deploy_yaml.py."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest import mock

import audit_onnx_and_deploy_yaml as aud


class TestAuditOnnxAndDeployYaml(unittest.TestCase):
    def test_unrelated_deploy_yaml_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "unrelated.yaml"
            p.write_text("foo: bar\nversion: 1\n", encoding="utf-8")
            ok, errs = aud.audit_deploy(p, expected_dof=29)
            self.assertFalse(ok)
            self.assertTrue(any("num_actions" in e for e in errs))
            self.assertTrue(any("waist_action_scale" in e for e in errs))

    def test_deploy_yaml_23_actions_rejected_for_29_dof(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "deploy.yaml"
            p.write_text("num_actions: 23\nwaist_action_scale: 0.20\n", encoding="utf-8")
            ok, errs = aud.audit_deploy(p, expected_dof=29)
            self.assertFalse(ok)
            self.assertTrue(any("23" in e and "29" in e for e in errs))

    def test_deploy_yaml_valid_29_dof_passes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "deploy.yaml"
            p.write_text("num_actions: 29\nwaist_action_scale: 0.25\n", encoding="utf-8")
            ok, errs = aud.audit_deploy(p, expected_dof=29)
            self.assertTrue(ok, errs)

    def test_onnx_23_action_output_rejected_for_29_dof(self) -> None:
        ok, errs = aud.audit_onnx_shapes(
            inputs={"obs": [1, 96]},
            outputs={"actions": [1, 23]},
            expected_dof=29,
        )
        self.assertFalse(ok)
        self.assertTrue(any("23 != expected_dof 29" in e for e in errs))

    def test_onnx_exact_29_action_output_passes(self) -> None:
        ok, errs = aud.audit_onnx_shapes(
            inputs={"obs": [1, 96]},
            outputs={"actions": [1, 29]},
            expected_dof=29,
        )
        self.assertTrue(ok, errs)

    def test_missing_onnx_dependency_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            fake_onnx = Path(td) / "policy.onnx"
            fake_onnx.write_bytes(b"mock")
            real_import = __import__

            def fake_import(name, *args, **kwargs):
                if name == "onnx":
                    raise ImportError("No module named 'onnx'")
                return real_import(name, *args, **kwargs)

            with mock.patch("builtins.__import__", side_effect=fake_import):
                ok, errs, _ = aud.audit_onnx(fake_onnx, expected_dof=29)
            self.assertFalse(ok)
            self.assertTrue(any("FAIL-CLOSED" in e for e in errs))


if __name__ == "__main__":
    unittest.main()
