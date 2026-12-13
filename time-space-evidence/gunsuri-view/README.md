# Gunsuri evidence view: TSE-U rules on a documentary reconstruction

A schematic model of the main hall of the Gunsuri Temple Site, Buyeo, built in Blender from the dimensions of a 2025 restoration-design report, and a browser interface that shows the reconstruction type and evidence of each element and checks documentary claims with the TSE-U rules.

![The evidence view with the lower stylobate selected: its evidence and page references, the registered conflict over its north–south length, and the claim check.](../media/gunsuri-tseu-view.jpg)

## Files

| Path | Content |
|---|---|
| [`golden_hall.json`](golden_hall.json) | Thirteen elements; each property with its value, reconstruction type, source and page; plan dimensions; heights, with placeholders flagged; the registered conflict; the two plan options; seven claims |
| [`build_model.py`](build_model.py) | Blender script that builds the hall from the data file and exports the model; each object carries its element identifier, type and plan option as custom properties |
| [`model/golden_hall.glb`](model/golden_hall.glb) | The exported model, 20 objects |
| [`index.html`](index.html) | The interface: three.js viewer, layers by reconstruction type, plan options, element evidence, conflict chart and claim check |

## Run

```bash
blender -b -P build_model.py      # rebuilds model/golden_hall.glb; tested with Blender 5.3.1
python3 -m http.server 8765       # from this folder, then open http://127.0.0.1:8765/
```

URL parameters set the initial state: `select=GS-07`, `hide=USV/n`, `option=2`, `record=0`. The page loads three.js 0.170.0 and the Pretendard font from jsDelivr.

## Claim rules

| Rule | Origin | A claim is rejected when |
|---|---|---|
| `modelled_as_measured` | TSE-U | it is asserted as measured, but the property is not an excavated remain (US) |
| `indirect_source_only` | TSE-U | it is asserted as measured or as fact, but the property rests only on comparanda or general rules (USV/n) |
| `missing_conflict` | TSE-U | it states a value of a property with registered conflicting values without acknowledging them |
| `missing_alternative` | This view | it is asserted as fact for an element with a registered alternative hypothesis |
| `geometric_consistency` | This view | its value is smaller than a span derived from the data file, here the 18.51 m between the aisle column rows |

## Sources and limits

- **Source.** An unpublished restoration-design report on the Gunsuri Temple Site (2025), Traditional Architecture Restoration Design course, Department of Traditional Architecture, Korea National University of Heritage. Page numbers are the printed ones. No figure of the report is reproduced, and the report's own sources are not re-checked here.
- **Geometry.** Schematic. The plan follows the report; the heights of both stylobates (0.6 m each) and of the main columns (4.8 m), the stair sizes and the aisle-roof geometry are placeholders. The positions of the three excavated stones are approximate. The model is aligned to grid north; the site axis is N5°E.
- **Option 2.** Only the main building changes. The report also respaces the sides of the aisle in option 2; the model keeps the aisle of option 1.
- **Classification.** The reconstruction type of each property follows the wording of the report and has not been reviewed by an expert. It is coarser than the 64 elements of the v1 graph.
- **Claims.** The seven claims were written to exercise the rules; they are not drawn from the literature.
