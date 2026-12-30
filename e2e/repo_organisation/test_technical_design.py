# Shared from Baldrick Reserve (shared/go/cli/e2e/repo_organisation).
# Edit the Reserve copy first, then sync it into consuming repositories.

import re
import unittest

from . import ROOT


class TechnicalDesignTest(unittest.TestCase):
    def test_technical_design_is_discoverable(self):
        link = (
            r"\]\((?:\./)?(TECHNICAL_DESIGN\.md|doc/design/[^\s)#]+\.md)(?:#[^\s)]+)?\)"
        )
        for filename in ("CONTRIBUTING.md", "README.md"):
            guide = ROOT / filename
            if not guide.is_file():
                continue
            for target in re.findall(link, guide.read_text(encoding="utf-8")):
                design = ROOT / target
                if design.is_file() and re.search(
                    r"(?m)^# +\S", design.read_text(encoding="utf-8")
                ):
                    return
        self.fail(
            "Link to a technical design document from CONTRIBUTING.md or README.md."
        )
