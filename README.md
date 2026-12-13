# Spatial Heritage Research Portfolio

**Yeeun Lee**, M.Sc. candidate, Heritage Information Lab, Korea National University of Heritage

**Reconstructing and validating spatial evidence for heritage conservation.**

**Research question.** When can a spatial record of a monument, a performance or a specimen be used as evidence, and how should its limits travel with it?

The five case studies below take up this question at three points: reconstructing geometry from acquired data, integrating spatial representations that arrive in different frames, units and time bases, and keeping each interpretation linked to its source. Each case reports the quantitative tests that its reference data permit and states where those tests end, so that visual plausibility is not read as measurement accuracy.

![Research workflow: spatial observations lead to reconstruction and integration, geometric and empirical validation, evidence and uncertainty modelling, and research and conservation interfaces; validation feeds back into reconstruction.](.github/research-workflow.svg)

## Case studies

| Case study | Research contribution | Links |
|---|---|---|
| [<img src="magoksa-stone-twin/media/explorer.jpg" width="160" alt="Per-stone model of the Magoksa pagoda in the explorer">](magoksa-stone-twin/)<br>[**Magoksa stone pagoda**](magoksa-stone-twin/) | Published survey records, a per-stone model and modelled climate exposure, linked through 122 stone identifiers; an audit of the damage and exposure analysis that corrected its unit of analysis and its climate window. | [Case study](magoksa-stone-twin/), [explorer](https://magoksa-pagoda-twin.netlify.app/) |
| [<img src="time-space-evidence/media/gunsuri-tseu-view.jpg" width="160" alt="Evidence view of the Gunsuri main hall with claim checks">](time-space-evidence/)<br>[**Time–Space–Evidence**](time-space-evidence/) | Excavated remains and reconstruction hypotheses separated for each element of a lost timber hall; the same model extended to change estimated from point clouds, with a synthetic benchmark of when a change can be claimed and an evidence view that checks documentary claims. | [Case study](time-space-evidence/), [benchmark](time-space-evidence/tse-u/), [evidence view](time-space-evidence/gunsuri-view/) |
| [<img src="chunaengjeon-4dgs/media/4dgs-viewer.jpg" width="160" alt="Per-frame Gaussian Splatting of the dancer in the viewer">](chunaengjeon-4dgs/)<br>[**Chunaengjeon**](chunaengjeon-4dgs/) | The missing calibration of a 32-camera rig recovered from renders of the delivered meshes, 2D–3D correspondences and PnP, and used to reconstruct 58,843 frames with per-frame Gaussian Splatting. | [Case study](chunaengjeon-4dgs/), [viewer](https://chunaengjeon-4d.vercel.app/), [calibration data](https://github.com/yeeunlee2062/Digital-Heritage-Portfolio/tree/79c706a91df0796e0bd55019b7a401de031aab05/02_chunaengjeon-4d/pipeline/calib) |
| [<img src="hansan-mosi-spatial-4d/media/weaving-4d-viewer.jpg" width="160" alt="Weaver, loom and hall in one 4D scene">](hansan-mosi-spatial-4d/)<br>[**Hansan Mosi weaving**](hansan-mosi-spatial-4d/) | A reconstructed hall, a volumetric recording and loom models integrated in one scene through recorded scale and time mappings, with annotations attached to the frames of the source recording. | [Case study](hansan-mosi-spatial-4d/), [archive](https://hansan-mosi-archive.vercel.app/) |
| [<img src="natural-heritage-spatial-platform/media/specimen-viewer.jpg" width="160" alt="3D crane specimen with its digitisation record">](natural-heritage-spatial-platform/)<br>[**Natural heritage**](natural-heritage-spatial-platform/) | The specimen data model behind a deployed 3D specimen platform, and two related prototypes, map narratives and graph-based exploration, linked to it at the level of hyperlinks. | [Case study](natural-heritage-spatial-platform/), [article](https://doi.org/10.3390/app16199955) |

Every case study uses the same five sections: research problem, data and contribution, technical methodology, evaluation and findings, and limitations and reproducibility. Contributions, the use of AI tools, funding and data availability are stated in [CONTRIBUTIONS_AND_DATA.md](CONTRIBUTIONS_AND_DATA.md). The earlier and broader portfolio is [Digital-Heritage-Portfolio](https://github.com/yeeunlee2062/Digital-Heritage-Portfolio).

## Repository

| Path | Content |
|---|---|
| `<case>/` | `README.md`, `reproducibility.md` and `media/` of one case study |
| `time-space-evidence/tse-u/` | The TSE-U benchmark: protocol, configuration, code, tests, sample geometry, results and figures |
| `time-space-evidence/gunsuri-view/` | The evidence view of the Gunsuri main hall: data file, Blender script, model and interface |
| `.github/` | The workflow figure, the [checks workflow](.github/workflows/checks.yml) and its scripts |

The checks workflow runs the TSE-U tests and a link and typography check of the documents on every push.

**Licences.** Code is released under the [MIT licence](LICENSE). Text, figures and data files written by the author are released under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Third-party material keeps its own terms, as listed in [CONTRIBUTIONS_AND_DATA.md](CONTRIBUTIONS_AND_DATA.md#data-availability).

**Citation.** See [CITATION.cff](CITATION.cff).
