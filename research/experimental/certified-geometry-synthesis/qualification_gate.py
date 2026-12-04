"""Fail-closed qualification and exact timing-field projection for the synthesis lab.

A successful model campaign is not independent producer admission or production authority.
"""

import json

# Historical literal-head reports provide conservative minimum discovered test counts.
# B5's standalone toy oracle is separately executed by the laboratory.
MIN_DISCOVERY = {"A1": 113, "A2": 32, "B1": 112, "B5": 2}


def suite_gate(suites, *, core_subset=False):
    """Return explicit scope and fail on missing, empty, skipped or failed suites."""
    if core_subset:
        if suites == {"status": "NOT_RUN_CORE_SUBSET"}:
            return {"status": "CORE_SUBSET_ONLY", "full_suite_gate": "NOT_RUN", "failures": []}
        return {"status": "FAIL", "full_suite_gate": "FAIL", "failures": ["unexpected core suite report"]}
    failures = []
    if type(suites) is not dict or set(suites) != set(MIN_DISCOVERY):
        return {"status": "FAIL", "full_suite_gate": "FAIL", "failures": ["missing or unexpected donor lane"]}
    for lane, minimum in MIN_DISCOVERY.items():
        report = suites[lane]
        if type(report) is not dict:
            failures.append(f"{lane}: invalid report")
            continue
        count = report.get("tests")
        if type(count) is not int or count < minimum:
            failures.append(f"{lane}: insufficient discovered tests (expected at least {minimum})")
        if report.get("passed") is not True:
            failures.append(f"{lane}: suite did not pass")
        for key in ("failures", "errors", "skips"):
            if type(report.get(key)) is not int or report[key] != 0:
                failures.append(f"{lane}: nonzero or invalid {key}")
    status = "FAIL" if failures else "PASS"
    return {"status": status, "full_suite_gate": status, "failures": failures}


def semantic_record(record, path=()):
    """Exclude only documented timing slots, never identically named receipt fields."""
    if isinstance(record, dict):
        excluded = ({"elapsed_ms"} if path == () else
                    {"full_ms", "incremental_ms"} if path == ("evidence", "B1", "edit") else set())
        return {k: semantic_record(v, path + (k,)) for k, v in record.items() if k not in excluded}
    if isinstance(record, list):
        return [semantic_record(v, path + (i,)) for i, v in enumerate(record)]
    return record


def semantic_equal(a, b):
    return json.dumps(semantic_record(a), sort_keys=True, separators=(",", ":")) == json.dumps(semantic_record(b), sort_keys=True, separators=(",", ":"))
