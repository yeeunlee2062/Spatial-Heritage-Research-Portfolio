"""Evaluation against the synthetic ground truth. This is the only module that reads results/truth/.

  python -m src.evaluate --config configs/benchmark.yaml

1. Calibration from the pilot split only: per method and mask, the fixed threshold that gives
   a 5 % false-positive rate on null elements, and the factor k on the combined uncertainty.
2. Decisions for every element row under the four rules of PROTOCOL.md.
3. Metrics for the test, null200, b1 and b2 splits, written to results/*.csv, plus
   results/failure_cases.csv and results/displacement_estimates.csv.gz (no truth columns).
Confidence intervals are percentile bootstraps over pairs (run_id), 2,000 resamples.
"""
import argparse
import gzip
import json

import numpy as np
import pandas as pd

from . import config as C
from .geometry import Scene
from .register import rot_angle
from .uncertainty import calibrate_null, lod95, mdb

RULES = ["fixed_5mm", "fixed_fpr", "lod95", "calibrated_uncertainty"]
OUT = C.ROOT / "results"
B = 2000


def load(split):
    raw = OUT / "raw"
    est = pd.read_csv(raw / f"{split}_estimates.csv.gz", keep_default_na=True)
    reg = pd.read_csv(raw / f"{split}_registration.csv.gz")
    truth = {}
    with gzip.open(OUT / "truth" / f"{split}_truth.jsonl.gz", "rt", encoding="utf-8") as f:
        for line in f:
            t = json.loads(line)
            truth[t["run_id"]] = t
    return est, reg, truth


def add_truth(est, truth):
    """True normal component (mm) of the applied change along the element's estimated normal."""
    tv, tn = [], []
    for r in est.itertuples():
        v = np.array(truth[r.run_id]["shift_vectors"].get(r.element_id, [0.0, 0.0, 0.0]))
        n = np.array([getattr(r, "nx", np.nan), getattr(r, "ny", np.nan), getattr(r, "nz", np.nan)])
        tv.append(np.linalg.norm(v) * 1000)
        tn.append(float(v @ n) * 1000 if np.all(np.isfinite(n)) else (0.0 if not v.any() else np.nan))
    est = est.copy()
    est["true_change_mm"] = tv            # magnitude of the 3D offset
    est["true_normal_mm"] = tn            # its component along the element normal
    est["err_mm"] = est["estimated_normal_mm"] - est["true_normal_mm"]
    return est


def calibrate(pilot):
    cal = {}
    ok = pilot[(pilot.status == "ok") & (pilot.true_change_mm == 0)]
    for (m, k), g in ok.groupby(["method", "mask"]):
        tau, kk = calibrate_null(g.estimated_normal_mm, g.u_d_mm, 0.95)
        cal[f"{m}|{k}"] = {"fixed_fpr_threshold_mm": tau, "k": kk,
                           "n_null_elements": int(len(g)), "n_pairs": int(g.run_id.nunique())}
    return cal


def decide(est, cal, cfg):
    dc = cfg["decision"]
    est = est.copy()
    ok = est.status == "ok"
    a = est.estimated_normal_mm.abs()
    u = est.u_d_mm
    keys = est.method + "|" + est["mask"]
    tau = keys.map(lambda s: cal.get(s, {}).get("fixed_fpr_threshold_mm", np.nan))
    kk = keys.map(lambda s: cal.get(s, {}).get("k", np.nan))
    thr = {"fixed_5mm": pd.Series(dc["fixed_threshold_mm"], index=est.index), "fixed_fpr": tau,
           "lod95": lod95(u, dc["z"]), "calibrated_uncertainty": kk * u}
    for rule, t in thr.items():
        d = np.where(a > t, "significant_change", "not_detected")
        est[f"thr_{rule}_mm"] = t
        est[f"dec_{rule}"] = np.where(ok, d, "insufficient_observation")
    est["lod95_mm"] = lod95(u, dc["z"])
    est["ci_low_mm"] = est.estimated_normal_mm - dc["z"] * u
    est["ci_high_mm"] = est.estimated_normal_mm + dc["z"] * u
    est["ci_cal_low_mm"] = est.estimated_normal_mm - kk * u
    est["ci_cal_high_mm"] = est.estimated_normal_mm + kk * u
    est["mdb80_mm"] = mdb(u, dc["z"], dc["z_power80"])
    return est


def boot_ci(df, stat, rng, groups="run_id"):
    """Percentile bootstrap over pairs for a statistic computed on a frame."""
    ids = df[groups].unique()
    if len(ids) < 2:
        return np.nan, np.nan
    idx = {k: v.index.values for k, v in df.groupby(groups)}
    vals = []
    for _ in range(B):
        pick = rng.choice(ids, len(ids), replace=True)
        sub = df.loc[np.concatenate([idx[p] for p in pick])]
        vals.append(stat(sub))
    vals = np.array(vals, float)
    vals = vals[np.isfinite(vals)]
    if not len(vals):
        return np.nan, np.nan
    return float(np.quantile(vals, 0.025)), float(np.quantile(vals, 0.975))


def wilson(k, n, z=1.96):
    if n == 0:
        return np.nan, np.nan
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def reg_metrics(reg, truth, points):
    rows = []
    for r in reg.itertuples():
        t = truth[r.run_id]
        Rp, tp = np.array(t["R_pert"]), np.array(t["t_pert"])
        if not isinstance(r.R, str):
            continue
        R, tt = np.array(json.loads(r.R)), np.array(json.loads(r.t))
        E, te = R @ Rp, R @ tp + tt
        P = points[r.station]
        err = np.linalg.norm(P @ E.T + te - P, axis=1) * 1000
        rows.append({"run_id": r.run_id, "split": r.split, "case": getattr(r, "case", ""), "station": r.station,
                     "method": r.method, "mask": r.mask,
                     "shift_mm": r.shift_mm, "direction": r.direction, "noise_mm": r.noise_mm, "density": r.density,
                     "occlusion": r.occlusion, "status": r.status, "iterations": r.iterations,
                     "rot_err_deg": np.degrees(rot_angle(E)), "err_targets_max_mm": err.max(),
                     "err_targets_mean_mm": err.mean(), "condition": r.condition, "weak_dof": r.weak_dof,
                     "rmse_plane_mm": r.rmse_plane_mm, "fitness": r.fitness})
    return pd.DataFrame(rows)


def summarise_reg(rm, by):
    g = rm.groupby(by)
    return g.agg(pairs=("run_id", "nunique"), converged=("status", lambda s: float((s == "ok").mean())),
                 rot_err_deg_median=("rot_err_deg", "median"), rot_err_deg_p95=("rot_err_deg", lambda s: s.quantile(0.95)),
                 err_targets_max_mm_median=("err_targets_max_mm", "median"),
                 err_targets_max_mm_p95=("err_targets_max_mm", lambda s: s.quantile(0.95)),
                 iterations_median=("iterations", "median"), condition_median=("condition", "median")).reset_index()


def disp_metrics(e, by):
    rows = []
    for key, g in e.groupby(by):
        v = g[g.status == "ok"]
        err = v.err_mm.dropna()
        rows.append({**dict(zip(by, key if isinstance(key, tuple) else (key,))), "n_total": len(g), "n_valid": len(err),
                     "bias_mm": err.mean(), "mae_mm": err.abs().mean(), "rmse_mm": np.sqrt((err ** 2).mean()),
                     "medae_mm": err.abs().median(), "u_d_median_mm": v.u_d_mm.median(),
                     "u_reg_median_mm": v.u_reg_mm.median(), "u_noise_median_mm": v.u_noise_mm.median(),
                     "coverage_lod95": float((err.abs() <= 1.96 * v.loc[err.index, "u_d_mm"]).mean()) if len(err) else np.nan,
                     "coverage_calibrated": float((err.abs() <= (v.loc[err.index, "thr_calibrated_uncertainty_mm"])).mean())
                     if len(err) else np.nan})
    return pd.DataFrame(rows)


def detection(e, by, rng, ci=True):
    """FPR on true-zero elements, recall by magnitude, precision, F1, abstention, per rule."""
    rows = []
    for key, g in e.groupby(by):
        base = dict(zip(by, key if isinstance(key, tuple) else (key,)))
        null = g[g.true_change_mm == 0]
        pos = g[g.true_change_mm > 0]
        for rule in RULES:
            col = f"dec_{rule}"
            fp = (null[col] == "significant_change")
            tp = (pos[col] == "significant_change")
            row = {**base, "rule": rule, "n_null": len(null), "fp": int(fp.sum()),
                   "fpr": float(fp.mean()) if len(null) else np.nan,
                   "abstain_null": float((null[col] == "insufficient_observation").mean()) if len(null) else np.nan,
                   "n_pos": len(pos), "tp": int(tp.sum()), "recall": float(tp.mean()) if len(pos) else np.nan,
                   "abstain_pos": float((pos[col] == "insufficient_observation").mean()) if len(pos) else np.nan}
            prec = tp.sum() / (tp.sum() + fp.sum()) if (tp.sum() + fp.sum()) else np.nan
            row["precision"] = prec
            row["f1"] = 2 * prec * row["recall"] / (prec + row["recall"]) if len(pos) and prec == prec and (prec + row["recall"]) else np.nan
            for mag in sorted(pos.true_change_mm.round(3).unique()):
                pm = pos[pos.true_change_mm.round(3) == mag]
                row[f"recall_{mag:g}mm"] = float((pm[col] == "significant_change").mean())
            if ci and len(null):
                lo, hi = boot_ci(null, lambda s: float((s[col] == "significant_change").mean()), rng)
                row["fpr_ci_low"], row["fpr_ci_high"] = lo, hi
            rows.append(row)
    return pd.DataFrame(rows)


def target_points(scene, cfg):
    out = {}
    for st in scene.stations:
        role, _ = scene.roles(st, cfg["selection"])
        frac = scene.tri_visible_fraction(st)
        pts = []
        for k in np.nonzero(role == "target")[0]:
            m = (scene.tri_obj == k) & scene.tri_main & (frac > 0)
            w = scene.tri_area[m] * frac[m]
            pts.append((scene.tri[m].mean(1) * w[:, None]).sum(0) / w.sum())
        out[st] = np.array(pts)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="configs/benchmark.yaml")
    a = ap.parse_args(argv)
    cfg = C.load(a.config)
    rng = np.random.default_rng(20261213)
    scene = Scene(C.ROOT / cfg["geometry"]["npz"], cfg["geometry"]["main_face_max_angle_deg"])
    pts = target_points(scene, cfg)
    report = {"config_hash": cfg["_hash"]}

    # 1. calibration, pilot only
    pe, pr, pt = load("pilot")
    pe = add_truth(pe, pt)
    cal = calibrate(pe)
    C.write_json(OUT / "calibration.json", {"source_split": "pilot", "rule": "95th percentile of null elements",
                                             "per_method_mask": cal})

    # 2. sanity
    se, sr, st = load("sanity")
    se = decide(add_truth(se, st), cal, cfg)
    srm = reg_metrics(sr, st, pts)
    sanity = se[se.status == "ok"].groupby(["case", "method", "mask"]).err_mm.agg(
        median_abs_err_mm=lambda s: s.abs().median(), max_abs_err_mm=lambda s: s.abs().max()).reset_index()
    sanity = sanity.merge(srm.groupby(["case", "method", "mask"]).agg(rot_err_deg_max=("rot_err_deg", "max"),
                                                                     err_targets_max_mm=("err_targets_max_mm", "max")).reset_index())
    sanity.to_csv(OUT / "sanity_checks.csv", index=False, float_format="%.4f")

    # 3. experiment A (test)
    te, tr, tt = load("test")
    te = decide(add_truth(te, tt), cal, cfg)
    rm = reg_metrics(tr, tt, pts)
    rm.to_csv(OUT / "registration_metrics.csv.gz", index=False, float_format="%.6g")
    summarise_reg(rm, ["method", "mask", "noise_mm", "occlusion"]).to_csv(OUT / "registration_summary.csv", index=False,
                                                                           float_format="%.4g")
    tgt = te[te.role == "target"]
    disp_metrics(tgt, ["method", "mask", "noise_mm", "shift_mm"]).to_csv(OUT / "displacement_metrics.csv", index=False,
                                                                          float_format="%.4g")
    disp_metrics(te, ["method", "mask", "role", "noise_mm", "density", "occlusion"]).to_csv(
        OUT / "displacement_metrics_by_condition.csv", index=False, float_format="%.4g")
    det = detection(te, ["method", "mask", "noise_mm"], rng)
    det.to_csv(OUT / "detection_metrics.csv", index=False, float_format="%.4g")
    detection(te, ["method", "mask", "noise_mm", "occlusion"], rng, ci=False).to_csv(
        OUT / "detection_metrics_by_occlusion.csv", index=False, float_format="%.4g")
    keep = ["run_id", "seed", "split", "station", "element_id", "role", "epoch_pair", "noise_mm", "density", "occlusion",
            "method", "mask", "estimated_normal_mm", "u_noise_mm", "u_reg_mm", "u_d_mm", "lod95_mm", "ci_low_mm",
            "ci_high_mm", "n_valid", "n0_pts", "n1_pts", "status", "failure_reason"] + [f"dec_{r}" for r in RULES]
    te[keep].to_csv(OUT / "displacement_estimates.csv.gz", index=False, float_format="%.5g")

    # failures: abstentions, registration problems and large errors of the primary configuration
    pm = cfg["decision"]["primary"]
    prim = te[(te.method == pm["method"]) & (te["mask"] == pm["mask"])]
    fail = prim[(prim.status != "ok") | (prim.err_mm.abs() > 3 * prim.u_d_mm)].copy()
    fail["failure_reason"] = np.where(fail.status != "ok", fail.failure_reason, "error_above_3u")
    fail[["run_id", "element_id", "role", "noise_mm", "density", "occlusion", "shift_mm", "status", "failure_reason",
          "estimated_normal_mm", "true_normal_mm", "u_d_mm", "n_valid"]].to_csv(OUT / "failure_cases.csv", index=False,
                                                                               float_format="%.4g")
    bad_reg = rm[rm.status != "ok"]
    report["test"] = {"pairs": int(te.run_id.nunique()), "element_rows": int(len(te)),
                      "registration_not_ok": int(len(bad_reg)), "primary_failures": int(len(fail))}

    # 4. null200: primary method, false-positive rate with pair-level intervals
    ne, nr, nt = load("null200")
    ne = decide(add_truth(ne, nt), cal, cfg)
    rows = []
    for (m, k), g in ne.groupby(["method", "mask"]):
        for rule in RULES:
            col = f"dec_{rule}"
            fp = g[col] == "significant_change"
            lo, hi = boot_ci(g, lambda s: float((s[col] == "significant_change").mean()), rng)
            pair_any = g.groupby("run_id")[col].apply(lambda s: (s == "significant_change").any())
            plo, phi = wilson(int(pair_any.sum()), len(pair_any))
            v = g[g.status == "ok"]
            rows.append({"method": m, "mask": k, "rule": rule, "pairs": g.run_id.nunique(), "elements": len(g),
                         "fpr": fp.mean(), "fpr_ci_low": lo, "fpr_ci_high": hi,
                         "pairs_with_any_fp": float(pair_any.mean()), "pairs_any_ci_low": plo, "pairs_any_ci_high": phi,
                         "abstention": float((g[col] == "insufficient_observation").mean()),
                         "coverage_lod95": float((v.err_mm.abs() <= 1.96 * v.u_d_mm).mean()),
                         "coverage_calibrated": float((v.err_mm.abs() <= v.thr_calibrated_uncertainty_mm).mean()),
                         "u_d_median_mm": v.u_d_mm.median(), "lod95_median_mm": (1.96 * v.u_d_mm).median(),
                         "mdb80_median_mm": v.mdb80_mm.median()})
    pd.DataFrame(rows).to_csv(OUT / "null200_metrics.csv", index=False, float_format="%.4g")
    reg_metrics(nr, nt, pts).pipe(summarise_reg, ["method", "mask"]).to_csv(OUT / "null200_registration.csv", index=False,
                                                                             float_format="%.4g")

    # 5. experiment B1: direction and view geometry
    be, br, bt = load("b1")
    ze, zr, zt = load("b1_null")
    be = pd.concat([decide(add_truth(be, bt), cal, cfg), decide(add_truth(ze, zt), cal, cfg)], ignore_index=True)
    brm = pd.concat([reg_metrics(br, bt, pts), reg_metrics(zr, zt, pts)], ignore_index=True)
    brm.to_csv(OUT / "b1_registration.csv", index=False, float_format="%.5g")
    b1 = []
    for key, g in be[be.role == "target"].groupby(["station", "mask", "direction", "shift_mm"]):
        v = g[g.status == "ok"]
        b1.append({"station": key[0], "mask": key[1], "direction": key[2], "shift_mm": key[3], "n_total": len(g),
                   "n_valid": len(v), "true_normal_mm_median": v.true_normal_mm.median(),
                   "estimated_normal_mm_median": v.estimated_normal_mm.median(), "medae_mm": v.err_mm.abs().median(),
                   "rmse_mm": float(np.sqrt((v.err_mm ** 2).mean())),
                   "detected_calibrated": float((g.dec_calibrated_uncertainty == "significant_change").mean()),
                   "detected_fixed_5mm": float((g.dec_fixed_5mm == "significant_change").mean()),
                   "u_d_median_mm": v.u_d_mm.median()})
    pd.DataFrame(b1).to_csv(OUT / "b1_metrics.csv", index=False, float_format="%.4g")
    summarise_reg(brm, ["station", "mask", "direction", "shift_mm"]).to_csv(OUT / "b1_registration_summary.csv",
                                                                            index=False, float_format="%.4g")

    # 6. experiment B2: neighbourhood scale at core level
    k2 = pd.read_csv(OUT / "raw" / "b2_cores.csv.gz")
    _, _, t2 = load("b2")
    k2["true_mm"] = 0.0
    k2["in_recess_centre"] = False
    for rid, g in k2.groupby("run_id"):
        t = t2[rid]
        for el, v in t["shift_vectors"].items():
            m = (k2.run_id == rid) & (k2.element_id == el)
            k2.loc[m, "true_mm"] = np.linalg.norm(v) * 1000
        for el, rc in t["recess"].items():
            m = (k2.run_id == rid) & (k2.element_id == el)
            c = np.array(rc["centre"])
            d = np.linalg.norm(k2.loc[m, ["x", "y", "z"]].values - c, axis=1)
            k2.loc[m, "dist_recess_mm"] = d * 1000
            k2.loc[m[m].index[d <= 0.01], "in_recess_centre"] = True
            k2.loc[m[m].index[d <= 0.01], "true_mm"] = -rc["depth_mm"]
    k2["u_mm"] = np.sqrt(k2.u_noise_mm ** 2 + k2.u_reg_mm ** 2)
    b2 = []
    for r, g in k2.groupby("radius_mm"):
        for sc_, h in g.groupby("scenario"):
            for sh, q in h.groupby("shift_mm"):
                if sc_ == "recess":
                    q = q[q.in_recess_centre]
                v = q[q.d_mm.notna()]
                det = (v.d_mm.abs() > 1.96 * v.u_mm)
                b2.append({"radius_mm": r, "scenario": sc_, "shift_mm": sh, "cores": len(q),
                           "valid_fraction": len(v) / max(len(q), 1), "median_points_epoch0": q.n0.median(),
                           "u_median_mm": v.u_mm.median(), "lod95_median_mm": 1.96 * v.u_mm.median(),
                           "estimate_median_mm": v.d_mm.median(), "true_mm": q.true_mm.median(),
                           "detected_lod95": float(det.mean()) if len(v) else np.nan})
    pd.DataFrame(b2).to_csv(OUT / "b2_metrics.csv", index=False, float_format="%.4g")

    report["calibration"] = cal
    C.write_json(OUT / "evaluation_summary.json", report)
    print(json.dumps(report, indent=1)[:2000])


if __name__ == "__main__":
    main()
