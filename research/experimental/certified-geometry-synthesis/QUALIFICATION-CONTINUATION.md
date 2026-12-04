# Qualification continuation — 4 December 2026

Research-only / Draft/HOLD. Parent synthesis #474 at `8832a872119948dc22081096745c7b42e9e19352`; unchanged accepted main `48222d6c40b15ad42cc36d56e6d25f3b284e7fc9`. All four donor PR heads were re-read and matched the original pins. This is a qualification-boundary correction, not a new geometry theorem or fresh donor qualification.

## Falsifiers and correction

1. The parent `--qualify` wrote reports containing unsuccessful or empty donor discovery, but its final exit path did not enforce those reports. B5 discovery was omitted (the standalone toy oracle was included). The new gate requires all four lane reports, positive conservative discovery floors A1=113, A2=32, B1=112, B5=2, explicit true pass status, zero failures/errors/skips, and signals failure after writing the report. Floors are historical test-discovery controls, not independent completeness proofs; the A2 floor is based on the reported prior 32-test review, not a new current-head count. The six-blob mode stays explicitly CORE_SUBSET_ONLY.
2. The parent recursive semantic projection stripped elapsed_ms, full_ms and incremental_ms anywhere, including unexpected nested receipt keys. A local isolated reproduction of the literal parent functions accepted an added full_ms field inside an A1 receipt; the new comparison rejected it. Only the root elapsed_ms and evidence.B1.edit full_ms/incremental_ms slots are excluded. Source pins and donor verification remain unchanged.
3. The prior 13/13 semantic replay evidence was not executed by the published qualify command itself. The command now reruns each admitted source and checks strict semantic equality.

## Actual local evidence

CPython local execution of the two new boundary files: **6/6 unit-test methods PASS**, including under-discovery, false pass, skipped/error counts, bool/int alias and unexpected timing-key injection. Git blob identities of locally tested files:

- qualification_gate.py: `e3b0708d84354c2d46908b86bc22a2b60c4cff8d`
- test_qualification_gate.py: `c5bece042d2fc8422d922b8c02a3d06fbe9ac80d`

The tests exercise synthetic report metadata and the actual new projection; they are not donor geometry tests. The full repository checkout was attempted and blocked by GitHub DNS resolution. The modified full lab CLI, all donor suites, exact-head hosted checks and Windows/browser end-to-end remain **NOT RUN** for this continuation. Prior 1,420 checks, 13 geometry specimens, 13 replays, benchmark and B5 results stay attached to the earlier source, not silently transferred. No protected source/authority/registry, CI, native B-rep, STEP, CyberSand or donor branch changes.

**Disposition:** qualification-boundary regression GO locally; integrated current-head execution and distinct independent A3/B5 admission HOLD; production NO-GO. MC-B/MC-1 NOT_ESTABLISHED; production_authorized=false. Do not merge.
