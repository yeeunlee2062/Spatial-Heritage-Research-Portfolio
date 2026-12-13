"""Build the schematic Gunsuri main hall from golden_hall.json and export model/golden_hall.glb.

Run headless:  blender -b -P build_model.py
Optional:      blender -b -P build_model.py -- --preview /path/preview.png

Every object carries element_id, etype and variant as custom properties; the glTF exporter
writes them to node extras, which the viewer reads. Axes: x east, y north, z up (glTF: y up).
"""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix

HERE = Path(__file__).resolve().parent
D = json.loads((HERE / "golden_hall.json").read_text(encoding="utf-8"))
P, H = D["plan"], D["heights_m"]
TYPE_RGB = {"US": (0.145, 0.49, 0.878), "USV/s": (0.957, 0.447, 0.188),
            "USV/n": (0.0, 0.722, 0.58), "placeholder": (0.76, 0.76, 0.76), "record": (0.85, 0.2, 0.2)}


def lines(bays_mm):
    """Column-line coordinates in metres, centred on 0."""
    pos = [0.0]
    for b in bays_mm:
        pos.append(pos[-1] + b / 1000.0)
    half = pos[-1] / 2
    return [p - half for p in pos]


def perimeter(xs, ys):
    pts = [(x, ys[0]) for x in xs] + [(x, ys[-1]) for x in xs]
    pts += [(xs[0], y) for y in ys[1:-1]] + [(xs[-1], y) for y in ys[1:-1]]
    return pts


def add_box(bm, cx, cy, z0, sx, sy, sz):
    m = Matrix.Translation((cx, cy, z0 + sz / 2)) @ Matrix.Diagonal((sx, sy, sz, 1))
    bmesh.ops.create_cube(bm, size=1.0, matrix=m)


def add_cyl(bm, cx, cy, z0, r, h, segs=20):
    m = Matrix.Translation((cx, cy, z0 + h / 2))
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r, radius2=r, depth=h, matrix=m)


def add_poly(bm, verts, faces):
    vs = [bm.verts.new(v) for v in verts]
    for f in faces:
        bm.faces.new([vs[i] for i in f])


_mats = {}


def material(etype):
    if etype not in _mats:
        m = bpy.data.materials.new(f"type_{etype}")
        m.diffuse_color = (*TYPE_RGB[etype], 1.0)
        m.use_nodes = True
        m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*TYPE_RGB[etype], 1.0)
        _mats[etype] = m
    return _mats[etype]


def make(name, element_id, etype, variant, build):
    bm = bmesh.new()
    build(bm)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj["element_id"], obj["etype"], obj["variant"] = element_id, etype, variant
    mesh.materials.append(material(etype))
    bpy.context.scene.collection.objects.link(obj)
    return obj


def hip_and_gable(bm, w, d, z_eave, z_ridge, gable_frac=0.55):
    """Hip-and-gable roof over a w x d eave rectangle with regular hips and vertical gables."""
    hh = z_ridge - z_eave
    z1 = z_eave + gable_frac * hh
    g = w / 2 - gable_frac * (d / 2)
    d1 = (d / 2) * (1 - gable_frac)
    v = [(-w / 2, -d / 2, z_eave), (w / 2, -d / 2, z_eave), (w / 2, d / 2, z_eave), (-w / 2, d / 2, z_eave),
         (-g, -d1, z1), (g, -d1, z1), (g, d1, z1), (-g, d1, z1), (-g, 0, z_ridge), (g, 0, z_ridge)]
    f = [(0, 1, 5, 4), (4, 5, 9, 8), (2, 3, 7, 6), (6, 7, 8, 9),
         (1, 2, 6, 5), (3, 0, 4, 7), (5, 6, 9), (7, 4, 8)]
    add_poly(bm, v, f)
    return g


def lean_to(bm, outer, z_out, inner, z_in):
    (ow, od), (iw, idp) = outer, inner
    v = [(-ow / 2, -od / 2, z_out), (ow / 2, -od / 2, z_out), (ow / 2, od / 2, z_out), (-ow / 2, od / 2, z_out),
         (-iw / 2, -idp / 2, z_in), (iw / 2, -idp / 2, z_in), (iw / 2, idp / 2, z_in), (-iw / 2, idp / 2, z_in)]
    add_poly(bm, v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])


def stairs(bm, cx, cy, direction, width, z_top, steps=3, tread=0.4):
    rise = z_top / steps
    for i in range(steps):
        depth = tread * (steps - i)
        off = depth / 2
        if direction in ("S", "N"):
            s = -1 if direction == "S" else 1
            add_box(bm, cx, cy + s * off, 0.0, width, depth, rise * (i + 1))
        else:
            s = -1 if direction == "W" else 1
            add_box(bm, cx + s * off, cy, 0.0, depth, width, rise * (i + 1))


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    xs, ys = lines(P["aisle_bays_x_mm"]), lines(P["aisle_bays_y_mm"])
    zl = H["lower_stylobate"]["value"]
    zu = zl + H["upper_stylobate"]["value"]
    st_h, ac_h, mc_h = 0.12, H["aisle_column"]["value"], H["main_column"]["value"]
    lw, ld = P["lower_stylobate_adopted_m"]
    uw, ud = P["upper_stylobate_m"]

    make("GS-01_lower_stylobate", "GS-01", "US", "all", lambda bm: add_box(bm, 0, 0, 0, lw, ld, zl))
    make("GS-02_upper_stylobate", "GS-02", "USV/s", "all", lambda bm: add_box(bm, 0, 0, zl, uw, ud, zu - zl))

    # Aisle stones: three excavated (approximate positions), the rest restored on the column lines.
    exc = []
    for s in P["excavated_stones"]:
        if "y_line" in s:
            exc.append((xs[s["x_line"]], ys[s["y_line"]]))
        else:
            exc.append((xs[s["x_line"]], ys[-1] + s["y_offset_m"]))
    a = P["aisle_stone_m"]
    make("GS-03_excavated_stones", "GS-03", "US", "all",
         lambda bm: [add_box(bm, x, y, zl - 0.04, a, a, st_h) for x, y in exc])
    ring = perimeter(xs, ys)
    restored = [p for p in ring if all(math.dist(p, e) > 0.01 for e in exc)]
    make("GS-04_restored_aisle_stones", "GS-04", "USV/s", "all",
         lambda bm: [add_box(bm, x, y, zl - 0.04, a, a, st_h) for x, y in restored])
    r_ac = P["aisle_column_d_m"] / 2
    make("GS-05_aisle_columns", "GS-05", "USV/s", "all",
         lambda bm: [add_cyl(bm, x, y, zl + 0.08, r_ac, ac_h) for x, y in ring])
    z_ac_top = zl + 0.08 + ac_h

    opt1 = ([xs[i] for i in range(P["option1_main_lines"]["x"][0], P["option1_main_lines"]["x"][1] + 1)],
            [ys[i] for i in range(P["option1_main_lines"]["y"][0], P["option1_main_lines"]["y"][1] + 1)])
    opt2 = (lines(P["option2_main_bays_x_mm"]), lines(P["option2_main_bays_y_mm"]))
    r_mc, ms = P["main_column_d_m"] / 2, P["main_stone_m"]
    for tag, (mx, my) in (("option1", opt1), ("option2", opt2)):
        pts = perimeter(mx, my)
        mw, md = mx[-1] - mx[0], my[-1] - my[0]
        make(f"GS-06_main_stones_{tag}", "GS-06", "USV/n", tag,
             lambda bm: [add_box(bm, x, y, zu - 0.04, ms, ms, st_h) for x, y in pts])
        make(f"GS-07_main_columns_{tag}", "GS-07", "USV/n", tag,
             lambda bm: [add_cyl(bm, x, y, zu + 0.08, r_mc, mc_h) for x, y in pts])
        z_mc_top = zu + 0.08 + mc_h

        def frame(bm, mx=mx, my=my, pts=pts, mw=mw, md=md):
            for x, y in pts:
                add_box(bm, x, y, z_mc_top, 0.6, 0.6, 0.25)
            for y in (my[0], my[-1]):
                add_box(bm, 0, y, z_mc_top + 0.25, mw + 0.6, 0.193, 0.35)
            for x in (mx[0], mx[-1]):
                add_box(bm, x, 0, z_mc_top + 0.25, 0.193, md + 0.6, 0.35)
            for y in (ys[0], ys[-1]):
                add_box(bm, 0, y, z_ac_top, xs[-1] - xs[0] + 0.4, 0.175, 0.3)
            for x in (xs[0], xs[-1]):
                add_box(bm, x, 0, z_ac_top, 0.175, ys[-1] - ys[0] + 0.4, 0.3)
        make(f"GS-08_brackets_beams_{tag}", "GS-08", "USV/n", tag, frame)

        z_base = z_mc_top + 0.6
        rise = md / 3.0                      # one third of the side length (YZFS, R25 p. 18)
        slope = rise / (md / 2)
        ew, ed = xs[-1] - xs[0], ys[-1] - ys[0]   # eaves reach the aisle column line (R25 p. 15)
        z_eave = z_base - slope * (ed - md) / 2
        z_ridge = z_base + rise
        g = [0.0]
        make(f"GS-09_main_roof_{tag}", "GS-09", "USV/n", tag,
             lambda bm: g.__setitem__(0, hip_and_gable(bm, ew, ed, z_eave, z_ridge)))
        make(f"GS-10_aisle_roof_{tag}", "GS-10", "USV/n", tag,
             lambda bm: lean_to(bm, (ew + 1.6, ed + 1.6), z_ac_top + 0.15, (mw, md), z_ac_top + 0.85))
        make(f"GS-11_ridge_ornaments_{tag}", "GS-11", "USV/s", tag,
             lambda bm: [add_box(bm, s * g[0], 0, z_ridge - 0.1, 0.45, 0.35, 1.1) for s in (-1, 1)])

    cw = P["aisle_bays_x_mm"][4] / 1000.0
    sw = P["aisle_bays_y_mm"][2] / 1000.0
    make("GS-12_stairs_SNW", "GS-12", "USV/s", "all", lambda bm: (
        stairs(bm, 0, -ld / 2, "S", cw, zl), stairs(bm, 0, ld / 2, "N", cw, zl), stairs(bm, -lw / 2, 0, "W", sw, zl)))
    make("GS-13_stair_E", "GS-13", "USV/n", "all", lambda bm: stairs(bm, lw / 2, 0, "E", sw, zl))

    rw, rd = P["lower_stylobate_site_description_m"]
    t = 0.07

    def outline(bm):
        for y in (-rd / 2, rd / 2):
            add_box(bm, 0, y, zl, rw + t, t, 0.05)
        for x in (-rw / 2, rw / 2):
            add_box(bm, x, 0, zl, t, rd + t, 0.05)
    make("R-01_site_description_outline", "R-01", "record", "all", outline)


def preview(path):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 32
    sc.render.resolution_x, sc.render.resolution_y = 1200, 750
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 44
    cam.location = (34, -40, 30)
    cam.rotation_euler = (math.radians(58), 0, math.radians(40))
    sc.collection.objects.link(cam)
    sc.camera = cam
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = 3.5
    sun.rotation_euler = (math.radians(40), math.radians(10), math.radians(30))
    sc.collection.objects.link(sun)
    world = bpy.data.worlds.new("w")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.9, 0.9, 0.9, 1)
    sc.world = world
    for o in sc.objects:
        if o.get("variant") == "option2":
            o.hide_render = True
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    build()
    out = HERE / "model" / "golden_hall.glb"
    out.parent.mkdir(exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", export_extras=True,
                              export_yup=True, use_selection=False)
    print("exported", out, len([o for o in bpy.context.scene.objects if o.get("element_id")]), "objects")
    if "--preview" in argv:
        preview(argv[argv.index("--preview") + 1])
