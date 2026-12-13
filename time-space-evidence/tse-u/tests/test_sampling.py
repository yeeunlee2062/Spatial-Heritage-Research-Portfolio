import numpy as np


def centres(n):
    uv = []
    for i in range(n):
        for j in range(n - i):
            uv.append(((i + 1 / 3) / n, (j + 1 / 3) / n))
            if i + j <= n - 2:
                uv.append(((i + 2 / 3) / n, (j + 2 / 3) / n))
    return np.array(uv)


def test_cell_index_follows_export_order(scene):
    st = "SE"
    off = scene.visoff[st]
    t = int(np.nonzero((scene.tri_nsub == 7) & (off[1:] > off[:-1]))[0][0])
    uv = centres(7)
    assert len(uv) == 49
    _, idx = scene.cell_visible(st, np.full(len(uv), t), uv[:, 0], uv[:, 1])
    assert np.array_equal(idx - scene.visoff[st][t], np.arange(49))


def test_epochs_are_independent_and_match_density(scene):
    a, ta = scene.sample("SE", 2000, np.random.default_rng(1))
    b, tb = scene.sample("SE", 2000, np.random.default_rng(2))
    area = scene.visible_area("SE").sum()
    for P in (a, b):
        assert abs(len(P) / (2000 * area) - 1) < 0.05
    common = set(map(tuple, np.round(a, 9))) & set(map(tuple, np.round(b, 9)))
    assert not common


def test_points_only_on_visible_cells(scene):
    P, t = scene.sample("S", 500, np.random.default_rng(3))
    # no point on a face that the south station cannot see (east-facing main faces)
    east = np.array([scene.obj_face[k] == "E" for k in scene.tri_obj[t]]) & scene.tri_main[t]
    assert east.sum() == 0
