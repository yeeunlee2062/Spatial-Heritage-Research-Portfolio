"""Export observation, registration, estimate, uncertainty and decision records as RDF, validate
them with SHACL and answer the competency questions.

  python -m src.export_evidence --config configs/benchmark.yaml

Exported subset (fixed): the test split, primary method and mask, seed 2000, noise 2 mm,
density 1.0, every change level with occlusion 0, plus change 5 mm with occlusion 0.3; all
targets and holdouts of these pairs; and the documentary assertions of the same elements
(2016 damage ratios and the 2016 storey offsets of their levels, R2016 pp.185-191).
Outputs: results/evidence.ttl, results/shacl_report.txt, results/cq_results.json.
"""
import argparse
import json
from pathlib import Path

import pandas as pd
from pyshacl import validate
from rdflib import RDF, RDFS, XSD, Graph, Literal, Namespace, URIRef
from rdflib.namespace import PROV, SOSA

from . import config as C
from .evaluate import add_truth, decide, load

TSEU = Namespace("https://w3id.org/tse-u/ns#")
EX = Namespace("https://w3id.org/tse-u/magoksa/")
DEC = lambda x: Literal(f"{x:.3f}", datatype=XSD.decimal)

CQS = {
    "CQ1 Which t0 and t1 observations, with coordinate frame, exist for an element?": """
SELECT ?element ?obs ?epoch ?frame ?type WHERE {
  ?obs a tseu:EpochObservation ; sosa:hasFeatureOfInterest ?el ; tseu:epoch ?epoch ;
       tseu:coordinateFrame ?frame ; tseu:sourceType ?type . ?el tseu:canonicalId ?element .
  FILTER (?element = "MGP_B1__S__1") } ORDER BY ?obs ?epoch LIMIT 4""",
    "CQ2 Which registration method and configuration produced an element's estimate?": """
SELECT ?element ?run ?algorithm ?region ?config WHERE {
  ?est a tseu:DisplacementEstimate ; tseu:aboutElement/tseu:canonicalId ?element ; prov:wasGeneratedBy ?act .
  ?act prov:used ?reg . ?reg a tseu:RegistrationActivity ; tseu:algorithm ?algorithm ; tseu:controlRegion ?region ;
       tseu:configHash ?config ; tseu:runId ?run .
  FILTER (?element = "MGP_R5__S__1") } ORDER BY ?run""",
    "CQ3 Estimate, uncertainty, threshold and decision of an element, together": """
SELECT ?run ?estimate ?u ?ureg ?threshold ?rule ?decision WHERE {
  ?a a tseu:ChangeAssessment ; tseu:runId ?run ; tseu:decision ?decision ; tseu:thresholdMm ?threshold ; tseu:rule ?rule ;
     prov:wasDerivedFrom ?e , ?un .
  ?e a tseu:DisplacementEstimate ; tseu:estimateMm ?estimate ; tseu:aboutElement/tseu:canonicalId "MGP_B3__E__1" .
  ?un a tseu:UncertaintyEstimate ; tseu:standardUncertaintyMm ?u ; tseu:registrationComponentMm ?ureg .
} ORDER BY ?run""",
    "CQ4 How many assessments are not detected versus insufficiently observed?": """
SELECT ?decision (COUNT(?a) AS ?n) WHERE { ?a a tseu:ChangeAssessment ; tseu:decision ?decision . }
GROUP BY ?decision ORDER BY ?decision""",
    "CQ5 How many records come from synthetic, measured or documentary sources?": """
SELECT ?type (COUNT(DISTINCT ?x) AS ?n) WHERE { ?x tseu:sourceType ?type . } GROUP BY ?type ORDER BY ?type""",
    "CQ6 Do documentary values and new estimates coexist for the same element without overwriting?": """
SELECT ?element ?doc ?page ?docvalue ?run ?estimate WHERE {
  ?d a tseu:DocumentaryAssertion ; tseu:aboutElement ?el ; tseu:sourceDocument ?doc ; tseu:page ?page ;
     tseu:assertionType "damage_ratio:black_crust" ; tseu:valuePercent ?docvalue .
  ?e a tseu:DisplacementEstimate ; tseu:aboutElement ?el ; tseu:estimateMm ?estimate ; prov:wasGeneratedBy/prov:used/tseu:runId ?run .
  ?el tseu:canonicalId ?element . FILTER (?element = "MGP_B1__S__1") } ORDER BY ?run""",
}


def build(cfg, est, reg, cw, ext):
    g = Graph()
    for p, n in (("tseu", TSEU), ("ex", EX), ("sosa", SOSA), ("prov", PROV)):
        g.bind(p, n)
    soft = EX["software/tse-u"]
    g.add((soft, RDF.type, PROV.SoftwareAgent))
    g.add((soft, RDFS.label, Literal(f"TSE-U benchmark {cfg['version']}")))
    cwi = cw.set_index("model_object")
    els = {}
    for el in sorted(est.element_id.unique()):
        u = EX[f"element/{el}"]
        els[el] = u
        g.add((u, RDF.type, TSEU.HeritageElement))
        g.add((u, TSEU.canonicalId, Literal(el)))
        g.add((u, TSEU.modelReference, Literal(f"{cfg['geometry']['source_file']}@{cfg['geometry']['source_commit'][:7]}#{el}")))
        g.add((u, TSEU.physicalStoneStatus, Literal(cwi.loc[el, "physical_stone_status"])))
        g.add((u, TSEU.atLevel, Literal(cwi.loc[el, "storey_level"])))
    for rid, rg in est.groupby("run_id"):
        r0 = rg.iloc[0]
        rr = reg[(reg.run_id == rid) & (reg.method == r0.method) & (reg["mask"] == r0["mask"])].iloc[0]
        run = EX[f"run/{rid}"]
        obs = []
        for ep in ("t0", "t1"):
            o = EX[f"observation/{rid}/{ep}"]
            obs.append(o)
            g.add((o, RDF.type, TSEU.EpochObservation))
            g.add((o, TSEU.sourceType, TSEU.synthetic))
            g.add((o, TSEU.epoch, Literal(ep)))
            g.add((o, TSEU.unit, Literal("m")))
            g.add((o, TSEU.coordinateFrame, Literal("model frame of pagoda_detailed.blend" + (" (epoch 1 before registration: perturbed)" if ep == "t1" else ""))))
            g.add((o, TSEU.geometryHash, Literal(cfg["geometry"]["source_sha256"][:16])))
            g.add((o, TSEU.runId, Literal(rid)))
            for el in rg.element_id:
                g.add((o, SOSA.hasFeatureOfInterest, els[el]))
        ra = EX[f"registration/{rid}"]
        g.add((ra, RDF.type, TSEU.RegistrationActivity))
        for o in obs:
            g.add((ra, PROV.used, o))
        g.add((ra, TSEU.algorithm, Literal(rr.method)))
        g.add((ra, TSEU.controlRegion, Literal(rr["mask"])))
        g.add((ra, TSEU.configHash, Literal(cfg["_hash"])))
        g.add((ra, TSEU.transform, Literal(json.dumps({"R": json.loads(rr.R), "t": json.loads(rr.t)}))))
        g.add((ra, TSEU.rmsePlaneMm, DEC(rr.rmse_plane_mm)))
        g.add((ra, TSEU.conditionNumber, DEC(rr.condition)))
        g.add((ra, TSEU.runId, Literal(rid)))
        g.add((ra, PROV.wasAssociatedWith, soft))
        ea = EX[f"estimation/{rid}"]
        g.add((ea, RDF.type, TSEU.EstimationActivity))
        g.add((ea, PROV.used, ra))
        g.add((ea, PROV.wasAssociatedWith, soft))
        for r in rg.itertuples():
            e = EX[f"estimate/{rid}/{r.element_id}"]
            g.add((e, RDF.type, TSEU.DisplacementEstimate))
            g.add((e, TSEU.aboutElement, els[r.element_id]))
            g.add((e, TSEU.estimator, Literal("median of local normal-projected cylinder differences (r 25 mm)")))
            g.add((e, TSEU.validCoreCount, Literal(int(r.n_valid) if r.n_valid == r.n_valid else 0, datatype=XSD.integer)))
            g.add((e, PROV.wasGeneratedBy, ea))
            un = EX[f"uncertainty/{rid}/{r.element_id}"]
            a = EX[f"assessment/{rid}/{r.element_id}"]
            g.add((a, RDF.type, TSEU.ChangeAssessment))
            g.add((a, TSEU.rule, Literal("calibrated_uncertainty")))
            g.add((a, TSEU.methodVersion, Literal(cfg["version"])))
            g.add((a, TSEU.runId, Literal(rid)))
            g.add((a, PROV.wasDerivedFrom, e))
            g.add((a, PROV.wasDerivedFrom, un))
            g.add((a, TSEU.decision, TSEU[r.dec_calibrated_uncertainty]))
            g.add((un, RDF.type, TSEU.UncertaintyEstimate))
            g.add((un, PROV.wasDerivedFrom, e))
            g.add((un, TSEU.uncertaintyMethod, Literal("core spread (median standard error) and block-bootstrap registration covariance in quadrature")))
            g.add((un, TSEU.assumptions, Literal("independent cores; registration component propagated linearly to the element centroid; synthetic Gaussian noise")))
            if r.status == "ok":
                g.add((e, TSEU.estimateMm, DEC(r.estimated_normal_mm)))
                g.add((e, TSEU.normalReference, Literal(json.dumps([round(r.nx, 4), round(r.ny, 4), round(r.nz, 4)]))))
                g.add((un, TSEU.standardUncertaintyMm, DEC(r.u_d_mm)))
                g.add((un, TSEU.registrationComponentMm, DEC(r.u_reg_mm)))
                g.add((un, TSEU.ciLowMm, DEC(r.ci_cal_low_mm)))
                g.add((un, TSEU.ciHighMm, DEC(r.ci_cal_high_mm)))
                g.add((a, TSEU.thresholdMm, DEC(r.thr_calibrated_uncertainty_mm)))
    # documentary assertions for the same elements
    for d in ext["damage"]:
        el = f"{d['member']}__{d['face']}__{d['piece']}"
        if el not in els:
            continue
        for term in ext["damage_columns"]:
            u = EX[f"document/{d['doc']}/p{d['page']}/{el}/{term}"]
            g.add((u, RDF.type, TSEU.DocumentaryAssertion))
            g.add((u, TSEU.aboutElement, els[el]))
            g.add((u, TSEU.sourceType, TSEU.documentary))
            g.add((u, TSEU.sourceDocument, Literal(d["doc"])))
            g.add((u, TSEU.page, Literal(int(d["page"]), datatype=XSD.integer)))
            g.add((u, TSEU.assertionType, Literal(f"damage_ratio:{term}")))
            g.add((u, TSEU.valuePercent, DEC(float(d[term]))))
            g.add((u, TSEU.observedYear, Literal("2016 (report year; mapping date not separated)")))
            g.add((u, TSEU.interpretationStatus, Literal("as reported; area ratio of the face-piece")))
    for d in ext["displacement_2016"]:
        targets = [u for el, u in els.items() if cwi.loc[el, "storey_level"] == d["level"]]
        if not targets:
            continue
        u = EX[f"document/R2016/p191/{d['level']}"]
        g.add((u, RDF.type, TSEU.DocumentaryAssertion))
        for t in targets:
            g.add((u, TSEU.aboutElement, t))
        g.add((u, TSEU.sourceType, TSEU.documentary))
        g.add((u, TSEU.sourceDocument, Literal("R2016")))
        g.add((u, TSEU.page, Literal(191, datatype=XSD.integer)))
        g.add((u, TSEU.assertionType, Literal("storey_offset:ns")))
        g.add((u, TSEU.valueMm, DEC(d["ns_mm"] * (1 if d["ns_dir"] == "N" else -1))))
        g.add((u, TSEU.observedYear, Literal("2016 (report year)")))
        g.add((u, TSEU.interpretationStatus, Literal("offset of the storey relative to the survey reference; not a change between epochs")))
    return g


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="configs/benchmark.yaml")
    a = ap.parse_args(argv)
    cfg = C.load(a.config)
    cal = json.loads((C.ROOT / "results/calibration.json").read_text())["per_method_mask"]
    te, tr, tt = load("test")
    te = decide(add_truth(te, tt), cal, cfg)
    pm = cfg["decision"]["primary"]
    sel = te[(te.method == pm["method"]) & (te["mask"] == pm["mask"]) & (te.seed == 2000) & (te.noise_mm == 2.0) & (te.density == 1.0)
             & (((te.occlusion == 0.0)) | ((te.occlusion == 0.3) & (te.shift_mm == 5)))]
    cw = pd.read_csv(C.ROOT / "data/element_id_crosswalk.csv")
    ext = json.loads((C.ROOT / "data/sample/magoksa_records_extract.json").read_text(encoding="utf-8"))
    g = build(cfg, sel, tr, cw, ext)
    out = C.ROOT / "results"
    g.serialize(out / "evidence.ttl", format="turtle")
    shapes = Graph().parse(C.ROOT / "ontology/shapes.ttl")
    onto = Graph().parse(C.ROOT / "ontology/tseu.ttl")
    conforms, _, text = validate(g, shacl_graph=shapes, ont_graph=onto, inference="rdfs", advanced=True)
    (out / "shacl_report.txt").write_text(text, encoding="utf-8")
    ns = {"tseu": TSEU, "sosa": SOSA, "prov": PROV}
    res = {"conforms": bool(conforms), "triples": len(g), "assessments": len(sel), "cq": {}}
    qdir = C.ROOT / "ontology/queries"
    qdir.mkdir(exist_ok=True)
    for i, (q, s) in enumerate(CQS.items(), 1):
        (qdir / f"cq{i}.rq").write_text(f"# {q}\nPREFIX tseu: <{TSEU}>\nPREFIX sosa: <{SOSA}>\nPREFIX prov: <{PROV}>\n{s.strip()}\n", encoding="utf-8")
        rows = [[str(x) for x in row] for row in g.query(s, initNs=ns)]
        res["cq"][q] = {"rows": len(rows), "sample": rows[:6], "answered": len(rows) > 0}
    C.write_json(out / "cq_results.json", res)
    print(json.dumps({k: v for k, v in res.items() if k != "cq"}), {k[:4]: v["rows"] for k, v in res["cq"].items()})


if __name__ == "__main__":
    main()
