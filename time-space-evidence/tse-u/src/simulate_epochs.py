"""Synthetic epoch pairs: independent samples, known deformation, noise, occlusion and pose error.

Order of operations for epoch 1: sample the visible surface, displace the target objects (rigid
offset of each target face-piece, or a local recess on its main face), remove a contiguous
azimuth band seen from the station (occlusion), add isotropic Gaussian noise, then apply the
rigid pose perturbation. Epoch 0 is sampled with its own generator and only receives noise. The
ground truth (offset vectors, recess centres, pose) is returned separately and is written to a
file that only the evaluation step reads.
"""
from dataclasses import dataclass, field

import numpy as np


def rotation_from_axis_angle(axis, angle):
    axis = np.asarray(axis, float)
    axis = axis / np.linalg.norm(axis)
    K = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    return np.eye(3) + np.sin(angle) * K + (1 - np.cos(angle)) * K @ K


def unit_sphere(rng):
    v = rng.normal(size=3)
    return v / np.linalg.norm(v)


@dataclass
class Condition:
    split: str
    station: str
    seed: int
    shift_mm: float = 0.0
    direction: str = "normal"
    scenario: str = "rigid"
    noise_mm: float = 2.0
    density: float = 1.0
    occlusion: float = 0.0
    perturb: bool = True
    case: str = ""
    extra: dict = field(default_factory=dict)

    @property
    def run_id(self):
        parts = [self.split, self.station, f"s{self.seed}", f"d{self.shift_mm:g}", self.direction[:3], self.scenario[:3],
                 f"n{self.noise_mm:g}", f"r{self.density:g}", f"o{self.occlusion:g}", "p" if self.perturb else "np"]
        if self.case:
            parts.append(self.case)
        return "_".join(parts)


@dataclass
class Pair:
    cond: Condition
    P0: np.ndarray
    tri0: np.ndarray
    P1: np.ndarray
    tri1: np.ndarray          # oracle labels of epoch 1, used only for the stable-control mask
    truth: dict


def shift_vectors(scene, role, cond):
    """Offset vector (m) for each object: targets move by shift_mm along normal, tangent or oblique."""
    S = np.zeros((scene.n_obj, 3))
    if cond.shift_mm == 0 or cond.scenario != "rigid":
        return S
    d = cond.shift_mm / 1000.0
    up = np.array([0.0, 0.0, 1.0])
    for k in np.nonzero(role == "target")[0]:
        n = scene.obj_face_dir[k]
        t = np.cross(up, n)
        if cond.direction == "normal":
            v = n
        elif cond.direction == "tangent":
            v = t
        elif cond.direction == "oblique":
            v = (n + t) / np.sqrt(2.0)
        else:
            raise ValueError(cond.direction)
        S[k] = d * v
    return S


def recess_centres(scene, role, station):
    """Deterministic recess centre per target: the visible main-face sub-cell closest to the
    area-weighted centroid of the visible main face (a point on the surface that the station sees)."""
    frac = scene.tri_visible_fraction(station)
    out = {}
    for k in np.nonzero(role == "target")[0]:
        m = (scene.tri_obj == k) & scene.tri_main & (frac > 0)
        tris = np.nonzero(m)[0]
        w = scene.tri_area[tris] * frac[tris]
        cen = (scene.tri[tris].mean(1) * w[:, None]).sum(0) / w.sum()
        best, bestd = None, np.inf
        for t in tris:
            n = scene.tri_nsub[t]
            ii, jj = np.meshgrid(np.arange(n), np.arange(n), indexing="ij")
            sel = ii + jj <= n - 1
            u = (ii[sel] + 1 / 3) / n
            v = (jj[sel] + 1 / 3) / n
            ok, _ = scene.cell_visible(station, np.full(len(u), t), u, v)
            if not ok.any():
                continue
            tri = scene.tri[t]
            P = tri[0] + u[ok, None] * (tri[1] - tri[0]) + v[ok, None] * (tri[2] - tri[0])
            dd = np.linalg.norm(P - cen, axis=1)
            i = int(np.argmin(dd))
            if dd[i] < bestd:
                best, bestd = P[i], dd[i]
        out[int(k)] = best
    return out


def make_pair(scene, cond, cfg, role, recess=None):
    ss = np.random.SeedSequence([abs(hash_str(cond.split)) % (2 ** 31), cond.seed, abs(hash_str(cond.run_id)) % (2 ** 31)])
    g_t0, g_t1, g_n0, g_n1, g_occ, g_pose = [np.random.default_rng(s) for s in ss.spawn(6)]
    dens = cfg["sampling"]["density_full_per_m2"] * cond.density
    st = cond.station
    P0, tri0 = scene.sample(st, dens, g_t0)
    P1, tri1 = scene.sample(st, dens, g_t1)
    obj1 = scene.tri_obj[tri1]
    S = shift_vectors(scene, role, cond)
    P1 = P1 + S[obj1]
    rec = {}
    if cond.scenario == "recess":
        R = cfg["splits"]["b2"]["recess_radius_m"]
        depth = cfg["splits"]["b2"]["recess_depth_mm"] / 1000.0
        for k, c in recess.items():
            m = (obj1 == k) & scene.tri_main[tri1] & (np.linalg.norm(P1 - c, axis=1) <= R)
            P1[m] -= depth * scene.obj_face_dir[k]
            rec[k] = {"centre": c.tolist(), "radius_m": R, "depth_mm": depth * 1000, "normal": scene.obj_face_dir[k].tolist()}
    occl_info = None
    if cond.occlusion > 0:
        s = scene.stations[st]
        az = np.arctan2(P1[:, 1] - s[1], P1[:, 0] - s[0])
        order = np.argsort(az)
        q = np.empty(len(P1))
        q[order] = (np.arange(len(P1)) + 0.5) / len(P1)
        start = g_occ.uniform(0.0, 1.0 - cond.occlusion)
        keep = (q < start) | (q >= start + cond.occlusion)
        occl_info = {"start_quantile": float(start), "removed": int((~keep).sum()), "before": int(len(P1))}
        P1, tri1 = P1[keep], tri1[keep]
    sig = cond.noise_mm / 1000.0
    if sig > 0:
        P0 = P0 + g_n0.normal(scale=sig, size=P0.shape)
        P1 = P1 + g_n1.normal(scale=sig, size=P1.shape)
    Rp, tp = np.eye(3), np.zeros(3)
    if cond.perturb:
        pc = cfg["perturbation"]
        Rp = rotation_from_axis_angle(unit_sphere(g_pose), np.radians(pc["rotation_deg"]))
        tp = unit_sphere(g_pose) * pc["translation_mm"] / 1000.0
        P1 = P1 @ Rp.T + tp
    truth = {"run_id": cond.run_id, "shift_vectors": {scene.obj_name[k]: S[k].tolist() for k in np.nonzero(np.any(S != 0, 1))[0]},
             "recess": {scene.obj_name[k]: v for k, v in rec.items()}, "R_pert": Rp.tolist(), "t_pert": tp.tolist(),
             "occlusion": occl_info, "n0": int(len(P0)), "n1": int(len(P1))}
    return Pair(cond, P0, tri0, P1, tri1, truth)


def hash_str(s):
    """Stable 31-bit hash of a string (Python's hash() is salted per process)."""
    h = 2166136261
    for ch in s.encode():
        h = ((h ^ ch) * 16777619) & 0xFFFFFFFF
    return h & 0x7FFFFFFF
