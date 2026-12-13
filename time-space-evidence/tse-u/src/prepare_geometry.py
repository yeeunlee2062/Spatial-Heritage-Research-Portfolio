"""Geometry audit: units, identifiers and hashes of the exported model, and the ID crosswalk.

  python -m src.prepare_geometry --config configs/benchmark.yaml [--hbim <HBIM_3D_visualization dir>]

Checks, each of which stops the run when it fails:
  1. the exported file's source hash equals the configured .blend hash;
  2. the ground stone's model width matches the report value within the tolerance (unit check);
  3. the stone objects and the 2016 damage records match one-to-one by (member, face, piece).
Writes data/geometry_manifest.json and data/element_id_crosswalk.csv. With --hbim the small
records extract in data/sample/ is regenerated from the source repository.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from . import config as C
from .geometry import Scene

LEVEL = {f"B{i}": f"{i}F" for i in range(1, 6)} | {f"R{i}": f"{i}F" for i in range(1, 6)} | {"NB": "NB"}


def build_extract(hbim):
    rec = json.loads((hbim / "data/survey_records.json").read_text(encoding="utf-8"))
    exp = json.loads((hbim / "data/twin_exposure.json").read_text(encoding="utf-8"))
    yrs = exp["years"]
    pre = [i for i, y in enumerate(yrs) if 1991 <= y <= 2015]
    surf = {}
    for p in exp["patches"]:
        surf[p["id"]] = {m: round(float(np.mean([p["series"][m][i] for i in pre])), 2) for m in exp["metrics"]}
    disp = [dict(d, doc="R2016", page=191) for d in rec["displacement"]]
    d9 = dict(rec["displacement_2009"], page=195)
    return {"source": "HBIM_3D_visualization data/survey_records.json and data/twin_exposure.json",
            "docs": rec["docs"], "members": rec["members"], "conflicts": rec["conflicts"],
            "damage_columns": rec["damage_columns"], "damage": rec["damage"], "displacement_2016": disp,
            "displacement_2009_NB": d9,
            "exposure_1991_2015_mean": {"note": "modelled from ERA5 reanalysis and ray casting, not measured on site",
                                        "metrics": exp["metrics"], "surfaces": surf}}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="configs/benchmark.yaml")
    ap.add_argument("--hbim", default=None)
    a = ap.parse_args(argv)
    cfg = C.load(a.config)
    g = cfg["geometry"]
    ext_path = C.ROOT / "data/sample/magoksa_records_extract.json"
    if a.hbim:
        C.write_json(ext_path, build_extract(Path(a.hbim)))
    ext = json.loads(ext_path.read_text(encoding="utf-8"))
    sc = Scene(C.ROOT / g["npz"], g["main_face_max_angle_deg"])
    checks = {}
    checks["source_hash"] = sc.meta["blend_sha256"] == g["source_sha256"]
    uc = g["unit_check"]
    m = np.isin(sc.tri_obj, [i for i, n in enumerate(sc.obj_name) if n.startswith(uc["object_prefix"])])
    ax = "xyz".index(uc["axis"])
    width_mm = float(np.ptp(sc.tri[m][:, :, ax])) * 1000
    checks["unit_width_mm"] = round(width_mm, 2)
    checks["unit_ok"] = abs(width_mm - uc["report_mm"]) <= uc["tolerance_mm"]
    dmg = {(d["member"], d["face"], d["piece"]): d for d in ext["damage"]}
    objs = {(sc.obj_member[k], sc.obj_face[k], sc.obj_piece[k]): k for k in range(sc.n_obj) if sc.obj_short[k] and sc.obj_short[k] != "FM"}
    checks["records"] = len(dmg)
    checks["stone_objects"] = len(objs)
    checks["one_to_one"] = set(dmg) == set(objs) and len(dmg) == g["expected_face_piece_records"]
    pieces = {}
    for (mem, f, p), d in dmg.items():
        pieces.setdefault(mem, {})[f] = d["pieces"]
    roles = {st: sc.roles(st, cfg["selection"]) for st in sc.stations}
    rows = []
    for key, k in sorted(objs.items(), key=lambda kv: kv[1]):
        mem, f, p = key
        d = dmg.get(key, {})
        short = mem.split("_", 1)[1]
        n_face = pieces.get(mem, {})
        if all(v == 1 for v in n_face.values()) and len(n_face) == 4:
            status = "one record per face; whether the four face records describe one physical stone is not established"
        elif short == "UBD" and p in (1, d.get("pieces", 0)):
            status = "corner piece; may be the same physical stone as the adjacent face's corner piece"
        else:
            status = "face-piece record; physical stone not identified"
        row = {"model_object": sc.obj_name[k], "survey_member": mem, "face": f, "piece": p,
               "pieces_on_face": d.get("pieces"), "damage_doc": d.get("doc"), "damage_page": d.get("page"),
               "graph_iri": f"hcd:pc_{mem}_{f}_{p}", "exposure_surface": f"{mem}__{f}",
               "storey_level": LEVEL.get(short, "base"), "physical_stone_status": status}
        for st, (role, area) in roles.items():
            row[f"role_{st}"] = role[k]
            row[f"main_face_visible_m2_{st}"] = round(float(area[k]), 4)
        rows.append(row)
    cw = pd.DataFrame(rows)
    cw.to_csv(C.ROOT / "data/element_id_crosswalk.csv", index=False)
    man = {"model": g["source_file"], "source_commit": g["source_commit"], "source_sha256": g["source_sha256"],
           "export_sha256": C.sha256_file(C.ROOT / g["npz"]), "blender_version": sc.meta["blender_version"],
           "cell_m": sc.meta["cell_m"], "objects": sc.n_obj, "triangles": int(len(sc.T)), "unit": "metre",
           "coordinate_frame": "model frame of pagoda_detailed.blend: z up, faces aligned with the cardinal directions "
                               "(+x east, +y north), origin at the centre of the ground stone's base",
           "stations": {k: v.tolist() for k, v in sc.stations.items()},
           "visible_area_m2": {k: round(float(sc.visible_area(k).sum()), 3) for k in sc.stations},
           "checks": checks}
    C.write_json(C.ROOT / "data/geometry_manifest.json", man)
    print(json.dumps(checks))
    bad = [k for k in ("source_hash", "unit_ok", "one_to_one") if not checks[k]]
    if bad:
        raise SystemExit(f"geometry audit failed: {bad}")


if __name__ == "__main__":
    main()
