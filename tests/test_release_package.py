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
SKILL = PLUGIN / "skills" / "harbormaster" / "SKILL.md"


class ReleasePackageTests(unittest.TestCase):
    def test_public_manifest_contract_and_assets(self):
        payload = json.loads(MANIFEST.read_text())

        self.assertEqual("harbormaster", payload["name"])
        self.assertEqual("0.1.2", payload["version"])
        self.assertEqual("LicenseRef-Harbormaster-1.0", payload["license"])
        self.assertEqual(
            "https://github.com/FibonacciAi/harbormaster",
            payload["repository"],
        )

        interface = payload["interface"]
        self.assertGreaterEqual(self._contrast_against_white(interface["brandColor"]), 2.0)
        self.assertEqual("Inspect local ports in Codex", interface["shortDescription"])
        self.assertIn("Hosted ChatGPT", interface["longDescription"])
        for key in ("websiteURL", "privacyPolicyURL", "termsOfServiceURL"):
            self.assertTrue(interface[key].startswith("https://"))

        prompts = interface["defaultPrompt"]
        self.assertLessEqual(len(prompts), 3)
        self.assertTrue(all(len(prompt) <= 128 for prompt in prompts))
        self.assertTrue(all("Codex" in prompt for prompt in prompts))

        for key in ("composerIcon", "logo", "logoDark"):
            asset = (PLUGIN / interface[key]).resolve()
            self.assertTrue(asset.is_relative_to(PLUGIN.resolve()))
            self.assertTrue(asset.is_file(), f"missing manifest asset: {asset}")

    def test_skill_routes_hosted_surfaces_to_local_codex(self):
        skill = SKILL.read_text()
        self.assertIn("## Surface gate", skill)
        self.assertIn("Hosted ChatGPT cannot see", skill)
        self.assertIn("do **not** run the bundled engine", skill)
        self.assertIn("Never infer that zero sandbox listeners", skill)

    @staticmethod
    def _contrast_against_white(hex_color: str) -> float:
        channels = [int(hex_color[index : index + 2], 16) / 255 for index in (1, 3, 5)]
        linear = [
            channel / 12.92
            if channel <= 0.04045
            else ((channel + 0.055) / 1.055) ** 2.4
            for channel in channels
        ]
        luminance = 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]
        return 1.05 / (luminance + 0.05)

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
