# TSE-U: change estimates with their uncertainty and evidence, on a synthetic stone monument

TSE-U asks when a change between two scans of a stone element can be claimed, and what has to be recorded so that the claim can be checked. It is a synthetic benchmark. Two-epoch point clouds are sampled from a survey-derived model of the Magoksa five-storey stone pagoda, with known changes. The experiment then measures how registration choices, viewing geometry, noise and the decision rule affect the estimate and the decision. The results are written as an evidence graph next to the documentary records of the same stones.

**Scope.** This is a controlled, synthetic proof of concept. It does not measure the pagoda, evaluate a scanner, or segment stones automatically: element identities come from the model.

## Research questions

1. **RQ1.** How do the observation geometry and the registration choice affect whether element-level displacement can be observed and estimated?
2. **RQ2.** Can a locally scaled uncertainty separate real change from noise and registration error at a controlled false-positive rate?
3. **RQ3.** Do rules that check observability, uncertainty and evidence type stop unsupported condition claims that a source-present check accepts?

## Method

- **Reference geometry.** The scene is the Blender model of the Magoksa twin: 122 stone face-pieces, in metres, at commit 61cdaad of the author's private HBIM_3D_visualization repository. The exported geometry is included in [data/sample/](data/sample/), so the benchmark runs without access to that repository. It was exported with [blender/export_scan_geometry.py](blender/export_scan_geometry.py) and checked for units, identifiers and hash ([data/geometry_manifest.json](data/geometry_manifest.json)).
- **Visibility.** Two stations, south-east and south, cast one ray per 1 cm surface cell; 42 million rays in total.
- **Epochs.** The two epochs are sampled independently from the visible cells, so no point is shared between them.
- **Changes and conditions.**
  - Rigid shifts of the target elements: 0, 2, 5, 10 or 20 mm.
  - Gaussian noise of 0.5, 2 or 5 mm.
  - Full or half density, and 0 or 30 % occlusion.
  - A pose perturbation of 10 mm and 0.2° between the epochs.
- **Registration.** Point-to-point or point-to-plane ICP, either on all points or on predefined stable controls in the base. The pose covariance comes from a block bootstrap of the control correspondences.
- **Estimation.** The change estimate is a local normal-projected distance, inspired by M3C2 but not M3C2. It is computed in 25 mm cylinders on a 50 mm grid of core points. The element value is the median of its cores.
- **Uncertainty.** The core spread and the propagated registration covariance, combined in quadrature ([src/uncertainty.py](src/uncertainty.py)).
- **Decision rules.** Four rules are compared:
  - a fixed 5 mm threshold;
  - a fixed threshold set on the pilot split for a 5 % false-positive rate;
  - the nominal 1.96 × u;
  - k × u, with k taken from the pilot split's unchanged elements.
- **Outcomes.** Each assessment ends as "significant change", "not detected" or "insufficient observation".

The protocol was frozen before the pilot and test splits were run ([PROTOCOL.md](PROTOCOL.md)), and only the evaluation reads the truth files.

## Results

| Experiment | Size | Result |
|---|---|---|
| A, main comparison | 600 test pairs × 4 registrations; 120 pilot pairs for calibration | Point-to-plane on stable controls: error at targets 1.4 mm (median, 2 mm noise); mean absolute error of the normal estimate 0.60–0.73 mm. On all points the registration absorbs 56–60 % of the change. Point-to-point leaves a twist of about 0.13°. |
| Null | 200 pairs without change | 1.96 × u flags 58 % of unchanged elements; k × u (k = 8.45 from the pilot) flags 1.65 % (95 % CI 0.83–2.58). |
| B0, analytic controls | four shapes, three face sets | One plane constrains 3 of 6 pose parameters. A translation is recovered in full only from three non-parallel faces. |
| B1, direction | 140 pairs, two stations | Normal shifts are detected; a 10 mm slide along the face is estimated as 0.6 mm and detected in 3 % of cases. |
| B2, scale | 40 pairs, radii 10–100 mm | The detection limit falls from 2.2 to 0.75 mm up to 50 mm, while a 5 mm recess shrinks to 3.5 mm and then to 0.9 mm at 100 mm. |
| C, claims | 204 claims, 11 corruption types | Corrupted claims accepted: 100 % (source present), 52 % (element, epoch, unit), 0 % (with observability and uncertainty). The rules were written together with the corruptions. |
| Evidence graph | 156 assessments | SHACL conforms; six competency questions answered. |

The main negative result is that **the modelled uncertainty is about three times too small**. Errors grow with height above the stable controls, from 0.2 mm to 1.2 mm in spread. A systematic residual tilt of about 0.01°, which the bootstrap does not represent, drives much of this. [results/validation_report.md](results/validation_report.md) gives every number with its source file. [results/limitations.md](results/limitations.md) lists what the benchmark does not show.

![Experiment B1: a normal-direction estimate recovers shifts along the face normal but reads a 5 or 10 mm slide along the face as about zero.](figures/a_geometry_observability.png)

![Registration error by method and control region; absorption of the change when all points are used; and error growing with height above the stable controls.](figures/b_registration_displacement.png)

Further figures: [detection and scale](figures/c_detection_scale.png), [claim decisions](figures/d_claim_decisions.png) and [the evidence of one element](figures/e_feature_evidence.png).

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pytest -q                                              # 19 tests, about 2 s
python -m src.prepare_geometry                         # audit the exported geometry
python -m src.observability                            # B0 analytic controls
for s in sanity pilot test null200 b1 b1_null b2; do python -m src.run_benchmark --split $s; done
python -m src.evaluate                                 # reads the truth files; writes results/
python -m src.diagnose_bias                            # post hoc diagnosis
python -m src.benchmark_claims
python -m src.export_evidence
python -m src.plot_results
```

On an 8-core laptop the splits take about 20 minutes and the evaluation 3 minutes. The seeds are fixed in [configs/benchmark.yaml](configs/benchmark.yaml), and each run records its configuration hash in [results/run_manifest.json](results/run_manifest.json).

| Path | Content |
|---|---|
| `src/` | geometry, simulation, registration, estimation, uncertainty, evaluation, claims, graph export, figures |
| `data/sample/` | the exported scan geometry (2.5 MB) and the transcribed records used by the claims |
| `results/raw/`, `results/truth/` | per-run estimates and the simulation truth, kept apart |
| `results/` | metrics, failure cases, the evidence graph (`evidence.ttl`), SHACL report and the reports |
| `ontology/` | the TSE-U vocabulary, SHACL shapes and the competency queries |

**AI assistance.** The code and the reports were drafted with an AI coding assistant (Claude Code) under the author's direction. The research questions, the experiment plan and its success criteria are the author's. Every number reported here is produced by the code in this folder and can be regenerated with the commands above.
