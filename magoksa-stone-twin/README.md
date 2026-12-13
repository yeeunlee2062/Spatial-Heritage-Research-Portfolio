# Magoksa stone pagoda: a per-stone condition model built from published surveys

Published survey records, a per-stone model and modelled climate exposure, joined through 122 stone identifiers, and an audit of the damage and exposure analysis built on them.

[Explorer](https://magoksa-pagoda-twin.netlify.app/) | [Reproducibility](reproducibility.md)

| At a glance | |
|---|---|
| **Heritage** | Five-storey stone pagoda at Magoksa, Gongju |
| **Data** | Survey reports of 1989, 2016 and 2023 and studies of the finial; ERA5 reanalysis, 1991–2025 |
| **Method** | Per-stone knowledge graph with SHACL shapes; Blender models from report dimensions; ray-cast exposure model |
| **Key result** | After correcting the unit of analysis and the climate window, the association between biological growth and irradiation fell from ρ = −0.39 to −0.26, and to −0.06 without the north face |
| **Status** | Independent case study on published data; schematic geometry |

![The explorer: the per-stone model coloured by element class, with the competency questions, the inspector and the time slicer.](media/explorer.jpg)

## 1. Research problem

The pagoda has been recorded by a measured survey (1989), a precision survey with laser scanning, structured light and drone imagery (2016), a condition survey (2023) and studies of its finial, each in its own units. A question such as "does biological growth follow the faces that receive less sun?" can only be asked once these records are attached to the same elements and compared over the right period. The project asks how far published records support such questions.

## 2. Data and contribution

| Component | Source | Used here as |
|---|---|---|
| Survey and condition reports, 1989–2023 | Published reports | Values transcribed from page images, each with its document and page |
| 2016 damage tables | Published report | 122 face-pieces, the stones visible on one face of one member, used as identifiers |
| Climate | ERA5 hourly reanalysis via Open-Meteo | Exposure series for 1991–2025 |

**Contribution.** Transcription and data model; a knowledge graph of 13,419 triples that conforms to its SHACL shapes, with 976 damage observations, 43 dimension records, 8 displacement observations and 404 surface exposure observations; two Blender models; the exposure model; the explorer; and the method audit. Where sources disagree (five values), both values are kept. The reports do not state whether two records at a corner describe one physical stone, so the model does not claim it.

**Not part of this work.** No field data were acquired.

## 3. Technical methodology

**Geometry.** Two Blender models are generated from report dimensions: an analysis model at LOD 200 and a presentation model with one object per face-piece. Both use the 2016 four-face mean widths and heights, with joints drawn at equal spacing. No registered raw scan was available, so neither is a scan-derived surface.

**Crosswalk and evidence status.** A crosswalk checks that each record has exactly one model object and one graph node, with consistent orientation and units. Each of the 59 geometric features is labelled by evidence status: 43 report means, 8 values on which the sources conflict, 5 interpreted, and 3 schematic, assumed or not applied.

**Exposure.** Ray casting on the analysis model gives each surface a rain-catch ratio for 24 wind directions, a sunlit fraction for 648 sun positions and a sky-view factor. Combined with hourly ERA5 reanalysis, these yield yearly driving rain, irradiation, wet freeze–thaw days and damp shaded days: modelled quantities, not microclimate measurements.

**Audit.** The earlier comparison treated 122 stone rows as independent, although the stones of one course share one exposure value, and its climate window ran past the 2016 survey. The revised analysis averages damage per exposure surface (76), restricts exposure to 1991–2015, uses permutations within each member and a bootstrap over the 19 members, and adjusts 23 exploratory pairs with the Holm and Benjamini–Hochberg procedures.

## 4. Evaluation and findings

| Evaluation | Result | What it shows |
|---|---|---|
| Earlier comparison, 122 stone rows | ρ = −0.39 | Overstated: rows are not independent and the window includes years after the survey |
| Revised comparison, 76 surfaces, 1991–2015 | ρ = −0.26 (95 % interval −0.50 to −0.02) | A weaker association |
| Revised comparison without the north face | ρ = −0.06 (−0.36 to 0.25) | The north face also carries the damage of the 1782 fire, so the overall relation is confounded with that event |
| Sensitivity: window, exposure thresholds, face rotation up to 15° | ρ changes by at most 0.002 with the window; the sign holds in 32 of 48 combinations | The direction is not robust to every modelling choice |
| Inspection rule | 24 stones flagged (23 before) | Hypotheses for inspection, not diagnoses |

![Biological growth against modelled irradiation for 76 surfaces, and the earlier and revised estimates of their rank correlation.](media/surface_analysis.png)

## 5. Limitations and reproducibility

- **Geometry.** Schematic and unsuitable for metric analysis; the 2016 storey offsets are displayed, not applied.
- **Displacement records.** Their reference points are not stated, so the 2009 and 2016 offsets are not differenced.
- **Exposure.** A 0.25° reanalysis grid, no shelter by trees or buildings, and freeze–thaw from air rather than stone temperature.
- **Scope.** An association within one monument, not a cause or a prediction.

The presentation model is the reference geometry of the synthetic benchmark in [TSE-U](../time-space-evidence/tse-u/). Commits, commands, seeds and tests are in [reproducibility.md](reproducibility.md).
