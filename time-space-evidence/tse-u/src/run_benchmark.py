"""Run one split of the benchmark with the fixed configuration.

  python -m src.run_benchmark --config configs/benchmark.yaml --split test [--workers 8]

Writes, under results/raw/:
  <split>_estimates.csv.gz     element rows (no ground truth)
  <split>_registration.csv.gz  one row per pair, method and mask (no ground truth)
  <split>_cores.csv.gz         core-point rows (split b2 only)
and the ground truth separately under results/truth/<split>_truth.jsonl.gz, which only
src/evaluate.py reads.
"""
import argparse
import gzip
import itertools
import json
import os
import platform
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from . import config as C
from .estimate_change import ElementGeometry
from .geometry import Scene
from .register import icp, pca_normals, rot_angle, voxel_down
from .simulate_epochs import Condition, make_pair, recess_centres

_S = {}


def conditions(cfg, split):
    sp = cfg["splits"][split]
    lo, hi = sp["seeds"]
    out = []
    if split == "sanity":
        for case in sp["cases"]:
            for seed in range(lo, hi):
                out.append(Condition(split, sp["station"], seed, shift_mm=case["shift_mm"], noise_mm=case["noise_mm"],
                                     density=case["density"], occlusion=case["occlusion"], perturb=case["perturb"],
                                     case=case["name"]))
        return out
    stations = sp.get("stations", [sp.get("station")])
    dirs = sp.get("directions", ["normal"])
    scen = sp.get("scenario", ["rigid"])
    for st, sc, d, sh, nz, de, oc in itertools.product(stations, scen, dirs, sp["shift_mm"], sp["noise_mm"],
                                                       sp["density"], sp["occlusion"]):
        if sc == "recess" and sh != 0:
            continue
        for seed in range(lo, hi):
            out.append(Condition(split, st, seed, shift_mm=sh, direction=d, scenario=sc, noise_mm=nz, density=de,
                                 occlusion=oc))
    return out


def _init(cfg_path):
    cfg = C.load(cfg_path)
    scene = Scene(C.ROOT / cfg["geometry"]["npz"], cfg["geometry"]["main_face_max_angle_deg"])
    _S.update(cfg=cfg, scene=scene, roles={}, recess={})


def _roles(station):
    if station not in _S["roles"]:
        _S["roles"][station] = _S["scene"].roles(station, _S["cfg"]["selection"])[0]
    return _S["roles"][station]


def run_pair(cond):
    cfg, scene = _S["cfg"], _S["scene"]
    sp = cfg["splits"][cond.split]
    role = _roles(cond.station)
    recess = None
    if cond.scenario == "recess":
        if cond.station not in _S["recess"]:
            _S["recess"][cond.station] = recess_centres(scene, role, cond.station)
        recess = _S["recess"][cond.station]
    t_start = time.time()
    pair = make_pair(scene, cond, cfg, role, recess)
    rc = cfg["registration"]
    station = scene.stations[cond.station]
    obj0, obj1 = scene.tri_obj[pair.tri0], scene.tri_obj[pair.tri1]
    D0, L0 = voxel_down(pair.P0, obj0, rc["voxel_m"])
    D1, L1 = voxel_down(pair.P1, obj1, rc["voxel_m"])
    N0 = pca_normals(D0, rc["normal_k"], station)
    elements = np.nonzero(np.isin(role, ["target", "holdout"]))[0]
    radii = sp.get("radii_m", [cfg["estimation"]["cyl_radius_m"]])
    geo = ElementGeometry(scene, pair.P0, pair.tri0, elements, cond.station, cfg, radii)
    methods = sp.get("methods", rc["methods"])
    masks = sp.get("masks", rc["masks"])
    if cond.split == "sanity":
        methods, masks = rc["methods"], rc["masks"]
    est_rows, reg_rows, core_rows = [], [], []
    base = {"run_id": cond.run_id, "split": cond.split, "seed": cond.seed, "station": cond.station,
            "epoch_pair": "t0/t1", "shift_mm": cond.shift_mm, "direction": cond.direction, "scenario": cond.scenario,
            "noise_mm": cond.noise_mm, "density": cond.density, "occlusion": cond.occlusion, "perturb": cond.perturb,
            "case": cond.case, "n0": len(pair.P0), "n1": len(pair.P1)}
    for mask in masks:
        if mask == "stable":
            st = role == "stable"
            s_src, s_tgt = st[L1], st[L0]
        else:
            s_src, s_tgt = np.ones(len(D1), bool), np.ones(len(D0), bool)
        tgt, tn = D0[s_tgt], N0[s_tgt]
        for method in methods:
            rng = np.random.default_rng([cond.seed, len(method), len(mask)])
            t1 = time.time()
            R, t, info = icp(D1[s_src], tgt, tn, method, cfg, block_m=rc["bootstrap_block_m"],
                             draws=rc["bootstrap_draws"], rng=rng)
            rt = time.time() - t1
            rv = np.zeros(3)
            ang = rot_angle(R)
            if ang > 0:
                w = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]) / (2 * np.sin(ang))
                rv = w * ang
            reg = {**base, "method": method, "mask": mask, "status": info.get("status"), "iterations": info["iterations"],
                   "n_src": int(s_src.sum()), "n_tgt": int(s_tgt.sum()), "n_corr": info.get("n_corr"),
                   "fitness": info.get("fitness"), "rmse_plane_mm": info.get("rmse_plane_mm"),
                   "rmse_point_mm": info.get("rmse_point_mm"), "condition": info.get("condition"),
                   "weak_dof": json.dumps(info.get("weak_dof")), "n_blocks": info.get("n_blocks"),
                   "R": json.dumps(np.round(R, 12).tolist()), "t": json.dumps(np.round(t, 9).tolist()),
                   "rotvec": json.dumps(np.round(rv, 12).tolist()), "runtime_s": round(rt, 3),
                   "pose_cov": json.dumps(np.asarray(info.get("pose_cov")).tolist()) if "pose_cov" in info else "",
                   "centre": json.dumps(np.asarray(info.get("centre", np.zeros(3))).tolist())}
            reg_rows.append(reg)
            if info.get("status") not in ("ok", "not_converged"):
                for e in elements:
                    est_rows.append({**base, "method": method, "mask": mask, "element_id": scene.obj_name[e],
                                     "role": role[e], "status": "insufficient_observation",
                                     "failure_reason": "registration_" + str(info.get("status"))})
                continue
            P1r = pair.P1 @ R.T + t
            rows, cores = geo.estimate(P1r, info.get("pose_cov"), info["centre"], keep_cores=(cond.split == "b2"))
            for r in rows:
                r.update({**base, "method": method, "mask": mask, "role": role[scene.name_to_idx[r["element_id"]]],
                          "reg_status": info.get("status"), "algorithm_version": cfg["version"],
                          "config_hash": cfg["_hash"]})
                if info.get("status") == "not_converged" and r.get("status") == "ok":
                    r["failure_reason"] = "registration_not_converged"
                est_rows.append(r)
            for c in cores:
                c.update({"run_id": cond.run_id, "seed": cond.seed, "shift_mm": cond.shift_mm, "scenario": cond.scenario,
                          "method": method, "mask": mask})
                core_rows.append(c)
    truth = pair.truth
    truth.update(split=cond.split, seed=cond.seed, runtime_s=round(time.time() - t_start, 2))
    return est_rows, reg_rows, core_rows, truth


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="configs/benchmark.yaml")
    ap.add_argument("--split", required=True)
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    ap.add_argument("--limit", type=int, default=0, help="run only the first N pairs (smoke test)")
    ap.add_argument("--out", default="results")
    a = ap.parse_args(argv)
    cfg = C.load(a.config)
    conds = conditions(cfg, a.split)
    if a.limit:
        conds = conds[: a.limit]
    out = C.ROOT / a.out
    (out / "raw").mkdir(parents=True, exist_ok=True)
    (out / "truth").mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    E, R, K, TR = [], [], [], []
    if a.workers > 1:
        with ProcessPoolExecutor(a.workers, initializer=_init, initargs=(a.config,)) as ex:
            for i, (e, r, k, tr) in enumerate(ex.map(run_pair, conds, chunksize=1)):
                E += e; R += r; K += k; TR.append(tr)
                if (i + 1) % 20 == 0:
                    print(f"{a.split}: {i + 1}/{len(conds)} pairs, {time.time() - t0:.0f}s", flush=True)
    else:
        _init(a.config)
        for c in conds:
            e, r, k, tr = run_pair(c)
            E += e; R += r; K += k; TR.append(tr)
    pd.DataFrame(E).to_csv(out / "raw" / f"{a.split}_estimates.csv.gz", index=False, float_format="%.6g")
    pd.DataFrame(R).to_csv(out / "raw" / f"{a.split}_registration.csv.gz", index=False, float_format="%.9g")
    if K:
        pd.DataFrame(K).to_csv(out / "raw" / f"{a.split}_cores.csv.gz", index=False, float_format="%.6g")
    with gzip.open(out / "truth" / f"{a.split}_truth.jsonl.gz", "wt", encoding="utf-8") as f:
        for tr in TR:
            f.write(json.dumps(tr) + "\n")
    import scipy
    man_path = out / "run_manifest.json"
    man = json.loads(man_path.read_text()) if man_path.exists() else {"splits": {}}
    man.update(config=cfg["_path"], config_hash=cfg["_hash"], version=cfg["version"],
               geometry_npz=cfg["geometry"]["npz"], geometry_sha256=C.sha256_file(C.ROOT / cfg["geometry"]["npz"]),
               source_model=cfg["geometry"]["source_file"], source_commit=cfg["geometry"]["source_commit"],
               python=sys.version.split()[0], numpy=np.__version__, scipy=scipy.__version__, pandas=pd.__version__,
               platform=platform.platform())
    man["splits"][a.split] = {"pairs": len(conds), "seeds": cfg["splits"][a.split]["seeds"], "limit": a.limit,
                              "element_rows": len(E), "registration_rows": len(R), "core_rows": len(K),
                              "wall_time_s": round(time.time() - t0, 1), "workers": a.workers,
                              "finished": time.strftime("%Y-%m-%dT%H:%M:%S")}
    C.write_json(man_path, man)
    print(f"{a.split}: {len(conds)} pairs, {len(E)} element rows in {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
