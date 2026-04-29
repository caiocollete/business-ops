from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path


class SmokeTest(unittest.TestCase):
    def test_cli_generates_artifacts(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        result = subprocess.run(
            [
                sys.executable,
                "scripts/run_discovery.py",
                "--target-country",
                "Brazil",
                "--source-markets",
                "United States,United Kingdom,Europe",
                "--niche",
                "AI B2B SaaS",
                "--limit",
                "5",
            ],
            cwd=repo_root,
            capture_output=True,
            text=True,
            check=True,
        )
        payload = json.loads(result.stdout)
        self.assertEqual(payload["target_country"], "Brazil")
        self.assertGreaterEqual(payload["opportunity_count"], 1)
        self.assertTrue(Path(payload["report_path"]).exists())
        self.assertTrue(Path(payload["csv_path"]).exists())


if __name__ == "__main__":
    unittest.main()
