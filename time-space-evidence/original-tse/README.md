# TSE v1: an evidence model for the virtual reconstruction of a lost timber hall

This folder summarises the original Time–Space–Evidence framework. Its full description, figures and prototype are in the earlier portfolio ([06 TSE collaborative environment](https://github.com/yeeunlee2062/Digital-Heritage-Portfolio/tree/79c706a91df0796e0bd55019b7a401de031aab05/06_tse-collaborative-environment), commit `79c706a`) and at [time-space-evidence-for-ecosystem.netlify.app](https://time-space-evidence-for-ecosystem.netlify.app/).

**Publication.** Lee, Y. et al. *Semantic Reasoning on Stratigraphic Data: A Time-Space-Evidence Framework for Transparent Digital Restoration.* Digital Humanities 2026, Book of Abstracts, pp. 422–423 (first author).

## Case and question

**The site.** The case is the main hall of the Gunsuri Temple Site in Buyeo, a Baekje temple of the Sabi period (538–660). Of the hall, only traces of a two-tier, tile-faced platform, some foundation stones and the footings of missing stones survive. Everything above them has to be inferred from excavation records, historical texts and comparable halls.

**The question.** The framework asks how each reconstructed member can stay traceable to the sources behind it, so that remains and inferences are not presented as equally certain.

## Model

The model adapts archaeological stratigraphy and the Extended Matrix to architecture. Every element carries a reconstruction type:

- **US:** an excavated remain.
- **USV/s:** a hypothesis constrained by remains or negative traces, such as the footing of a missing foundation stone.
- **USV/n:** a hypothesis that rests on comparanda or general rules.

CIDOC CRM extensions are used where they fit:

- CRMarchaeo for stratigraphic logic;
- CRMdig for the provenance of 3D models;
- CRMgeo for combining model and site coordinates;
- CRMinf for argumentation.

Classes for the hierarchy of East Asian timber members were added because those extensions do not cover them.

## What was instantiated

| Item | Count |
|---|---|
| Elements of the main hall | 64: 2 US, 1 USV/s, 61 USV/n |
| Assertions | 64 reconstruction-type, 64 component-type, 256 property and 218 relation assertions |
| Evidence | 500 fragments from 143 sources (117 photographs and figures, 17 articles and theses, 8 reports, 1 drawing set) |
| Graph | 1,983 nodes in 16 classes, 4,628 relationships of 18 types |
| Recorded gaps | 3 relations to elements not yet entered; 2 relations to an identifier used for two elements |

**What is modelled but not instantiated.** Support levels, reconstruction versions, researchers and alternative hypotheses are modelled but not instantiated, because the source sheet does not record them. The support assessments carry no score and are flagged for expert review.

**The prototype.** It links element identifiers to a 3D proxy model of the hall and supports graph editing, annotation on the model and natural-language queries. It has not been evaluated with users.

![Linkage between the knowledge graph and the 3D proxy model: each element joins its reconstruction type, classification, attributes, related documents and evidence.](../media/v1-graph-model-linkage.png)

## Relation to TSE-U

**What TSE-U reuses.** TSE-U keeps the element as the unit to which claims attach, and the separation between a claim and the evidence behind it.

**What TSE-U adds.**

- claims derived from sensor data;
- the observation, registration and estimation activities that produce them;
- their uncertainty;
- an explicit decision rule.

The two studies use different monuments; neither dataset is reused in the other.
