import numpy as np

from src.estimate_change import ElementGeometry
from src.register import icp


def test_element_without_points_is_insufficient(cfg, scene):
    P0, t0 = scene.sample("SE", 2000, np.random.default_rng(1))
    k = scene.name_to_idx["MGP_B1__N__1"]                 # not visible from the south-east
    k2 = scene.name_to_idx["MGP_B1__S__1"]
    geo = ElementGeometry(scene, P0, t0, [k, k2], "SE", cfg, [0.025])
    rows, _ = geo.estimate(P0.copy(), np.zeros((6, 6)), np.zeros(3))
    by = {r["element_id"]: r for r in rows}
    assert by["MGP_B1__N__1"]["status"] == "insufficient_observation"
    assert by["MGP_B1__S__1"]["status"] == "ok"
    assert abs(by["MGP_B1__S__1"]["estimated_normal_mm"]) < 0.5   # same points in both epochs


def test_registration_reports_too_few_correspondences(cfg):
    rng = np.random.default_rng(2)
    P = rng.uniform(0, 1, (300, 3))
    n = np.tile([0.0, 0.0, 1.0], (300, 1))
    _, _, info = icp(P + 0.2, P, n, "point_to_plane", cfg)
    assert info["status"] == "too_few_correspondences"
