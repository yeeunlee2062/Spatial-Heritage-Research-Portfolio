# Reproducibility: natural heritage

## 1. Source and version

Only the NEXUS analyses can be re-run from public files. The platform database is operational and not published. The NHIV editions are static pages that can be viewed but not rebuilt from this repository.

**Package.** [Digital-Heritage-Portfolio](https://github.com/yeeunlee2062/Digital-Heritage-Portfolio), folder [`03_nexus-natural-heritage/reproducibility/`](https://github.com/yeeunlee2062/Digital-Heritage-Portfolio/tree/79c706a91df0796e0bd55019b7a401de031aab05/03_nexus-natural-heritage/reproducibility), commit `79c706a91df0796e0bd55019b7a401de031aab05`. File hashes are listed in `SHA256SUMS.txt`.

## 2. What can be checked from public files

| Check | Command | What it reproduces |
|---|---|---|
| Competency questions | `python3 validate_cq_subset.py` | CQ1–CQ7 on the corrected subset of one focal taxon (44 nodes, 46 relations), and three negative controls with positive witnesses from other taxa |
| Ranking | `node reproduce_ranking.cjs` | Profile differences (Overlap@10, Kendall's τ), sensitivity to ±10 % and ±20 % affinity changes, and term ablations for the 12 focal records, on a minimal projection of 398 nodes and 618 relations; writes `results_reproduced.json` |

**Scope of these checks.**

- **Graph.** They test the graph paths and the ranking engine on the released subsets. The complete crane graph (2,910 nodes, 3,251 relations) is not released, and its totals cannot be checked from public files.
- **Ranking evidence.** The 12 focal records were chosen because each has direct specimen, observation, designation and documentary relations. They are not a random sample.
- **User study.** Participant responses are not released; only the aggregated results in the article are.
- **3D models.** Nothing here concerns the geometry or accuracy of the specimen models.

**Deployment, as checked on 13 December 2026.**

| Component | Address | Kind |
|---|---|---|
| AINR platform, map page | [ainrnature.com/user-web/map-visualization](https://ainrnature.com/user-web/map-visualization) | Deployed platform; lists and links the three editions |
| NHIV, shorebirds | [nhiv-shorebird.vercel.app](https://nhiv-shorebird.vercel.app/) | Static page, deployed separately |
| NHIV, sea turtles | [nhiv-sea-turtle-five.vercel.app](https://nhiv-sea-turtle-five.vercel.app/) | Static page, deployed separately |
| NHIV, migratory birds | [nhiv-migratory-bird.vercel.app](https://nhiv-migratory-bird.vercel.app/) | Static page, deployed separately |
| NEXUS | [natural-extended-specimen.netlify.app](https://natural-extended-specimen.netlify.app/) | Research prototype, deployed separately |

## 3. Running the code

**Requirements.** Python 3 and Node.js with their standard libraries; no database is needed. The Cypher files reproduce the same competency questions in a separate empty Neo4j 5.26 database.

**Last run.** On 13 December 2026 (Python 3.9, Node.js 20.16), both scripts reported that all checks passed, and the regenerated `results_reproduced.json` was identical to the committed file. The ranking is deterministic; no random seed is involved.

## 4. Data and rights

- **Specimen models.** They were produced by the digitisation partner within the national programme and are shown as the platform publishes them.
- **NHIV map layers.** Each layer is credited to its provider in the page itself:
  - shorebird surveys: National Institute of Biological Resources;
  - protected areas: World Database on Protected Areas (WDPA) and the Korea Heritage Service geographic information service;
  - sea-turtle occurrences: OBIS and MABIK;
  - satellite tracks: MABIK MBRIS, through the Public Data Portal;
  - petroglyph drawings: Korea Heritage Service;
  - species ranges: IUCN Red List;
  - basemaps: © OpenStreetMap contributors, OpenMapTiles and OpenFreeMap.
- **Screenshots.** The two screenshots in [media/](media/) are the author's captures of the platform and of NEXUS.
