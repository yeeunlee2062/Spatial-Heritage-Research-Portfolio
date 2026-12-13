import numpy as np

from src.observability import shape, translation_from_normals
from src.register import icp


def test_single_plane_has_three_unobservable_dofs(cfg):
    rng = np.random.default_rng(1)
    tgt, tn = shape("single_plane", rng)
    _, _, info = icp(tgt + [0.0, 0.0, 0.002], tgt, tn, "point_to_plane", cfg, solver="lstsq")
    w = np.array(info["eig"]) / max(info["eig"])
    assert (w > 1e-3).sum() == 3


def test_tangent_shift_of_a_plane_has_zero_normal_component():
    N = np.array([[0.0, -1.0, 0.0]])                 # one south-facing face
    v = np.array([0.005, 0.0, 0.0])                   # 5 mm east, tangent to the face
    d = N @ v
    assert np.allclose(d, 0.0)                        # the normal estimate reads zero ...
    vh, rank, _ = translation_from_normals(N, d)
    assert rank == 1 and np.linalg.norm(vh - v) > 0.004   # ... although the element moved


def test_three_independent_faces_recover_a_translation():
    N = np.array([[0.0, -1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 1.0]])
    v = np.array([0.002, -0.003, 0.004])
    vh, rank, _ = translation_from_normals(N, N @ v)
    assert rank == 3 and np.allclose(vh, v)
