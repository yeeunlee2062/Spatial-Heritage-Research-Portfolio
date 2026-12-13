"""Experiment B0: analytic controls for what a geometry lets us observe.

  python -m src.observability --config configs/benchmark.yaml   ->  results/observability.csv

Part 1, registration: sampled analytic surfaces (one plane, two orthogonal planes, a three-plane
corner and a rough sinusoidal patch) receive a known rigid transform; point-to-plane ICP is run
and the eigenvalues of the 6x6 normal matrix (rotation scaled by the RMS radius) give the rank
and the weakest direction. A direction whose eigenvalue share is below RANK_TOL is unobservable.

Part 2, element translation from normal displacements: an element whose visible faces have
unit normals N (k x 3) observes d = N v for a translation v. The translation is recoverable only
when N has rank 3; otherwise only the projection on the row space is. A tangent shift of a
single plane gives a normal displacement of zero, which must not be read as "no change".
These are oracle tests: the faces of one rigid block are known to belong together. The pagoda
face-pieces are not linked this way, because the records do not establish which face-pieces
belong to one physical stone.
"""
import argparse

import numpy as np
import pandas as pd

from . import config as C
from .register import icp, rot_angle
from .simulate_epochs import rotation_from_axis_angle

RANK_TOL = 1e-3          # eigenvalue share of the largest eigenvalue, fixed before the runs


def plane(rng, n, origin, u, v, size=1.0):
    a, b = rng.uniform(-size / 2, size / 2, (2, n))
    return origin + a[:, None] * u + b[:, None] * v


def shape(name, rng, n=6000, sigma=0.0):
    ex, ey, ez = np.eye(3)
    if name == "single_plane":
        P = plane(rng, n, np.zeros(3), ex, ey)
        N = np.tile(ez, (len(P), 1))
    elif name == "two_planes":
        P1 = plane(rng, n // 2, np.zeros(3), ex, ey)
        P2 = plane(rng, n // 2, np.array([0, 0.5, 0.5]), ex, ez)
        P, N = np.vstack([P1, P2]), np.vstack([np.tile(ez, (len(P1), 1)), np.tile(-ey, (len(P2), 1))])
    elif name == "corner":
        P1 = plane(rng, n // 3, np.zeros(3), ex, ey)
        P2 = plane(rng, n // 3, np.array([0, 0.5, 0.5]), ex, ez)
        P3 = plane(rng, n // 3, np.array([0.5, 0, 0.5]), ey, ez)
        P = np.vstack([P1, P2, P3])
        N = np.vstack([np.tile(ez, (len(P1), 1)), np.tile(-ey, (len(P2), 1)), np.tile(-ex, (len(P3), 1))])
    elif name == "rough_patch":
        a, b = rng.uniform(-0.5, 0.5, (2, n))
        A, k = 0.01, 2 * np.pi / 0.25
        z = A * np.sin(k * a) * np.cos(k * b)
        P = np.c_[a, b, z]
        gx, gy = A * k * np.cos(k * a) * np.cos(k * b), -A * k * np.sin(k * a) * np.sin(k * b)
        N = np.c_[-gx, -gy, np.ones(n)]
        N /= np.linalg.norm(N, axis=1, keepdims=True)
    else:
        raise ValueError(name)
    if sigma:
        P = P + rng.normal(scale=sigma, size=P.shape)
    return P, N


def registration_controls(cfg, seeds=range(10)):
    rows = []
    for name in ["single_plane", "two_planes", "corner", "rough_patch"]:
        for seed in seeds:
            rng = np.random.default_rng([7, seed, len(name)])
            tgt, tn = shape(name, rng)
            src, _ = shape(name, rng)                    # independent sample of the same surface
            Rp = rotation_from_axis_angle(rng.normal(size=3), np.radians(0.2))
            tp = rng.normal(size=3)
            tp = tp / np.linalg.norm(tp) * 0.01
            src = src @ Rp.T + tp
            R, t, info = icp(src, tgt, tn, "point_to_plane", cfg, solver="lstsq")
            w = np.array(info["eig"])
            share = w / w.max()
            rank = int((share > RANK_TOL).sum())
            E, te = R @ Rp, R @ tp + t
            probe = np.array([0.3, 0.3, 0.3])
            weak = np.array(info["weak_dof"])
            rows.append({"part": "registration", "geometry": name, "seed": seed, "rank": rank,
                         "condition": info["condition"], "weak_rotation": np.round(weak[:3], 2).tolist(),
                         "weak_translation": np.round(weak[3:], 2).tolist(), "rot_err_deg": np.degrees(rot_angle(E)),
                         "err_probe_mm": float(np.linalg.norm(E @ probe + te - probe) * 1000),
                         "converged": info["converged"]})
    return rows


def translation_from_normals(N, d):
    """Least-squares translation from per-face normal displacements with rank diagnostics."""
    U, s, Vt = np.linalg.svd(N, full_matrices=True)
    rank = int((s / s.max() > 0.1).sum()) if len(s) else 0
    v = np.linalg.lstsq(N, d, rcond=None)[0]
    return v, rank, s


def block_controls(seeds=range(200), sigma_face_mm=0.5):
    ex, ey, ez = np.eye(3)
    views = {"one_face": np.array([-ey]), "two_faces": np.array([-ey, ex]), "three_faces": np.array([-ey, ex, ez])}
    truths = {"normal": -ey * 5.0, "tangent": ex * 5.0, "oblique": (-ey + ex) / np.sqrt(2) * 5.0,
              "vertical": ez * 5.0}
    rows = []
    for vname, N in views.items():
        for tname, v in truths.items():
            errs, recov = [], []
            for seed in seeds:
                rng = np.random.default_rng([11, seed])
                d = N @ v + rng.normal(scale=sigma_face_mm, size=len(N))
                vh, rank, s = translation_from_normals(N, d)
                # only the component in the row space of N is identifiable
                P = N.T @ np.linalg.pinv(N.T)
                recov.append(np.linalg.norm(P @ v))
                errs.append(np.linalg.norm(vh - v))
            rows.append({"part": "block_translation", "geometry": vname, "truth": tname, "rank": rank,
                         "singular_values": np.round(s, 3).tolist(), "true_norm_mm": float(np.linalg.norm(v)),
                         "observable_norm_mm": float(np.mean(recov)), "vector_error_mm_median": float(np.median(errs)),
                         "normal_displacements_mm": np.round(N @ v, 3).tolist()})
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="configs/benchmark.yaml")
    a = ap.parse_args(argv)
    cfg = C.load(a.config)
    reg = pd.DataFrame(registration_controls(cfg))
    blk = pd.DataFrame(block_controls())
    summ = reg.groupby("geometry").agg(rank=("rank", "median"), condition_median=("condition", "median"),
                                       rot_err_deg_median=("rot_err_deg", "median"),
                                       err_probe_mm_median=("err_probe_mm", "median"),
                                       weak_translation=("weak_translation", "first"),
                                       weak_rotation=("weak_rotation", "first")).reset_index()
    summ["part"] = "registration"
    out = pd.concat([summ, blk], ignore_index=True)
    out.to_csv(C.ROOT / "results" / "observability.csv", index=False, float_format="%.4g")
    print(out.to_string())


if __name__ == "__main__":
    main()
