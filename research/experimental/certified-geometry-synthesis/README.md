# CERTIFIED-GEOMETRY-RESEARCH-SYNTHESIS-001

Research-only / Draft/HOLD. 4 December 2026. Evidence classification: DETERMINISTIC_MODEL. This is an additive experiment, not a production admission, original-source closure, native B-rep or STEP implementation. No MC-B/MC-1, historical census, operation coverage or production authority changes.

## Reproduction

Requires Python 3.10+; no third-party Python packages. Full donor-tree replay requires Git. The portable six-blob subset requires no Git or network. The lab extracts the Python sources in four pinned donor subtrees from the local Git object database into isolated temporary directories, checks each SHA-1 Git blob, and executes each lane in a separate Python subprocess (avoids same-named receipt_integrity modules). No checkout, donor edits, automatic fetch or registry modification. From a full repository clone (or fetch the relevant remote branch refs first):

```sh
git fetch origin refs/pull/470/head refs/pull/471/head refs/pull/472/head refs/pull/473/head
python research/experimental/certified-geometry-synthesis/lab.py --self-test
python research/experimental/certified-geometry-synthesis/lab.py --repo . --qualify --out qualification.json
python research/experimental/certified-geometry-synthesis/lab.py --repo . --serve
```

Open http://127.0.0.1:8765 in a browser. Stop with Ctrl+C. The evaluator binds only to loopback, runs real donor algorithms on request and exports the complete record; the plotted residual is sampled for visualization only. For the downloadable standalone lab, extract the ZIP, run `launch.cmd` on Windows or `python lab.py --core-dir core --serve` in a terminal. `python lab.py --core-dir core --qualify --out qualification.json` uses six byte-matched core modules and labels full donor suites NOT_RUN_CORE_SUBSET. No clone or network is required for that subset. Enter reduced rational strings (e.g. 1/6), not decimals or exponent notation.

Single record: `python lab.py --repo /path/to/clone --out experiment.json`. Replay: `python lab.py --repo /path/to/clone --replay experiment.json --expected-source <trusted-source-sha256>`. The expected source digest must be obtained separately from the record being challenged; a self-supplied digest does not authenticate an external source. Replay recomputes donor receipts and compares the complete semantic record excluding timings. Git object pins establish exact source identity, not original CAD source custody or external authorship.

## Research architecture and boundaries

A1 #470 (fe0dada7), A2 #471 (d9cb56e7), B1 #473 (cc67313f), B5 #472 (20c55ebb); accepted main 48222d6c. Exact full pins in lab.py. A1 uses pi phase, A2 uses 2pi: the explicit rate conversion 1 to 1/2 is tested at the rational event of -1+sin(pi*t). A1 gives exact rational equality and a bounded quadratic algebraic-time decision; A2 supplies exact local valuation/sign, not unrestricted open-root isolation. The shared polynomial subset uses zero-harmonic rational coefficients. No bypass of B1's existing harmonic-source admission or its historical head registry.

B1 consumes normalized exact polynomial pieces reconstructed independently from the source. For circle/line residual (t-c)^2+y^2-r^2, a rational square root of r^2-y^2 gives a complete analytic root list on [0,1]; partition also includes the vertex. Irrational roots refuse rather than round. Polynomial contact (t-r)^n for n=1..3 gives exact root/order; boundary is distinguished from interior crossing or tangency. B1 verifies the sign partition independently of the analytical root list. These are scalar implicit event decisions, not general planar curve intersection.

A2 spline source grammar: cubic, clamped [0]*4+[1]*3+[2]*4, scalar rational controls [s,s/3,0,0,0,0,-1], positive s<=8 in the editable experiment. Direct Bernstein-to-power conversion independently checks A2 global polynomial coefficients after normalization, exact window and expected sided orders 2 and 3 at the shared knot. The edit doubles s, affecting only control 0 and 1, checks the actual new A2 spans and runs B1 local replacement followed by full strict readmission. The shared knot control 3 remains zero. Dependencies include knots, degree, phase, policy and exact donor identities; the fixed-span grammar is essential. No general B-spline/NURBS, native geometry, physical CAD ancestry or arbitrary reparameterization claim. Each admitted geometry specimen also executes B1's actual midpoint split and negative affine transform, checks exact values and event side reversal, and strictly readmits the transformed records. Full donor test discovery is separate.

The common JSON record includes typed experiment source, exact parameter bounds/coefficients, SHA-256 source identity, all donor Git blob pins, producer receipts, independently replayed checker results, event types, and (for spline) dependency contract and edit result. Arithmetic/parser resource caps are refusals, not root-free classifications. A1 and A2 local germs are not silently substituted for complete B1 certificates. Historical B1 consumer admission is HOLD, independent origin custody is HOLD.

## Performance and falsification

`--qualify` executes actual bounded geometry cases, phase conversion, A1 quadratic control, B5 dependency counterexamples, source/receipt mutation negatives, three matched B1 benchmark configurations, and donor unittest discovery. Both benchmark arms generate certificates, serialize the same full source/receipt records, strictly verify each edit, and hash the same ordered revision/parent/event trace. Production, strict replay and provenance timing are separately reported; the record's trace must match across arms. These are in-process Python timings excluding donor checkout/startup; report variability and no native speedup. The historical B1 209.243 vs 159.531 ms (64 edits) is not a result of this lab.

The B5 toy oracle is executed unchanged: finite radius-one positive control, remote/global dependency, two-step influence and ABA/history counterexamples. The static spline local-edit proof does not transfer to general CAD topology, dynamic partitions or external dependencies. A full strict readmission is retained even for reused leaves. Arithmetic self-test compares exact polynomial and independent Bernstein-form values; it does not execute donors.

## Qualification status at publication

Local self-test: 1,420 checks PASS, Python compilation PASS. Six exact donor core files were reconstructed from connector-returned source and matched to their published Git blobs. Actual core-backed geometry 13/13, semantic replay 13/13, A1/A2 phase and quadratic controls, B5 4/4 and ten additional negative controls PASS; strict benchmark executed. Portable exact-core CLI spline and export/replay PASS. HTTP handler 4/4 and static Chromium rendering of those real records 4/4 PASS; direct browser navigation was administratively blocked. Full donor-tree Git extraction and complete test suites, exact-head hosted CI, owner Windows/Firefox browser end-to-end and distinct independent acceptance are **NOT RUN / HOLD**. See EVIDENCE.md and the portable raw JSON report. No native/STEP/CyberSand evidence; production NO-GO. No general algebraic/analytic decidability claim. No donor source modification or merge.

## Qualification-gate correction (continuation, 4 December 2026)

The original published evidence above remains attached to head `8832a872119948dc22081096745c7b42e9e19352`. The updated harness includes `qualification_gate.py`; retain it next to `lab.py` in portable copies. It now performs all 13 semantic replays as part of `--qualify`, discovers tests in all four pinned donor subtrees (B5's toy oracle is still run separately), checks conservative historical minimum test counts, refuses skipped/failed/missing/empty reports, and returns a nonzero exit status after writing the failure report. Core-only execution is explicitly `CORE_SUBSET_ONLY`, never a full-donor PASS. A PASS is only the scoped model discovery gate, not independent admission or a production decision.

Run the new standalone qualification-boundary regressions with:

```sh
cd research/experimental/certified-geometry-synthesis
python -m unittest -v test_qualification_gate.py
```

See `QUALIFICATION-CONTINUATION.md` for source-bound evidence and remaining HOLDs.
