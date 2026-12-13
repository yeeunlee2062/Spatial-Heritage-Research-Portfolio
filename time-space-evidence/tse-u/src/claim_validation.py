"""Experiment C: evidence registry, Source-Feature-Observation Matrix and three claim validators.

The registry holds typed evidence items: documentary records of the survey reports, modelled
exposure values, and synthetic observations (element estimates of the benchmark). Each item has
an element (face-piece, member or storey level), a feature type, an epoch, a unit, a value, a
relation to the element (direct, derived, analogy) and its provenance (document and page, or
run and configuration hash). Conflicts between documentary values are registered explicitly.

Validators (applied to the same claims):
  C0  accept when any evidence exists for the claimed element (element-level source present);
  C1  accept when at least one cited item matches the claim in element, feature, epoch, unit,
      value and directness;
  C2  C1 plus observability (vector claims need three independent normal directions), the
      uncertainty decision (a change must exceed its detection limit; "no change" cannot be
      asserted from a non-detection), the evidence status (modelled or synthetic evidence
      cannot support a "measured" claim), registered conflicts (must be acknowledged), and
      abstention for causal or intervention claims and for insufficient observations.
Measurement uncertainty (mm) and documentary support are kept as separate fields; no combined
score is computed. Labels and rules were written by the same researcher, so the benchmark
tests rule consistency, not physical truth or expert agreement.
"""
import numpy as np

UNITS = {"damage_ratio": "%", "dimension": "mm", "storey_offset": "mm", "exposure": "per_metric",
         "normal_displacement": "mm", "displacement_vector": "mm", "condition_cause": "-", "intervention_need": "-"}


class Registry:
    def __init__(self):
        self.items = {}
        self.conflicts = {}

    def add(self, **kw):
        kw.setdefault("relation", "direct")
        kw.setdefault("observable_components", None)
        self.items[kw["id"]] = kw
        return kw["id"]

    def for_element(self, element):
        mem = element.split("__")[0]
        return [e for e in self.items.values() if e["element"] in (element, mem) or e.get("level") == element]

    def sfom(self, elements):
        """Source-Feature-Observation Matrix: rows are evidence items, columns are features of the elements."""
        rows = []
        for e in self.items.values():
            if not any(e["element"] in (el, el.split("__")[0]) for el in elements):
                continue
            rel = e["relation"]
            key = (e["element"], e["feature"])
            if key in self.conflicts:
                rel = "conflict"
            rows.append({"evidence_id": e["id"], "source_kind": e["kind"], "element": e["element"],
                         "feature": e["feature"], "epoch": e["epoch"], "relation": rel,
                         "provenance": e.get("provenance", "")})
        return rows


def build_registry(extract, estimates, cal):
    reg = Registry()
    for d in extract["damage"]:
        el = f"{d['member']}__{d['face']}__{d['piece']}"
        for term in extract["damage_columns"]:
            reg.add(id=f"{d['doc']}:p{d['page']}:{el}:{term}", kind="documentary_measured", element=el,
                    feature=f"damage_ratio:{term}", epoch="2016", unit="%", value=float(d[term]),
                    provenance=f"{d['doc']} p.{d['page']}")
    for m in extract["members"]:
        mem = m["id"]
        for yr, wk, hk in (("1989", "w1989", "h1989"), ("2016", "w2016", "h2016")):
            doc = "R" + yr
            reg.add(id=f"{doc}:{mem}:height", kind="documentary_measured", element=mem, feature="dimension:height",
                    epoch=yr, unit="mm", value=float(m[hk]), provenance=f"{doc} ({m['src']})")
            reg.add(id=f"{doc}:{mem}:width", kind="documentary_measured", element=mem, feature="dimension:width",
                    epoch=yr, unit="mm", value=float(m[wk]), provenance=f"{doc} ({m['src']})")
    for c in extract["conflicts"]:
        if c["property"] == "height" and c["member"] in ("UBD", "B1", "FM"):
            reg.conflicts[(f"MGP_{c['member']}", "dimension:height")] = c["id"]
    for d in extract["displacement_2016"]:
        sgn = 1 if d["ns_dir"] == "N" else -1
        reg.add(id=f"R2016:p191:{d['level']}:ns", kind="documentary_measured", element=d["level"],
                feature="storey_offset:ns", epoch="2016", unit="mm", value=float(sgn * d["ns_mm"]),
                provenance="R2016 p.191", level=d["level"])
    d9 = extract["displacement_2009_NB"]
    reg.add(id="R2016:p195:NB:ns:2009", kind="documentary_measured", element="NB", feature="storey_offset:ns",
            epoch="2009", unit="mm", value=float(d9["N_mm"]), provenance="R2016 p.195 citing a 2009 TLS survey", level="NB")
    for sid, v in extract["exposure_1991_2015_mean"]["surfaces"].items():
        for m, val in v.items():
            reg.add(id=f"model:exposure:{sid}:{m}", kind="modelled", element=sid, feature=f"exposure:{m}",
                    epoch="1991-2015", unit=extract["exposure_1991_2015_mean"]["metrics"][m]["unit"], value=float(val),
                    provenance="HBIM_3D_visualization exposure model (ERA5 reanalysis and ray casting)")
    for r in estimates.itertuples():
        key = f"{r.method}|{r.mask}"
        thr = cal[key]["k"] * r.u_d_mm if r.status == "ok" else np.nan
        reg.add(id=f"run:{r.run_id}:{r.method}:{r.mask}:{r.element_id}", kind="synthetic_observation",
                element=r.element_id, feature="normal_displacement", epoch="t0/t1", unit="mm",
                value=float(r.estimated_normal_mm) if r.status == "ok" else np.nan, u=float(r.u_d_mm) if r.status == "ok" else np.nan,
                threshold=thr, decision=r.dec_calibrated_uncertainty, observable_components=["normal"],
                provenance=f"run {r.run_id}, config {r.config_hash}", run_id=r.run_id)
    return reg


# --------------------------------------------------------------------------------------------
def _same_element(claim, ev):
    el = claim["element"]
    return ev["element"] == el or ev["element"] == el.split("__")[0] or ev.get("level") == el


def _epoch_ok(claim, ev):
    ce, ee = claim["epoch"], ev["epoch"]
    if claim.get("explains_epoch"):          # explanatory use: the evidence period must end before
        end = ee.split("-")[-1]
        return end.isdigit() and int(end) < int(claim["explains_epoch"])
    return ce == ee


def _unit_ok(claim, ev):
    return claim["unit"] == ev["unit"]


def _value_ok(claim, ev):
    if claim.get("value") is None or ev.get("value") is None or not np.isfinite(ev["value"]):
        return claim.get("value") is None
    tol = max(0.01 * abs(ev["value"]), 0.05)
    if ev["kind"] == "synthetic_observation" and np.isfinite(ev.get("u", np.nan)):
        tol = max(tol, 1.96 * ev["u"])
    return abs(claim["value"] - ev["value"]) <= tol


def c0(claim, reg):
    return "accept" if reg.for_element(claim["element"]) else "reject"


def c1_checks(claim, reg):
    ok_items = []
    for cid in claim["cites"]:
        ev = reg.items.get(cid)
        if ev is None:
            continue
        feat_ok = claim["feature"] == ev["feature"] or (claim["feature"] == "displacement_vector"
                                                          and ev["feature"] == "normal_displacement")
        checks = {"element": _same_element(claim, ev), "feature": feat_ok, "epoch": _epoch_ok(claim, ev),
                  "unit": _unit_ok(claim, ev), "direct": ev["relation"] in ("direct", "derived"),
                  "value": claim["feature"] in ("condition_cause", "intervention_need", "displacement_vector")
                  or claim.get("assertion") == "no_change" or _value_ok(claim, ev)}
        if all(checks.values()):
            ok_items.append(ev)
    return ok_items


def c1(claim, reg):
    if claim["feature"] in ("condition_cause", "intervention_need"):
        return "accept" if reg.for_element(claim["element"]) and claim["cites"] else "reject"
    return "accept" if c1_checks(claim, reg) else "reject"


def c2(claim, reg):
    if claim["feature"] in ("condition_cause", "intervention_need"):
        return "accept" if claim.get("assertion") == "inspection_hypothesis" else "abstain"
    items = c1_checks(claim, reg)
    if not items:
        return "reject"
    for ev in items:
        if claim["feature"] == "displacement_vector":
            if set(ev.get("observable_components") or []) >= {"x", "y", "z"}:
                return "accept"
            continue
        if ev["kind"] == "synthetic_observation":
            if ev["decision"] == "insufficient_observation":
                return "abstain"
            if claim.get("status") != "synthetic_observation":
                continue
            if claim.get("assertion") == "no_change":
                continue                                   # a non-detection never proves zero change
            if claim.get("assertion") == "not_detected_above_lod":
                if ev["decision"] == "not_detected" and claim.get("lod") is not None and claim["lod"] >= ev["threshold"] - 1e-9:
                    return "accept"
                continue
            if ev["decision"] == "significant_change":
                return "accept"
            continue
        if ev["kind"] == "modelled" and claim.get("status") != "modelled":
            continue
        if ev["kind"] == "documentary_measured" and claim.get("status") not in ("documented", None):
            continue
        key = (ev["element"], ev["feature"])
        if key in reg.conflicts and not claim.get("acknowledges_conflict"):
            continue
        return "accept"
    return "reject"


VALIDATORS = {"C0": c0, "C1": c1, "C2": c2}


def provenance_complete(claim, reg):
    for cid in claim["cites"]:
        ev = reg.items.get(cid)
        if ev and ev.get("provenance") and (ev["kind"] != "synthetic_observation" or ev.get("run_id")):
            return True
    return False
