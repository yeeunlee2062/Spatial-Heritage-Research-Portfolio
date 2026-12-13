# Contributions and data availability

## Contributions

**Conventions.** "YL" is Yeeun Lee. Roles follow the [CRediT taxonomy](https://credit.niso.org/) and are given in parentheses.

**Where the work was done.**

- Chunaengjeon, Hansan Mosi, natural heritage and TSE v1 were carried out at the Heritage Information Lab, Korea National University of Heritage, under the supervision of the lab's Principal Investigator, who also secured the funding.
- The Magoksa case study, TSE-U and the Gunsuri evidence view are independent work by YL on published reports, open data, synthetic data and an unpublished report cited to page.

**[Magoksa stone pagoda](magoksa-stone-twin/)**

- **YL:**
  - transcription of the survey reports and the data model (data curation, methodology);
  - knowledge graph, SHACL shapes, competency questions and inspection rule (methodology);
  - Blender models and the surface exposure model (software, formal analysis);
  - the explorer (software, visualisation);
  - the method audit of December 2026 (formal analysis, validation).
- **Others:** none. The project draws only on published reports and on ERA5 reanalysis obtained through Open-Meteo.

**[Time–Space–Evidence](time-space-evidence/)**

- **v1, YL:**
  - first author of the Digital Humanities 2026 abstract;
  - the TSE ontology and data-entry scheme (conceptualisation, methodology);
  - the knowledge graph (data curation);
  - the collaborative prototype (software, visualisation).
- **v1, others:** co-authors as listed in the abstract; architectural-heritage experts were consulted separately.
- **TSE-U, YL:** research questions, protocol and success criteria (conceptualisation, methodology); benchmark, evaluation and evidence graph (software, formal analysis, validation); reporting (writing).
- **Gunsuri evidence view, YL:** scope and design of the view, and the application of the TSE-U claim rules to documentary claims (conceptualisation, software, visualisation).
- **Others:** none for TSE-U. The evidence view takes its dimensions and arguments from an unpublished 2025 restoration-design report of the Department of Traditional Architecture, Korea National University of Heritage; the report's author did not take part in the view.

**[Chunaengjeon](chunaengjeon-4dgs/)**

- **YL:**
  - camera recovery and its checks, per-frame 3DGS training, the web sequence format and players (methodology, software);
  - annotation of the movement frame ranges and the dance database (data curation);
  - the viewer (software, visualisation).
- **Others:**
  - a capture partner provided the capture equipment and environment and delivered the meshes and video;
  - two university partners worked on the compression of high-volume 4D data and on interfaces in virtual environments.
- **Not YL's work:** the capture itself.

**[Hansan Mosi weaving](hansan-mosi-spatial-4d/)**

- **YL:**
  - integration of the hall reconstruction, volumetric recording and loom models in one scene, with the records of their transformations (software, data curation);
  - the annotation tool and the 30 anchors (software, data curation);
  - the scene-centred semantic model, the archive and its export and validation (conceptualisation, software).
- **Others:**
  - a capture partner provided the data acquisition equipment and environment for the 3D and 4D documentation;
  - a software partner developed a management platform in a distributed-ledger environment;
  - practitioners of Hansan Mosi weaving performed.
- **Not YL's work:** acquisition and reconstruction of the source data.

**[Natural heritage](natural-heritage-spatial-platform/)**

- **YL:**
  - the specimen data model and database design (conceptualisation, methodology);
  - first author of the NEXUS article: requirements analysis, ontologies, ranking model and its evaluation, reproducibility package (formal analysis, software, data curation);
  - direction, concept and interfaces of the three NHIV editions (project administration, visualisation).
- **Others:**
  - a digitisation partner made the 3D scans of the specimens;
  - a software partner developed the collection management system and the platform;
  - co-authors as listed in the articles.
- **Not YL's work:** the 3D digitisation and the platform software.

## Use of AI tools

AI coding assistants, including Claude Code, were used for code development, debugging and drafting of documentation.

**TSE-U, the Magoksa audit and the Gunsuri evidence view.** For this work, carried out in December 2026, Claude Code wrote most of the code and drafted the reports under YL's direction. YL set the research questions, the experiment plan and its success criteria. The TSE-U protocol was frozen in a commit before the pilot and test data were generated, and changes made after it are listed in the validation report.

**Numbers.** Every number reported for these studies is produced by the published code or taken from a cited page, and can be regenerated or checked with the instructions in each folder.

**Responsibility.** The research questions, models, interpretations and the decisions about what to report are YL's.

## Funding

- **Chunaengjeon.** Ministry of Culture, Sports and Tourism, through the Korea Creative Content Agency (KOCCA): RS-2026-25531229.
- **Natural heritage.** Ministry of Culture, Sports and Tourism, through KOCCA: RS-2024-00442308.
- **Hansan Mosi.** Korea Heritage Service, through the National Research Institute of Cultural Heritage: RS-2026-25536820.

## Data availability

The data behind each case study fall into four kinds:

- **Public:** in this repository or another public repository.
- **Restricted:** held by a project or partner and not published.
- **Synthetic:** generated by the published code.
- **Third party:** published by others and used under their terms.

| Case study | Public | Restricted | Synthetic | Third party |
|---|---|---|---|---|
| [Magoksa stone pagoda](magoksa-stone-twin/) | Case study, figures and summary results in this repository; the transcribed survey values, modelled 1991–2015 exposure and exported model geometry used by TSE-U in [time-space-evidence/tse-u/data/sample/](time-space-evidence/tse-u/data/sample/) | Code, transcribed records, models, exposure series and graph, held in the author's private repository and available on request | None | Values from published survey reports (cited to document and page; no figures, maps or photographs reproduced); ERA5 reanalysis via Open-Meteo, CC BY 4.0 |
| [Time–Space–Evidence v1](time-space-evidence/original-tse/) | Description, figures and prototype | The data-entry sheet and graph, which cite third-party figures | None | Excavation reports, studies and comparable cases, cited as sources in the graph |
| [Gunsuri evidence view](time-space-evidence/gunsuri-view/) | Data file, Blender script, exported model and interface in this repository | None | None; the geometry is schematic and its unsourced heights are marked as placeholders | Dimensions and arguments from an unpublished 2025 restoration-design report (Korea National University of Heritage), cited to page, with no figures reproduced; three.js and the Pretendard font, loaded from jsDelivr under their licences |
| [TSE-U](time-space-evidence/tse-u/) | Code, configuration, sample geometry (2.5 MB), per-run estimates, truth files, metrics and evidence graph in this repository | None | All point clouds and changes | Survey values in `data/sample/magoksa_records_extract.json` (damage shares, offsets, conflicts), cited to report and page, with the modelled 1991–2015 exposure |
| [Chunaengjeon](chunaengjeon-4dgs/) | Pipeline code and the recovered camera parameters at commit `79c706a` of [Digital-Heritage-Portfolio](https://github.com/yeeunlee2062/Digital-Heritage-Portfolio); a 150-frame excerpt for viewing | Raw capture (about 844 GB), full sequences and the meshes, held within the collaborative project | None | None |
| [Hansan Mosi weaving](hansan-mosi-spatial-4d/) | Data model, shapes, five sample records and validation reports at commit `79c706a`; web derivatives in the archive | Master files of the hall, the performance and the loom (the volumetric master on request, as its record states); application code | None | Rights and licences per asset, as stated in each record |
| [Natural heritage](natural-heritage-spatial-platform/) | NEXUS reproducibility package at commit `79c706a`; the AINR platform and NHIV pages | The operational database | None | Occurrence, survey, tracking and range data used by NHIV (National Institute of Biological Resources, WDPA, OBIS, MABIK, Korea Heritage Service, IUCN Red List), basemaps © OpenStreetMap contributors |

**What this repository does not contain:**

- raw captures or full-resolution scans from any project;
- partner or institutional data that is not public;
- material from study participants beyond the aggregated results published in the articles;
- figures, drawings or photographs reproduced from survey, excavation or restoration reports.

**Images.** The screenshots in the case-study `media/` folders are the author's own captures of the author's applications. Their terms are as follows:

- **Chunaengjeon.** The viewer screenshot and the frames come from a recording made within a collaborative project; reuse beyond viewing requires permission.
- **Hansan Mosi.** The screenshots show the archive's 4D viewer and movement cards, with practitioners as published in the archive.
- **Natural heritage.** The specimen screenshot shows a model produced within the national digitisation programme.
- **Gunsuri evidence view.** The captures show the interface in [time-space-evidence/gunsuri-view/](time-space-evidence/gunsuri-view/) and its schematic model.

All other figures are generated by code in this repository or its source repositories.
