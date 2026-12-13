"""Figures from the result tables. Every value drawn here is read from results/ (and, for panel a,
from the sample geometry); nothing is typed in.

  python -m src.plot_results --config configs/benchmark.yaml   ->  figures/*.png

a  geometry and observability      b  registration and displacement error
c  detection and scale             d  claim decisions             e  evidence of one element
"""
import argparse
import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from . import config as C  # noqa: E402
from .evaluate import add_truth, decide, load  # noqa: E402
from .geometry import Scene  # noqa: E402

# categorical slots in fixed order (validated: adjacent CVD dE 11.8, normal-vision 23.8; slots 2-4
# are below 3:1 on white, so every series is also labelled directly or carries a marker shape)
BLUE, ORANGE, AQUA, YELLOW = "#257de0", "#f47230", "#00b894", "#f2a600"
INK, INK2, GRID, AXIS, MUTED = "#191919", "#666666", "#e7e7e7", "#c2c2c2", "#d9d9d9"
RES, FIG = C.ROOT / "results", C.ROOT / "figures"

plt.rcParams.update({
    "font.family": ["Helvetica", "Arial", "DejaVu Sans"], "font.size": 9, "axes.edgecolor": AXIS,
    "axes.labelcolor": INK, "axes.titlesize": 10, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "axes.titlecolor": INK, "xtick.color": INK2, "ytick.color": INK2, "axes.grid": True, "grid.color": GRID,
    "grid.linewidth": 0.8, "axes.axisbelow": True, "axes.spines.top": False, "axes.spines.right": False,
    "legend.frameon": False, "figure.dpi": 150, "savefig.dpi": 200, "savefig.bbox": "tight", "lines.linewidth": 2})


def note(fig, text):
    fig.text(0.0, -0.02, text, ha="left", va="top", fontsize=7.5, color=INK2, wrap=True)


def fig_a(cfg, scene):
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(10.5, 4.6), gridspec_kw={"width_ratios": [1, 1.5], "wspace": 0.35})
    P, tri = scene.sample("SE", 1500, np.random.default_rng(7))
    role, _ = scene.roles("SE", cfg["selection"])
    r = role[scene.tri_obj[tri]]
    u = (P[:, 0] + P[:, 1]) / np.sqrt(2)          # across the line of sight from the south-east
    for name, col, lab in (("context", MUTED, "other surfaces"), ("none", MUTED, None), ("stable", BLUE, "stable controls"),
                           ("holdout", AQUA, "held-out (no change)"), ("target", ORANGE, "change targets")):
        m = r == name
        ax.scatter(u[m], P[m, 2], s=0.15, c=col, lw=0, rasterized=True, label=lab)
    ax.set_aspect("equal")
    ax.set_xlabel("across the line of sight (m)")
    ax.set_ylabel("height (m)")
    ax.set_title("a  Synthetic scan, south-east station")
    ax.grid(False)
    h = [plt.Line2D([], [], marker="o", ls="", color=c, ms=5, label=l) for c, l in
         ((ORANGE, "change targets"), (AQUA, "held-out, no change"), (BLUE, "stable controls"), (MUTED, "other surfaces"))]
    ax.legend(handles=h, loc="upper left", fontsize=7.5, handletextpad=0.2, bbox_to_anchor=(-0.05, 1.0))

    b1 = pd.read_csv(RES / "b1_metrics.csv")
    q = b1[(b1.station == "SE") & (b1["mask"] == "stable") & (b1.shift_mm > 0)]
    order = [("normal", 5), ("normal", 10), ("oblique", 5), ("oblique", 10), ("tangent", 5), ("tangent", 10)]
    x = np.arange(len(order))
    for i, (d, s) in enumerate(order):
        row = q[(q.direction == d) & (q.shift_mm == s)].iloc[0]
        bx.plot([i - 0.22, i + 0.22], [row.true_normal_mm_median] * 2, color=INK, lw=2)
        bx.scatter(i, s, s=46, facecolors="white", edgecolors=INK2, lw=1.2, zorder=3)
        bx.scatter(i, row.estimated_normal_mm_median, s=40, color=BLUE, zorder=4)
        bx.text(i, max(s, row.estimated_normal_mm_median) + 0.9, f"{row.detected_calibrated:.0%}\ndetected",
                ha="center", va="bottom", fontsize=7.5, color=INK)
    bx.set_xticks(x, [f"{d}\n{s} mm" for d, s in order])
    bx.set_ylim(-1.5, 14.5)
    bx.set_ylabel("displacement of the element (mm)")
    bx.set_title("B1  What a normal-direction estimate sees")
    h = [plt.Line2D([], [], marker="o", ls="", mfc="white", mec=INK2, label="true 3D shift"),
         plt.Line2D([], [], color=INK, lw=2, label="true component along the face normal"),
         plt.Line2D([], [], marker="o", ls="", color=BLUE, label="estimate (median of targets)")]
    bx.legend(handles=h, loc="upper right", fontsize=7.5)
    note(fig, "Synthetic data. Right: point-to-plane ICP on stable controls, 2 mm noise, 10 seeds, 20 target faces. "
              "A 5 or 10 mm shift parallel to the face is estimated as about 0 mm and is reported as not detected, "
              "which does not mean that the element did not move. Source: results/b1_metrics.csv.")
    fig.savefig(FIG / "a_geometry_observability.png")
    plt.close(fig)


def fig_b(cfg):
    rm = pd.read_csv(RES / "registration_metrics.csv.gz")
    fig, axs = plt.subplots(1, 3, figsize=(12, 4.0))
    ax = axs[0]
    combos = [("point_to_point", "all"), ("point_to_point", "stable"), ("point_to_plane", "all"), ("point_to_plane", "stable")]
    labels = ["point-to-point\nall points", "point-to-point\nstable controls", "point-to-plane\nall points",
              "point-to-plane\nstable controls"]
    for i, (m, k) in enumerate(combos):
        v = rm[(rm.method == m) & (rm["mask"] == k) & (rm.noise_mm == 2.0)].err_targets_max_mm
        lo, md, hi = np.percentile(v, [5, 50, 95])
        col = BLUE if (m, k) == ("point_to_plane", "stable") else INK2
        ax.plot([i, i], [lo, hi], color=col, lw=2, solid_capstyle="round")
        ax.scatter(i, md, s=40, color=col, zorder=3)
        ax.text(i + 0.12, md, f"{md:.1f}", va="center", fontsize=7.5, color=INK)
    ax.set_xticks(range(4), labels, fontsize=7.5)
    ax.set_ylabel("largest registration error at targets (mm)")
    ax.set_title("b  Registration error, 2 mm noise")

    te, _, tt = load("test")
    te = add_truth(te, tt)
    bx = axs[1]
    for (k, col, lab, off) in (("all", ORANGE, "all points", -0.15), ("stable", BLUE, "stable controls", 0.15)):
        g = te[(te.method == "point_to_plane") & (te["mask"] == k) & (te.noise_mm == 2.0) & (te.role == "target") &
               (te.status == "ok")]
        s = g.groupby("shift_mm").estimated_normal_mm.describe(percentiles=[0.05, 0.5, 0.95])
        xs = s.index.values + off
        bx.vlines(xs, s["5%"], s["95%"], color=col, lw=2)
        bx.plot(xs, s["50%"], "o-" if k == "stable" else "s-", color=col, ms=5, lw=1.2, label=lab)
    bx.plot([0, 20], [0, 20], color=INK2, lw=1, ls="--")
    bx.text(19.6, 20.4, "estimate = true", ha="right", fontsize=7.5, color=INK2)
    bx.set_xlabel("true normal shift of the targets (mm)")
    bx.set_ylabel("estimated normal shift (mm)")
    bx.set_title("Point-to-plane: control region")
    bx.legend(loc="upper left", fontsize=7.5)

    cx = axs[2]
    ne, _, nt = load("null200")
    ne = add_truth(ne, nt)
    p = ne[(ne["mask"] == "stable") & (ne.status == "ok")].copy()
    p["member"] = p.element_id.str.split("__").str[0].str.replace("MGP_", "")
    g = p.groupby("member").agg(z=("cz", "median"), bias=("err_mm", "mean"), sd=("err_mm", "std"),
                                ureg=("u_reg_mm", "median"), ud=("u_d_mm", "median")).sort_values("z")
    cx.plot(g.z, g.sd, "o-", color=BLUE, ms=5, lw=1.5, label="observed spread of the error (SD)")
    cx.plot(g.z, g.bias, "s-", color=ORANGE, ms=5, lw=1.5, label="observed bias (mean error)")
    cx.plot(g.z, g.ud, "^--", color=INK2, ms=5, lw=1.2, label="modelled uncertainty u (median)")
    for _, r in g.iloc[[0, -1]].iterrows():
        cx.annotate(r.name, (r.z, r.sd), textcoords="offset points", xytext=(4, 4), fontsize=7.5, color=INK)
    cx.set_xlabel("height of the element centroid (m)")
    cx.set_ylabel("error of the normal estimate (mm)")
    cx.set_title("No change, 200 pairs: error grows with height")
    cx.legend(loc="upper left", fontsize=7.5)
    dm = pd.read_csv(RES / "displacement_metrics.csv")
    ab = dm[(dm.method == "point_to_plane") & (dm["mask"] == "all") & (dm.noise_mm == 2.0) & (dm.shift_mm > 0)]
    ab = (-ab.bias_mm / ab.shift_mm * 100)
    note(fig, "Synthetic data, test split (600 pairs) and null split (200 pairs). Left: 5th to 95th percentile and median. "
              f"Middle: registration on all points absorbs {ab.min():.0f} to {ab.max():.0f} % of the targets' shift. Right: stable controls lie in the "
              "base, so a residual tilt is amplified with height; the modelled uncertainty captures about a third of the spread. "
              "Sources: results/registration_metrics.csv.gz, results/raw/.")
    fig.tight_layout()
    fig.savefig(FIG / "b_registration_displacement.png")
    plt.close(fig)


def fig_c(cfg):
    d = pd.read_csv(RES / "detection_metrics.csv")
    q = d[(d.method == "point_to_plane") & (d["mask"] == "stable") & (d.noise_mm == 2.0)]
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(10, 4.0))
    names = {"fixed_5mm": ("fixed 5 mm", INK2, "D"), "fixed_fpr": ("fixed, pilot 5 % FPR", ORANGE, "s"),
             "lod95": ("1.96 u (nominal LoD95)", YELLOW, "^"), "calibrated_uncertainty": ("k u, k from pilot nulls", BLUE, "o")}
    mags = [2, 5, 10, 20]
    for rule, (lab, col, mk) in names.items():
        r = q[q.rule == rule].iloc[0]
        y = [r[f"recall_{m}mm"] for m in mags]
        ax.plot(mags, y, marker=mk, color=col, ms=5, lw=1.5, label=f"{lab}: false positives {r.fpr * 100:.2g} % ({r.fp:.0f} of {r.n_null:.0f})")
    ax.set_xscale("log")
    ax.set_xticks(mags, [str(m) for m in mags])
    ax.minorticks_off()
    ax.set_xlim(1.7, 24)
    ax.legend(loc="lower right", fontsize=7.5)
    ax.set_ylim(-0.03, 1.05)
    ax.set_xlabel("true normal shift (mm)")
    ax.set_ylabel("share of changed targets detected")
    ax.set_title("c  Detection, point-to-plane on stable controls, 2 mm noise")

    b2 = pd.read_csv(RES / "b2_metrics.csv")
    rig = b2[(b2.scenario == "rigid") & (b2.shift_mm == 0)].sort_values("radius_mm")
    rec = b2[b2.scenario == "recess"].sort_values("radius_mm")
    bx.plot(rig.radius_mm, rig.lod95_median_mm, "o-", color=BLUE, ms=5, lw=1.5)
    bx.plot(rec.radius_mm, -rec.estimate_median_mm, "s-", color=ORANGE, ms=5, lw=1.5)
    bx.axhline(5, color=INK2, lw=1, ls="--")
    bx.text(100, 5.15, "true recess depth 5 mm", ha="right", fontsize=7.5, color=INK2)
    bx.text(11, rig.lod95_median_mm.iloc[0] + 0.25, "LoD95 per core (median)", fontsize=7.5, color=INK)
    bx.text(11, -rec.estimate_median_mm.iloc[0] + 0.25, "recess depth recovered (median)", fontsize=7.5, color=INK)
    bx.set_xscale("log")
    bx.set_xticks([10, 25, 50, 100], ["10", "25", "50", "100"])
    bx.minorticks_off()
    bx.set_ylim(0, 6.5)
    bx.set_xlabel("neighbourhood radius (mm)")
    bx.set_ylabel("mm")
    bx.set_title("B2  Scale of the neighbourhood")
    note(fig, "Synthetic data. Left: 600-pair test split; FPR is measured on elements that did not change. Thresholds were "
              "fixed on the 120-pair pilot split before the test split was run. Right: 40 pairs; a recess of 40 mm radius and 5 mm depth "
              "on one face per pair, read at its centre. Sources: results/detection_metrics.csv, results/b2_metrics.csv.")
    fig.tight_layout()
    fig.savefig(FIG / "c_detection_scale.png")
    plt.close(fig)


def fig_d(cfg):
    a = pd.read_csv(RES / "claim_acceptance_by_corruption.csv")
    m = pd.read_csv(RES / "claim_metrics.csv")
    a = a.sort_values(["C1", "corruption"], ascending=[True, False]).reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(7.4, 4.6))
    sty = {"C0": (INK2, "D", -0.2, "C0 source present"), "C1": (ORANGE, "s", 0.0, "C1 + element, epoch, unit, directness"),
           "C2": (BLUE, "o", 0.2, "C2 + observability, uncertainty, conflicts")}
    for v, (col, mk, off, lab) in sty.items():
        ax.scatter(a[v], a.index + off, marker=mk, color=col, s=36, label=lab, zorder=3)
    y = len(a) + 0.8
    for v, (col, mk, off, lab) in sty.items():
        r = m[(m.split == "test") & (m.validator == v)].iloc[0]
        ax.scatter(r.supported_acceptance, y + off, marker=mk, color=col, s=36, zorder=3)
    ax.set_yticks(list(a.index) + [y], [c.replace("_", " ") for c in a.corruption] + ["valid claims (accepted)"])
    ax.axhline(len(a) + 0.1, color=AXIS, lw=0.8)
    ax.set_xlim(-0.05, 1.05)
    ax.set_xticks([0, 0.5, 1], ["0 %", "50 %", "100 %"])
    ax.set_xlabel("share of claims accepted")
    ax.set_title("d  Claim validity: corrupted claims accepted by each validator")
    ax.legend(loc="center", fontsize=7.5, bbox_to_anchor=(0.5, 0.42))
    note(fig, "204 claims from the transcribed Magoksa records and the synthetic runs; every corrupted claim is paired with "
              "a valid one. The corruption types were written together with the rules, so C2's result shows that the rules do "
              "what they specify; it is not an estimate for claims written by others. Source: results/claim_*.csv.")
    fig.savefig(FIG / "d_claim_decisions.png")
    plt.close(fig)


def fig_e(cfg, element="MGP_B1__S__1"):
    cal = json.loads((RES / "calibration.json").read_text())["per_method_mask"]
    te, _, tt = load("test")
    te = decide(add_truth(te, tt), cal, cfg)
    pm = cfg["decision"]["primary"]
    s = te[(te.method == pm["method"]) & (te["mask"] == pm["mask"]) & (te.seed == 2000) & (te.noise_mm == 2.0) &
           (te.density == 1.0) & (te.element_id == element) & ((te.occlusion == 0) | (te.shift_mm == 5))]
    s = s.sort_values(["occlusion", "shift_mm"]).reset_index(drop=True)
    ext = json.loads((C.ROOT / "data/sample/magoksa_records_extract.json").read_text(encoding="utf-8"))
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(10.5, 4.0), gridspec_kw={"width_ratios": [1.5, 1]})
    for i, r in s.iterrows():
        k = r.thr_calibrated_uncertainty_mm / r.u_d_mm
        ax.plot([i, i], [r.estimated_normal_mm - k * r.u_d_mm, r.estimated_normal_mm + k * r.u_d_mm], color=BLUE, lw=2)
        ax.scatter(i, r.estimated_normal_mm, color=BLUE, s=36, zorder=3)
        ax.scatter(i + 0.18, r.true_normal_mm, facecolors="white", edgecolors=INK2, s=30, zorder=3)
        ax.plot([i - 0.25, i + 0.25], [r.thr_calibrated_uncertainty_mm] * 2, color=ORANGE, lw=1.5)
        dec = {"significant_change": "change", "not_detected": "not detected",
               "insufficient_observation": "insufficient"}[r.dec_calibrated_uncertainty]
        ax.text(i, -4.2, dec, ha="center", fontsize=7.5, color=INK)
    ax.set_xticks(range(len(s)), [f"{r.shift_mm:g} mm" + ("\n30 % occluded" if r.occlusion > 0 else "") for _, r in s.iterrows()],
                  fontsize=7.5)
    ax.set_ylim(-5, 24)
    ax.set_xlabel("synthetic epoch pair (true shift of the targets)")
    ax.set_ylabel("normal displacement (mm)")
    ax.set_title(f"e  {element}: estimates, intervals and decisions")
    h = [plt.Line2D([], [], marker="o", ls="-", color=BLUE, label="estimate with k u interval"),
         plt.Line2D([], [], color=ORANGE, lw=1.5, label="decision threshold k u"),
         plt.Line2D([], [], marker="o", ls="", mfc="white", mec=INK2, label="true value (simulation only)")]
    ax.legend(handles=h, loc="upper left", fontsize=7.5)

    bx.axis("off")
    d = next(x for x in ext["damage"] if f"{x['member']}__{x['face']}__{x['piece']}" == element)
    lev = next(x for x in ext["displacement_2016"] if x["level"] == "1F")
    lines = [("Same element, documentary records", True),
             (f"R2016 p.{d['page']}: damage mapped as area shares", False),
             (f"  black crust {d['black_crust']:g} %, biological {d['biological']:g} %,", False),
             (f"  exfoliation {d['exfoliation']:g} %, spalling {d['spalling']:g} %", False),
             ("R2016 p.191: offset of the first storey", False),
             (f"  {lev['ns_mm']} mm to the {lev['ns_dir']}, {lev['ew_mm']} mm to the {lev['ew_dir']}", False),
             ("  reference and measuring points not stated;", False),
             ("  not a change between two epochs", False),
             ("", False),
             ("Kept apart in the graph", True),
             ("sourceType documentary vs synthetic; the", False),
             ("estimates do not overwrite or test the", False),
             ("documentary values (CQ6 in cq_results.json)", False)]
    y = 0.98
    for t, bold in lines:
        bx.text(0.0, y, t, transform=bx.transAxes, fontsize=8, va="top", color=INK, fontweight="bold" if bold else "normal")
        y -= 0.075
    note(fig, "Synthetic runs of the exported subset (seed 2000, 2 mm noise, full density, point-to-plane on stable controls). "
              "Documentary values are transcribed from the 2016 survey report. Source: results/evidence.ttl.")
    fig.savefig(FIG / "e_feature_evidence.png")
    plt.close(fig)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="configs/benchmark.yaml")
    a = ap.parse_args(argv)
    cfg = C.load(a.config)
    FIG.mkdir(exist_ok=True)
    scene = Scene(C.ROOT / cfg["geometry"]["npz"], cfg["geometry"]["main_face_max_angle_deg"])
    fig_a(cfg, scene)
    fig_b(cfg)
    fig_c(cfg)
    fig_d(cfg)
    fig_e(cfg)
    print(sorted(p.name for p in FIG.glob("*.png")))


if __name__ == "__main__":
    main()
