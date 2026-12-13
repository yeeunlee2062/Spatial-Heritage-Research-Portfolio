# Reproducibility: Magoksa stone pagoda

## 1. Source and version

The code, transcribed records, models, exposure series and graph are kept in the author's private repository, HBIM_3D_visualization, and are available on request. The commits below identify the versions behind the case study.

| What | Commit |
|---|---|
| Explorer, pipeline, records and graph as deployed | `61cdaad` |
| Method audit: pre-survey window, surface-level analysis, crosswalk, evidence status, tests (branch `method-audit-p0`) | `b92696f` |

## 2. What can be checked from public files

- **Survey values and exposure.** The values used by TSE-U are in [magoksa_records_extract.json](../time-space-evidence/tse-u/data/sample/magoksa_records_extract.json): damage shares for the 122 face-pieces, the storey offsets and the five source conflicts, each cited to its report and page, and the modelled 1991–2015 exposure of the 101 surfaces.
- **Geometry.** The exported presentation model is in [magoksa_scan_geometry.npz](../time-space-evidence/tse-u/data/sample/magoksa_scan_geometry.npz), with its units, identifiers and hash in [geometry_manifest.json](../time-space-evidence/tse-u/data/geometry_manifest.json).
- **Not checkable.** The correlation analysis, the sensitivity runs and the 17 tests need the private repository.

The explorer at [magoksa-pagoda-twin.netlify.app](https://magoksa-pagoda-twin.netlify.app/) is built from `61cdaad`. The explorer was not regenerated in the audit. Its condition-space view still shows the stone-level correlation with the 1991–2020 climate normals, which the README of the private repository now describes as descriptive only. The inferential results quoted in the case study come from `b92696f`.

## 3. Running the code (with access to the private repository)

### Environment

- Python 3.9 or later with the pinned packages in `src/requirements.txt` (numpy 2.0.2, pandas 2.3.3, rdflib 7.6.0, pyshacl 0.40.2, Pillow 11.3.0).
- Blender 5.3, run headless, for the `blender_*.py` scripts only.

Every Python step runs from the repository root in isolated mode (`python -I`).

### Results quoted in the case study

```bash
git checkout b92696f
python -I src/compare_pre2016.py .        # surface-level analysis, about 90 s
python -I src/exposure_sensitivity.py .   # thresholds and face orientation
python -I src/id_crosswalk.py .           # 122 records, model objects and graph nodes
python -I src/feature_evidence.py .       # evidence status of 59 features, displacement records
python -m pytest -q tests                 # 17 tests
```

| Output | Content |
|---|---|
| `data/compare_pre2016.json` | ρ, intervals and adjusted p-values for 1991–2015, 2006–2015 and the 1991–2020 normals, with and without the north face; the earlier row-level result is kept for comparison |
| `data/exposure_sensitivity_rho.csv` | ρ under wet thresholds 0.25, 0.5, 1.0 L/m², dark thresholds 0.5, 1, 2 kWh/m² and face rotations of ±5° and ±15° |
| `data/element_id_crosswalk.csv`, `data/model_manifest.json` | one row per record with model node, graph IRI, orientation check; model hash and unit check |
| `data/feature_evidence.csv`, `data/displacement_records.csv` | evidence status per geometric feature; displacement records with their comparability |
| `docs/method_validation.md`, `CHANGELOG.md` | the audit, with the earlier and revised results side by side |

**Seeds and resampling.** `compare_pre2016.py` uses the seed 20261213, with 10,000 within-member permutations and 5,000 member bootstrap draws. The default run of `src/exposure.py` reproduces the published exposure files byte for byte (SHA-256 of `data/twin_exposure.json` begins `31479eff`).

The figure [media/surface_analysis.png](media/surface_analysis.png) is drawn from `data/compare_pre2016.json` by [make_case_figures.py](../.github/scripts/make_case_figures.py).

## 4. Data and rights

- **Survey reports.** Values are transcribed from the published reports and cited to document and page. No drawings, maps or photographs from the reports are reproduced.
- **Climate data.** ERA5 hourly reanalysis (Copernicus Climate Change Service), obtained through the Open-Meteo API under CC BY 4.0. The responses used are stored in `data/raw/era5_hourly/` of the private repository.
- **Restricted data.** No restricted or partner data are used.
