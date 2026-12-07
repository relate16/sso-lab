"""Exercise reporting with real temporary Gradle-style XML trees; no Docker needed."""

import contextlib
import importlib.util
import io
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch


spec = importlib.util.spec_from_file_location(
    "junit_report", Path(__file__).with_name("report-junit-failures.py")
)
reporter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reporter)


class JunitReportTest(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name) / "backend"
        self.environment = patch.dict(os.environ, {}, clear=False)
        self.environment.start()
        self.addCleanup(self.environment.stop)
        os.environ.pop("GITHUB_STEP_SUMMARY", None)

    def write_report(self, name, cases, module="gallery-server", declared=None):
        target = self.root / module / "build/test-results/test" / f"TEST-{name}.xml"
        target.parent.mkdir(parents=True, exist_ok=True)
        count = len(cases) if declared is None else declared
        target.write_text(
            f'<testsuite name="{name}" tests="{count}">{"".join(cases)}</testsuite>',
            encoding="utf-8",
        )

    def run_report(self, *args, root=None):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            status = reporter.main([str(root or self.root), *args])
        return status, output.getvalue()

    def test_counts_pass_failure_error_and_skip_and_redacts_nested_cause(self):
        self.write_report("ExampleTest", [
            '<testcase name="pass"/>',
            '<testcase name="failure"><failure message="SQL failed">'
            'Caused by: SQLException: password=example-value\n'
            'Caused by: column visitor_ip not found</failure></testcase>',
            '<testcase name="error"><error message="setup failed"/></testcase>',
            '<testcase name="skip"><skipped/></testcase>',
        ])
        status, output = self.run_report()
        self.assertEqual(status, 1)
        self.assertIn("tests=4|passed=1|failures=1|errors=1|skipped=1", output)
        self.assertIn("column visitor_ip not found", output)
        self.assertIn("[REDACTED]", output)
        self.assertNotIn("example-value", output)

    def test_local_skips_are_partial_and_postgresql_skips_fail_ci(self):
        self.write_report("GalleryPostgresqlIntegrationTest", ['<testcase name="db"><skipped/></testcase>'])
        local_status, output = self.run_report()
        self.assertEqual(local_status, 0)
        self.assertIn("status=partial", output)
        status, output = self.run_report("--require-postgresql")
        self.assertEqual(status, 1)
        self.assertIn("PostgreSQL suite was empty or skipped", output)

    def test_ci_requires_postgresql_reports_even_when_unit_tests_pass(self):
        self.write_report("UnitTest", ['<testcase name="unit"/>'])
        status, output = self.run_report("--require-postgresql")
        self.assertEqual(status, 1)
        self.assertIn("No PostgreSQL suites", output)

    def test_ci_accepts_executed_postgresql_suites_and_module_root(self):
        self.write_report("GalleryPostgresqlIntegrationTest", ['<testcase name="db"/>'])
        status, output = self.run_report("--require-postgresql", root=self.root / "gallery-server")
        self.assertEqual(status, 0)
        self.assertIn("status=passed", output)
        self.assertIn("postgresql_suites=1", output)

    def test_one_skipped_postgresql_suite_fails_even_if_another_runs(self):
        self.write_report("GalleryPostgresqlIntegrationTest", ['<testcase name="db"/>'])
        self.write_report("AuthPostgresqlIntegrationTest", ['<testcase name="db"><skipped/></testcase>'], "auth-server")
        self.assertEqual(self.run_report("--require-postgresql")[0], 1)

    def test_missing_reports_are_not_success(self):
        status, output = self.run_report()
        self.assertEqual(status, 1)
        self.assertIn("No JUnit XML reports", output)

    def test_empty_and_truncated_reports_are_not_success(self):
        self.write_report("EmptyTest", [])
        self.assertEqual(self.run_report()[0], 1)
        self.write_report("EmptyTest", ['<testcase name="one"/>'], declared=2)
        status, output = self.run_report()
        self.assertEqual(status, 1)
        self.assertIn("declared 2 tests but found 1", output)

    def test_malformed_xml_produces_actionable_failure(self):
        self.write_report("BrokenTest", [])
        target = next(self.root.rglob("TEST-*.xml"))
        target.write_text("<testsuite", encoding="utf-8")
        status, output = self.run_report()
        self.assertEqual(status, 1)
        self.assertIn("Cannot read TEST-BrokenTest.xml", output)

    def test_github_summary_separates_modules_and_skips(self):
        self.write_report("UnitTest", ['<testcase name="pass"/>'])
        self.write_report("UnitTest", ['<testcase name="skip"><skipped/></testcase>'], "auth-server")
        summary = Path(self.directory.name) / "summary.md"
        os.environ["GITHUB_STEP_SUMMARY"] = str(summary)
        self.run_report()
        result = summary.read_text(encoding="utf-8")
        self.assertIn("**partial**", result)
        self.assertIn("| auth-server | 1 | 0 | 0 | 0 | 1 |", result)
        self.assertIn("| gallery-server | 1 | 1 | 0 | 0 | 0 |", result)

    def test_annotations_escape_properties_and_bearer_credentials(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            reporter.annotation("error", "test,a:b%", "Authorization=Bearer example-value")
        result = output.getvalue()
        self.assertIn("title=test%2Ca%3Ab%25", result)
        self.assertNotIn("example-value", result)


if __name__ == "__main__":
    unittest.main()
