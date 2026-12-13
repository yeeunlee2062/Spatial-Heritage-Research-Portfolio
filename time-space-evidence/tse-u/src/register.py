"""Rigid registration of epoch 1 onto epoch 0 (ICP), with a block-bootstrap pose covariance.

Both variants share the same preprocessing (voxel centroids), correspondence search (nearest
neighbour in epoch 0 within max_corr_m), iteration limit and stopping rule:
  point_to_point  closed-form Kabsch update on matched points;
  point_to_plane  linearised least squares on the epoch-0 normals.
The transform maps epoch-1 coordinates into the epoch-0 frame: x0 = R x1 + t.

Pose uncertainty: at convergence the per-correspondence normal equations are summed per spatial
block (cubes of bootstrap_block_m), blocks are resampled with replacement and the one-step
Gauss-Newton update is re-solved for each draw. The covariance of these updates, expressed for
a small rotation vector about the registration centre and a translation, is propagated to a
location x with normal n through J = [(x - c) x n, n]. This is a simplified, spatially blocked
estimate of the registration component, not M3C2-EP's full error propagation.
"""
import numpy as np
from scipy.spatial import cKDTree


def voxel_down(P, labels, voxel):
    key = np.floor(P / voxel).astype(np.int64)
    _, inv, cnt = np.unique(key, axis=0, return_inverse=True, return_counts=True)
    inv = inv.ravel()
    C = np.zeros((len(cnt), 3))
    np.add.at(C, inv, P)
    C /= cnt[:, None]
    first = np.full(len(cnt), -1, dtype=np.int64)
    order = np.argsort(inv, kind="stable")
    starts = np.r_[0, np.cumsum(cnt)[:-1]]
    first = order[starts]
    return C, labels[first]


def pca_normals(P, k, viewpoint, tree=None):
    tree = tree or cKDTree(P)
    k = min(k, len(P))
    _, idx = tree.query(P, k=k)
    nb = P[idx]
    nb = nb - nb.mean(1, keepdims=True)
    cov = np.einsum("nki,nkj->nij", nb, nb)
    w, v = np.linalg.eigh(cov)
    n = v[:, :, 0]
    flip = np.einsum("ij,ij->i", n, viewpoint - P) < 0
    n[flip] *= -1
    return n


def rodrigues(w):
    a = np.linalg.norm(w)
    if a < 1e-15:
        return np.eye(3)
    k = w / a
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K


def rot_angle(R):
    return float(np.arccos(np.clip((np.trace(R) - 1) / 2, -1.0, 1.0)))


def kabsch(A, B):
    """R, t minimising |R A + t - B|."""
    ca, cb = A.mean(0), B.mean(0)
    H = (A - ca).T @ (B - cb)
    U, _, Vt = np.linalg.svd(H)
    D = np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U.T))])
    R = Vt.T @ D @ U.T
    return R, cb - R @ ca


def _system(method, Pc, q, nq, c):
    """Rows of the linearised problem for parameters xi = (omega, t) about centre c."""
    if method == "point_to_plane":
        A = np.hstack([np.cross(Pc - c, nq), nq])
        r = np.einsum("ij,ij->i", Pc - q, nq)
        return A[:, :, None], r[:, None]               # (n, 6, 1), (n, 1)
    # point to point: residual e = p - q, d e / d xi = [-[p]x, I]
    p = Pc - c
    n = len(p)
    J = np.zeros((n, 3, 6))
    J[:, 0, 1], J[:, 0, 2] = p[:, 2], -p[:, 1]
    J[:, 1, 0], J[:, 1, 2] = -p[:, 2], p[:, 0]
    J[:, 2, 0], J[:, 2, 1] = p[:, 1], -p[:, 0]
    J[:, :, 3:] = np.eye(3)
    return J.transpose(0, 2, 1), (Pc - q)               # (n, 6, 3), (n, 3)


def icp(src, tgt, tgt_normals, method, cfg, tgt_tree=None, block_m=None, draws=0, rng=None, solver="solve"):
    """solver='lstsq' gives the minimum-norm update for rank-deficient geometry (analytic controls only)."""
    rc = cfg["registration"]
    tree = tgt_tree or cKDTree(tgt)
    c = tgt.mean(0)
    R, t = np.eye(3), np.zeros(3)
    info = {"converged": False, "iterations": 0}
    for it in range(rc["max_iter"]):
        Pc = src @ R.T + t
        d, j = tree.query(Pc, distance_upper_bound=rc["max_corr_m"])
        ok = np.isfinite(d)
        if ok.sum() < rc["min_correspondences"]:
            info.update(status="too_few_correspondences", n_corr=int(ok.sum()))
            return R, t, info
        P, q, nq = Pc[ok], tgt[j[ok]], tgt_normals[j[ok]]
        if method == "point_to_point":
            Ri, ti = kabsch(P, q)
            R, t = Ri @ R, Ri @ t + ti
            dw, dt = rot_angle(Ri), np.linalg.norm(Ri @ c + ti - c)
        else:
            A = np.hstack([np.cross(P - c, nq), nq])
            r = np.einsum("ij,ij->i", P - q, nq)
            if solver == "lstsq":
                xi = -np.linalg.lstsq(A.T @ A, A.T @ r, rcond=1e-10)[0]
            else:
                xi = -np.linalg.solve(A.T @ A, A.T @ r)
            Ri = rodrigues(xi[:3])
            R, t = Ri @ R, Ri @ (t - c) + c + xi[3:]
            dw, dt = np.linalg.norm(xi[:3]), np.linalg.norm(xi[3:])
        info["iterations"] = it + 1
        if dw < rc["tol_rot_rad"] and dt < rc["tol_trans_m"]:
            info["converged"] = True
            break
    Pc = src @ R.T + t
    d, j = tree.query(Pc, distance_upper_bound=rc["max_corr_m"])
    ok = np.isfinite(d)
    P, q, nq = Pc[ok], tgt[j[ok]], tgt_normals[j[ok]]
    res_n = np.einsum("ij,ij->i", P - q, nq)
    info.update(status="ok" if info["converged"] else "not_converged", n_corr=int(ok.sum()), n_src=int(len(src)),
                fitness=float(ok.mean()), rmse_plane_mm=float(np.sqrt(np.mean(res_n ** 2)) * 1000),
                rmse_point_mm=float(np.sqrt(np.mean(d[ok] ** 2)) * 1000), centre=c)
    # geometric conditioning of the point-to-plane problem, rotation scaled by the RMS radius
    L = float(np.sqrt(np.mean(np.sum((q - c) ** 2, 1))))
    A = np.hstack([np.cross(P - c, nq) / L, nq])
    H = A.T @ A
    w, v = np.linalg.eigh(H)
    info["condition"] = float(w[-1] / max(w[0], 1e-300))
    info["weak_dof"] = v[:, 0].round(3).tolist()
    info["eig"] = w.tolist()
    # block bootstrap of the converged linearised problem
    if draws:
        Jt, r = _system(method, P, q, nq, c)
        blk = np.floor(q / block_m).astype(np.int64)
        _, b = np.unique(blk, axis=0, return_inverse=True)
        b = b.ravel()
        nb = b.max() + 1
        Hb = np.zeros((nb, 6, 6))
        gb = np.zeros((nb, 6))
        np.add.at(Hb, b, np.einsum("nik,njk->nij", Jt, Jt))
        np.add.at(gb, b, np.einsum("nik,nk->ni", Jt, r))
        rng = rng or np.random.default_rng(0)
        X = np.zeros((draws, 6))
        for s in range(draws):
            pick = np.bincount(rng.integers(0, nb, nb), minlength=nb).astype(float)
            Hs = np.einsum("b,bij->ij", pick, Hb)
            gs = pick @ gb
            X[s] = -np.linalg.lstsq(Hs, gs, rcond=None)[0]
        info["pose_cov"] = np.cov(X.T)
        info["n_blocks"] = int(nb)
    return R, t, info


def u_reg_normal(pose_cov, centre, x, n):
    """Standard uncertainty (m) of the registration component along n at location x."""
    J = np.concatenate([np.cross(x - centre, n), n])
    return float(np.sqrt(max(J @ pose_cov @ J, 0.0)))
