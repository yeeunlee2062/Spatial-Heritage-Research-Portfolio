# TSE-U validation report

All results are synthetic. The scans were generated from a survey-derived model of the Magoksa five-storey stone pagoda, and the changes were applied by the simulation. Nothing here measures a real monument or a real scanner.

Setup:

- Configuration hash `7f08ebeb286a86c3`; full settings in [configs/benchmark.yaml](../configs/benchmark.yaml).
- Protocol frozen in commit 7904308 before the pilot and test splits were run.
- Run log: [run_manifest.json](run_manifest.json).
- Thresholds and the factor k were fixed on the pilot split (120 pairs). The test split was evaluated once and not used to recalibrate.

**Primary configuration:** point-to-plane ICP on the stable controls, with the calibrated rule k × u. Its numbers below are for 2 mm noise unless stated otherwise.

## 1. Success criteria of the protocol

| Criterion | Outcome |
|---|---|
| 1. Sanity: identity and known transform recover the pose; a 10 mm shift is recovered within 0.5 mm without noise | **Met for point-to-plane, missed for point-to-point.** Identity: error ≤ 0.05 mm (median) for all variants. Known shift, stable controls: median error 0.04 mm, maximum 0.16 mm. Known transform, point-to-plane: rotation error ≤ 0.01°, error at targets ≤ 1.13 mm. Point-to-point on stable controls leaves a 0.33° twist and up to 17 mm at the targets ([sanity_checks.csv](sanity_checks.csv)). |
| 2. Two methods, two masks, four rules on the same pairs | **Met.** 600 test pairs × 4 registrations × 26 elements = 62,400 element rows. |
| 3. FPR of the uncertainty rules with intervals, against the nominal 5 % | **Reported; the nominal rule fails.** 1.96 × u gives 58.4 % false positives on 200 null pairs (95 % CI 54.5–62.3). The calibrated k × u gives 1.65 % (0.83–2.58), which is conservative at 2 mm noise. At 5 mm noise it gives 8.0 % (4.8–11.4) in the test split, above the nominal 5 %. |
| 4. Performance by magnitude and observation quality, with failures | **Met.** [detection_metrics.csv](detection_metrics.csv), [displacement_metrics_by_condition.csv](displacement_metrics_by_condition.csv) and [failure_cases.csv](failure_cases.csv). The failure list keeps 7,138 primary rows whose error exceeds 3 × u and 268 abstentions. |
| 5. SHACL conformance and provenance paths | **Met for the exported subset.** 6,132 triples and 156 assessments; the six competency questions return answers ([cq_results.json](cq_results.json)). Conformance shows structure, not accuracy. |

## 2. Registration (RQ1)

| Configuration (2 mm noise, no occlusion) | Largest error at targets, median (95th percentile) | Rotation error, median |
|---|---|---|
| point-to-plane, stable controls | 1.42 mm (2.67) | 0.014° |
| point-to-plane, all points | 5.32 mm (22.4) | 0.043° |
| point-to-point, stable controls | 9.60 mm (14.1) | 0.133° |
| point-to-point, all points | 7.57 mm (21.9) | 0.139° |

- **Absorption.** Registration on all points absorbs 56–60 % of the targets' shift into the transform (bias −1.12, −2.92, −5.87 and −11.9 mm at 2, 5, 10 and 20 mm). This is the deformation-absorption effect that the stable mask is meant to avoid.
- **Convergence.** 157 of 2,400 test registrations reached the 60-iteration limit before the convergence tolerance. Their estimates are kept and counted.
- **Observability from one side.** In B1, the south station sees the stable controls almost only on their south faces. The point-to-plane system then has a weak east–west direction (median condition number about 430, against 11 from the south-east station), and 60–90 % of its registrations stop at the iteration limit. Normal estimates on south faces stay within 0.4–1.0 mm (median absolute error), because the weak direction is tangent to them.
- **Analytic controls** ([observability.csv](observability.csv)):
  - One plane constrains 3 of the 6 pose parameters, and two planes constrain 5.
  - A corner and a rough patch constrain all 6.
  - A block translation measured by normal distances is recovered in full only from three non-parallel faces. From one face only the normal component is recovered; from two faces the vertical component is lost.

## 3. Displacement and uncertainty (RQ1, RQ2)

**Targets, primary configuration**

| Noise | Bias | MAE | RMSE | u (median) | Coverage of ±1.96 × u | Coverage of ±k × u |
|---|---|---|---|---|---|---|
| 0.5 mm | +0.32 to +0.37 mm | 0.34–0.37 mm | 0.41–0.44 mm | 0.12 mm | 21–31 % | 100 % |
| 2 mm | +0.36 to +0.54 mm | 0.60–0.73 mm | 0.76–0.91 mm | 0.25 mm | 41–51 % | 99.4–100 % |
| 5 mm | −0.02 to +0.58 mm | 1.84–2.38 mm | 2.35–2.96 mm | 0.46 mm | 21–32 % | 81–89 % |

Ranges are over the five change levels.

**The modelled uncertainty is about three times too small.** The pilot calibration gives k = 8.45 instead of 1.96.

A post hoc diagnosis ([null200_error_by_height.csv](null200_error_by_height.csv), [null200_residual_pose.json](null200_residual_pose.json)) shows where the error comes from:

- The error grows linearly with height above the stable controls, which lie in the base. The spread grows from 0.22 mm at the upper base die (1.3 m) to 1.16 mm at the fifth roof (6.5 m), and the bias from 0.09 to 0.67 mm.
- Over 200 null pairs, the residual registration pose has a mean tilt of 6.6 ± 0.8 and 7.0 ± 0.8 millidegrees about the east and north axes. It is unrelated to the applied perturbation (|r| ≤ 0.11).
- About half of the error variance (0.32 of 0.60 mm²) is common to all elements of one pair.

The block bootstrap estimates the variance of the pose, not this systematic tilt, and the core spread treats cores as independent. The cause of the tilt has not been isolated. It appears without noise as well (sanity, known transform), which points to the one-sided sampling of the control surfaces rather than to the noise.

## 4. Detection (RQ2)

| Rule (primary registration) | False positives, 0.5 / 2 / 5 mm noise | Detected at 2 mm | Detected at 5 mm | Detected at 10 mm |
|---|---|---|---|---|
| fixed 5 mm | 0 / 0 / 2.8 % | 0 / 0 / 16 % | 95 / 75 / 55 % | 99 / 99 / 96 % |
| fixed 3.44 mm (pilot 5 % FPR) | 0 / 0 / 7.0 % | 0 / 11 / 36 % | 99.5 / 99.8 / 74 % | 99 / 99 / 98 % |
| 1.96 × u (nominal LoD95) | 76 / 43 / 62 % | 99 / 99 / 77 % | 99.5 / 99.8 / 94 % | 99 / 99 / 99 % |
| k × u, k from pilot nulls | 0 / 0.05 / 8.0 % | 98 / 63 / 36 % | 99.5 / 99.2 / 67 % | 99 / 99 / 95 % |

Rates are per element; detection is over the changed targets, and false positives are counted on elements that did not change.

- **k × u against the fixed thresholds.** At comparable false-positive rates, k × u detects more 2 mm changes than either fixed threshold at 0.5 and 2 mm noise. At 5 mm noise it gives no gain over the fixed 3.44 mm threshold.
- **Calibration across noise levels.** One k was calibrated over all noise levels. It is conservative at low noise and too permissive at 5 mm. A k per noise level would need the noise to be known or estimated, which the protocol did not include.
- **Abstention.** About 3 % of rows are "insufficient observation" (too few valid cores), and they are counted in every denominator.

**Tangent motion (B1, south-east station, stable controls).**

| Shift | Estimated normal component | Detected |
|---|---|---|
| normal, 5 / 10 mm | 5.52 / 10.62 mm | 100 / 100 % |
| oblique, 5 / 10 mm (normal component 3.53 / 7.05 mm) | 3.75 / 7.82 mm | 88 / 100 % |
| tangent, 5 / 10 mm | 0.35 / 0.60 mm | 0 / 3 % |

A stone that slides 10 mm along its face is therefore reported as "not detected". The decision has to be read as "no change detected along the normal", never as "no change".

**Neighbourhood scale (B2, core level, stable controls).**

| Radius | Valid cores | Median LoD95 | Recovered depth of a 5 mm recess (40 mm radius, at its centre) |
|---|---|---|---|
| 10 mm | 60 % | 2.15 mm | 5.59 mm |
| 25 mm | 100 % | 1.08 mm | 4.69 mm |
| 50 mm | 100 % | 0.75 mm | 3.52 mm |
| 100 mm | 100 % | 0.90 mm | 0.92 mm |

- **Trade-off.** Larger neighbourhoods lower the detection limit until about 50 mm. They also smooth a local recess away, and beyond 50 mm the limit rises again.
- **Core level.** At this level, 1.96 × u flags 13–31 % of unchanged cores, consistent with the underestimated u above.

## 5. Claim validity (RQ3)

The benchmark has 204 claims: 100 valid and 104 corrupted, across 11 corruption types. They come from the transcribed Magoksa records and the synthetic runs, and are split into development and test halves.

| Validator | Corrupted claims accepted (test half) | Valid claims accepted | Abstention |
|---|---|---|---|
| C0: a source is cited | 100 % | 100 % | 0 % |
| C1: + element, epoch, unit, directness | 51.9 % | 100 % | 0 % |
| C2: + observability, uncertainty, decision, conflicts | 0 % | 100 % | 3.9 % |

C1 stops wrong elements, epoch mismatches, unit mismatches, indirect sources and differences presented as measurements. It accepts these corruptions:

- a non-detection reported as zero change;
- a 3D vector from a single face;
- modelled exposure presented as measured;
- causal or intervention claims;
- a claim that ignores a registered conflict.

C2 rejects all eleven types.

The corruption types and the rules were written together. C2's result therefore shows that the rules implement their specification; it does not estimate how they would perform on claims written by others ([claim_metrics.csv](claim_metrics.csv), [claim_acceptance_by_corruption.csv](claim_acceptance_by_corruption.csv)).

## 6. Changes after the protocol was frozen

- **Before the test split:** two estimator filters (maximum curvature and normal deviation), recorded in [PROTOCOL.md](../PROTOCOL.md).
- **After the test split, changing no estimate, threshold or decision:**
  - The evaluation takes each sanity case label from its own row instead of from row order.
  - The combination and calibration functions moved to `src/uncertainty.py`.
  - `register.icp` gained an optional minimum-norm solver, used only by the analytic controls (B0) for rank-deficient shapes; the default solver of all splits is unchanged.
  - The diagnosis in section 3 (`src/diagnose_bias.py`) was added after the results were seen and is labelled post hoc.
  - `src/export_evidence.py` and `src/plot_results.py` read the results and write no new estimates.
- **Before the test split was evaluated:** the claim benchmark and its rules were written while the test split was running.
