# TSE-U benchmark protocol

This protocol was frozen before the pilot and test splits were run. The configuration it
refers to is [`configs/benchmark.yaml`](configs/benchmark.yaml); its hash is recorded in
`results/run_manifest.json` for every split. Two estimator settings were added after the
sanity split and before any pilot or test pair was generated (see "Changes before the test
split" below).

## Scope

The benchmark is a **synthetic proof of concept**. It asks how observation geometry,
registration choices and uncertainty estimates affect element-level change estimates on the
geometry of a real stone monument. It does not evaluate a terrestrial laser scanner, a real
monitoring campaign or the deterioration of the Magoksa pagoda.

## Reference geometry

- Source: `blender/pagoda_detailed.blend` of
  [HBIM_3D_visualization](https://github.com/yeeunlee2062/HBIM_3D_visualization) at commit
  `61cdaad`, the presentation model built from the 1989 and 2016 survey reports. Each of its
  122 stone objects is one face-piece record of the 2016 damage tables, not a verified
  physical stone (see `data/element_id_crosswalk.csv`).
- Export: `blender/export_scan_geometry.py` writes the world-space triangles in metres and,
  for two virtual stations 8 m from the pagoda axis at 1.6 m height (south-east `SE` and
  south `S`), a line-of-sight visibility bit for every sub-triangle of at most 10 mm edge.
- Unit check: the ground stone's model width is compared with the 2,307.75 mm four-face mean
  of the 2016 report (tolerance 1 mm).

## Roles, fixed by rule before any run

| Role | Members | Use |
|---|---|---|
| target | storey body and roof stones `B1`–`B5`, `R1`–`R5` | receive the synthetic change |
| holdout | upper base die `UBD` | stable, never used for registration, evaluated like targets |
| stable control | `GB`, `LBF`, `LBD`, `LBC`, `UBC`, `BS1`, `BS2` | registration with the stable mask |
| context | other visible objects (noban, finial, faces below the area threshold) | present in the point clouds |

Targets and holdouts must expose at least 0.05 m² of main face (within 15° of the face
direction) to the station. With the `SE` station this gives 20 targets and 6 holdouts.

## Simulation

Epoch 0 and epoch 1 are independent Poisson samples of the visible surface (separate random
generators, no shared point identifiers). Epoch 1 then receives, in order: the known change of
the targets, a contiguous azimuth band removed for the occlusion condition, isotropic Gaussian
noise and a rigid pose perturbation (10 mm translation and 0.2° rotation about random axes).
The ground truth is written to `results/truth/` and read only by `src/evaluate.py`.

## Splits and seeds

| Split | Purpose | Design | Seeds |
|---|---|---|---|
| sanity | correctness | identity, known transform, known 10 mm shift; noise 0 | 0–2 |
| pilot | calibration only | change 0; noise 0.5, 2, 5 mm; density 1.0, 0.5; occlusion 0, 0.3 | 1000–1009 |
| test | experiment A | change 0, 2, 5, 10, 20 mm with the same 12 observation conditions | 2000–2009 |
| null200 | false-positive rate | change 0; noise 2 mm; density 1.0; occlusion 0 | 3000–3199 |
| b1, b1_null | experiment B1 | change 5, 10 mm (and 0); direction normal, tangent, oblique; stations S, SE | 4000–4009, 4100–4109 |
| b2 | experiment B2 | rigid 0, 2, 5 mm and a 5 mm local recess of 40 mm radius; radii 10, 25, 50, 100 mm | 5000–5009 |

Density 1.0 is 20,000 points per m² (about 7 mm spacing). Every pair is generated from a
seed sequence that includes the split, the seed and the condition, so pairs are independent
across conditions, while all registration variants of one pair see the same data.

## Methods compared on the same pairs

- Registration: point-to-point and point-to-plane ICP with identical preprocessing (20 mm voxel
  centroids, epoch-0 normals from 12 neighbours), correspondence distance 50 mm, at most 60
  iterations, and two masks: all points, or the stable controls only. The stable mask uses the
  reference model's labels, so it is an oracle control and is reported as such.
- Change estimation: local normal-projected distance in cylinders of 25 mm radius and 50 mm
  half-length around core points on a 50 mm grid, aggregated per element by the median.
- Uncertainty: noise term from the spread of core estimates; registration term from a
  spatial block bootstrap of the converged registration (0.4 m blocks, 200 draws) propagated
  to the element centroid along its normal.

## Decision rules

Each element receives `significant_change`, `not_detected` or `insufficient_observation`
(fewer than 5 valid cores, or failed registration). `not_detected` does not mean that no
change occurred.

| Rule | Threshold on the absolute estimate |
|---|---|
| fixed_5mm | 5 mm, fixed in advance |
| fixed_fpr | the 95th percentile of absolute null estimates in the pilot split, per method and mask |
| lod95 | 1.96 times the element's combined standard uncertainty |
| calibrated_uncertainty | k times that uncertainty, with k the 95th percentile of the absolute ratio of estimate to uncertainty in pilot nulls, per method and mask |

The pilot split is used only to set `fixed_fpr` and `k`. Neither is changed after the test
split has been run.

## Metrics

Registration: rotation error (degrees) and displacement error at the target centroids (mm)
against the known pose, iterations, convergence and conditioning. Displacement: signed bias,
MAE, RMSE and median absolute error against the true normal component, with the number of
valid estimates out of all estimates. Detection: false-positive rate on true-zero elements
(targets of null pairs, and holdouts of all pairs), recall by change magnitude, precision and
F1, and the abstention rate. Uncertainty: empirical coverage of the 95 % interval, median
interval width, LoD95 and the power-based detectable change `(1.96 + 0.842) u`. Confidence
intervals are percentile bootstraps over pairs (2,000 resamples), because elements of one
pair share the registration and are not independent.

## Success criteria (targets, not results)

1. Sanity checks pass: identity and known transform recover the pose; a known 10 mm shift is
   recovered within 0.5 mm by the stable-mask point-to-plane variant without noise.
2. Two registration methods, two masks and four decision rules are compared on the same pairs.
3. The false-positive rate of the uncertainty-based rules on null elements is reported with a
   confidence interval and compared with the nominal 5 %. If the coverage target is missed it
   is reported as missed; the test split is not used to recalibrate.
4. Performance by change magnitude, degradation with observation quality, and failures are
   reported, including the cases that look unfavourable.
5. The evidence graph conforms to its SHACL shapes and every assessment has a provenance path.
   Conformance shows structural consistency only, not measurement accuracy.

## Changes before the test split

The sanity split (noise 0, known 10 mm shift) showed that roof elements under-read the shift
(7.9–8.6 mm). Cores on the thin eave strips took their normal from the adjacent underside, so
the element median mixed two directions. Two core filters were added before the pilot and test
splits were generated: a planarity limit (`max_curvature: 0.05`) and a normal-consistency limit
(`max_normal_deviation_deg: 15`). After the change the known shift was recovered with a median
error of 0.06 mm (maximum 0.16 mm) for the stable-mask point-to-plane variant.
