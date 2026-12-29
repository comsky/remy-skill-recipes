"""Run with python3 -m unittest discover -s skills/pr-review-merge/scripts."""

import unittest
from unittest.mock import patch

import merge_gate as gate


class CheckTests(unittest.TestCase):
    def test_no_wait_keeps_optional_failures_and_cancellations(self):
        required = [{"name": "build", "bucket": "pending"}]
        checks = required + [
            {"name": "integration", "bucket": "fail"},
            {"name": "deploy", "bucket": "cancel"},
            {"name": "lint", "bucket": "pending"},
            {"name": "Vendor scan", "bucket": "fail"},
        ]

        def read_checks(*args):
            return required if "--required" in args else checks

        state = {"repo": "org/repo", "prs": [1], "exempt": ["vendor"]}
        with patch.object(gate, "gh_json", return_value={"state": "OPEN", "isDraft": False}), \
                patch.object(gate, "unresolved_threads", return_value=0), \
                patch.object(gate, "gh_checks", side_effect=read_checks):
            # A state file created before --no-wait-ci keeps the original behavior.
            self.assertEqual(gate.evaluate(state), [(1, "open", "pending checks: build; not merged")])
            state["no_wait_ci"] = True
            self.assertEqual(gate.evaluate(state), [(1, "open", "failing checks: integration, deploy; not merged")])

    def test_merged_summary_requires_a_pass(self):
        for checks, expected in [
            (None, "no check result yet"),
            ([], "no check result yet"),
            ([{"name": "lint", "bucket": "skipping"}], "skipped checks: lint"),
            ([{"name": "vendor", "bucket": "fail"}], "exempt checks: vendor (fail)"),
            ([{"name": "build", "bucket": "pass"}], "checks passed"),
            ([{"name": "lint", "bucket": "fail"}, {"name": "build", "bucket": "pending"}],
             "failing checks: lint; pending checks: build"),
        ]:
            with self.subTest(checks=checks), patch.object(gate, "gh_checks", return_value=checks):
                self.assertEqual(gate.merged_checks("org/repo", 1, {"vendor"}), expected)


if __name__ == "__main__":
    unittest.main()
