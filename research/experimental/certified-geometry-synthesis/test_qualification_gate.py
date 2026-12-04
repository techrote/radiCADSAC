"""Independent ingress/report controls, not donor geometry qualification."""
import copy
import unittest
from qualification_gate import MIN_DISCOVERY, semantic_equal, suite_gate


def good():
    return {lane: {"tests": n, "passed": True, "failures": 0, "errors": 0, "skips": 0}
            for lane, n in MIN_DISCOVERY.items()}


class QualificationGateTests(unittest.TestCase):
    def test_complete(self):
        self.assertEqual(suite_gate(good())["status"], "PASS")

    def test_subset_is_not_full(self):
        self.assertEqual(suite_gate({"status": "NOT_RUN_CORE_SUBSET"}, core_subset=True)["status"], "CORE_SUBSET_ONLY")
        self.assertEqual(suite_gate(good(), core_subset=True)["status"], "FAIL")
        self.assertEqual(suite_gate({"status": "NOT_RUN_CORE_SUBSET"})["status"], "FAIL")

    def test_lane_missing(self):
        reports = good(); del reports["B5"]
        self.assertEqual(suite_gate(reports)["status"], "FAIL")

    def test_empty_and_underdiscovered(self):
        for lane, minimum in MIN_DISCOVERY.items():
            for n in (0, minimum - 1, True, str(minimum)):
                with self.subTest(lane=lane, count=n):
                    reports = good(); reports[lane]["tests"] = n
                    self.assertEqual(suite_gate(reports)["status"], "FAIL")

    def test_failure_error_skip_and_forged_pass(self):
        for lane in MIN_DISCOVERY:
            for field, value in (("failures", 1), ("errors", 1), ("skips", 1), ("passed", False),
                                 ("passed", 1), ("errors", False), ("skips", None)):
                with self.subTest(lane=lane, field=field, value=value):
                    reports = good(); reports[lane][field] = value
                    self.assertEqual(suite_gate(reports)["status"], "FAIL")

    def test_only_documented_timings_ignored(self):
        a = {"source": {"case": "spline"}, "elapsed_ms": 8,
             "evidence": {"B1": {"edit": {"full_ms": 2, "incremental_ms": 3, "record": {"proof": 1}}}}}
        b = copy.deepcopy(a); b["elapsed_ms"] = 9; b["evidence"]["B1"]["edit"]["full_ms"] = 7
        self.assertTrue(semantic_equal(a, b))
        for field in ("elapsed_ms", "full_ms", "incremental_ms"):
            with self.subTest(field=field):
                c = copy.deepcopy(b); c["evidence"]["B1"]["edit"]["record"][field] = 0
                self.assertFalse(semantic_equal(a, c))
        b["evidence"]["B1"]["edit"]["record"]["proof"] = True
        self.assertFalse(semantic_equal(a, b))


if __name__ == "__main__":
    unittest.main()
