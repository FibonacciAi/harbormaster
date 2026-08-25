from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins" / "harbormaster"
MANIFEST = PLUGIN / ".codex-plugin" / "plugin.json"
MARKETPLACE = ROOT / ".agents" / "plugins" / "marketplace.json"


class ReleasePackageTests(unittest.TestCase):
    def test_public_manifest_contract_and_assets(self):
        payload = json.loads(MANIFEST.read_text())

        self.assertEqual("harbormaster", payload["name"])
        self.assertEqual("0.1.0", payload["version"])
        self.assertEqual("LicenseRef-Harbormaster-1.0", payload["license"])
        self.assertEqual(
            "https://github.com/FibonacciAi/harbormaster",
            payload["repository"],
        )

        interface = payload["interface"]
        for key in ("websiteURL", "privacyPolicyURL", "termsOfServiceURL"):
            self.assertTrue(interface[key].startswith("https://"))

        prompts = interface["defaultPrompt"]
        self.assertLessEqual(len(prompts), 3)
        self.assertTrue(all(len(prompt) <= 128 for prompt in prompts))

        for key in ("composerIcon", "logo", "logoDark"):
            asset = (PLUGIN / interface[key]).resolve()
            self.assertTrue(asset.is_relative_to(PLUGIN.resolve()))
            self.assertTrue(asset.is_file(), f"missing manifest asset: {asset}")

    def test_repository_marketplace_points_to_packaged_plugin(self):
        payload = json.loads(MARKETPLACE.read_text())
        entry = payload["plugins"][0]
        self.assertEqual("harbormaster", entry["name"])
        source = (ROOT / entry["source"]["path"]).resolve()
        self.assertEqual(PLUGIN.resolve(), source)
        self.assertTrue((source / ".codex-plugin" / "plugin.json").is_file())

    def test_direct_launcher_exposes_cli(self):
        result = subprocess.run(
            [str(ROOT / "bin" / "ports"), "--help"],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn("Harbormaster", result.stdout)
        self.assertIn("free", result.stdout)

    def test_direct_launcher_works_through_a_path_symlink(self):
        with tempfile.TemporaryDirectory() as temporary:
            launcher = Path(temporary) / "ports"
            launcher.symlink_to(ROOT / "bin" / "ports")
            result = subprocess.run(
                [str(launcher), "--help"],
                capture_output=True,
                text=True,
                timeout=10,
                check=False,
            )
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn("Harbormaster", result.stdout)


if __name__ == "__main__":
    unittest.main()
