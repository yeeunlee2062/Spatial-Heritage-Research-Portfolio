# Natural heritage: connecting 3D specimens to their records, places and narratives

A specimen data model that keeps a 3D model linked to its specimen, digitisation and sources, deployed in a national specimen platform and extended by two prototypes for map narratives and graph-based exploration.

[AINR platform map page](https://ainrnature.com/user-web/map-visualization) | [NEXUS prototype](https://natural-extended-specimen.netlify.app/) | [Reproducibility](reproducibility.md)

| At a glance | |
|---|---|
| **Heritage** | Natural history specimens digitised in 3D, and the species and places they document |
| **Data** | 3,685 records from seven South Korean institutions; 3D specimen models from a national digitisation programme; public occurrence, survey, tracking and range data |
| **Method** | Specimen data model separating taxon, occurrence, specimen, digitisation event, file, designation and source; knowledge-graph ranking (NEXUS); map narratives (NHIV) |
| **Key result** | Four user profiles reordered the same candidates (Overlap@10 0.625), while rankings stayed stable under ±20 % changes of the affinities (Overlap@10 0.978) |
| **Status** | Data model deployed in the AINR platform; NEXUS a research prototype; NHIV linked to the platform by hyperlinks |

![A specimen page in NEXUS: the 3D model of a red-crowned crane, with the specimen, its digitisation instance and the file item kept as separate linked records.](media/specimen-viewer.jpg)

## 1. Research problem

Natural history collections increasingly digitise specimens in 3D, but the models are often stored as attachments to a catalogue record, while what makes a species natural heritage lies elsewhere: where it occurs, how it moves through the year, which designations protect it and which sources record it. The project asks how a 3D specimen can become an entry point to these contexts. That requires keeping the specimen, its digitisation and its derived files distinct, so that a file conversion or a revised identification does not overwrite evidence elsewhere.

## 2. Data and contribution

| Component | Source | Used here as |
|---|---|---|
| Operational database, 3,685 records | Seven South Korean institutions, through a collection management system built by a software partner | 919 taxon records (473 linked to at least one of 643 specimens), 641 digitisation events, 532 file items, most of them GLB |
| 3D specimen models | Digitisation partner, national programme | Specimen views in the platform and the prototypes |
| Occurrence, survey, tracking and range data | Public providers, credited in each page | Map layers of NHIV |

**Contribution.** The specimen data model and database design; NEXUS, a knowledge-graph prototype for adaptive exploration (first-author article in *Applied Sciences*, 2026); direction of the three NHIV map editions.

**Not part of this work.** The 3D digitisation and the platform software.

## 3. Technical methodology

**Data model.** Digitisation is modelled as an event with its actors, methods, equipment and decisions, separate from the specimen and from the resulting files. Crosswalks align the model with Darwin Core, PROV-O, MorphoSource practice and CIDOC CRM. The same model underlies the specimen pages of the AINR platform.

**Map narratives (NHIV).** Three static editions start from a heritage question: shorebirds of the tidal flats, sea turtles from the Bangudae petroglyphs to the ocean, and the annual cycle of migratory birds. Each presents specimens as glTF models with hotspots that explain morphological features, and continues on a map with public survey, occurrence, tracking and range data.

**Graph exploration (NEXUS).** For the crane family, a Neo4j graph of 2,910 nodes joins specimens, occurrences, designations, documentary sources and digitisation records. A user's context, elicited by six questions, weights eight relation types. Candidates within three hops are ranked by a decomposable score, so every recommendation shows its path and the contribution of each term.

![What is deployed where: the specimen database behind the AINR platform, the NHIV editions linked from it, and the separately deployed NEXUS prototype.](media/deployment-map.svg)

## 4. Evaluation and findings

| Evaluation | Result | What it shows |
|---|---|---|
| Deployment, checked on 13 December 2026 | The AINR map page lists and links the three NHIV editions, which link back to specimen pages; NEXUS is deployed separately | Integration at the level of hyperlinks, not shared code or a live data connection |
| NEXUS competency questions | Seven questions with negative controls found four erroneous designation links, which were excluded | The graph paths answer the intended questions on the released subset |
| NEXUS ranking, 12 focal records | Overlap@10 0.625 and Kendall's τ 0.180 between profiles; Overlap@10 0.978 under ±20 % affinity changes | Profiles change the order; the ranking is stable to the affinity values |
| Formative user study, 20 participants | Adaptive and static interfaces rated similarly (median 4.43 and 4.33), no significant difference | No evidence of a preference |

These results concern the recommendation model, not the geometric accuracy of the 3D models, which was not assessed.

![AINR platform home with its 3D specimen collection, and the NEXUS recommendation view with its graph evidence.](media/platform-and-nexus.png)

## 5. Limitations and reproducibility

- **3D models.** Produced by the digitisation partner; their acquisition parameters and accuracy are not reported or assessed here. A sample model has 166,456 triangles in 198.4 MB.
- **NEXUS.** The affinities are researcher-specified, and the user study is small and covers one case.
- **NHIV.** No user evaluation was carried out. Some layers are provisional displays, such as the World Heritage areas in the shorebird edition, drawn from protected-area data.
- **Integration.** The platform and the prototypes are linked, not integrated: a query in one does not reach the data of the others.

The NEXUS reproducibility package re-runs the competency questions and ranking analyses without a database; see [reproducibility.md](reproducibility.md).
