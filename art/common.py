"""Shared Blender kit. Use inside a script run by art/build.sh:
    import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..')); from common import *
    reset()
    b = box("body", (1,1,1), at=(0,0,.5), m="wood", bevel=.02)
    finish("crate", budget=500)
"""

import bpy, bmesh, math, os, sys, time

_T = time.time()


def _lap(n):
    global _T
    print(f"TIME {n} {time.time()-_T:.1f}s")
    _T = time.time()


from mathutils import Vector, Matrix, Euler

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
# name: (hex colour, kind). kinds: matte, gloss, metal, glow, glass
PALETTE = {
    "snow": ("E6EEF7", "matte"),
    "snow_shade": ("B9CBE0", "matte"),
    "ice": ("9FC3D9", "gloss"),
    "rock": ("5B6470", "matte"),
    "rock_dark": ("3C434E", "matte"),
    "earth": ("4A4038", "matte"),
    "bark": ("4A3C33", "matte"),
    "bark_dark": ("2F2723", "matte"),
    "needles": ("2C4A45", "matte"),
    "needles_dark": ("1D3532", "matte"),
    "wood": ("7A5B42", "matte"),
    "wood_dark": ("4B372A", "matte"),
    "wood_pale": ("A08567", "matte"),
    "concrete": ("848A90", "matte"),
    "concrete_dark": ("5C6268", "matte"),
    "brick": ("6E4038", "matte"),
    "mortar": ("8D8781", "matte"),
    "paint_green": ("4C6656", "matte"),
    "paint_cream": ("CBBF9F", "matte"),
    "paint_blue": ("3F5E7C", "matte"),
    "paint_grey": ("6C757C", "matte"),
    "paint_red": ("A5322B", "matte"),
    "steel": ("8C949B", "metal"),
    "steel_dark": ("474E55", "metal"),
    "rust": ("6B4434", "matte"),
    "brass": ("A98B4E", "metal"),
    "rubber": ("1E2124", "matte"),
    "plastic_black": ("24282C", "gloss"),
    "plastic_grey": ("6A7076", "gloss"),
    "car_paint": ("2F6470", "gloss"),
    "chrome": ("C3CACF", "metal"),
    "fabric_dark": ("2E3540", "matte"),
    "fabric_navy": ("33465F", "matte"),
    "fabric_mustard": ("A3834A", "matte"),
    "fabric_wool": ("A9A39A", "matte"),
    "leather": ("4F382B", "matte"),
    "fur": ("B7A58E", "matte"),
    "skin": ("D3A184", "matte"),
    "skin_cold": ("9FA9B5", "matte"),
    "hair": ("3B2A22", "matte"),
    "walker": ("15181D", "matte"),
    "paper": ("E2DAC4", "matte"),
    "ink": ("23262B", "matte"),
    "glow_warm": ("FFA24A", "glow"),
    "glow_white": ("DDEBFF", "glow"),
    "glow_red": ("FF3B2A", "glow"),
    "glass": ("9DB8C6", "glass"),
}


def _lin(h):
    c = [int(h[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def mat(name, hexcol=None, kind=None):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    if hexcol is None:
        hexcol, kind = PALETTE[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m["kind"] = kind or "matte"
    m["col"] = _lin(hexcol)
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*_lin(hexcol), 1)
    m.diffuse_color = (*_lin(hexcol), 1)
    return m


def link(o):
    if o.name not in bpy.context.scene.collection.objects:
        bpy.context.scene.collection.objects.link(o)
    return o


def mesh(name, verts, faces, m="wood", smooth=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    me.validate()
    me.update()
    o = link(bpy.data.objects.new(name, me))
    me.materials.append(mat(m))
    if smooth:
        me.shade_smooth()
    return o


def _place(o, at, rot, m, bevel, seg):
    o.location = at
    o.rotation_euler = rot
    o.data.materials.clear()
    o.data.materials.append(mat(m))
    if bevel:
        b = o.modifiers.new("bevel", "BEVEL")
        b.width = bevel
        b.segments = seg
        b.limit_method = "ANGLE"
        b.harden_normals = False
    return o


def box(name, size, at=(0, 0, 0), m="wood", rot=(0, 0, 0), bevel=0, seg=1):
    x, y, z = [s / 2 for s in size]
    o = mesh(
        name,
        [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)],
        [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)],
        m,
    )
    return _place(o, at, rot, m, bevel, seg)


def cyl(name, r, h, at=(0, 0, 0), m="steel", rot=(0, 0, 0), n=16, r2=None, bevel=0, seg=1, smooth=True):
    """Cylinder/cone along local Z, centred on `at`."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=h)
    bm.to_mesh(me)
    bm.free()
    o = link(bpy.data.objects.new(name, me))
    if smooth:
        me.shade_smooth()
    _place(o, at, rot, m, bevel, seg)
    if smooth:
        o["autosmooth"] = 35
    return o


def ball(name, r, at=(0, 0, 0), m="snow", scale=(1, 1, 1), sub=2, smooth=True):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    bm.to_mesh(me)
    bm.free()
    o = link(bpy.data.objects.new(name, me))
    o.scale = scale
    if smooth:
        me.shade_smooth()
    return _place(o, at, (0, 0, 0), m, 0, 1)


def tube(name, pts, r, m="steel", n=6, closed=False):
    """Pipe through points."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = max(0, (n - 4) // 2)
    cu.use_fill_caps = True
    s = cu.splines.new("POLY")
    s.points.add(len(pts) - 1)
    s.use_cyclic_u = closed
    for p, q in zip(s.points, pts):
        p.co = (*q, 1)
    o = link(bpy.data.objects.new(name, cu))
    cu.materials.append(mat(m))
    return to_mesh(o)


def text(name, s, size, at=(0, 0, 0), m="paint_cream", rot=(math.pi / 2, 0, 0), depth=0.01, align="CENTER"):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = s
    cu.size = size
    cu.extrude = depth
    cu.align_x = align
    cu.align_y = "CENTER"
    cu.resolution_u = 2
    o = link(bpy.data.objects.new(name, cu))
    cu.materials.append(mat(m))
    o.location = at
    o.rotation_euler = rot
    return to_mesh(o)


def to_mesh(o):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    n = o.name
    mw = o.matrix_world.copy()
    mats = [x for x in o.data.materials]
    bpy.data.objects.remove(o, do_unlink=True)
    q = link(bpy.data.objects.new(n, me))
    q.matrix_world = mw
    if not me.materials:
        for x in mats:
            me.materials.append(x)
    return q


def marker(name, at, rot=(0, 0, 0), parent=None):
    o = link(bpy.data.objects.new(name, None))
    o.location = at
    o.rotation_euler = rot
    o.empty_display_size = 0.1
    if parent:
        keep_parent(o, parent)
    return o


def col(name, size, at, rotz=0, parent=None):
    o = box(name if name.startswith("col_") else "col_" + name, size, at, "concrete", (0, 0, rotz))
    if parent:
        keep_parent(o, parent)
    return o


def keep_parent(o, p):
    bpy.context.view_layer.update()
    mw = o.matrix_world.copy()
    o.parent = p
    o.matrix_parent_inverse = p.matrix_world.inverted()
    o.matrix_world = mw


def apply(o):
    """Apply every modifier except Armature."""
    if o.type != "MESH" or o.data.shape_keys:
        return o
    arm = [m for m in o.modifiers if m.type == "ARMATURE"]
    vis = [(m, m.show_viewport) for m in arm]
    for m in arm:
        m.show_viewport = False
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    o.data = me
    for m in [m for m in o.modifiers if m.type != "ARMATURE"]:
        o.modifiers.remove(m)
    for m, v in vis:
        m.show_viewport = v
    if "autosmooth" in o:
        me.set_sharp_from_angle(angle=math.radians(o["autosmooth"]))
    return o


def join(objs, name, origin=None):
    """Apply modifiers, join meshes into one object; origin (world) defaults to 0,0,0."""
    objs = [o for o in objs if o.type == "MESH"]
    for o in objs:
        apply(o)
    bpy.context.view_layer.update()
    bm = bmesh.new()
    mats = []
    dst = bpy.data.meshes.new(name)
    T = Matrix.Translation(-Vector(origin or (0, 0, 0)))
    for o in objs:
        me = o.data.copy()
        me.transform(T @ o.matrix_world)
        if o.matrix_world.determinant() < 0:
            me.flip_normals()
        remap = []
        for mm in me.materials:
            if mm not in mats:
                mats.append(mm)
            remap.append(mats.index(mm))
        idx = [remap[p.material_index] if remap else 0 for p in me.polygons]
        me.polygons.foreach_set("material_index", idx)
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    bm.to_mesh(dst)
    bm.free()
    for mm in mats:
        dst.materials.append(mm)
    for o in objs:
        bpy.data.objects.remove(o, do_unlink=True)
    q = link(bpy.data.objects.new(name, dst))
    q.location = origin or (0, 0, 0)
    return q


def tris(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


# Which photo texture a colour name gets in the game: layer numbers of public/textures (see art/textures.py).
SURF = dict(
    plain=0,
    snow=1,
    rock=2,
    bark=3,
    needle=4,
    wood=5,
    concrete=6,
    clay=7,
    paint=8,
    rust=9,
    steel=10,
    fabric=11,
    wool=12,
    leather=13,
    rubber=14,
    paper=15,
    earth=16,
    ice=17,
    skin=18,
    grime=19,
    tile=20,
    terrazzo=21,
    ceiling=22,
    flesh=23,
)
_SURF = [
    (r"^tile", "tile"),
    (r"^terr", "terrazzo"),
    (r"^board", "ceiling"),
    (r"^flesh", "flesh"),
    (r"^cab_|^enamel|^sealed", "paint"),
    (r"^top_black", "rubber"),
    (r"^book_", "fabric"),
    (r"^clear_jar|^liquid", "plain"),
    (r"snow|pale$", "snow"),
    (r"^ice", "ice"),
    (r"^rock|^ridge|^stone", "rock"),
    (r"bark|^snag", "bark"),
    (r"needle|straw|cattail|^reed", "needle"),
    (r"wood|plank|^fl_|sign_brown|^desk_top|^char|^burnt", "wood"),
    (r"concrete|^conc|^stain", "concrete"),
    (r"brick|^brk|mortar|porcelain", "clay"),
    (r"rust|^sooty", "rust"),
    (r"^body$", "grime"),
    (r"^mirrorf|lens|glass|refl|glow|flute|iris|pupil|limbus|sclera|void|ink|mark|telltale|dial", "plain"),
    (
        r"paint|^sid_|^dado|^cream|^ceil|^trim|^desk|^box_|^green|^zinc_|^in_|^sheet|^car_|^bodyin|^platec|^core|^skid|^slat",
        "paint",
    ),
    (r"steel|metal|brass|copper|zinc|chrome|alu|bright|strip|iron|wheelp|torch_(alu|grip|dark)|knob", "steel"),
    (r"mustard|wool|knit", "wool"),
    (r"fabric|cloth|^seat|carpet|visor|^head|belt|^fur|thread|^mat$|strap", "fabric"),
    (r"leather|dash|^wheelr|dtop|^hub", "leather"),
    (r"rubber|tyre|^rub|under|scut|torch_rubber", "rubber"),
    (r"paper|card|carton|label|^map|ticket|^blue", "paper"),
    (r"earth", "earth"),
    (r"skin|walker", "skin"),
    (r"plastic|^black|^face|flask", "grime"),
    (r"^print_", "paper"),
]


def _grain(me):
    """Which way the wood grain runs: along the longest side of each loose part. 0 = x, .25 = up, .5 = y."""
    par = list(range(len(me.vertices)))

    def top(i):
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i

    for e in me.edges:
        a, b = top(e.vertices[0]), top(e.vertices[1])
        if a != b:
            par[a] = b
    box = {}
    for v in me.vertices:
        k = top(v.index)
        b = box.setdefault(k, [9e9] * 3 + [-9e9] * 3)
        for i in range(3):
            b[i] = min(b[i], v.co[i])
            b[i + 3] = max(b[i + 3], v.co[i])
    way = {k: max(((b[3] - b[0], 0), (b[5] - b[2], 0.25), (b[4] - b[1], 0.5)))[1] for k, b in box.items()}
    return [way[top(i)] for i in range(len(par))]


def surface(name, kind):
    import re

    n = re.sub(r"\.\d+$", "", name)
    if n.startswith("tint_base"):
        return SURF[
            {"leather": "leather", "cloth": "fabric", "knit": "wool", "skin": "skin", "wetskin": "bark", "moldskin": "flesh"}.get(
                kind, "plain"
            )
        ]
    if kind in ("glow", "glass", "mirror"):
        return 0
    for r, l in _SURF:
        if re.search(r, n):
            return SURF[l]
    l = {
        "metal": "steel",
        "cloth": "fabric",
        "knit": "wool",
        "leather": "leather",
        "skin": "skin",
        "wetskin": "bark",
        "moldskin": "flesh",
        "paint": "grime",
    }.get(kind)
    if l is None:
        print("MODEL surface: no texture for", n)
    return SURF[l or "plain"]


KIND = {"matte": (0.88, 0), "gloss": (0.32, 0), "metal": (0.42, 0.75)}


def _paint(objs, ao, samples, ground):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = samples
    sc.cycles.device = "CPU"
    if sc.world is None:
        sc.world = bpy.data.worlds.new("w")
    g = None
    if ground:
        g = box("__ground", (200, 200, 0.02), (0, 0, -0.012), "snow")
    for o in objs:
        me = o.data
        if "ao" in me.color_attributes:
            me.color_attributes.remove(me.color_attributes["ao"])
        a = me.color_attributes.new("ao", "FLOAT_COLOR", "POINT")
        me.color_attributes.active_color = a
        a.data.foreach_set("color", [1.0] * (4 * len(me.vertices)))
    if ao:
        hid = []
        for o in bpy.data.objects:
            if o.name.startswith("col_"):
                hid.append(o)
                o.hide_render = True
        bpy.ops.object.select_all(action="DESELECT")
        for o in objs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        sc.render.bake.target = "VERTEX_COLORS"
        r = bpy.ops.object.bake(type="AO")
        q = [d.color[0] for o in objs for d in o.data.color_attributes["ao"].data]
        print(f"TIME ao {r} min {min(q):.2f} mean {sum(q)/len(q):.2f} max {max(q):.2f}")
    if g:
        bpy.data.objects.remove(g, do_unlink=True)
    for o in objs:
        me = o.data
        A = me.color_attributes["ao"]
        av = [A.data[i].color[0] for i in range(len(me.vertices))]
        cols = []
        kinds = []
        surf = [surface(m.name, m.get("kind", "matte")) for m in me.materials] or [0]
        for m in me.materials:
            cols.append(tuple(m.get("col", (0.5, 0.5, 0.5))))
            kinds.append(m.get("kind", "matte"))
        if not cols:
            cols = [(0.5, 0.5, 0.5)]
            kinds = ["matte"]
        C = []
        U = []
        grain = _grain(me) if 5 in surf else None
        for p in me.polygons:
            c = cols[p.material_index]
            k = kinds[p.material_index]
            for vi in p.vertices:
                s = 1 if k in ("glow", "glass") else 0.38 + 0.62 * min(1, av[vi] * 1.05)
                C += [c[0] * s, c[1] * s, c[2] * s, 1]
                U += [surf[p.material_index] + (grain[vi] if surf[p.material_index] == 5 else 0), 1 - min(1, av[vi])]
        me.color_attributes.remove(A)
        if "Color" in me.color_attributes:
            me.color_attributes.remove(me.color_attributes["Color"])
        while me.uv_layers:
            me.uv_layers.remove(me.uv_layers[0])
        me.uv_layers.new(name="surface").data.foreach_set("uv", U)
        CA = me.color_attributes.new("Color", "BYTE_COLOR", "CORNER")
        CA.data.foreach_set("color", C)
        me.color_attributes.active_color = CA
        me.color_attributes.render_color_index = me.color_attributes.find("Color")
        pk = [kinds[p.material_index] for p in me.polygons]
        used = sorted(set(pk))
        me.materials.clear()
        for k in used:
            me.materials.append(_kindmat(k))
        me.polygons.foreach_set("material_index", [used.index(k) for k in pk])
        me.update()


def _kindmat(k):
    n = "k_" + k
    if n in bpy.data.materials:
        return bpy.data.materials[n]
    m = bpy.data.materials.new(n)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    v = nt.nodes.new("ShaderNodeVertexColor")
    v.layer_name = "Color"
    nt.links.new(v.outputs["Color"], p.inputs["Base Color"])
    r, me = KIND.get(k, (0.2, 0))
    p.inputs["Roughness"].default_value = r
    p.inputs["Metallic"].default_value = me
    if k == "glow":
        nt.links.new(v.outputs["Color"], p.inputs["Emission Color"])
        p.inputs["Emission Strength"].default_value = 4
    if k == "glass":
        p.inputs["Alpha"].default_value = 0.28
        p.inputs["Roughness"].default_value = 0.08
        m.surface_render_method = "BLENDED"
    return m


def finish(
    name, budget=5000, ao=True, samples=48, ground=True, views=("front", "back"), clips=False, look=None, dist=None, shots=()
):
    """Bake, export public/models/<name>.glb, render art/previews/<name>_<view>.png.
    look/dist frame the previews. shots: extra (label, camera_pos, target, clip_or_None, frame, lens_mm)."""
    objs = [o for o in bpy.context.scene.objects if o.type == "MESH" and not o.name.startswith("col_")]
    for o in objs:
        apply(o)
    for o in bpy.context.scene.objects:
        if o.name.startswith("col_"):
            apply(o)
    _lap("model")
    t = sum(tris(o) for o in objs)
    _paint(objs, ao, samples, ground)
    _lap("shade")
    print(f"MODEL {name}: {t} triangles (limit {budget}), {len(objs)} meshes", "OVER BUDGET" if t > budget else "ok")
    os.makedirs(f"{ROOT}/public/models", exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    bpy.ops.export_scene.gltf(
        filepath=f"{ROOT}/public/models/{name}.glb",
        export_format="GLB",
        export_yup=True,
        export_apply=False,
        export_vertex_color="ACTIVE",
        export_all_vertex_colors=False,
        export_animations=clips,
        export_animation_mode="ACTIONS",
        export_extras=False,
        export_texcoords=True,
        export_materials="EXPORT",
    )
    _lap("export")
    if os.environ.get("NO_PREVIEW"):
        return
    render(name, objs, views, look, dist, shots)
    _lap("render")


def render(name, objs, views, look, dist, shots):
    sc = bpy.context.scene
    bpy.context.view_layer.update()
    for o in sc.objects:
        if o.name.startswith("col_"):
            o.hide_render = True
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    c = Vector(look) if look else (lo + hi) / 2
    r = dist or (hi - lo).length * 1.25
    box("__g", (400, 400, 0.02), (0, 0, -0.012), "snow").data.materials[0].node_tree.nodes["Principled BSDF"].inputs[
        "Roughness"
    ].default_value = 0.9
    w = sc.world or bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.16, 0.24, 0.38, 1)
    bg.inputs[1].default_value = 0.7

    def sun(e, col, rot):
        l = bpy.data.lights.new("s", "SUN")
        l.energy = e
        l.color = col
        l.angle = 0.05
        o = link(bpy.data.objects.new("s", l))
        o.rotation_euler = rot

    sun(3, (0.8, 0.88, 1), (math.radians(48), 0, math.radians(-38)))
    sun(0.9, (1, 0.72, 0.45), (math.radians(65), 0, math.radians(120)))
    cam = bpy.data.cameras.new("c")
    co = link(bpy.data.objects.new("c", cam))
    sc.camera = co
    cam.clip_end = 3000
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.eevee.taa_render_samples = 24
    sc.render.resolution_x = 960
    sc.render.resolution_y = 720
    sc.view_settings.view_transform = "AgX"
    V = {"front": (0.62, -1, 0.42), "back": (-0.62, 1, 0.42), "side": (1, 0, 0.12), "face": (0, -1, 0.02), "top": (0.01, -0.2, 1)}
    jobs = [(v, c + Vector(V[v]).normalized() * r, c, None, 1, 45) for v in views] + list(shots)
    for lab, pos, tgt, clip, fr, lens in jobs:
        if clip:
            a = bpy.data.actions[clip]
            for o in sc.objects:
                if o.type == "ARMATURE":
                    o.animation_data_create()
                    o.animation_data.action = a
                    if a.slots:
                        o.animation_data.action_slot = a.slots[0]
            sc.frame_set(fr)
        cam.lens = lens
        co.location = pos
        d = Vector(tgt) - Vector(pos)
        co.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        cam.clip_start = 0.01
        sc.render.filepath = f"{ROOT}/art/previews/{name}_{lab}.png"
        bpy.ops.render.render(write_still=True)
