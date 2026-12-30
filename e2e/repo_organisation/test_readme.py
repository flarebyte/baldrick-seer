# Shared from Baldrick Reserve (shared/go/cli/e2e/repo_organisation).
# Edit the Reserve copy first, then sync it into consuming repositories.

import unittest

from . import ROOT


class ReadmeTest(unittest.TestCase):
    def test_readme_describes_cli_installation_and_usage(self):
        path = ROOT / "README.md"
        self.assertTrue(path.is_file(), "Add a README.md at the repository root.")
        readme = path.read_text(encoding="utf-8")
        self.assertRegex(readme, r"(?m)^# +\S", "Give the README a project heading.")
        self.assertRegex(
            readme,
            r"(?im)^#{2,}\s+[^\n]*(?:install|quick start|getting started)\b",
            "Give users a section for installing or getting started with the CLI.",
        )
        self.assertRegex(
            readme,
            r"(?m)^```(?:bash|sh|shell|console)\s*$",
            "Include a shell example for users of the CLI.",
        )
