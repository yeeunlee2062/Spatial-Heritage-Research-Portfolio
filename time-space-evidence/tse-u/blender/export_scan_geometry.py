"""Export the stone surfaces of the Magoksa detailed model with line-of-sight visibility.

Run headless with Blender 5.3 (the model is not modified):
  Blender -b <HBIM_3D_visualization>/blender/pagoda_detailed.blend --python-exit-code 1 \
      -P blender/export_scan_geometry.py -- <out.npz> <cell_m> <station_name>=x,y,z ...

For every mesh object the script writes its world-space triangles in metres together with the
object's survey record keys (member, face, piece). For each virtual scanner station, every
triangle that faces the station is divided into n*n barycentric sub-triangles (n chosen so that
the longest edge is cut into cells of at most <cell_m>), and a ray is cast from the station to
the centre of each sub-triangle against a BVH of the whole model. A sub-triangle is visible when
the first hit lies on the same surface point (within 2 mm) and the incidence angle is below 80
degrees. The benchmark samples points uniformly on triangles and keeps those that fall in
visible sub-triangles, so the two epochs of a pair are drawn independently while sharing the
same occlusion geometry. This is a geometric visibility model, not a simulation of a scanner's
beam divergence, intensity or range noise.
"""
import hashlib
import sys
import time

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:]
OUT, CELL = argv[0], float(argv[1])
STATIONS = {}
for a in argv[2:]:
    k, v = a.split("=")
    STATIONS[k] = np.array([float(x) for x in v.split(",")])
MAX_N, MAX_INC = 128, np.radians(80.0)
t0 = time.time()

blend_path = bpy.data.filepath
blend_sha = hashlib.sha256(open(blend_path, "rb").read()).hexdigest()
dg = bpy.context.evaluated_depsgraph_get()
names, member, face, piece, mclass = [], [], [], [], []
V, T, OBJ = [], [], []
voff = 0
for ob in sorted((o for o in bpy.context.scene.objects if o.type == "MESH"), key=lambda o: o.name):
    ev = ob.evaluated_get(dg)
    me = ev.to_mesh()
    me.calc_loop_triangles()
    mw = ob.matrix_world
    vs = np.array([tuple(mw @ v.co) for v in me.vertices], dtype=np.float64)
    tr = np.array([tuple(t.vertices) for t in me.loop_triangles], dtype=np.int64)
    k = len(names)
    names.append(ob.name)
    member.append(str(ob.get("member", "")))
    face.append(str(ob.get("face", "")))
    piece.append(int(ob.get("piece", 0)))
    mclass.append(str(ob.get("mclass", "")))
    V.append(vs)
    T.append(tr + voff)
    OBJ.append(np.full(len(tr), k, dtype=np.int32))
    voff += len(vs)
    ev.to_mesh_clear()
V = np.concatenate(V)
T = np.concatenate(T)
OBJ = np.concatenate(OBJ)
tri = V[T]                                   # (m, 3, 3)
cr = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
area = 0.5 * np.linalg.norm(cr, axis=1)
good = area > 1e-10
nrm = np.zeros_like(cr)
nrm[good] = cr[good] / (2 * area[good, None])
bvh = BVHTree.FromPolygons([Vector(v) for v in V], [tuple(t) for t in T], all_triangles=True)
edge = np.max(np.stack([np.linalg.norm(tri[:, 1] - tri[:, 0], axis=1), np.linalg.norm(tri[:, 2] - tri[:, 1], axis=1),
                        np.linalg.norm(tri[:, 0] - tri[:, 2], axis=1)], 1), 1)
n_sub = np.clip(np.ceil(edge / CELL), 1, MAX_N).astype(np.int32)


def cell_centres(n):
    """Barycentric (u, v) of the n*n sub-triangle centres, in the index order used by the sampler."""
    uv = []
    for i in range(n):
        for j in range(n - i):
            uv.append(((i + 1 / 3) / n, (j + 1 / 3) / n))          # upright cell (i, j)
            if i + j <= n - 2:
                uv.append(((i + 2 / 3) / n, (j + 2 / 3) / n))      # inverted cell (i, j)
    return np.array(uv)


CC = {}
result = {"V": V.astype(np.float64), "T": T.astype(np.int32), "tri_obj": OBJ, "tri_normal": nrm, "tri_area": area,
          "tri_nsub": n_sub, "obj_name": np.array(names), "obj_member": np.array(member), "obj_face": np.array(face),
          "obj_piece": np.array(piece), "obj_mclass": np.array(mclass), "cell_m": np.array(CELL),
          "blend_sha256": np.array(blend_sha), "blender_version": np.array(bpy.app.version_string),
          "station_names": np.array(list(STATIONS))}
for sname, s in STATIONS.items():
    vis_parts, offs = [], np.zeros(len(T) + 1, dtype=np.int64)
    n_rays = 0
    for t in range(len(T)):
        if not good[t]:
            offs[t + 1] = offs[t]
            continue
        c = tri[t].mean(0)
        to_s = s - c
        cosi = float(np.dot(nrm[t], to_s / np.linalg.norm(to_s)))
        if cosi <= np.cos(MAX_INC):
            offs[t + 1] = offs[t]
            continue
        n = int(n_sub[t])
        if n not in CC:
            CC[n] = cell_centres(n)
        uv = CC[n]
        P = tri[t, 0] + uv[:, :1] * (tri[t, 1] - tri[t, 0]) + uv[:, 1:] * (tri[t, 2] - tri[t, 0])
        vis = np.zeros(len(P), dtype=bool)
        sv = Vector(s)
        for i, p in enumerate(P):
            d = Vector(p) - sv
            L = d.length
            loc, _, idx, dist = bvh.ray_cast(sv, d / L, L + 0.01)
            n_rays += 1
            if loc is not None and (idx == t or abs(dist - L) < 0.002):
                inc = np.dot(nrm[t], -(p - s) / L)
                vis[i] = inc > np.cos(MAX_INC)
        vis_parts.append(vis)
        offs[t + 1] = offs[t] + len(vis)
    result[f"vis_{sname}"] = np.concatenate(vis_parts) if vis_parts else np.zeros(0, bool)
    result[f"visoff_{sname}"] = offs
    result[f"station_{sname}"] = s
    print(sname, "rays", n_rays, "visible", int(result[f"vis_{sname}"].sum()), f"{time.time() - t0:.1f}s", flush=True)
np.savez_compressed(OUT, **result)
print("objects", len(names), "triangles", len(T), "vertices", len(V), f"{time.time() - t0:.1f}s")
