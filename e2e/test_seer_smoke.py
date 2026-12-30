import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GOLDEN = ROOT / "testdata" / "golden"
MINIMAL_CONFIG = "testdata/config/minimal.cue"
VALID_REPORT_CONFIG = "testdata/config/valid_report.cue"
INVALID_REFERENCE_CONFIG = "testdata/config/invalid_reference.cue"


class SeerSmokeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build_dir = tempfile.TemporaryDirectory(prefix="seer-e2e-")
        cls.addClassCleanup(build_dir.cleanup)
        cls.binary = Path(build_dir.name) / "seer"
        subprocess.run(
            ["go", "build", "-o", str(cls.binary), "./cmd/seer"],
            cwd=ROOT,
            check=True,
            timeout=180,
        )

    def run_seer(self, *args):
        result = subprocess.run(
            [str(self.binary), *args],
            cwd=ROOT,
            check=False,
            capture_output=True,
            timeout=10,
        )
        return result.returncode, result.stdout, result.stderr

    def assert_success(self, args, golden):
        code, stdout, stderr = self.run_seer(*args)
        self.assertEqual(code, 0, stderr)
        self.assertEqual(stdout, (GOLDEN / golden).read_bytes())
        self.assertEqual(stderr, b"")

    def assert_failure(self, args, golden):
        code, stdout, stderr = self.run_seer(*args)
        self.assertEqual(code, 1, stderr)
        self.assertEqual(stdout, b"")
        self.assertEqual(stderr, (GOLDEN / golden).read_bytes())

    def assert_repeatable(self, *args):
        self.assertEqual(self.run_seer(*args), self.run_seer(*args))

    def test_validate_single_cue_file(self):
        self.assert_success(
            ("validate", "--config", MINIMAL_CONFIG),
            "validate_success.stdout.golden",
        )

    def test_validate_cue_directory(self):
        self.assert_success(
            ("validate", "--config", "testdata/config_split"),
            "validate_success.stdout.golden",
        )

    def test_validate_requires_config(self):
        self.assert_failure(("validate",), "missing_config.stderr.golden")

    def test_validate_rejects_invalid_reference(self):
        self.assert_failure(
            ("validate", "--config", INVALID_REFERENCE_CONFIG),
            "invalid_validation.stderr.golden",
        )

    def test_generate_minimal_report(self):
        self.assert_success(
            ("report", "generate", "--config", MINIMAL_CONFIG),
            "report_generate_success.stdout.golden",
        )

    def test_generate_multiple_reports(self):
        self.assert_success(
            ("report", "generate", "--config", VALID_REPORT_CONFIG),
            "report_generate_valid_report.stdout.golden",
        )

    def test_generate_rejects_malformed_cue(self):
        self.assert_failure(
            ("report", "generate", "--config", "testdata/config/malformed.cue"),
            "malformed_cue.stderr.golden",
        )

    def test_generate_rejects_empty_cue_directory(self):
        self.assert_failure(
            ("report", "generate", "--config", "testdata/config_empty"),
            "directory_path.stderr.golden",
        )

    def test_validate_success_is_repeatable(self):
        self.assert_repeatable("validate", "--config", MINIMAL_CONFIG)

    def test_report_generation_is_repeatable(self):
        self.assert_repeatable("report", "generate", "--config", VALID_REPORT_CONFIG)

    def test_validation_failure_is_repeatable(self):
        self.assert_repeatable("validate", "--config", INVALID_REFERENCE_CONFIG)
