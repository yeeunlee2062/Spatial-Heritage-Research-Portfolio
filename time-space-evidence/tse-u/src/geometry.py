"""Scene geometry exported from the Magoksa detailed model, and visibility-aware surface sampling.

The exported file holds every mesh triangle of the model in world coordinates (metres), the
survey record keys of the object each triangle belongs to, and for each virtual station a
visibility bit for every barycentric sub-triangle of every triangle that faces that station
(see blender/export_scan_geometry.py). Sampling draws a Poisson number of points uniformly on
the candidate triangles and keeps the points whose sub-triangle is visible, which is a Poisson
process restricted to the visible surface. Two calls with different generators therefore give
independent samples of the same visible surface.
"""
import numpy as np

FACE_DIR = {"E": (1.0, 0.0, 0.0), "N": (0.0, 1.0, 0.0), "W": (-1.0, 0.0, 0.0), "S": (0.0, -1.0, 0.0)}


class Scene:
    def __init__(self, npz_path, main_face_max_angle_deg=15.0):
        d = np.load(npz_path, allow_pickle=False)
        self.V = d["V"]
        self.T = d["T"]
        self.tri = self.V[self.T]
        self.tri_obj = d["tri_obj"].astype(np.int64)
        self.tri_normal = d["tri_normal"]
        self.tri_area = d["tri_area"]
        self.tri_nsub = d["tri_nsub"].astype(np.int64)
        self.obj_name = [str(x) for x in d["obj_name"]]
        self.obj_member = [str(x) for x in d["obj_member"]]
        self.obj_face = [str(x) for x in d["obj_face"]]
        self.obj_piece = [int(x) for x in d["obj_piece"]]
        self.obj_mclass = [str(x) for x in d["obj_mclass"]]
        self.obj_short = [m.split("_", 1)[1] if m.startswith("MGP_") else "" for m in self.obj_member]
        self.n_obj = len(self.obj_name)
        self.stations = {str(s): d[f"station_{s}"] for s in d["station_names"]}
        self.vis = {s: d[f"vis_{s}"] for s in self.stations}
        self.visoff = {s: d[f"visoff_{s}"].astype(np.int64) for s in self.stations}
        self.meta = {"blend_sha256": str(d["blend_sha256"]), "blender_version": str(d["blender_version"]),
                     "cell_m": float(d["cell_m"])}
        fd = np.array([FACE_DIR.get(f, (0.0, 0.0, 0.0)) for f in self.obj_face])
        self.obj_face_dir = fd
        cosang = np.einsum("ij,ij->i", self.tri_normal, fd[self.tri_obj])
        self.tri_main = cosang > np.cos(np.radians(main_face_max_angle_deg))
        self.name_to_idx = {n: i for i, n in enumerate(self.obj_name)}

    # ---- visibility ---------------------------------------------------------------------------
    def tri_visible_fraction(self, station):
        vis, off = self.vis[station], self.visoff[station]
        cnt = off[1:] - off[:-1]
        frac = np.zeros(len(self.T))
        has = cnt > 0
        if has.any():
            frac[has] = np.add.reduceat(vis.astype(np.int64), off[:-1][has]) / cnt[has]
        return frac

    def visible_area(self, station, main_face_only=False):
        a = self.tri_area * self.tri_visible_fraction(station)
        if main_face_only:
            a = a * self.tri_main
        return np.bincount(self.tri_obj, weights=a, minlength=self.n_obj)

    # ---- sampling -----------------------------------------------------------------------------
    def sample(self, station, density_per_m2, rng):
        """Independent visibility-aware sample. Returns points (n, 3) and triangle indices (n,)."""
        vis, off = self.vis[station], self.visoff[station]
        cand = np.nonzero(off[1:] > off[:-1])[0]
        A = self.tri_area[cand]
        total = A.sum()
        n = rng.poisson(density_per_m2 * total)
        cdf = np.cumsum(A) / total
        t = cand[np.minimum(np.searchsorted(cdf, rng.random(n), side="right"), len(cand) - 1)]
        r1, r2 = rng.random(n), rng.random(n)
        flip = r1 + r2 > 1.0
        r1[flip], r2[flip] = 1.0 - r1[flip], 1.0 - r2[flip]
        keep, _ = self.cell_visible(station, t, r1, r2)
        t, r1, r2 = t[keep], r1[keep], r2[keep]
        tri = self.tri[t]
        P = tri[:, 0] + r1[:, None] * (tri[:, 1] - tri[:, 0]) + r2[:, None] * (tri[:, 2] - tri[:, 0])
        return P, t

    def cell_visible(self, station, t, u, v):
        """Visibility bit of the sub-triangle that contains barycentric (u, v) of triangle t."""
        vis, off = self.vis[station], self.visoff[station]
        n = self.tri_nsub[t]
        un, vn = u * n, v * n
        i = np.minimum(np.floor(un).astype(np.int64), n - 1)
        j = np.minimum(np.floor(vn).astype(np.int64), n - 1 - i)
        j = np.maximum(j, 0)
        inv = ((un - i) + (vn - j) >= 1.0) & (i + j <= n - 2)
        idx = off[t] + 2 * n * i - i * i + 2 * j + inv.astype(np.int64)
        ok = off[t + 1] > off[t]
        out = np.zeros(len(t), dtype=bool)
        out[ok] = vis[idx[ok]]
        return out, idx

    # ---- roles --------------------------------------------------------------------------------
    def roles(self, station, selection):
        """Fixed selection rule: role per object for one station (target, holdout, stable, context)."""
        main_area = self.visible_area(station, main_face_only=True)
        any_area = self.visible_area(station)
        role = np.array(["none"] * self.n_obj, dtype=object)
        thr = selection["min_main_face_visible_m2"]
        for k in range(self.n_obj):
            s = self.obj_short[k]
            if any_area[k] <= 0:
                continue
            if s in selection["targets"] and main_area[k] >= thr:
                role[k] = "target"
            elif s in selection["holdout"] and main_area[k] >= thr:
                role[k] = "holdout"
            elif s in selection["stable"]:
                role[k] = "stable"
            else:
                role[k] = "context"
        return role, main_area
