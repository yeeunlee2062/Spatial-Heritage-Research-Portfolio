"""Post hoc diagnosis of the error of the primary configuration on the null200 split
(added after the test results were seen; it changes no estimate, threshold or decision).

  python -m src.diagnose_bias  ->  results/null200_error_by_height.csv, results/null200_residual_pose.json

1. Error of the normal estimate per member, ordered by height: bias, spread and the modelled u.
2. Residual registration pose (estimated transform composed with the applied perturbation):
   mean and spread over the 200 pairs, and its correlation with the applied rotation. A mean
   that differs from zero is a systematic error, which the block bootstrap (a variance
   estimate) cannot represent.
3. Share of the error variance that is common to all elements of one pair.
"""
import json

import numpy as np
from scipy.spatial.transform import Rotation

from . import config as C
from .evaluate import add_truth, load

OUT = C.ROOT / "results"


def main():
    e, r, t = load("null200")
    e = add_truth(e, t)
    p = e[(e["mask"] == "stable") & (e.status == "ok")].copy()
    p["member"] = p.element_id.str.split("__").str[0]
    g = p.groupby("member").agg(height_m=("cz", "median"), elements=("element_id", "nunique"), rows=("err_mm", "size"),
                                bias_mm=("err_mm", "mean"), sd_mm=("err_mm", "std"), u_d_median_mm=("u_d_mm", "median"),
                                u_reg_median_mm=("u_reg_mm", "median"), u_noise_median_mm=("u_noise_mm", "median"))
    g.sort_values("height_m").round(4).to_csv(OUT / "null200_error_by_height.csv")
    res, pert = [], []
    for x in r[r["mask"] == "stable"].itertuples():
        R, tt = np.array(json.loads(x.R)), np.array(json.loads(x.t))
        Rp, tp = np.array(t[x.run_id]["R_pert"]), np.array(t[x.run_id]["t_pert"])
        E, te = R @ Rp, R @ tp + tt
        res.append(np.r_[np.degrees(Rotation.from_matrix(E).as_rotvec()), te * 1000])
        pert.append(np.degrees(Rotation.from_matrix(Rp).as_rotvec()))
    res, pert = np.array(res), np.array(pert)
    n = len(res)
    out = {"pairs": n, "frame": "model frame: x east, y north, z up",
           "residual_rotation_mdeg_mean": (res[:, :3].mean(0) * 1000).round(2).tolist(),
           "residual_rotation_mdeg_sd": (res[:, :3].std(0, ddof=1) * 1000).round(2).tolist(),
           "residual_rotation_mdeg_se_of_mean": (res[:, :3].std(0, ddof=1) / np.sqrt(n) * 1000).round(2).tolist(),
           "residual_translation_mm_mean": res[:, 3:].mean(0).round(3).tolist(),
           "residual_translation_mm_sd": res[:, 3:].std(0, ddof=1).round(3).tolist(),
           "corr_residual_vs_applied_rotation": [round(float(np.corrcoef(res[:, i], pert[:, i])[0, 1]), 3) for i in range(3)],
           "error_variance_mm2": round(float(p.err_mm.var()), 4),
           "variance_of_pair_mean_error_mm2": round(float(p.groupby("run_id").err_mm.mean().var()), 4)}
    C.write_json(OUT / "null200_residual_pose.json", out)
    print(g.sort_values("height_m").round(3).to_string())
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
