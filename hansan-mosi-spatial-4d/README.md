# Hansan Mosi weaving: a reconstructed hall, a volumetric performance and loom models in one scene

Three spatial records of one craft, delivered in different frames, units and time bases, brought into one scene through documented transformations, with annotations keyed to the source recording.

[Archive](https://hansan-mosi-archive.vercel.app/) | [Earlier case study and data model](https://github.com/yeeunlee2062/Digital-Heritage-Portfolio/tree/79c706a91df0796e0bd55019b7a401de031aab05/01_hansan-mosi-scene-archive) | [Reproducibility](reproducibility.md)

| At a glance | |
|---|---|
| **Heritage** | Hansan Mosi weaving, the making of fine ramie fabric, on UNESCO's Representative List of the Intangible Cultural Heritage of Humanity |
| **Data** | 3D Gaussian Splatting reconstruction of the weaving hall; volumetric recording of a weaver (32 cameras, 1,603 frames at 60 fps); two loom models |
| **Method** | Recorded scale and time mappings into one scene; anchors keyed to source frames; scene-centred semantic model with SHACL validation |
| **Key result** | 30 anchors keyed to frames of the recording; an export of 27,602 triples that conforms to its shapes; 8 of 9 competency questions pass |
| **Status** | Deployed archive; alignment judged visually, landmark test planned |

![The 4D viewer of the archive: weaving hall, volumetric weaver and loom in one scene, with labelled loom components, switches for the space, the performance and the loom with or without warp, and playback on the 1,603 source frames.](media/weaving-4d-viewer.jpg)

## 1. Research problem

The documentation of Hansan Mosi weaving produced three spatial records of one practice: a reconstruction of the weaving hall, a volumetric recording of a weaver and models of the loom. Each arrived in its own frame, unit and time base. Shown side by side, they cannot answer which part of the loom a movement acts on, and when. The problem was to bring them into one scene through documented transformations, with annotations attached to the source recording rather than to a delivery copy, so that the scene can be rebuilt and its alignment checked.

## 2. Data and contribution

| Component | Source | Used here as |
|---|---|---|
| Weaving hall | 3D Gaussian Splatting reconstruction by a capture partner, `.splat`, 37.8 MB | Spatial context of the scene |
| Weaving performance | Volumetric capture by a capture partner: 32 cameras, 1,603 frames at 60 fps (26.7 s), metres with +Y up, scale not corrected | Time base of the scene and of every annotation |
| Loom | Two glTF models, with and without warp threads, from the same calibration session, about 10–12 MB each | Components that the annotations name |

**Contribution.** Integration of the three representations in one scene, the records of each transformation and of the time mapping, the annotation tool and anchors, and the semantic model and archive, as part of a master's thesis.

**Not part of this work.** Acquisition and reconstruction of the source data. Practitioners of the craft performed.

## 3. Technical methodology

**Space.** The loom models include the scale adjustment of the calibration session; the volumetric sequence does not. A uniform factor of 0.9532 is therefore applied to the volumetric representation only. The master files are not rescaled; the factor is recorded in the asset and item records, where the master is described as "metres, scale not corrected, factor 0.9532 required", so the master remains the reference.

**Time.** The 60 fps master was resampled to a 15 fps web sequence of 401 frames. Every temporal annotation stores the 60 fps source frame number and is converted on playback, so it refers to the recording, not to one delivery format.

**Anchors.** The 30 anchors cover the 22 loom elements operated by the eight identified weaving movements and eight further structural elements. Moving parts are keyed to frames of the recording: reed and batten with 28 keyframes each, shuttle with 36, set 40–80 source frames apart. Each anchor stores its source frame, annotator and verification status.

**Records.** The archive describes 705 records with 2,216 relations; its export carries the provenance and rights of each asset.

![Documented transformations from the three source representations to the shared scene.](media/scene-integration.svg)

## 4. Evaluation and findings

| Evaluation | Result | What it shows |
|---|---|---|
| Annotation placement | Anchors placed and reviewed on paused frames of the recording | Consistency with the displayed scene, judged by eye |
| SHACL validation of the export | 27,602 triples, no violations | The records follow the published shapes |
| Competency questions | 8 of 9 pass; the question linking 4D items to movements is partial | Timed movement segments are not yet stored in the graph, so the temporal coverage of the annotations is not verified |
| Scene alignment | No residual: no landmarks were measured independently | A plausibility check, not an accuracy measurement |

The next test is planned but not yet run: identify 5–10 corresponding loom landmarks in volumetric frames and on the loom model, and report the residual after the 0.9532 scaling.

![Movement cards of the archive: choosing a card moves the 4D scene to that movement, and each card lists the action, the loom component it operates and the effect on the threads.](media/motion-cards.jpg)

## 5. Limitations and reproducibility

- **Scale factor.** The published records state the 0.9532 factor but not its derivation, so its uncertainty is unknown.
- **Hall placement.** The placement of the hall reconstruction is not recorded as a transformation in the published records.
- **Persistent identifiers.** The `w3id.org/hansan-mosi` namespace is not yet registered, so the identifiers do not resolve.
- **User study.** A usability study is instrumented in the application but has not been run.

The data model, shapes, sample records and validation reports are public; the application code and the master files are not. Details are in [reproducibility.md](reproducibility.md).
