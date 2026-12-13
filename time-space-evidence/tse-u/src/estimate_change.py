"""Element-level normal-direction change, estimated from local cylinders around epoch-0 core points.

For each evaluated element (a target or holdout face-piece) the epoch-0 points on its main face
are selected with the reference model's object labels. These labels act as a known semantic
mask: the benchmark does not test automatic stone segmentation. Core points are taken on a
regular grid (core_spacing_m). At each core the normal is the smallest principal axis of the
epoch-0 points within normal_radius_m, oriented towards the station. Points of each epoch inside
a cylinder of radius r and half-length h along that normal are projected on it; the core
estimate is the difference of the mean projections (epoch 1 minus epoch 0). This follows the
logic of M3C2 (Lague et al., 2013) but is a simplified local normal-projected distance, not an
implementation of M3C2 or py4dgeo.

Cores whose normal neighbourhood is not locally planar (smallest eigenvalue share above
max_curvature) are dropped, because cylinders at edges also collect points of the adjacent
surfaces and clip the shift. Cores whose normal deviates from the element's median core normal
by more than max_normal_deviation_deg are dropped as well, so that all retained cores measure
along one direction and the element's reference normal (their mean) is well defined.

Element estimate: the median of the valid core estimates. Its noise term is the standard error
of a median, 1.2533 * 1.4826 * MAD / sqrt(m), computed from the m valid cores (cores are at
least 2r apart, so their cylinders do not overlap at the default radius). The registration term
is propagated from the pose covariance at the element centroid. The two are combined in
quadrature; the registration term is spatially correlated across elements and is not reduced by
using more points.
"""
import numpy as np
from scipy.spatial import cKDTree

from .register import u_reg_normal


class ElementGeometry:
    """Epoch-0 quantities that do not depend on the registration (computed once per pair)."""

    def __init__(self, scene, P0, tri0, elements, station, cfg, radii):
        ec = cfg["estimation"]
        self.ec, self.radii = ec, sorted(radii)
        self.h = ec["cyl_half_length_m"]
        self.station = scene.stations[station]
        self.tree0 = cKDTree(P0)
        self.P0 = P0
        obj0 = scene.tri_obj[tri0]
        main0 = scene.tri_main[tri0]
        sp = ec["core_spacing_m"]
        self.items = []
        for k in elements:
            sel = np.nonzero((obj0 == k) & main0)[0]
            rec = {"k": int(k), "name": scene.obj_name[k], "n_main0": int(len(sel)), "cores": np.zeros((0, 3)),
                   "normals": np.zeros((0, 3))}
            if len(sel) >= ec["min_points_per_epoch"]:
                Pm = P0[sel]
                key = np.floor(Pm / sp).astype(np.int64)
                _, inv, cnt = np.unique(key, axis=0, return_inverse=True, return_counts=True)
                inv = inv.ravel()
                C = np.zeros((len(cnt), 3))
                np.add.at(C, inv, Pm)
                C /= cnt[:, None]
                dist = np.linalg.norm(Pm - C[inv], axis=1)
                order = np.lexsort((dist, inv))
                first = order[np.r_[0, np.cumsum(cnt)[:-1]]]
                cores = Pm[first]
                normals, keep = [], []
                for i, nb in enumerate(self.tree0.query_ball_point(cores, ec["normal_radius_m"])):
                    if len(nb) < 10:
                        continue
                    Q = P0[nb] - P0[nb].mean(0)
                    w, v = np.linalg.eigh(Q.T @ Q)
                    if w[0] / max(w.sum(), 1e-300) > ec["max_curvature"]:
                        continue                      # not locally planar (edge, corner or relief step)
                    n = v[:, 0]
                    if np.dot(n, self.station - cores[i]) < 0:
                        n = -n
                    normals.append(n)
                    keep.append(i)
                normals = np.array(normals).reshape(-1, 3)
                cores = cores[keep]
                if len(normals):
                    med = np.median(normals, 0)
                    med /= np.linalg.norm(med)
                    ok = normals @ med >= np.cos(np.radians(ec["max_normal_deviation_deg"]))
                    cores, normals = cores[ok], normals[ok]
                rec["cores"] = cores
                rec["normals"] = normals
            rec["stats0"] = self._cyl_stats(self.tree0, self.P0, rec["cores"], rec["normals"])
            self.items.append(rec)
        allc = [r["cores"] for r in self.items if len(r["cores"])]
        self.bbox = (np.min(np.vstack(allc), 0) - 0.2, np.max(np.vstack(allc), 0) + 0.2) if allc else None

    def _cyl_stats(self, tree, P, cores, normals):
        R = len(self.radii)
        out = {"n": np.zeros((len(cores), R), int), "mean": np.full((len(cores), R), np.nan),
               "var": np.full((len(cores), R), np.nan)}
        if len(cores) == 0:
            return out
        rmax = np.sqrt(self.radii[-1] ** 2 + self.h ** 2)
        for i, nb in enumerate(tree.query_ball_point(cores, rmax)):
            if not nb:
                continue
            v = P[nb] - cores[i]
            a = v @ normals[i]
            rad2 = np.einsum("ij,ij->i", v, v) - a * a
            inside_h = np.abs(a) <= self.h
            for j, r in enumerate(self.radii):
                m = inside_h & (rad2 <= r * r)
                c = int(m.sum())
                out["n"][i, j] = c
                if c:
                    out["mean"][i, j] = a[m].mean()
                    out["var"][i, j] = a[m].var(ddof=1) if c > 1 else 0.0
        return out

    def estimate(self, P1, pose_cov, centre, keep_cores=False):
        """Element rows (and optionally core rows) for a registered epoch 1."""
        lo, hi = self.bbox
        m = np.all((P1 >= lo) & (P1 <= hi), axis=1)
        P1s = P1[m]
        tree1 = cKDTree(P1s) if len(P1s) else None
        ec = self.ec
        jdef = self.radii.index(ec["cyl_radius_m"]) if ec["cyl_radius_m"] in self.radii else 0
        rows, cores_out = [], []
        for rec in self.items:
            row = {"element_id": rec["name"], "n_main0": rec["n_main0"], "n_cores": int(len(rec["cores"]))}
            if len(rec["cores"]) == 0 or tree1 is None:
                row.update(status="insufficient_observation", failure_reason="no_epoch0_cores")
                rows.append(row)
                continue
            s1 = self._cyl_stats(tree1, P1s, rec["cores"], rec["normals"])
            s0 = rec["stats0"]
            nbar = rec["normals"].mean(0)
            nbar /= np.linalg.norm(nbar)
            xbar = rec["cores"].mean(0)
            ureg = u_reg_normal(pose_cov, centre, xbar, nbar) if pose_cov is not None else np.nan
            mp = ec["min_points_per_epoch"]
            for j, r in enumerate(self.radii):
                valid = (s0["n"][:, j] >= mp) & (s1["n"][:, j] >= mp)
                d = s1["mean"][:, j] - s0["mean"][:, j]
                if keep_cores:
                    un = np.sqrt(s0["var"][:, j] / np.maximum(s0["n"][:, j], 1) + s1["var"][:, j] / np.maximum(s1["n"][:, j], 1))
                    for i in range(len(d)):
                        cores_out.append({"element_id": rec["name"], "radius_mm": r * 1000, "core": i,
                                          "x": rec["cores"][i, 0], "y": rec["cores"][i, 1], "z": rec["cores"][i, 2],
                                          "n0": int(s0["n"][i, j]), "n1": int(s1["n"][i, j]),
                                          "d_mm": d[i] * 1000 if valid[i] else np.nan,
                                          "u_noise_mm": un[i] * 1000 if valid[i] else np.nan,
                                          "u_reg_mm": u_reg_normal(pose_cov, centre, rec["cores"][i], rec["normals"][i]) * 1000})
                if j != jdef:
                    continue
                mv = int(valid.sum())
                row.update(nx=nbar[0], ny=nbar[1], nz=nbar[2], cx=xbar[0], cy=xbar[1], cz=xbar[2], n_valid=mv,
                           n0_pts=int(s0["n"][valid, j].sum()), n1_pts=int(s1["n"][valid, j].sum()))
                if mv < ec["min_valid_cores"]:
                    row.update(status="insufficient_observation", failure_reason="too_few_valid_cores")
                    continue
                dv = d[valid]
                med = float(np.median(dv))
                mad = float(np.median(np.abs(dv - med)))
                unoise = 1.2533 * 1.4826 * mad / np.sqrt(mv)
                ud = float(np.sqrt(unoise ** 2 + (ureg if np.isfinite(ureg) else 0.0) ** 2))
                row.update(status="ok", failure_reason="", estimated_normal_mm=med * 1000, u_noise_mm=unoise * 1000,
                           u_reg_mm=ureg * 1000, u_d_mm=ud * 1000)
            rows.append(row)
        return rows, cores_out
