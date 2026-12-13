# Magoksa stone pagoda: a per-stone condition model built from published surveys

[Open the explorer](https://magoksa-pagoda-twin.netlify.app/) | [Implementation](https://github.com/yeeunlee2062/HBIM_3D_visualization) | [Reproducibility](reproducibility.md)

## Research problem

The five-storey stone pagoda at Magoksa, Gongju, has been recorded by a measured survey (1989), a precision survey with laser scanning, structured light and drone imagery (2016), a condition survey (2023) and studies of its finial, each in its own units. A question such as "does biological growth follow the faces that receive less sun?" can only be asked once these records are attached to the same elements and compared over the right period. The project asks how far published records support such questions.

## Data and contribution

This is an independent case study on published reports and open climate data.

- **Transcription.** I transcribed the reports by hand from page images and kept the document and page of every value.
- **Identifiers.** The 2016 damage tables record face-pieces, the stones visible on one face of one member, and I used these 122 face-pieces as identifiers. The reports do not state whether two records at a corner describe one physical stone, so the model does not claim it.
- **Knowledge graph.** The graph holds 13,419 triples, conforms to its SHACL shapes and contains 976 damage observations, 43 dimension records, 8 displacement observations and 404 surface exposure observations. Where sources disagree (five values), both are kept.

## Technical methodology

**Geometry.** I generated two Blender models from report dimensions: an analysis model at LOD 200 and a presentation model with one object per face-piece.

- **Schematic.** Both use the 2016 four-face mean widths and heights, and their joints are drawn at equal spacing. No registered raw scan was available, so neither is a scan-derived surface.
- **Crosswalk.** It checks that each record has exactly one model object and one graph node, with consistent orientation and units.
- **Evidence status.** Each of the 59 geometric features is labelled: 43 report means, 8 values on which the sources conflict, 5 interpreted, and 3 schematic, assumed or not applied.

**Exposure.** Ray casting on the analysis model gives each surface a rain-catch ratio for 24 wind directions, a sunlit fraction for 648 sun positions and a sky-view factor. With hourly ERA5 reanalysis for 1991–2025 these yield yearly driving rain, irradiation, wet freeze–thaw days and damp shaded days: modelled quantities, not microclimate measurements.

![The explorer: the per-stone model coloured by element class, with the competency questions, the inspector and the time slicer.](media/explorer.jpg)

## Evaluation and findings

**Audit.** My earlier comparison reported ρ = −0.39 between biological growth and irradiation, but it treated 122 stone rows as independent although the stones of one course share one exposure value, and its climate window ran past the 2016 survey.

**Revised analysis.**

- **Unit.** Damage is averaged per exposure surface (76).
- **Window.** Exposure is restricted to 1991–2015.
- **Uncertainty.** Permutations within each member and a bootstrap over the 19 members.
- **Multiple comparisons.** Holm and Benjamini–Hochberg adjustment over 23 exploratory pairs.

**Result.**

- The association is ρ = −0.26 (95 % interval −0.50 to −0.02).
- Without the north face it is ρ = −0.06 (−0.36 to 0.25). The north face also carries the damage of the 1782 fire, so the overall relation is confounded with that event.

**Sensitivity.** Shifting the window changes ρ by at most 0.002; varying the exposure thresholds and rotating the faces by up to 15° keeps the sign in 32 of 48 pair and subset combinations. The inspection rule now flags 24 stones (23 before), as hypotheses for inspection, not diagnoses.

![Biological growth against modelled irradiation for 76 surfaces, and the earlier and revised estimates of their rank correlation.](media/surface_analysis.png)

## Limitations and reproducibility

- **Geometry.** Schematic and unsuitable for metric analysis; the 2016 storey offsets are displayed, not applied.
- **Displacement records.** Their reference points are not stated, so the 2009 and 2016 offsets are not differenced.
- **Exposure.** A 0.25° reanalysis grid, no shelter by trees or buildings, and freeze–thaw from air rather than stone temperature.
- **Scope.** An association within one monument, not a cause or a prediction.

The presentation model is the reference geometry of the synthetic benchmark in [TSE-U](../time-space-evidence/tse-u/), whose results are reported there. Commits, commands, seeds and tests are in [reproducibility.md](reproducibility.md).
