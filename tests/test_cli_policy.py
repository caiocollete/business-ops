from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path


class CliPolicyTest(unittest.TestCase):
    def test_seed_mode_is_rejected(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        result = subprocess.run(
            [
                sys.executable,
                "scripts/run_discovery.py",
                "--target-country",
                "Brazil",
                "--source-mode",
                "seed",
                "--niche",
                "AI B2B SaaS",
                "--limit",
                "5",
            ],
            cwd=repo_root,
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("invalid choice", result.stderr)

    def test_live_mode_without_network_or_tokens_fails_cleanly(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        result = subprocess.run(
            [
                sys.executable,
                "scripts/run_discovery.py",
                "--target-country",
                "Brazil",
                "--niche",
                "AI B2B SaaS",
                "--limit",
                "5",
            ],
            cwd=repo_root,
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(result.returncode, 0)
        combined = f"{result.stdout}\n{result.stderr}"
        self.assertIn("does not fall back to seed or synthetic data", combined)


if __name__ == "__main__":
    unittest.main()
