# CERTIFIED-GEOMETRY-RESEARCH-SYNTHESIS-001

Research-only / Draft/HOLD. 4 December 2026. Evidence classification: DETERMINISTIC_MODEL. This is an additive experiment, not a production admission, original-source closure, native B-rep or STEP implementation. No MC-B/MC-1, historical census, operation coverage or production authority changes.

## Reproduction

Requires Python 3.10+ and Git; no third-party Python packages. The lab extracts the Python sources in four pinned donor subtrees from the local Git object database into isolated temporary directories, checks each SHA-1 Git blob, and executes each lane in a separate Python subprocess (avoids same-named receipt_integrity modules). No checkout, donor edits, automatic fetch or registry modification. From a full repository clone (or fetch the relevant remote branch refs first):

```sh
git fetch origin refs/pull/470/head refs/pull/471/head refs/pull/472/head refs/pull/473/head
python research/experimental/certified-geometry-synthesis/lab.py --self-test
python research/experimental/certified-geometry-synthesis/lab.py --repo . --qualify --out qualification.json
python research/experimental/certified-geometry-synthesis/lab.py --repo . --serve
```

Open http://127.0.0.1:8765 in a browser. Stop with Ctrl+C. The evaluator binds only to loopback, runs real donor algorithms on request and exports the complete record; the plotted residual is sampled for visualization only. For the downloadable standalone lab, replace the script path with the extracted lab.py and supply the absolute path to the local repository with `--repo`.

Single record: `python lab.py --repo /path/to/clone --out experiment.json`. Replay: `python lab.py --repo /path/to/clone --replay experiment.json --expected-source <trusted-source-sha256>`. The expected source digest must be obtained separately from the record being challenged; a self-supplied digest does not authenticate an external source. Replay recomputes donor receipts and compares the complete semantic record excluding timings. Git object pins establish exact source identity, not original CAD source custody or external authorship.

## Research architecture and boundaries

A1 #470 (fe0dada7), A2 #471 (d9cb56e7), B1 #473 (cc67313f), B5 #472 (20c55ebb); accepted main 48222d6c. Exact full pins in lab.py. A1 uses pi phase, A2 uses 2pi: the explicit rate conversion 1 to 1/2 is tested at the rational event of -1+sin(pi*t). A1 gives exact rational equality and a bounded quadratic algebraic-time decision; A2 supplies exact local valuation/sign, not unrestricted open-root isolation. The shared polynomial subset uses zero-harmonic rational coefficients. No bypass of B1's existing harmonic-source admission or its historical head registry.

B1 consumes normalized exact polynomial pieces reconstructed independently from the source. For circle/line residual (t-c)^2+y^2-r^2, a rational square root of r^2-y^2 gives a complete analytic root list on [0,1]; partition also includes the vertex. Irrational roots refuse rather than round. Polynomial contact (t-r)^n for n=1..3 gives exact root/order; boundary is distinguished from interior crossing or tangency. B1 verifies the sign partition independently of the analytical root list. These are scalar implicit event decisions, not general planar curve intersection.

A2 spline source grammar: cubic, clamped [0]*4+[1]*3+[2]*4, scalar rational controls [s,s/3,0,0,0,0,-1], positive s<=8 in the editable experiment. Direct Bernstein-to-power conversion independently checks A2 global polynomial coefficients after normalization, exact window and expected sided orders 2 and 3 at the shared knot. The edit doubles s, affecting only control 0 and 1, checks the actual new A2 spans and runs B1 local replacement followed by full strict readmission. The shared knot control 3 remains zero. Dependencies include knots, degree, phase, policy and exact donor identities; the fixed-span grammar is essential. No general B-spline/NURBS, native geometry, physical CAD ancestry or arbitrary reparameterization claim. B1's original transform and other tests are replayed by qualification.

The common JSON record includes typed experiment source, exact parameter bounds/coefficients, SHA-256 source identity, all donor Git blob pins, producer receipts, independently replayed checker results, event types, and (for spline) dependency contract and edit result. Arithmetic/parser resource caps are refusals, not root-free classifications. A1 and A2 local germs are not silently substituted for complete B1 certificates. Historical B1 consumer admission is HOLD, independent origin custody is HOLD.

## Performance and falsification

`--qualify` executes actual bounded geometry cases, phase conversion, A1 quadratic control, B5 dependency counterexamples, source/receipt mutation negatives, three matched B1 benchmark configurations, and donor unittest discovery. Both benchmark arms generate certificates, serialize the same full source/receipt records, strictly verify each edit, and hash the same ordered revision/parent/event trace. Production, strict replay and provenance timing are separately reported; the record's trace must match across arms. These are in-process Python timings excluding donor checkout/startup; report variability and no native speedup. The historical B1 209.243 vs 159.531 ms (64 edits) is not a result of this lab.

The B5 toy oracle is executed unchanged: finite radius-one positive control, remote/global dependency, two-step influence and ABA/history counterexamples. The static spline local-edit proof does not transfer to general CAD topology, dynamic partitions or external dependencies. A full strict readmission is retained even for reused leaves. Arithmetic self-test compares exact polynomial and independent Bernstein-form values; it does not execute donors.

## Qualification status at publication

Local self-test: 1,414 checks PASS, Python compilation PASS. Container GitHub DNS/network unavailable; exact donor code was inspected through the GitHub connector but could not be materialized into the runtime. Therefore full donor execution, browser end-to-end, matched performance, exact-head CI and independent acceptance are **NOT RUN / HOLD**. The provided portable runner must be executed on a clone with the pinned Git objects. Do not count historical donor results as new execution. No native/STEP/CyberSand evidence; production NO-GO. No general algebraic/analytic decidability claim. No donor source modification or merge.
