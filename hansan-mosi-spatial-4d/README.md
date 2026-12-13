# Hansan Mosi weaving: a reconstructed hall, a volumetric performance and loom models in one scene

[Open the archive](https://hansan-mosi-archive.vercel.app/) | [Earlier case study and data model](https://github.com/yeeunlee2062/Digital-Heritage-Portfolio/tree/79c706a91df0796e0bd55019b7a401de031aab05/01_hansan-mosi-scene-archive) | [Reproducibility](reproducibility.md)

## Research problem

The documentation of Hansan Mosi weaving, the making of fine ramie fabric on UNESCO's Representative List of the Intangible Cultural Heritage of Humanity, produced three spatial records of one practice: a reconstruction of the weaving hall, a volumetric recording of a weaver and models of the loom. Each arrived in its own frame, unit and time base. Shown side by side, they cannot answer which part of the loom a movement acts on, and when. The problem was to bring them into one scene through documented transformations, with annotations attached to the source recording rather than to a delivery copy, so that the scene can be rebuilt and its alignment checked.

## Data and contribution

A capture partner produced the source data within a separate documentation project, and practitioners of the craft performed:

| Representation | Source | Delivered form |
|---|---|---|
| Weaving hall | 3D Gaussian Splatting reconstruction | `.splat`, 37.8 MB |
| Weaving performance | Volumetric capture with 32 cameras, 1,603 frames at 60 fps (26.7 s), metres with +Y up, scale not corrected | Mesh sequence |
| Loom | Two models, with and without warp threads, from the same calibration session as the performance | glTF, about 10–12 MB each |

I did not acquire these data. I carried out the integration in the scene, the records of each transformation and of the time mapping, the annotation tool and anchors, and the semantic model and archive, as part of my master's thesis.

## Technical methodology

**Space.** The loom models already include the scale adjustment of the calibration session, but the volumetric sequence does not. A uniform factor of 0.9532 is therefore applied to the volumetric representation only. Rather than rescaling the master files, I recorded the factor in the asset and item records, where the master is described as "metres, scale not corrected, factor 0.9532 required". The master thus remains the reference.

**Time.** The 60 fps master was resampled to a 15 fps web sequence of 401 frames (mesh segments with a texture video). Every temporal annotation stores the 60 fps source frame number and is converted on playback, so it refers to the recording, not to one delivery format.

**Anchors.** The annotation set has 30 anchors: the 22 loom elements operated by the eight identified weaving movements, and eight further structural elements. Parts that move during weaving are keyed to frames of the recording:

- reed and batten, 28 keyframes each;
- shuttle, 36 keyframes;
- keyframes set 40–80 source frames apart.

Each anchor stores its source frame and annotator, and unconfirmed values keep an explicit verification status.

**Records.** The surrounding archive describes 705 records with 2,216 relations; its export of 27,602 triples conforms to the SHACL shapes and carries the provenance and rights of each asset.

![The integrated scene: weaving hall, volumetric weaver and loom with labelled components, the cycle of repeated movements and the six weaving stages.](media/weaving-explorer.png)

![Documented transformations from the three source representations to the shared scene.](media/scene-integration.svg)

## Evaluation and findings

**What was checked:**

- **Annotation placement.** Anchors were placed and reviewed against the displayed scene on paused frames of the recording.
- **Data model.** Eight of nine competency questions pass, including the trace from a loom model back to its performance, practitioner and process. The question linking 4D items to movements is partial, because timed movement segments had not yet been stored in the graph, so the temporal coverage of the annotations is not yet verified.

**What was not checked.** No landmarks were measured independently, so the scene has no residual to report, absolute or relative. The alignment was judged visually, which is a plausibility check, not an accuracy measurement.

**The next test** is planned but not yet run: identify 5–10 corresponding loom landmarks in volumetric frames and on the loom model, and report the residual after the 0.9532 scaling.

![Annotation interface: placing the anchor of a loom component on a paused frame of the recording; the anchor is stored with the source frame number.](media/annotation-interface.png)

## Limitations and reproducibility

- **Scale factor.** The published records state the 0.9532 factor but not its derivation, so its uncertainty is unknown.
- **Hall placement.** The placement of the hall reconstruction is not recorded as a transformation in the published records.
- **Persistent identifiers.** The `w3id.org/hansan-mosi` namespace is not yet registered, so the persistent identifiers do not resolve.
- **User study.** A usability study is instrumented in the application but has not been run.

The data model, shapes, sample records and validation reports are public; the application code and the master files are not. Details are in [reproducibility.md](reproducibility.md).
