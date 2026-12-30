# Shared from Baldrick Reserve (shared/go/cli/e2e/repo_organisation).
# Edit the Reserve copy first, then sync it into consuming repositories.

import re
import unittest

from . import ROOT


class FlarebyteConfigTest(unittest.TestCase):
    def test_config_declares_a_go_cli_and_python_e2e(self):
        path = ROOT / ".gh-flarebyte.cue"
        self.assertTrue(path.is_file(), "Add .gh-flarebyte.cue at the repository root.")
        config = path.read_text(encoding="utf-8")
        for section, fields in {
            "build": {"language": "go", "mode": "binary"},
            "e2e": {"runtime": "python3"},
        }.items():
            block = re.search(rf"(?m)^\s*{section}\s*:\s*\{{([^}}]*)\}}", config)
            with self.subTest(section=section):
                self.assertIsNotNone(block, f"Configure {section} in {path.name}.")
                for field, value in fields.items():
                    self.assertRegex(block[1], rf'\b{field}\s*:\s*"{value}"')

    def test_config_preserves_repository_safeguards(self):
        config = (ROOT / ".gh-flarebyte.cue").read_text(encoding="utf-8")
        config = re.sub(r'("(?:\\.|[^"\\])*")|//[^\n]*', r"\1", config)
        repository = re.search(r"(?ms)^repository\s*:\s*\{(.*?)^\}", config)
        self.assertIsNotNone(
            repository, "Configure repository settings in .gh-flarebyte.cue."
        )
        for block_name, required in {
            "branchProtection": ("enabled",),
            "features": ("squashMerge", "deleteBranchOnMerge"),
        }.items():
            block = re.search(
                rf"(?m)^[ \t]*{block_name}\s*:\s*\{{([^}}]*)\}}", repository[1]
            )
            with self.subTest(block=block_name):
                self.assertIsNotNone(block, f"Configure repository.{block_name}.")
                for field in required:
                    self.assertRegex(
                        block[1],
                        rf"(?m)(?:^|,)[ \t]*{field}\s*:\s*true\s*(?:,|$)",
                        f"Enable repository.{block_name}.{field}.",
                    )

        coverage = re.search(r"(?m)^coverage\s*:\s*\{([^}]*)\}", config)
        self.assertIsNotNone(coverage, "Configure a coverage threshold.")
        minimum = re.search(
            r"(?m)(?:^|,)[ \t]*min\s*:\s*(\d+(?:\.\d+)?)\s*(?:,|$)", coverage[1]
        )
        self.assertIsNotNone(minimum, "Set coverage.min to a positive percentage.")
        self.assertGreater(float(minimum[1]), 0)
        self.assertLessEqual(float(minimum[1]), 100)
        self.assertRegex(
            coverage[1], r"(?m)(?:^|,)[ \t]*enforceMin\s*:\s*true\s*(?:,|$)"
        )
