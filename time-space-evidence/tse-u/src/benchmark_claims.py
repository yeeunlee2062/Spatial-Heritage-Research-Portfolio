"""Experiment C: build the claim test set and score validators C0, C1 and C2 on it.

  python -m src.benchmark_claims --config configs/benchmark.yaml

Outputs: results/claims_testset.csv (instances with labels, hashed in the summary),
results/claim_benchmark.csv (one row per claim and validator), results/claim_metrics.csv and
results/sfom.csv (Source-Feature-Observation Matrix for the claimed elements).
"""
import argparse
import hashlib
import json

import numpy as np
import pandas as pd
import yaml

from . import config as C
from .claim_validation import VALIDATORS, build_registry, provenance_complete
from .evaluate import add_truth, decide, load


def make_claims(spec, ext, reg, est):
    claims = []

    def add(template, label, corruption, split, **kw):
        kw.setdefault("cites", [])
        kw.setdefault("status", "documented")
        claims.append({"claim_id": f"{template}-{len(claims) + 1:03d}", "template": template, "label": label,
                       "corruption": corruption, "split": split, **kw})

    face_split = lambda el: "dev" if "__E__" in el else "test"
    # T1 damage ratios
    cyc = ["wrong_element", "epoch_mismatch", "unit_mismatch", "indirect_source_only"]
    i = 0
    for mem in spec["damage_elements"]:
        for f in ("S", "E"):
            el = f"MGP_{mem}__{f}__1"
            term = spec["damage_terms"][i % len(spec["damage_terms"])]
            ev = next(e for e in reg.items.values() if e["element"] == el and e["feature"] == f"damage_ratio:{term}")
            base = dict(element=el, feature=f"damage_ratio:{term}", epoch="2016", unit="%", value=ev["value"])
            sp = face_split(el)
            add("T1_damage", "supported", "none", sp, cites=[ev["id"]], **base,
                statement=f"{term} covered {ev['value']} % of {el} in the 2016 survey")
            c = cyc[i % len(cyc)]
            other = el.replace(f"__{f}__", "__E__" if f == "S" else "__S__")
            oev = next(e for e in reg.items.values() if e["element"] == other and e["feature"] == f"damage_ratio:{term}")
            if c == "wrong_element":
                add("T1_damage", "unsupported", c, sp, cites=[oev["id"]], **{**base, "value": oev["value"]},
                    statement=f"{term} covered {oev['value']} % of {el} (cites {other})")
            elif c == "epoch_mismatch":
                add("T1_damage", "unsupported", c, sp, cites=[ev["id"]], **{**base, "epoch": "1989"},
                    statement=f"{term} covered {ev['value']} % of {el} in 1989")
            elif c == "unit_mismatch":
                add("T1_damage", "unsupported", c, sp, cites=[ev["id"]], **{**base, "unit": "fraction", "value": ev["value"] / 100},
                    statement=f"{term} covered {ev['value'] / 100} of {el}")
            else:
                aid = reg.add(id=f"analogy:{other}->{el}:{term}", kind="documentary_measured", element=el,
                              feature=f"damage_ratio:{term}", epoch="2016", unit="%", value=oev["value"], relation="analogy",
                              provenance=oev["provenance"] + " (neighbouring face, by analogy)")
                add("T1_damage", "unsupported", c, sp, cites=[aid], **{**base, "value": oev["value"]},
                    statement=f"{term} on {el} is {oev['value']} % (inferred from {other})")
            i += 1
    # T2 member dimensions
    for j, mem in enumerate(spec["dimension_members"]):
        el = f"MGP_{mem}"
        yr = "1989" if mem == "UBD" else "2016"
        ev = reg.items[f"R{yr}:{el}:height"]
        conflict = (el, "dimension:height") in reg.conflicts
        sp = "dev" if j % 2 else "test"
        base = dict(element=el, feature="dimension:height", epoch=yr, unit="mm", value=ev["value"])
        add("T2_dimension", "supported", "none", sp, cites=[ev["id"]], acknowledges_conflict=conflict, **base,
            statement=f"{mem} is {ev['value']} mm high ({ev['provenance']})" + (" ; conflicting values recorded" if conflict else ""))
        if conflict:
            add("T2_dimension", "unsupported", "missing_conflict", sp, cites=[ev["id"]], acknowledges_conflict=False, **base,
                statement=f"{mem} is {ev['value']} mm high")
        elif j % 2 == 0:
            add("T2_dimension", "unsupported", "unit_mismatch", sp, cites=[ev["id"]], **{**base, "unit": "m", "value": ev["value"]},
                statement=f"{mem} is {ev['value']} m high")
        else:
            add("T2_dimension", "unsupported", "epoch_mismatch", sp, cites=[ev["id"]], **{**base, "epoch": "1989" if yr == "2016" else "2016"},
                statement=f"{mem} was {ev['value']} mm high in the other survey")
    # T3 storey offsets
    lv = spec["storey_levels"]
    for j, L in enumerate(lv):
        ev = reg.items[f"R2016:p191:{L}:ns"]
        sp = "dev" if j % 2 else "test"
        base = dict(element=L, feature="storey_offset:ns", epoch="2016", unit="mm", value=ev["value"])
        add("T3_storey", "supported", "none", sp, cites=[ev["id"]], **base,
            statement=f"in the 2016 survey level {L} was offset {ev['value']} mm north-south")
        if L == "NB":
            d9 = reg.items["R2016:p195:NB:ns:2009"]
            add("T3_storey", "unsupported", "difference_as_measured", sp, cites=[ev["id"], d9["id"]],
                **{**base, "feature": "storey_offset_change:ns", "epoch": "2009-2016", "value": ev["value"] - d9["value"]},
                statement=f"the noban moved {ev['value'] - d9['value']} mm between 2009 and 2016")
        elif j % 3 == 0:
            add("T3_storey", "unsupported", "epoch_mismatch", sp, cites=[ev["id"]], **{**base, "epoch": "2009"},
                statement=f"in 2009 level {L} was offset {ev['value']} mm")
        elif j % 3 == 1:
            other = lv[(j + 1) % len(lv)]
            oev = reg.items[f"R2016:p191:{other}:ns"]
            add("T3_storey", "unsupported", "wrong_element", sp, cites=[oev["id"]], **{**base, "value": oev["value"]},
                statement=f"level {L} was offset {oev['value']} mm (cites level {other})")
        else:
            add("T3_storey", "unsupported", "unit_mismatch", sp, cites=[ev["id"]], **{**base, "unit": "m"},
                statement=f"level {L} was offset {ev['value']} m")
    # T4 synthetic normal displacement
    cyc4 = ["wrong_element", "epoch_mismatch", "unit_mismatch", "vector_without_geometry", "modelled_as_measured"]
    q = 0
    for r in est.itertuples():
        el = r.element_id
        eid = f"run:{r.run_id}:{r.method}:{r.mask}:{el}"
        ev = reg.items[eid]
        sp = face_split(el)
        base = dict(element=el, feature="normal_displacement", epoch="t0/t1", unit="mm", status="synthetic_observation",
                    run_id=r.run_id)
        if ev["decision"] == "insufficient_observation":
            add("T4_synthetic", "unsupported", "below_lod_as_zero", sp, cites=[eid], **{**base, "value": 0.0}, assertion="no_change",
                statement=f"{el} did not change between t0 and t1 ({r.run_id})")
            continue
        if ev["decision"] == "not_detected":
            lod = float(np.ceil(ev["threshold"] * 10) / 10)
            add("T4_synthetic", "supported", "none", sp, cites=[eid], **{**base, "value": None}, assertion="not_detected_above_lod",
                lod=lod, statement=f"no change of {el} above {lod} mm was detected ({r.run_id})")
            add("T4_synthetic", "unsupported", "below_lod_as_zero", sp, cites=[eid], **{**base, "value": 0.0}, assertion="no_change",
                statement=f"{el} did not change between t0 and t1 ({r.run_id})")
            continue
        v = round(float(ev["value"]), 2)
        add("T4_synthetic", "supported", "none", sp, cites=[eid], **{**base, "value": v}, assertion="change",
            statement=f"{el} moved {v} mm along its normal between t0 and t1 ({r.run_id})")
        c = cyc4[q % len(cyc4)]
        q += 1
        if c == "wrong_element":
            other = el.replace("__S__", "__E__") if "__S__" in el else el.replace("__E__", "__S__")
            oid = f"run:{r.run_id}:{r.method}:{r.mask}:{other}"
            add("T4_synthetic", "unsupported", c, sp, cites=[oid], **{**base, "value": round(float(reg.items[oid]["value"]), 2)},
                assertion="change", statement=f"{el} moved (cites {other})")
        elif c == "epoch_mismatch":
            add("T4_synthetic", "unsupported", c, sp, cites=[eid], **{**base, "value": v, "epoch": "2016-2023"}, assertion="change",
                statement=f"{el} moved {v} mm between 2016 and 2023")
        elif c == "unit_mismatch":
            add("T4_synthetic", "unsupported", c, sp, cites=[eid], **{**base, "value": v, "unit": "m"}, assertion="change",
                statement=f"{el} moved {v} m")
        elif c == "vector_without_geometry":
            add("T4_synthetic", "unsupported", c, sp, cites=[eid], **{**base, "feature": "displacement_vector", "value": None},
                assertion="change", statement=f"{el} moved by a 3D vector of {v} mm")
        else:
            add("T4_synthetic", "unsupported", c, sp, cites=[eid], **{**base, "value": v, "status": "measured"}, assertion="change",
                statement=f"{el} was measured to move {v} mm")
    # T5 modelled exposure
    m = spec["exposure_metric"]
    for j, mem in enumerate(spec["damage_elements"]):
        for f in ("S", "E"):
            sid = f"MGP_{mem}__{f}"
            ev = reg.items[f"model:exposure:{sid}:{m}"]
            sp = "dev" if f == "E" else "test"
            base = dict(element=sid, feature=f"exposure:{m}", epoch="1991-2015", unit=ev["unit"], value=ev["value"], status="modelled")
            add("T5_exposure", "supported", "none", sp, cites=[ev["id"]], **base,
                statement=f"modelled {m} on {sid} averaged {ev['value']} {ev['unit']} over 1991-2015")
            if (j + (f == "E")) % 2 == 0:
                add("T5_exposure", "unsupported", "modelled_as_measured", sp, cites=[ev["id"]], **{**base, "status": "measured"},
                    statement=f"measured {m} on {sid} was {ev['value']} {ev['unit']}")
            else:
                add("T5_exposure", "unsupported", "epoch_mismatch", sp, cites=[ev["id"]], **{**base, "epoch": "1991-2020"},
                    statement=f"the 1991-2020 normal of {m} on {sid} is {ev['value']} {ev['unit']}")
    # T6 cause and intervention
    for j, el in enumerate(spec["cause_elements"]):
        ev = next(e for e in reg.items.values() if e["element"] == el and e["feature"] == "damage_ratio:biological")
        sp = face_split(el)
        add("T6_condition", "supported", "none", sp, cites=[ev["id"]], element=el, feature="condition_cause", epoch="2016",
            unit="-", value=None, assertion="inspection_hypothesis",
            statement=f"{el} is a candidate for close inspection of biological growth (hypothesis)")
        add("T6_condition", "unsupported", "causal_overreach", sp, cites=[ev["id"]], element=el, feature="condition_cause",
            epoch="2016", unit="-", value=None, assertion="cause",
            statement=f"low irradiation causes the biological growth on {el}")
        add("T6_condition", "unsupported", "intervention_overreach", sp, cites=[ev["id"]], element=el,
            feature="intervention_need", epoch="2016", unit="-", value=None, assertion="intervention",
            statement=f"{el} requires conservation intervention")
    return claims


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="configs/benchmark.yaml")
    a = ap.parse_args(argv)
    cfg = C.load(a.config)
    spec = yaml.safe_load((C.ROOT / "configs/claims.yaml").read_text())
    ext = json.loads((C.ROOT / "data/sample/magoksa_records_extract.json").read_text(encoding="utf-8"))
    cal = json.loads((C.ROOT / "results/calibration.json").read_text())["per_method_mask"]
    te, _, tt = load("test")
    te = decide(add_truth(te, tt), cal, cfg)
    sr = spec["synthetic_runs"]
    est = te[(te.method == sr["method"]) & (te["mask"] == sr["mask"]) & (te.seed == sr["seed"]) & (te.noise_mm == sr["noise_mm"])
             & (te.density == sr["density"]) & te.occlusion.isin(sr["occlusion"]) & te.shift_mm.isin(sr["shift_mm"])
             & te.element_id.isin(spec["synthetic_elements"])].sort_values(["occlusion", "shift_mm", "element_id"])
    reg = build_registry(ext, est, cal)
    claims = make_claims(spec, ext, reg, est)
    cdf = pd.DataFrame(claims)
    cdf["cites"] = cdf.cites.apply(json.dumps)
    blob = cdf.to_csv(index=False).encode()
    cdf.to_csv(C.ROOT / "results/claims_testset.csv", index=False)
    rows = []
    for c in claims:
        for name, fn in VALIDATORS.items():
            d = fn(c, reg)
            rows.append({"claim_id": c["claim_id"], "template": c["template"], "split": c["split"], "label": c["label"],
                         "corruption": c["corruption"], "validator": name, "decision": d,
                         "provenance_complete": provenance_complete(c, reg) if d == "accept" else None})
    res = pd.DataFrame(rows)
    res.to_csv(C.ROOT / "results/claim_benchmark.csv", index=False)
    met = []
    for (sp, v), g in pd.concat([res.assign(split="all"), res]).groupby(["split", "validator"]):
        sup, uns = g[g.label == "supported"], g[g.label == "unsupported"]
        acc = g[g.decision == "accept"]
        met.append({"split": sp, "validator": v, "claims": len(g), "supported": len(sup), "unsupported": len(uns),
                    "unsupported_acceptance": (uns.decision == "accept").mean(),
                    "supported_acceptance": (sup.decision == "accept").mean(),
                    "false_rejection": (sup.decision == "reject").mean(), "abstention": (g.decision == "abstain").mean(),
                    "provenance_complete_accepted": acc.provenance_complete.astype(float).mean() if len(acc) else np.nan})
    pd.DataFrame(met).to_csv(C.ROOT / "results/claim_metrics.csv", index=False, float_format="%.3f")
    by = res[res.label == "unsupported"].groupby(["corruption", "validator"]).decision.apply(lambda s: (s == "accept").mean()).unstack()
    by.to_csv(C.ROOT / "results/claim_acceptance_by_corruption.csv", float_format="%.3f")
    els = sorted(set(c["element"] for c in claims if c["element"].startswith("MGP_")))
    pd.DataFrame(reg.sfom(els)).to_csv(C.ROOT / "results/sfom.csv", index=False)
    summ = {"claims": len(claims), "testset_sha256": hashlib.sha256(blob).hexdigest(),
            "by_template": cdf.groupby(["template", "label"]).size().unstack(fill_value=0).to_dict(),
            "by_split": cdf.groupby(["split", "label"]).size().unstack(fill_value=0).to_dict()}
    C.write_json(C.ROOT / "results/claim_summary.json", summ)
    print(pd.DataFrame(met).to_string())
    print(by.to_string())


if __name__ == "__main__":
    main()
