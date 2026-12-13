# Time–Space–Evidence: from interpretative evidence to measurement uncertainty

[Original framework (v1)](original-tse/) | [TSE-U benchmark](tse-u/) | [v1 prototype](https://time-space-evidence-for-ecosystem.netlify.app/)

## Research problem

A model of a heritage element is a set of claims about it: its material and dimensions, where it stood, and, for a monitored monument, whether it has moved. An excavated remain, an inference from comparable buildings, a value transcribed from a report and an estimate from two scans support such claims in different ways. Time–Space–Evidence (TSE) asks how each claim can stay attached to its evidence and to the status of that evidence. The first version addressed archaeological and documentary evidence for a lost building. TSE-U extends the same element-centred model to change estimated from point clouds, where the evidence must include the measurement uncertainty and the conditions under which a change could have been observed at all.

## Data and contribution

| | v1: main hall of the Gunsuri Temple Site, Buyeo | TSE-U: Magoksa stone pagoda |
|---|---|---|
| **Evidence** | Excavation reports, historical texts, drawings and comparable halls in Korea and Japan | Synthetic two-epoch point clouds sampled from a survey-derived model, and transcribed report values |
| **Scale** | 64 elements; 500 evidence fragments from 143 sources; graph of 1,983 nodes and 4,628 relationships | 1,109 synthetic scan pairs in seven splits; 62,400 element estimates in the test split; 204 claims |
| **Status** | Graph of a real case. Support levels, alternative hypotheses and reconstruction versions are modelled but not instantiated, because the source sheet does not record them | Controlled proof of concept with known truth; no field measurement |
| **Output** | Abstract at Digital Humanities 2026 (first author) and a collaborative prototype | Benchmark code, results, evidence graph and tests in [tse-u/](tse-u/) |

I designed the TSE ontology and its data-entry scheme, built the v1 knowledge graph and prototype, and designed, implemented and evaluated TSE-U. Co-authors of the v1 abstract and the consulted experts are listed in [CONTRIBUTIONS.md](../CONTRIBUTIONS.md).

## Technical methodology

**v1: documentary evidence.**

- **Reconstruction types.** Every element carries one of three types: an excavated remain (US), a hypothesis constrained by remains or negative traces (USV/s), or a hypothesis resting on comparanda or general rules (USV/n). Of the 64 elements of the main hall, 2 are excavated, 1 is constrained by remains and 61 are inferred.
- **Assertions.** Every judgement about an element, such as a height or a relation to another member, is a separate assertion linked to the source fragment that supports it.

**TSE-U: sensor-derived evidence.** The same pattern is applied to change:

- two epoch observations;
- a registration activity;
- a displacement estimate and its uncertainty;
- a change assessment with one of three outcomes: significant change, not detected, or insufficient observation.

This chain is expressed in SOSA and PROV-O. Every claim records its source type (documentary, synthetic or measured). SHACL shapes refuse an assessment that is not derived from both an estimate and an uncertainty, a significant change whose estimate does not exceed its threshold, and a decision without a threshold unless the observation was insufficient.

![One element with two kinds of claims: documentary assertions from the 2016 report and a change assessment from a synthetic scan pair, both linked to the same element identifier.](media/one-element-two-claims.svg)

## Evaluation and findings

**v1.** The evaluation is structural: gaps in the source data were kept visible (three relations to elements not yet entered, one identifier used for two elements), and support assessments are flagged for expert review because the sheet records no grading.

**TSE-U.** The experiment tested the change chain on known synthetic change ([validation report](tse-u/results/validation_report.md)):

- **Uncertainty.** The modelled uncertainty was about three times too small. On 200 pairs without change, the nominal 1.96 × u threshold flagged 58 % of unchanged elements. A factor calibrated on separate pilot pairs reduced this to 1.65 % (95 % CI 0.83–2.58).
- **Registration on all points** absorbed 56–60 % of the change into the transform.
- **Registration on stable controls in the base** avoided this, but the error grew with height, from 0.22 to 1.16 mm in spread. A residual tilt of about 0.01° explained much of this growth, and the bootstrap of the pose did not represent it.
- **Tangent motion.** A 10 mm slide along a face was detected in 3 % of cases, because the estimate observes only the normal component.
- **Claim rules.** Rules that check observability and uncertainty rejected all 104 corrupted claims. Checks of element, epoch and unit accepted 50 % of them. The corruptions were written together with the rules, so this tests the specification, not performance on independent claims.

## Limitations and reproducibility

The two studies share a model, not a dataset: v1 concerns a lost timber hall, and TSE-U concerns a standing stone pagoda.

v1 has one case, its environment has not been evaluated with users, and its graph is not published here because the sources include third-party figures. TSE-U is synthetic, uses schematic geometry and knows the element boundaries and the stable region in advance.

[tse-u/README.md](tse-u/README.md) gives the commands, seeds, configuration hash and tests, and [tse-u/results/limitations.md](tse-u/results/limitations.md) the full list of limits.
