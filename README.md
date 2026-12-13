# Spatial Heritage Research Portfolio — Yeeun Lee

**Reconstructing and validating spatial evidence for heritage conservation.**

Yeeun Lee, M.Sc. candidate, Heritage Information Lab, Korea National University of Heritage

**Research question.** When can a spatial record of a monument, a performance or a specimen be used as evidence, and how should its limits travel with it?

My research examines how spatial observations can become reliable evidence for heritage research and conservation. I develop computational methods to reconstruct geometry from acquired data, integrate heterogeneous spatial representations and preserve the relationship between each interpretation and its source. I evaluate the resulting models through quantitative tests where reference data permit, and document the limits of those tests so that visual plausibility is not mistaken for measurement accuracy.

![Research workflow: spatial observations lead to reconstruction and integration, geometric and empirical validation, evidence and uncertainty modelling, and research and conservation interfaces; validation feeds back into reconstruction.](assets/research-workflow.svg)

## Selected research

| Project | Technical research contribution | Evidence |
|---|---|---|
| [<img src="assets/project-thumbnails/magoksa-stone-twin.jpg" width="160" alt="Per-stone model of the Magoksa pagoda in the explorer">](magoksa-stone-twin/)<br>[**Magoksa stone pagoda**](magoksa-stone-twin/) | I linked published survey records, a per-stone model and modelled climate exposure through 122 stone identifiers. I then audited my own damage and exposure analysis, correcting its unit of analysis and its climate window. | [Case study](magoksa-stone-twin/), [explorer](https://magoksa-pagoda-twin.netlify.app/), [code](https://github.com/yeeunlee2062/HBIM_3D_visualization) |
| [<img src="assets/project-thumbnails/time-space-evidence.jpg" width="160" alt="Change estimates with intervals for one stone element">](time-space-evidence/)<br>[**Time–Space–Evidence**](time-space-evidence/) | I separate excavated remains from reconstruction hypotheses at the level of each element. I extended this model to change estimated from point clouds, with a synthetic benchmark that tests when such a change can be claimed. | [Case study](time-space-evidence/), [benchmark and results](time-space-evidence/tse-u/) |
| [<img src="assets/project-thumbnails/chunaengjeon-4dgs.jpg" width="160" alt="Silhouette check of 32 recovered cameras">](chunaengjeon-4dgs/)<br>[**Chunaengjeon**](chunaengjeon-4dgs/) | I recovered the missing calibration of a 32-camera rig from renders of the delivered meshes, 2D–3D correspondences and PnP. I then used it to reconstruct 58,843 frames with per-frame Gaussian Splatting. | [Case study](chunaengjeon-4dgs/), [viewer](https://chunaengjeon-4d.vercel.app/), [calibration data](https://github.com/yeeunlee2062/Digital-Heritage-Portfolio/tree/79c706a91df0796e0bd55019b7a401de031aab05/02_chunaengjeon-4d/pipeline/calib) |
| [<img src="assets/project-thumbnails/hansan-mosi-spatial-4d.jpg" width="160" alt="Weaver, loom and hall in one 4D scene">](hansan-mosi-spatial-4d/)<br>[**Hansan Mosi weaving**](hansan-mosi-spatial-4d/) | I integrated a reconstructed hall, a volumetric recording and loom models in one scene through recorded scale and time mappings. Annotations are attached to the frames of the source recording. | [Case study](hansan-mosi-spatial-4d/), [archive](https://hansan-mosi-archive.vercel.app/) |
| [<img src="assets/project-thumbnails/natural-heritage-spatial-platform.jpg" width="160" alt="3D crane specimen with its digitisation record">](natural-heritage-spatial-platform/)<br>[**Natural heritage**](natural-heritage-spatial-platform/) | I designed the specimen data model behind a deployed 3D specimen platform. I also developed two related prototypes, map narratives and graph-based exploration, whose integration is at link level. | [Case study](natural-heritage-spatial-platform/), [article](https://doi.org/10.3390/app16199955) |

**Selected results** (each is qualified in its case study):

- **Chunaengjeon calibration.** A 32-camera calibration was recovered without any exported camera data: reprojection residual 1.40–1.61 px on the fitted correspondences, and silhouette IoU 0.960 against the images.
- **TSE-U change detection.** On 200 synthetic scan pairs without change, the nominal LoD95 flagged 58 % of unchanged elements; a threshold calibrated on separate pilot pairs flagged 1.65 %.
- **Magoksa damage and exposure.** After correcting the unit of analysis and the climate window, the association fell from ρ = −0.39 to −0.26, and to −0.06 without the north face.
- **Natural-heritage data model.** It holds 3,685 specimen records from seven institutions.

## Research practice

Each case study follows the same five parts: research problem, data and contribution, technical methodology, evaluation and findings, and limitations and reproducibility. Each separates source data from derived representations and states what I did and what partners did. It reports the evaluation that was possible and states where evidence ends:

- a fit residual is not a held-out error;
- a training-view PSNR is not geometric accuracy;
- a synthetic result is not a field measurement;
- a report-based condition is not a measured change.

Code is linked at fixed commits, and the new experiment in [time-space-evidence/tse-u](time-space-evidence/tse-u/) runs from this repository with its tests.

See the [contribution statement](CONTRIBUTIONS.md), including the use of AI coding assistants, the [data availability statement](DATA_AVAILABILITY.md) and my [full research portfolio](https://github.com/yeeunlee2062/Digital-Heritage-Portfolio).

---

## Repository layout and checks

| Path | Content |
|---|---|
| `<case>/README.md`, `<case>/reproducibility.md`, `<case>/media/` | One folder per case study: the text, the source commit and run path, and at most three figures |
| `time-space-evidence/tse-u/` | The TSE-U benchmark: protocol, configuration, code, tests, sample geometry, results and figures |
| `assets/` | The workflow figure and the project thumbnails |
| `tools/` | `make_case_figures.py` draws two case figures from the source repositories; `check_docs.py` checks links and typography |

The [checks workflow](.github/workflows/checks.yml) runs the TSE-U tests and `tools/check_docs.py` on every push.

**Licences.** Code is released under the [MIT licence](LICENSE). Text, figures and data files written by the author are released under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Third-party material keeps its own terms, as listed in [DATA_AVAILABILITY.md](DATA_AVAILABILITY.md).

**Citation.** To cite the repository, see [CITATION.cff](CITATION.cff).
