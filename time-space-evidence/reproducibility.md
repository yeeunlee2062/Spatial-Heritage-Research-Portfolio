# Reproducibility: Time–Space–Evidence

## 1. Source and version

| Part | Location | Version |
|---|---|---|
| TSE-U benchmark | [tse-u/](tse-u/) in this repository | Protocol, configuration and code frozen in commit `7904308` before the pilot and test splits; results in commit `34e92ef` |
| Gunsuri evidence view | [gunsuri-view/](gunsuri-view/) in this repository | Data file version 0.1.0 |
| v1 framework and prototype | [Digital-Heritage-Portfolio](https://github.com/yeeunlee2062/Digital-Heritage-Portfolio/tree/79c706a91df0796e0bd55019b7a401de031aab05/06_tse-collaborative-environment), folder `06_tse-collaborative-environment/` | Commit `79c706a91df0796e0bd55019b7a401de031aab05`; prototype at [time-space-evidence-for-ecosystem.netlify.app](https://time-space-evidence-for-ecosystem.netlify.app/) |

## 2. What can be checked from public files

- **TSE-U.** Everything: code, configuration, sample geometry, per-run estimates, truth files, metrics, the evidence graph and its SHACL report, and 19 tests. The [validation report](tse-u/results/validation_report.md) lists every change made after the freeze.
- **Evidence view.** The data file, the model and the rule results. The rules are recomputed in the browser from the data file on every load. The values themselves can be checked against the cited pages only with access to the unpublished report.
- **v1.** The description, figures and prototype. The data-entry sheet and graph are not public because they cite third-party figures.

## 3. Running the code

**TSE-U** (Python 3.9 or later; the CI runs Python 3.11):

```bash
cd tse-u
pip install -r requirements.txt
pytest -q                                   # 19 tests, about 2 s
```

The full sequence of splits, evaluation, claims, graph export and figures, with timings and seeds, is in [tse-u/README.md](tse-u/README.md#run-it). The seeds are fixed in [configs/benchmark.yaml](tse-u/configs/benchmark.yaml), and each run records its configuration hash in [results/run_manifest.json](tse-u/results/run_manifest.json).

**Evidence view** (Blender 5.3.1 and any static web server):

```bash
cd gunsuri-view
blender -b -P build_model.py                # rebuilds model/golden_hall.glb from golden_hall.json
python3 -m http.server 8765                 # then open http://127.0.0.1:8765/
```

The two figures in [media/](media/) were captured from this interface at 1600 × 1100 pixels, with `?select=GS-01` and with `?select=GS-05&hide=USV/n`.

## 4. Data and rights

- **TSE-U.** All point clouds and changes are synthetic. The survey values in `tse-u/data/sample/magoksa_records_extract.json` are cited to report and page.
- **Evidence view.** Dimensions and arguments come from an unpublished 2025 restoration-design report of the Department of Traditional Architecture, Korea National University of Heritage, cited to page; no figure of the report is reproduced. three.js (MIT licence) and Pretendard (SIL Open Font Licence) are loaded from jsDelivr.
- **v1.** Third-party figures cited in the graph are not redistributed.
