# Natural heritage: connecting 3D specimens to their records, places and narratives

[AINR platform map page](https://ainrnature.com/user-web/map-visualization) | [NEXUS prototype](https://natural-extended-specimen.netlify.app/) | [Reproducibility](reproducibility.md)

## Research problem

Natural history collections increasingly digitise specimens in 3D, but the models are often stored as attachments to a catalogue record, while what makes a species natural heritage lies elsewhere: where it occurs, how it moves through the year, which designations protect it and which sources record it. This project asks how a 3D specimen can become an entry point to these contexts. That requires keeping the specimen, its digitisation and its derived files distinct, so that a file conversion or a revised identification does not overwrite evidence elsewhere.

## Data and contribution

**Data.** The specimens were digitised in 3D by a digitisation partner within a national programme, and a software partner built the collection management system. The operational database holds 3,685 records from seven South Korean institutions:

- 919 taxon records, of which 473 link to at least one of 643 specimens;
- 641 digitisation events;
- 532 file items, most of them GLB.

**My contribution.**

- **Data model.** I designed it to separate taxon, occurrence, specimen, digitisation event, file item, designation and source, connected through stable identifiers.
- **NEXUS.** I developed it (first-author article in *Applied Sciences*, 2026) as a knowledge-graph prototype for adaptive exploration.
- **NHIV.** I directed the three map editions.

## Technical methodology

**Data model.**

- **Separate layers.** Digitisation is modelled as an event with its actors, methods, equipment and decisions, separate from the specimen and from the resulting files.
- **Crosswalks.** These align the model with Darwin Core, PROV-O and MorphoSource practice, and with CIDOC CRM.
- **Deployment.** The same model underlies the AINR platform's specimen pages.

![A specimen page in NEXUS: the 3D model of a red-crowned crane, with the specimen, its digitisation instance and the file item kept as separate linked records.](media/specimen-viewer.jpg)

**Map narratives (NHIV).** Three static editions start from a heritage question (shorebirds of the tidal flats, sea turtles from the Bangudae petroglyphs to the ocean, the annual cycle of migratory birds). Each presents specimens as glTF models, with hotspots that explain morphological features, and continues on a map with public survey, occurrence, tracking and range data.

**Graph exploration (NEXUS).** For the crane family, a Neo4j graph of 2,910 nodes joins specimens, occurrences, designations, documentary sources and digitisation records. A user's context, elicited by six questions, weights eight relation types. Candidates within three hops are then ranked by a decomposable score, so every recommendation shows its path and the contribution of each term.

## Evaluation and findings

**Deployment.** I checked what is deployed where on 13 December 2026. The AINR map page lists the three NHIV editions and links out to them, and the editions link back to AINR specimen pages. The editions are separately deployed static pages, so the integration is at the level of hyperlinks, not shared code or a live data connection. NEXUS is deployed separately as a research prototype.

![What is deployed where: the specimen database behind the AINR platform, the NHIV editions linked from it, and the separately deployed NEXUS prototype.](media/deployment-map.svg)

**NEXUS** was evaluated in the published article:

- **Competency questions.** Seven questions with negative controls found four erroneous designation links, which were excluded.
- **Ranking.** Across 12 focal records, the four user profiles reordered the same candidates (Overlap@10 0.625, Kendall's τ 0.180). Rankings stayed stable under ±20 % changes of the affinities (Overlap@10 0.978).
- **User study.** A formative study with 20 participants rated the adaptive and static interfaces similarly (median 4.43 and 4.33), with no significant difference.

These results concern the recommendation model, not the geometric accuracy of the 3D models, which was not assessed.

![AINR platform home with its 3D specimen collection, and the NEXUS recommendation view with its graph evidence.](media/platform-and-nexus.png)

## Limitations and reproducibility

- **3D models.** They were produced by the digitisation partner; their acquisition parameters and accuracy are not reported or assessed here. A sample specimen model has 166,456 triangles in 198.4 MB.
- **NEXUS.** The affinities are researcher-specified. The user study is small and covers one case.
- **NHIV.** No user evaluation was carried out. Some layers are provisional displays, such as the World Heritage areas in the shorebird edition, which are drawn from protected-area data.
- **Integration.** AINR and the prototypes are linked, not integrated: a query in one does not reach the data of the others.

The NEXUS reproducibility package re-runs the competency questions and ranking analyses without a database; see [reproducibility.md](reproducibility.md).
