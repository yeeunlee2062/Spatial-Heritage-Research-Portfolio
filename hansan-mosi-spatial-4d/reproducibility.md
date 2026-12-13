# Reproducibility: Hansan Mosi weaving

## 1. Source and version

[Digital-Heritage-Portfolio](https://github.com/yeeunlee2062/Digital-Heritage-Portfolio), folder `01_hansan-mosi-scene-archive/`, commit `79c706a91df0796e0bd55019b7a401de031aab05`.

| Path | Content |
|---|---|
| `data-model/vocab.ttl`, `data-model/shapes.ttl`, `data-model/catalog.ttl`, `data-model/context.jsonld` | Vocabulary, SHACL shapes, DCAT catalogue and JSON-LD context |
| `data-model/sample-records/ITM_008.ttl` | The volumetric master item: 60 fps, 1,603 frames, duration, coordinate convention, the 0.9532 scale note, the web derivative (15 fps, 401 frames) and its fixity check |
| `data-model/sample-records/AST_005.ttl` | The volumetric asset with its rights and licence |
| `data-model/cq_validation_report.md`, `data-model/validation_report.md` | Competency-question results (eight pass, CQ6 partial) and the export report (27,602 triples, no SHACL violations); in Korean |

The deployed archive is at [hansan-mosi-archive.vercel.app](https://hansan-mosi-archive.vercel.app/).

## 2. What can be checked from public files

- **Records.** The data model, shapes, five sample records and validation reports listed above can be read and validated (section 3).
- **Archive.** The deployed records resolve at `/id/{ID}` by content negotiation.
- **Not checkable.** No landmark coordinates exist yet, so the alignment of the scene cannot be checked quantitatively from public data.

## 3. Running the code

The earlier portfolio's test suite validates the five sample records against the published shapes and checks that their JSON-LD and Turtle forms are isomorphic.

```bash
git clone https://github.com/yeeunlee2062/Digital-Heritage-Portfolio && cd Digital-Heritage-Portfolio
git checkout 79c706a91df0796e0bd55019b7a401de031aab05
pip install rdflib pyshacl pytest
python -m pytest -q tests/test_hansan_mosi_records.py
```

## 4. Data and rights

**Not public.**

- **Application code.** The code of the archive and of its integrated viewer is not published.
- **Masters.** The volumetric master (a proprietary 4DS file) is provided on request, as its item record states. The loom and hall masters are not published. The web derivatives can be viewed in the archive.

**Rights.**

- **Names and images of practitioners.** They appear as published in the archive.
- **Rights and licences of each asset.** These are given in its record (`dcterms:license`, `hmv:IS_SUBJECT_TO_RIGHT`).
- **Screenshots.** The two screenshots in [media/](media/) are the author's own captures of the archive and carry the same terms.
