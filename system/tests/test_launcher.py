import json
import os
from pathlib import Path
import stat
import subprocess
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[2]


class LauncherTests(unittest.TestCase):
    def test_launcher_sets_project_with_cd_flag(self) -> None:
        root = Path(tempfile.mkdtemp())
        (root / "bin").mkdir()
        launcher = root / "bin" / "osdn"
        launcher.write_text((REPO / "bin" / "osdn").read_text(encoding="utf-8"), encoding="utf-8")
        launcher.chmod(launcher.stat().st_mode | stat.S_IXUSR)
        script = root / "system" / "scripts" / "vault.py"
        script.parent.mkdir(parents=True)
        script.write_text("import sys\nraise SystemExit(0)\n", encoding="utf-8")
        (root / "projects" / "alpha").mkdir(parents=True)
        fake_bin = root / "fake-bin"
        fake_bin.mkdir()
        fake = fake_bin / "codex"
        fake.write_text("#!/usr/bin/env python3\nimport json, os, pathlib, sys\npathlib.Path(os.environ['OSDN_CAPTURE']).write_text(json.dumps(sys.argv[1:]))\n", encoding="utf-8")
        fake.chmod(fake.stat().st_mode | stat.S_IXUSR)
        capture = root / "capture.json"
        env = os.environ | {"PATH": f"{fake_bin}:{os.environ['PATH']}", "OSDN_CAPTURE": str(capture), "OSDN_SKIP_DOCTOR": "1"}
        result = subprocess.run([str(launcher), "alpha", "--model", "test-model"], env=env, text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(capture.read_text(encoding="utf-8")), ["-C", str(root / "projects" / "alpha"), "--model", "test-model"])
