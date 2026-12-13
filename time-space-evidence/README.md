# Time–Space–Evidence: from interpretative evidence to measurement uncertainty

An element-centred evidence model for heritage reconstruction, applied to a lost timber hall, extended to change estimated from point clouds (TSE-U), and brought back to the hall as an evidence view that checks documentary claims.

[Original framework (v1)](original-tse/) | [TSE-U benchmark](tse-u/) | [Gunsuri evidence view](gunsuri-view/) | [v1 prototype](https://time-space-evidence-for-ecosystem.netlify.app/) | [Reproducibility](reproducibility.md)

| At a glance | |
|---|---|
| **Heritage** | Main hall of the Gunsuri Temple Site, Buyeo (v1 and the evidence view); Magoksa stone pagoda (TSE-U) |
| **Data** | Excavation reports, texts and comparable halls (v1); an unpublished 2025 restoration-design report (evidence view); synthetic two-epoch point clouds (TSE-U) |
| **Method** | Reconstruction types per element (US, USV/s, USV/n) in CIDOC CRM extensions; a SOSA and PROV-O chain from observation to change assessment, with SHACL shapes and claim rules |
| **Key result** | A calibrated threshold reduced false change flags on unchanged elements from 58 % to 1.65 %; the evidence view rejects 4 of 7 documentary claims and flags a dimension conflict in its source |
| **Status** | v1: one real case, abstract at Digital Humanities 2026; TSE-U: synthetic proof of concept; evidence view: schematic prototype |

![The evidence view of the Gunsuri main hall: elements coloured by reconstruction type, the evidence of the selected element with page references, a registered conflict over the north–south length of the lower stylobate, and the claim rules applied to seven documentary claims. The geometry is schematic.](media/gunsuri-tseu-view.jpg)

## 1. Research problem

A model of a heritage element is a set of claims about it: its material and dimensions, where it stood, and, for a monitored monument, whether it has moved. An excavated remain, an inference from comparable buildings, a value transcribed from a report and an estimate from two scans support such claims in different ways. Time–Space–Evidence (TSE) asks how each claim can stay attached to its evidence and to the status of that evidence. The first version addressed archaeological and documentary evidence for a lost building. TSE-U extends the same model to change estimated from point clouds, where the evidence must include the measurement uncertainty and the conditions under which a change could have been observed at all.

## 2. Data and contribution

| Component | Source | Used here as |
|---|---|---|
| v1 knowledge graph, Gunsuri main hall | Excavation reports, texts, drawings and comparable halls: 500 evidence fragments from 143 sources | 64 elements in a graph of 1,983 nodes and 4,628 relationships |
| Evidence view, Gunsuri main hall | An unpublished 2025 restoration-design report, Department of Traditional Architecture, Korea National University of Heritage, cited to page | 13 elements, two plan options, one registered conflict and seven claims |
| TSE-U benchmark, Magoksa stone pagoda | Synthetic two-epoch point clouds from a survey-derived model; transcribed report values | 1,109 scan pairs in seven splits, 62,400 element estimates in the test split and 204 claims |

**Contribution.** The TSE ontology and data-entry scheme, the v1 graph and prototype; the design, implementation and evaluation of TSE-U; the evidence view. Co-authors and consulted experts are listed in [CONTRIBUTIONS_AND_DATA.md](../CONTRIBUTIONS_AND_DATA.md).

**Not part of this work.** The excavations and the 2025 restoration design. No field measurement was made.

## 3. Technical methodology

**Reconstruction types (v1).** Every element is an excavated remain (US), a hypothesis constrained by remains or negative traces (USV/s), or a hypothesis resting on comparanda or general rules (USV/n). Every judgement about an element is a separate assertion linked to the source fragment that supports it.

**Change chain (TSE-U).** Two epoch observations, a registration activity, a displacement estimate and its uncertainty, and a change assessment with one of three outcomes (significant change, not detected, insufficient observation), expressed in SOSA and PROV-O. SHACL shapes refuse an assessment that is not derived from both an estimate and an uncertainty, a significant change whose estimate does not exceed its threshold, and a decision without a threshold unless the observation was insufficient.

![One element with two kinds of claims: documentary assertions from the 2016 report and a change assessment from a synthetic scan pair, both linked to the same element identifier.](media/one-element-two-claims.svg)

**Evidence view.** A Blender script builds the hall from a data file of dimensions, each with its type, source and page, and exports it to a three.js interface. Heights that the report does not give are marked as placeholders. Both plan options of the report are modelled. The browser evaluates three TSE-U claim rules (`modelled_as_measured`, `indirect_source_only`, `missing_conflict`) and two new ones (`missing_alternative`, `geometric_consistency`) on documentary claims.

## 4. Evaluation and findings

| Evaluation | Result | What it shows |
|---|---|---|
| v1 graph | Three relations to elements not yet entered and one identifier used for two elements kept visible; support flagged for expert review | A structural evaluation only |
| TSE-U uncertainty, 200 pairs without change | The nominal 1.96 × u threshold flagged 58 % of unchanged elements; a factor calibrated on separate pilot pairs, 1.65 % (95 % CI 0.83–2.58) | The modelled uncertainty was about three times too small |
| TSE-U registration | On all points, 56–60 % of the change was absorbed into the transform; on stable base controls, the spread grew with height from 0.22 to 1.16 mm, largely through a residual tilt of about 0.01° | The pose bootstrap does not represent tilt |
| TSE-U tangent motion, 10 mm slide | Detected in 3 % of cases | The estimate observes only the normal component |
| TSE-U claim rules, 104 corrupted claims | Rules on observability and uncertainty rejected all; checks of element, epoch and unit alone accepted 50 % | A test of the specification: rules and corruptions were written together |
| Evidence view, 7 documentary claims | 3 accepted, 4 rejected | The source gives 18.18 m for the north–south length of the lower stylobate, but the aisle column rows it restores stand 18.51 m apart; its Table 3 implies 20.20 m and the restoration adopts 19.94 m |

![The same model with all reconstruction types, and with only US and USV/s: what excavated remains and traces constrain. Ridge-end ornaments count as USV/s because fragments were found, but their position follows the inferred roof.](media/gunsuri-evidence-layers.jpg)

## 5. Limitations and reproducibility

- **Scope.** The studies share a model, not a dataset: a lost timber hall and a standing stone pagoda.
- **v1.** One case; the environment has not been evaluated with users; the graph is not published because its sources include third-party figures.
- **TSE-U.** Synthetic, with schematic geometry and with the element boundaries and the stable region known in advance.
- **Evidence view.** Schematic geometry with placeholder heights. The classification follows the wording of the report, at a coarser granularity than the v1 graph, and has not been reviewed by an expert. The claims were written to exercise the rules.

Commands, seeds and tests are in [reproducibility.md](reproducibility.md), and the full list of TSE-U limits is in [tse-u/results/limitations.md](tse-u/results/limitations.md).
