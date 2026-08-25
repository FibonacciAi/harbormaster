from __future__ import annotations

import argparse
import contextlib
import importlib.util
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "plugins" / "harbormaster" / "scripts" / "harbormaster.py"
SPEC = importlib.util.spec_from_file_location("harbormaster", SCRIPT)
assert SPEC and SPEC.loader
harbormaster = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(harbormaster)


class NativeIdentityTests(unittest.TestCase):
    def test_module_identity_works_without_cwd_or_psutil(self):
        with patch.object(harbormaster, "psutil", None), patch.object(
            harbormaster, "_lsof_process_metadata", return_value=(os.getuid(), "/usr/bin/python3")
        ), patch.object(
            harbormaster,
            "_ps_command",
            return_value=("/usr/bin/python3", "-m", "example_service", "--no-browser"),
        ):
            metadata = harbormaster.enrich(12345)
        project, root = harbormaster.project_for_process(
            metadata["cwd"], metadata["cmdline"], metadata["executable"]
        )
        self.assertEqual("example_service", project)
        self.assertIsNone(root)
        self.assertEqual(os.getuid(), metadata["owner_uid"])

    def test_launchd_identity_works_when_process_command_is_hidden(self):
        launchctl_output = """
        services = {
                   0      0  com.example.idle
               12345    -15  ai.example.meeting-capture
        }
        """
        completed = type("Completed", (), {
            "returncode": 0,
            "stdout": launchctl_output,
        })()
        with patch.object(harbormaster, "psutil", None), patch.object(
            harbormaster, "_lsof_process_metadata", return_value=(os.getuid(), "/usr/bin/python3")
        ), patch.object(
            harbormaster, "_ps_command", return_value=()
        ), patch.object(
            harbormaster.subprocess, "run", return_value=completed
        ):
            metadata = harbormaster.enrich(12345)
        project, root = harbormaster.project_for_process(
            metadata["cwd"], metadata["cmdline"], metadata["executable"],
            metadata["launchd_label"]
        )
        self.assertEqual("ai.example.meeting-capture", metadata["launchd_label"])
        self.assertEqual("meeting-capture", project)
        self.assertIsNone(root)

    def test_unknown_process_owner_fails_closed(self):
        with patch.object(harbormaster, "psutil", None), patch.object(
            harbormaster, "_lsof_process_metadata", return_value=(None, "")
        ), patch.object(harbormaster.os, "kill") as kill:
            ok, message = harbormaster.kill_pid(12345)
        self.assertFalse(ok)
        self.assertIn("could not verify", message)
        kill.assert_not_called()

    def test_collision_requires_a_different_known_project(self):
        self.assertFalse(harbormaster._is_collision("demo", "demo"))
        self.assertFalse(harbormaster._is_collision("meeting_capture", "meeting-capture"))
        self.assertTrue(harbormaster._is_collision("demo", "other"))
        self.assertFalse(harbormaster._is_collision("demo", None))


class SafeJsonTests(unittest.TestCase):
    def test_safe_json_omits_command_line_and_paths(self):
        holder = {
            "pid": 42,
            "command": "python3",
            "cmdline": "python3 app.py --token secret",
            "cwd": "/private/project",
            "project": "demo",
            "project_root": "/private/project",
            "kind": "dev",
            "addrs": ["127.0.0.1:3000"],
            "age_h": "1m",
            "is_self": False,
            "collision": False,
            "reserved_project": "demo",
        }
        args = argparse.Namespace(port=3000, json=True, safe=True)
        output = io.StringIO()
        with patch.object(harbormaster, "find_on_port", return_value=[holder]), contextlib.redirect_stdout(output):
            harbormaster.cmd_who(args)
        payload = json.loads(output.getvalue())
        item = payload["holders"][0]
        self.assertNotIn("cmdline", item)
        self.assertNotIn("cwd", item)
        self.assertNotIn("project_root", item)
        self.assertNotIn("secret", output.getvalue())


class ProcessControlTests(unittest.TestCase):
    def test_yes_never_bypasses_system_process_guard(self):
        holder = {
            "port": 3000,
            "pid": 42,
            "command": "sharingd",
            "kind": "system",
            "is_self": False,
        }
        with patch.object(harbormaster, "find_on_port", return_value=[holder]), patch.object(
            harbormaster, "kill_pid"
        ) as kill:
            ok, results = harbormaster.free_port(3000, assume_yes=True)
        self.assertFalse(ok)
        self.assertEqual("system process, not killed", results[0]["msg"])
        kill.assert_not_called()

    def test_multiple_process_holders_fail_closed_even_with_force(self):
        holders = [
            {"port": 3000, "pid": 41, "command": "node", "kind": "dev", "is_self": False},
            {"port": 3000, "pid": 42, "command": "node", "kind": "dev", "is_self": False},
        ]
        with patch.object(harbormaster, "find_on_port", return_value=holders), patch.object(
            harbormaster, "kill_pid"
        ) as kill:
            ok, results = harbormaster.free_port(
                3000, assume_yes=True, force=True
            )
        self.assertFalse(ok)
        self.assertIn("2 process holders", results[0]["msg"])
        kill.assert_not_called()


class StorageTests(unittest.TestCase):
    def test_reservations_remain_local_and_round_trip(self):
        with tempfile.TemporaryDirectory() as temporary:
            reservations = Path(temporary) / "reservations.json"
            with patch.object(harbormaster, "APP_DIR", Path(temporary)), patch.object(
                harbormaster, "RESERVATIONS_FILE", reservations
            ):
                harbormaster.reserve_port(3000, "demo", "local")
                self.assertEqual("demo", harbormaster.read_reservations()["3000"]["project"])


if __name__ == "__main__":
    unittest.main()
