"""Case-study figures drawn from the published data of the source repositories.

  python .github/scripts/make_case_figures.py --hbim <HBIM_3D_visualization checkout at b92696f (private repository)>
                                    --dhp <Digital-Heritage-Portfolio checkout at 79c706a>

Writes magoksa-stone-twin/media/surface_analysis.png from data/compare_pre2016.json and
chunaengjeon-4dgs/media/camera_recovery.png from 02_chunaengjeon-4d/pipeline/calib/cameras.json.
Every value drawn is read from those files.
"""
import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
BLUE, ORANGE, AQUA, YELLOW = "#257de0", "#f47230", "#00b894", "#f2a600"
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
plt.rcParams.update({
    "font.family": ["Helvetica", "Arial", "DejaVu Sans"], "font.size": 9, "axes.edgecolor": AXIS,
    "axes.labelcolor": INK, "axes.titlesize": 10, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "axes.titlecolor": INK, "xtick.color": INK2, "ytick.color": INK2, "axes.grid": True, "grid.color": GRID,
    "grid.linewidth": 0.8, "axes.axisbelow": True, "axes.spines.top": False, "axes.spines.right": False,
    "legend.frameon": False, "figure.dpi": 150, "savefig.dpi": 200, "savefig.bbox": "tight", "lines.linewidth": 2})


def note(fig, text):
    fig.text(0.0, -0.02, text, ha="left", va="top", fontsize=7.5, color=INK2, wrap=True)


def magoksa(hbim):
    d = json.loads((hbim / "data/compare_pre2016.json").read_text(encoding="utf-8"))
    s = d["surfaces"]
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(10, 4.2), gridspec_kw={"width_ratios": [1.2, 1], "wspace": 0.6})
    style = {"N": (BLUE, "o", "north"), "E": (ORANGE, "s", "east"), "S": (AQUA, "^", "south"), "W": (YELLOW, "D", "west")}
    for f, (col, mk, lab) in style.items():
        x = [r["x_IRR"] for r in s if r["face"] == f]
        y = [r["biological"] for r in s if r["face"] == f]
        ax.scatter(x, y, s=26, marker=mk, color=col, edgecolor="white", lw=0.6, label=f"{lab} face ({len(x)})", zorder=3)
    ax.set_xlabel("solar irradiation on the surface, 1991–2015 mean (kWh/m² per year, modelled)")
    ax.set_ylabel("biological growth, 2016 damage map (% of surface)")
    ax.set_title("Damage and exposure per surface")
    ax.legend(loc="upper center", fontsize=8, handletextpad=0.2, ncol=2, columnspacing=0.8)
    ax.set_ylim(-4, 118)

    res, leg = d["results"], d["legacy"]["biological|IRR"]
    a = res["pre_1991_2015|all_faces"]["biological|IRR"]
    b = res["pre_1991_2015|without_north"]["biological|IRR"]
    rows = [(f"earlier: 122 stone rows, 1991–2020", leg["all"]["rho"], None, INK2, "s"),
            (f"earlier: {leg['without_north']['n']} rows, without north", leg["without_north"]["rho"], None, INK2, "s"),
            (f"revised: {a['n_surfaces']} surfaces, 1991–2015", a["rho"], a["ci95"], BLUE, "o"),
            (f"revised: {b['n_surfaces']} surfaces, without north", b["rho"], b["ci95"], BLUE, "o")]
    for i, (lab, rho, ci, col, mk) in enumerate(rows):
        y = len(rows) - 1 - i
        if ci:
            bx.plot(ci, [y, y], color=col, lw=2.2, solid_capstyle="round")
        bx.plot(rho, y, marker=mk, ms=8, color=col, mec="white", mew=0.8, ls="")
        bx.text(rho, y + 0.22, f"ρ = {rho:.2f}".replace("-", "\u2212"), ha="center", fontsize=7.5, color=INK)
    bx.axvline(0, color=AXIS, lw=1)
    bx.set_yticks(range(len(rows)))
    bx.set_yticklabels([r[0] for r in rows][::-1], fontsize=8)
    bx.set_xlim(-0.65, 0.4)
    bx.set_ylim(-0.6, len(rows) - 0.3)
    bx.set_xlabel("Spearman ρ, biological growth against irradiation")
    bx.set_title("Earlier and revised estimate")
    bx.grid(axis="y", visible=False)
    note(fig, "Each surface is one face of one member: the stones of a course share one exposure value, so the 2016 damage "
              "shares are averaged per surface. Intervals: 95 % bootstrap over the 19 members. Exposure is modelled from ERA5 "
              "reanalysis and ray casting, not measured on site. The north face also carries the damage of the 1782 fire. "
              "Source: data/compare_pre2016.json of HBIM_3D_visualization (commit b92696f).")
    out = ROOT / "magoksa-stone-twin/media/surface_analysis.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def chunaengjeon(dhp):
    cams = json.loads((dhp / "02_chunaengjeon-4d/pipeline/calib/cameras.json").read_text(encoding="utf-8"))
    ids = list(cams)
    C, rp, inl = [], [], []
    for k in ids:
        W = np.array(cams[k]["w2c"])
        C.append(-W[:3, :3].T @ W[:3, 3])
        rp.append(cams[k]["reproj_px"])
        inl.append(cams[k]["n_inliers"])
    C, rp, inl = np.array(C), np.array(rp), np.array(inl)
    h = -C[:, 1]                                      # the world y axis points down
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(10, 4.0), gridspec_kw={"width_ratios": [1.2, 1.3], "wspace": 0.3})
    az = np.degrees(np.arctan2(C[:, 0], -C[:, 2])) % 360
    r = np.hypot(C[:, 0], C[:, 2])
    ax.scatter(az, h, s=34, color=BLUE, edgecolor="white", lw=0.6, zorder=3)
    for i in (0, 7, 15, 23, 31):
        ax.annotate(ids[i], (az[i], h[i]), xytext=(4, 4), textcoords="offset points", fontsize=7, color=INK2)
    ax.set_xlim(0, 360)
    ax.set_xticks(range(0, 361, 90))
    ax.set_ylim(-0.2, 4.4)
    ax.set_xlabel("azimuth around the centre of the rig (degrees)")
    ax.set_ylabel("height in the capture frame (m)")
    ax.set_title(f"Recovered camera centres, {r.min():.1f} to {r.max():.1f} m from the centre")

    x = np.arange(1, len(ids) + 1)
    bx.vlines(x, 1.3, rp, color=GRID, lw=1)
    bx.plot(x, rp, "o", color=BLUE, ms=6, mec="white", mew=0.6)
    bx.axhline(rp.mean(), color=INK2, lw=1, ls="--")
    bx.text(len(ids) + 0.8, rp.mean() + 0.008, f"mean {rp.mean():.2f}", va="bottom", fontsize=7.5, color=INK2)
    bx.set_ylim(1.3, 1.7)
    bx.set_xlim(0, len(ids) + 4)
    bx.set_xticks([1, 8, 16, 24, 32])
    bx.set_xlabel("camera")
    bx.set_ylabel("reprojection error after refinement (px)")
    bx.set_title(f"Reprojection residual, {rp.min():.2f} to {rp.max():.2f} px")
    note(fig, f"32 cameras, 2448 × 2048 px. Poses and intrinsics (focal length, principal point, k1) were solved from SIFT matches "
              f"between each camera image and renders of the textured mesh, lifted to 3D with the rendered depth "
              f"({inl.sum():,} inlier correspondences in total, {inl.min()} to {inl.max()} per camera). The residual is measured on "
              f"the correspondences used for the fit, so it is not a held-out error. Source: pipeline/calib/cameras.json of "
              f"Digital-Heritage-Portfolio (commit 79c706a).")
    out = ROOT / "chunaengjeon-4dgs/media/camera_recovery.png"
    fig.savefig(out)
    plt.close(fig)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--hbim", type=Path, required=True)
    ap.add_argument("--dhp", type=Path, required=True)
    a = ap.parse_args()
    for p in (magoksa(a.hbim), chunaengjeon(a.dhp)):
        print(p.relative_to(ROOT))
