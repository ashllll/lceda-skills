"""Regression tests for cli_bridge subprocess safety and fail-closed ratline checks."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import cli_bridge


class TestCliBridgeSubprocessSafety(unittest.TestCase):
    def test_invoke_js_passes_special_json_verbatim_without_powershell(self) -> None:
        tricky = {
            "expr": 'a"b$c`d;e{f}g',
            "nested": {"cmd": "$(whoami); `id`"},
        }
        fake_proc = MagicMock(returncode=0, stdout='{"ok": true, "value": 1}', stderr="")
        with patch.object(cli_bridge.os, "name", "nt"), patch.object(
            cli_bridge.subprocess, "run", return_value=fake_proc
        ) as mock_run:
            res = cli_bridge.invoke_js(Path(r"C:\Program Files\lceda-pro\lceda-pro.exe"), "sess-1", "return 1;", args_obj=tricky)

        self.assertTrue(res["ok"])
        mock_run.assert_called_once()
        cmd = mock_run.call_args.args[0]
        kwargs = mock_run.call_args.kwargs
        self.assertEqual(cmd[0], r"C:\Program Files\lceda-pro\lceda-pro.exe")
        self.assertNotEqual(cmd[0].lower(), "powershell")
        self.assertNotIn("powershell", " ".join(cmd).lower())
        args_idx = cmd.index("--args")
        self.assertEqual(json.loads(cmd[args_idx + 1]), tricky)
        self.assertEqual(kwargs["encoding"], "utf-8")
        self.assertEqual(kwargs["errors"], "replace")
        expected_flag = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
        self.assertEqual(kwargs["creationflags"], expected_flag)

    def test_run_lceda_cmd_sets_zero_creationflags_on_posix(self) -> None:
        fake_proc = MagicMock(returncode=0, stdout='{"ok": true}', stderr="")
        with patch.object(cli_bridge.os, "name", "posix"), patch.object(
            cli_bridge.subprocess, "run", return_value=fake_proc
        ) as mock_run:
            res = cli_bridge._run_lceda_cmd(Path("/usr/bin/lceda-pro"), ["doctor"])
        self.assertTrue(res["ok"])
        self.assertEqual(mock_run.call_args.kwargs["creationflags"], 0)


class TestCliBridgeRatlineFailClosed(unittest.TestCase):
    def _eval_js_with_mock_eda(self, scenario: str) -> dict:
        node = shutil.which("node")
        if not node:
            self.skipTest("node runtime not available")
        js_body = cli_bridge.build_repour_and_drc_js(fallback_pcb_uuid="pcb-1", wait_ms=0)
        harness = f"""
const scenario = {json.dumps(scenario)};
globalThis.eda = {{
  dmt_Project: {{
    getCurrentProjectInfo: async () => ({{ uuid: "proj-1", data: [{{ pcb: {{ uuid: "pcb-1" }} }}] }}),
    waitForReady: async () => true,
  }},
  dmt_EditorControl: {{
    openDocument: async () => "tab-1",
    waitForDocumentReady: async () => true,
    activateDocument: async () => true,
  }},
  pcb_PrimitivePour: {{
    rebuildAllCopperRegions: async () => [1, 2],
  }},
  pcb_Document: {{
    startCalculatingRatline: async () => {{
      if (scenario === "start_throws") throw new Error("ratline engine crashed");
    }},
    getRatlines: async () => {{
      if (scenario === "get_throws") throw new Error("getRatlines failed");
      if (scenario === "bad_shape") return {{ unexpected: true }};
      return {{ total: 0, items: [], hasMore: false }};
    }},
  }},
  pcb_Drc: {{
    check: async () => true,
    checkDetailed: async () => ({{ totalCount: 0, violations: [] }}),
  }},
}};
const fn = new (Object.getPrototypeOf(async function(){{}}).constructor)({json.dumps(js_body)});
fn().then(r => console.log(JSON.stringify(r))).catch(e => {{ console.error(e); process.exit(1); }});
"""
        proc = subprocess.run(
            [node, "-e", harness],
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=15,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000) if sys.platform == "win32" else 0,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return json.loads(proc.stdout.strip())

    def test_start_calculating_ratline_throw_fails_closed(self) -> None:
        out = self._eval_js_with_mock_eda("start_throws")
        self.assertFalse(out["passed"])
        self.assertEqual(out["ratlineTotal"], -1)
        self.assertIn("ratline engine crashed", out["ratlineError"])
        self.assertIn("ratline engine crashed", out["detail"]["ratlineError"])

    def test_get_ratlines_throw_fails_closed(self) -> None:
        out = self._eval_js_with_mock_eda("get_throws")
        self.assertFalse(out["passed"])
        self.assertEqual(out["ratlineTotal"], -1)
        self.assertIn("getRatlines failed", out["ratlineError"])

    def test_get_ratlines_bad_shape_fails_closed(self) -> None:
        out = self._eval_js_with_mock_eda("bad_shape")
        self.assertFalse(out["passed"])
        self.assertEqual(out["ratlineTotal"], -1)
        self.assertIsNotNone(out["ratlineError"])

    def test_clean_ratlines_passes(self) -> None:
        out = self._eval_js_with_mock_eda("clean")
        self.assertTrue(out["passed"])
        self.assertEqual(out["ratlineTotal"], 0)
        self.assertIsNone(out["ratlineError"])

    def test_drc_cli_rejects_ratline_error(self) -> None:
        bad = {"ok": True, "result": {"json": {"ok": True, "value": {"passed": True, "repourOk": 1, "repourErr": None, "ratlineError": "boom"}}}}
        with patch("cli_bridge.run_drc_and_repour", return_value=bad), patch("sys.argv", ["cli_bridge.py", "--drc", "board.eprj3"]):
            with self.assertRaises(SystemExit) as e:
                cli_bridge.main()
            self.assertNotEqual(e.exception.code, 0)


if __name__ == "__main__":
    unittest.main()
