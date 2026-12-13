import numpy as np

from src.observability import shape
from src.register import icp, rot_angle
from src.simulate_epochs import rotation_from_axis_angle


def test_point_to_plane_recovers_known_transform_on_corner(cfg):
    rng = np.random.default_rng(5)
    tgt, tn = shape("corner", rng)
    src, _ = shape("corner", rng)
    Rp = rotation_from_axis_angle([0.3, -0.5, 0.8], np.radians(0.2))
    tp = np.array([0.006, -0.004, 0.007])
    R, t, info = icp(src @ Rp.T + tp, tgt, tn, "point_to_plane", cfg)
    E, te = R @ Rp, R @ tp + t
    assert info["converged"]
    assert np.degrees(rot_angle(E)) < 0.02
    assert np.linalg.norm(te) * 1000 < 0.5


def test_identity_stays_identity(cfg):
    rng = np.random.default_rng(6)
    tgt, tn = shape("corner", rng)
    R, t, info = icp(tgt.copy(), tgt, tn, "point_to_plane", cfg)
    assert np.allclose(R, np.eye(3), atol=1e-9) and np.linalg.norm(t) < 1e-9
