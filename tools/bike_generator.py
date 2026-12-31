"""Procedural motorcycle generator for APEX MOTO (Blender 5.3.1).

Conventions:
- Units: meters, Z up.
- Bike faces -Y so glTF export (export_yup=True) maps front to Three.js +Z.
- Tyres touch Z = 0.0 (wheel radius = 0.31 m).
- Each bike lives in its own collection `Bike_<id>`.
- Contract object names (no spaces/dots): WheelFront, WheelRear, Rider,
  NumberNose, NumberTailL, NumberTailR, ExhaustL, ExhaustR.
- Contract material names: Paint_Primary, Paint_Secondary, Rim, Tyre,
  Metal_Dark, Chrome, Glass, Headlight, BrakeLight, Seat, Suit, Suit_Accent, Visor.
"""

import math
import os
import bpy
import bmesh
from mathutils import Vector, Matrix


WHEEL_R = 0.31
RENDERS_DIR = r"C:\Users\Kerem\.gemini\antigravity\brain\c8e529e9-3148-40cb-87c8-2f08aa4def83\scratch\renders"
DEFAULT_EXPORT_DIR = r"c:\Users\Kerem\OneDrive\Desktop\anti graviti proje 1\moto-racer\models"
DEFAULT_BLEND_PATH = r"c:\Users\Kerem\OneDrive\Desktop\anti graviti proje 1\moto-racer\tools\motogen.blend"

CONTRACT_MAT_NAMES = [
    "Paint_Primary",
    "Paint_Secondary",
    "Rim",
    "Tyre",
    "Metal_Dark",
    "Chrome",
    "Glass",
    "Headlight",
    "BrakeLight",
    "Seat",
    "Suit",
    "Suit_Accent",
    "Visor",
]


def hex_to_rgba(hex_str, alpha=1.0):
    h = hex_str.lstrip("#")
    r = int(h[0:2], 16) / 255.0
    g = int(h[2:4], 16) / 255.0
    b = int(h[4:6], 16) / 255.0

    def srgb_to_lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    return (srgb_to_lin(r), srgb_to_lin(g), srgb_to_lin(b), alpha)


BIKE_SPECS = [
    {
        "id": "ktm_rc390",
        "name": "KTM RC 390",
        "style": "sport",
        "wheelbase": 1.34,
        "trellis": "Paint_Primary",
        "headlight": "twin_small",
        "exhaust": "underbelly_short",
        "winglets": None,
        "ram_air": False,
        "tail_height": 0.90,
        "fairing_scale": 0.90,
        "tyre_rear_w": 0.070,
        "livery": {"primary": "#ff6a00", "secondary": "#1a1a1a", "rim": "#ff6a00"},
    },
    {
        "id": "kawa_zx6r",
        "name": "Kawasaki Ninja ZX-6R",
        "style": "sport",
        "wheelbase": 1.40,
        "trellis": None,
        "headlight": "twin_sharp",
        "exhaust": "side_can",
        "winglets": None,
        "ram_air": True,
        "tail_height": 0.87,
        "fairing_scale": 0.98,
        "tyre_rear_w": 0.080,
        "livery": {"primary": "#3dbb2b", "secondary": "#111111", "rim": "#3dbb2b"},
    },
    {
        "id": "yam_mt09",
        "name": "Yamaha MT-09",
        "style": "naked",
        "wheelbase": 1.43,
        "trellis": None,
        "headlight": "projector",
        "exhaust": "underbelly_short",
        "winglets": None,
        "ram_air": False,
        "tail_height": 0.85,
        "fairing_scale": 0.0,
        "tyre_rear_w": 0.082,
        "livery": {"primary": "#1b2a6b", "secondary": "#8a9099", "rim": "#00b4ff"},
    },
    {
        "id": "suz_gsxr",
        "name": "Suzuki GSX-R1000R",
        "style": "sport",
        "wheelbase": 1.42,
        "trellis": None,
        "headlight": "stacked",
        "exhaust": "side_can",
        "winglets": None,
        "ram_air": True,
        "tail_height": 0.86,
        "fairing_scale": 1.00,
        "tyre_rear_w": 0.085,
        "livery": {"primary": "#1f4fd6", "secondary": "#ffffff", "rim": "#c0c0c0"},
    },
    {
        "id": "yam_r1",
        "name": "Yamaha YZF-R1",
        "style": "sport",
        "wheelbase": 1.405,
        "trellis": None,
        "headlight": "twin_intake",
        "exhaust": "side_short",
        "winglets": None,
        "ram_air": True,
        "tail_height": 0.88,
        "fairing_scale": 0.98,
        "tyre_rear_w": 0.086,
        "livery": {"primary": "#0b3cc8", "secondary": "#ffffff", "rim": "#0b3cc8"},
    },
    {
        "id": "honda_cbr",
        "name": "Honda CBR1000RR-R Fireblade SP",
        "style": "sport",
        "wheelbase": 1.455,
        "trellis": None,
        "headlight": "twin",
        "exhaust": "side_can",
        "winglets": "sport",
        "ram_air": True,
        "tail_height": 0.88,
        "fairing_scale": 1.02,
        "tyre_rear_w": 0.086,
        "livery": {"primary": "#c8102e", "secondary": "#ffffff", "rim": "#1d3d8f"},
    },
    {
        "id": "aprilia_rsv4",
        "name": "Aprilia RSV4 Factory",
        "style": "sport",
        "wheelbase": 1.43,
        "trellis": None,
        "headlight": "triple",
        "exhaust": "side_can",
        "winglets": "sport",
        "ram_air": True,
        "tail_height": 0.89,
        "fairing_scale": 1.01,
        "tyre_rear_w": 0.088,
        "livery": {"primary": "#121212", "secondary": "#d0021b", "rim": "#d0021b"},
    },
    {
        "id": "bmw_m1000rr",
        "name": "BMW M 1000 RR",
        "style": "sport",
        "wheelbase": 1.457,
        "trellis": None,
        "headlight": "twin",
        "exhaust": "side_can",
        "winglets": "carbon",
        "ram_air": True,
        "tail_height": 0.88,
        "fairing_scale": 1.02,
        "tyre_rear_w": 0.088,
        "livery": {"primary": "#f2f4f7", "secondary": "#1c69d4", "rim": "#e2231a"},
    },
    {
        "id": "ducati_v4s",
        "name": "Ducati Panigale V4 S",
        "style": "sport",
        "wheelbase": 1.47,
        "trellis": None,
        "headlight": "twin_slim",
        "exhaust": "underbelly",
        "winglets": "sport",
        "ram_air": True,
        "tail_height": 0.90,
        "fairing_scale": 1.00,
        "tyre_rear_w": 0.090,
        "livery": {"primary": "#d40000", "secondary": "#ffffff", "rim": "#d40000"},
    },
    {
        "id": "kawa_h2",
        "name": "Kawasaki Ninja H2",
        "style": "hyper",
        "wheelbase": 1.455,
        "trellis": "Paint_Secondary",
        "headlight": "single_ram",
        "exhaust": "side_big",
        "winglets": "hyper",
        "ram_air": True,
        "tail_height": 0.89,
        "fairing_scale": 1.08,
        "tyre_rear_w": 0.092,
        "livery": {"primary": "#2b2f36", "secondary": "#3dbb2b", "rim": "#c0c0c0"},
    },
]


def local_matrix(obj):
    """Compute local transform matrix directly from location/rotation_euler/scale (no stale cache)."""
    loc = Matrix.Translation(obj.location)
    rot = obj.rotation_euler.to_matrix().to_4x4()
    scl = Matrix.Diagonal((obj.scale.x, obj.scale.y, obj.scale.z, 1.0))
    return loc @ rot @ scl


def ensure_scene():
    if "MotoGen" in bpy.data.scenes:
        sc = bpy.data.scenes["MotoGen"]
    else:
        sc = bpy.data.scenes.new("MotoGen")
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x = 1280
    sc.render.resolution_y = 720
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    if sc.world is None:
        sc.world = bpy.data.worlds.new("MotoGenWorld")
    w = sc.world
    if not w.node_tree:
        w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.34, 0.45, 0.58, 1.0)
        bg.inputs["Strength"].default_value = 1.0
    return sc


def ensure_collection(scene, name, clear=False):
    if name in bpy.data.collections:
        col = bpy.data.collections[name]
    else:
        col = bpy.data.collections.new(name)
    if col.name not in scene.collection.children:
        scene.collection.children.link(col)
    if clear:
        for obj in list(col.objects):
            data = obj.data
            bpy.data.objects.remove(obj, do_unlink=True)
            if data and data.users == 0:
                if isinstance(data, bpy.types.Mesh):
                    bpy.data.meshes.remove(data)
                elif isinstance(data, bpy.types.Curve):
                    bpy.data.curves.remove(data)
    return col


def link_only(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def set_smooth(mesh):
    for p in mesh.polygons:
        p.use_smooth = True


def make_materials_fresh(spec):
    """Create fresh materials with EXACT contract names for this bike (rename older ones first)."""
    # Clear any existing materials carrying exact contract names so new bike gets clean names
    for mname in CONTRACT_MAT_NAMES:
        existing = bpy.data.materials.get(mname)
        if existing is not None:
            existing.name = f"Prev_{mname}"

    liv = spec["livery"]
    is_hyper = spec["style"] == "hyper"

    def make_bsdf(name, color, metallic=0.0, roughness=0.5, alpha=1.0,
                  emission=None, em_strength=0.0, clearcoat=0.0, blend=False):
        mat = bpy.data.materials.new(name)
        if not mat.node_tree:
            mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

        bsdf.inputs["Base Color"].default_value = hex_to_rgba(color, 1.0)
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
        if "Alpha" in bsdf.inputs:
            bsdf.inputs["Alpha"].default_value = alpha
        if clearcoat > 0 and "Coat Weight" in bsdf.inputs:
            bsdf.inputs["Coat Weight"].default_value = clearcoat
        if emission is not None and "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = hex_to_rgba(emission, 1.0)
            bsdf.inputs["Emission Strength"].default_value = em_strength
        if blend:
            if hasattr(mat, "surface_render_method"):
                mat.surface_render_method = "BLENDED"
            if hasattr(mat, "blend_method"):
                try:
                    mat.blend_method = "BLEND"
                except Exception:
                    pass
        return mat

    return {
        "Paint_Primary": make_bsdf(
            "Paint_Primary",
            liv["primary"],
            metallic=0.90 if is_hyper else 0.50,
            roughness=0.14 if is_hyper else 0.25,
            clearcoat=0.8,
        ),
        "Paint_Secondary": make_bsdf(
            "Paint_Secondary",
            liv["secondary"],
            metallic=0.45,
            roughness=0.28,
            clearcoat=0.5,
        ),
        "Rim": make_bsdf("Rim", liv["rim"], metallic=0.82, roughness=0.24),
        "Tyre": make_bsdf("Tyre", "#16181c", metallic=0.0, roughness=0.92),
        "Metal_Dark": make_bsdf("Metal_Dark", "#1d222a", metallic=0.72, roughness=0.40),
        "Chrome": make_bsdf("Chrome", "#dbe3ec", metallic=0.96, roughness=0.11),
        "Glass": make_bsdf("Glass", "#7ec2ff", metallic=0.15, roughness=0.08, alpha=0.45, blend=True),
        "Headlight": make_bsdf("Headlight", "#ffffff", metallic=0.0, roughness=0.1, emission="#fff4d6", em_strength=3.0),
        "BrakeLight": make_bsdf("BrakeLight", "#600606", metallic=0.1, roughness=0.25, emission="#ff1818", em_strength=1.5),
        "Seat": make_bsdf("Seat", "#18191d", metallic=0.0, roughness=0.88),
        "Suit": make_bsdf("Suit", "#1e222b", metallic=0.05, roughness=0.60),
        "Suit_Accent": make_bsdf("Suit_Accent", liv["secondary"], metallic=0.1, roughness=0.42),
        "Visor": make_bsdf("Visor", "#0b0f16", metallic=0.94, roughness=0.06),
    }


def archive_bike_names(col, bike_id, mats):
    """After exporting GLB, prefix object & material names with bike_id so the next bike gets clean names."""
    for obj in col.objects:
        obj.name = f"{bike_id}_{obj.name}"
    for mname, mat in mats.items():
        if mat and mat.name == mname:
            mat.name = f"{bike_id}_{mname}"


def superellipse_ring(y, width, height, z_center, squareness=2.8, n_verts=16):
    hw = max(width * 0.5, 0.004)
    hh = max(height * 0.5, 0.004)
    p = max(1.2, min(squareness, 8.0))
    exp = 2.0 / p
    pts = []
    for i in range(n_verts):
        a = (i / n_verts) * math.tau
        ca = math.cos(a)
        sa = math.sin(a)
        x = math.copysign(abs(ca) ** exp, ca) * hw
        z = z_center + math.copysign(abs(sa) ** exp, sa) * hh
        pts.append((x, y, z))
    return pts


def loft(name, sections, mat, col, n_verts=16, subsurf=1, rot_x=0.0, loc=None):
    bm = bmesh.new()
    rings = []
    for sec in sections:
        y, w, h, zc, sq = sec
        ring_pts = superellipse_ring(y, w, h, zc, sq, n_verts)
        rings.append([bm.verts.new(p) for p in ring_pts])

    bm.verts.ensure_lookup_table()
    for ri in range(len(rings) - 1):
        r0 = rings[ri]
        r1 = rings[ri + 1]
        for vi in range(n_verts):
            vn = (vi + 1) % n_verts
            bm.faces.new((r0[vi], r0[vn], r1[vn], r1[vi]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    set_smooth(mesh)

    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    link_only(obj, col)

    if rot_x != 0.0:
        obj.rotation_euler = (rot_x, 0.0, 0.0)
    if loc is not None:
        obj.location = loc

    if subsurf > 0:
        mod = obj.modifiers.new("Subsurf", "SUBSURF")
        mod.levels = subsurf
        mod.render_levels = subsurf
    return obj


def apply_modifiers_to_mesh(obj):
    if not obj.modifiers:
        return
    deps = bpy.context.evaluated_depsgraph_get()
    eval_obj = obj.evaluated_get(deps)
    new_mesh = bpy.data.meshes.new_from_object(eval_obj)
    old_mesh = obj.data
    obj.modifiers.clear()
    obj.data = new_mesh
    set_smooth(obj.data)
    if old_mesh.users == 0:
        bpy.data.meshes.remove(old_mesh)


def tube(name, points, radius, mat, col, bevel_res=3, res_u=4, caps=True):
    cdata = bpy.data.curves.new(name, type="CURVE")
    cdata.dimensions = "3D"
    cdata.resolution_u = res_u
    cdata.bevel_depth = radius
    cdata.bevel_resolution = bevel_res
    cdata.use_fill_caps = caps

    spline = cdata.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for i, p in enumerate(points):
        spline.points[i].co = (p[0], p[1], p[2], 1.0)

    obj = bpy.data.objects.new(name, cdata)
    obj.data.materials.append(mat)
    link_only(obj, col)

    deps = bpy.context.evaluated_depsgraph_get()
    eval_obj = obj.evaluated_get(deps)
    mesh = bpy.data.meshes.new_from_object(eval_obj)
    mesh.name = name
    set_smooth(mesh)
    mesh_obj = bpy.data.objects.new(name, mesh)
    mesh_obj.data.materials.append(mat)
    link_only(mesh_obj, col)

    bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.curves.remove(cdata)
    return mesh_obj


def add_box(name, size, loc, rot, mat, col, bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=1, affect="EDGES", clamp_overlap=True)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.rotation_euler = rot
    obj.data.materials.append(mat)
    link_only(obj, col)
    return obj


def add_cylinder(name, radius, depth, loc, rot, mat, col, segs=16, smooth=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=radius, radius2=radius, depth=depth)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    if smooth:
        set_smooth(mesh)
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.rotation_euler = rot
    obj.data.materials.append(mat)
    link_only(obj, col)
    return obj


def add_sphere(name, radius, loc, mat, col, segs=16, rings=10, scale=(1, 1, 1)):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=radius)
    bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    set_smooth(mesh)
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.data.materials.append(mat)
    link_only(obj, col)
    return obj


def add_empty(name, loc, col):
    emp = bpy.data.objects.new(name, None)
    emp.empty_display_type = "PLAIN_AXES"
    emp.empty_display_size = 0.08
    emp.location = loc
    emp.rotation_euler = (0.0, 0.0, 0.0)
    link_only(emp, col)
    return emp


def join_objects(objs, name, col, origin=None):
    """Combine meshes into ONE clean object using explicit local_matrix (never stale matrix_world)."""
    valid = [o for o in objs if o and o.type == "MESH"]
    if not valid:
        return None
    for o in valid:
        apply_modifiers_to_mesh(o)

    mat_list = []
    mat_index_map = {}
    bm_all = bmesh.new()
    inv_origin = Matrix.Translation(-Vector(origin)) if origin is not None else Matrix.Identity(4)

    for o in valid:
        bm_tmp = bmesh.new()
        bm_tmp.from_mesh(o.data)
        xform = inv_origin @ local_matrix(o)
        bmesh.ops.transform(bm_tmp, matrix=xform, verts=bm_tmp.verts)
        local_to_global = {}
        for i, m in enumerate(o.data.materials):
            if m is None:
                continue
            if m.name not in mat_index_map:
                mat_index_map[m.name] = len(mat_list)
                mat_list.append(m)
            local_to_global[i] = mat_index_map[m.name]

        vert_map = {}
        for v in bm_tmp.verts:
            vert_map[v.index] = bm_all.verts.new(v.co)
        for f in bm_tmp.faces:
            try:
                nf = bm_all.faces.new([vert_map[v.index] for v in f.verts])
                nf.smooth = f.smooth
                nf.material_index = local_to_global.get(f.material_index, 0)
            except ValueError:
                pass
        bm_tmp.free()

    mesh = bpy.data.meshes.new(name)
    bm_all.to_mesh(mesh)
    bm_all.free()
    for m in mat_list:
        mesh.materials.append(m)

    out_obj = bpy.data.objects.new(name, mesh)
    if origin is not None:
        out_obj.location = Vector(origin)
    link_only(out_obj, col)

    for o in valid:
        d = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if d and d.users == 0:
            bpy.data.meshes.remove(d)
    return out_obj


def make_torus_mesh(name, major_r, minor_r, maj_segs=28, min_segs=12, mat=None, col=None):
    """Torus centered at origin with rotational axis = X (rolls along Y, stands upright in YZ)."""
    bm = bmesh.new()
    rings = []
    for i in range(maj_segs):
        a = (i / maj_segs) * math.tau
        ca, sa = math.cos(a), math.sin(a)
        ring = []
        for j in range(min_segs):
            b = (j / min_segs) * math.tau
            cb, sb = math.cos(b), math.sin(b)
            r = major_r + minor_r * cb
            x = minor_r * sb
            y = r * ca
            z = r * sa
            ring.append(bm.verts.new((x, y, z)))
        rings.append(ring)
    for i in range(maj_segs):
        r0 = rings[i]
        r1 = rings[(i + 1) % maj_segs]
        for j in range(min_segs):
            jn = (j + 1) % min_segs
            bm.faces.new((r0[j], r1[j], r1[jn], r0[jn]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    set_smooth(mesh)
    obj = bpy.data.objects.new(name, mesh)
    if mat:
        obj.data.materials.append(mat)
    link_only(obj, col)
    return obj


def build_wheel(name, y_pos, tyre_tube_w, num_spokes, twin_disc, mats, col,
                radius=WHEEL_R, thin_spokes=False, knobby=False, maj_segs=28, min_segs=12):
    """ONE joined wheel object with origin at axle (0, y_pos, radius), spin axis = X."""
    origin = (0.0, y_pos, radius)
    parts = []
    # Exact outer radius = radius so tyre rests on Z = 0.0
    major_r = radius - tyre_tube_w
    tyre = make_torus_mesh(f"{name}_tyre", major_r, tyre_tube_w, maj_segs=maj_segs, min_segs=min_segs, mat=mats["Tyre"], col=col)
    if knobby:
        tyre.scale = (0.86, 1.0, 1.0)
    tyre.location = origin
    parts.append(tyre)

    # Outer rim barrel (hollow alloy wheel with twin lip rings)
    rim_r = major_r - tyre_tube_w * 0.08
    rim_band = make_torus_mesh(f"{name}_rimband", rim_r, 0.017 if thin_spokes else 0.020,
                               maj_segs=min(maj_segs, 22), min_segs=6, mat=mats["Rim"], col=col)
    rim_band.location = origin
    parts.append(rim_band)

    if not thin_spokes:
        for sx in (-tyre_tube_w * 0.56, tyre_tube_w * 0.56):
            ring = make_torus_mesh(f"{name}_lip", rim_r - 0.004, 0.015, maj_segs=24, min_segs=6, mat=mats["Rim"], col=col)
            ring.location = (sx, y_pos, radius)
            parts.append(ring)

    # Hub
    parts.append(add_cylinder(f"{name}_hub", 0.048 if thin_spokes else 0.056, tyre_tube_w * 1.45,
                              origin, (0, math.pi / 2, 0), mats["Metal_Dark"], col, segs=10))

    # Spokes in YZ plane
    spoke_len = rim_r - 0.028
    sw = 0.009 if thin_spokes else 0.024
    sd = 0.009 if thin_spokes else 0.026
    for i in range(num_spokes):
        ang = (i / num_spokes) * math.tau
        sy = y_pos + math.cos(ang) * (spoke_len * 0.5 + 0.02)
        sz = radius + math.sin(ang) * (spoke_len * 0.5 + 0.02)
        sx = (0.018 if i % 2 == 0 else -0.018) if thin_spokes else 0.0
        sp = add_box(
            f"{name}_spoke_{i}",
            (sw, spoke_len, sd),
            (sx, sy, sz),
            (ang, 0.0, 0.0),
            mats["Chrome"] if thin_spokes else mats["Rim"],
            col,
        )
        parts.append(sp)

    # Brake disc(s) — proportional so colored rim spokes shine through
    disc_r = rim_r * (0.52 if thin_spokes else (0.56 if twin_disc else 0.46))
    disc_xs = (-tyre_tube_w - 0.010, tyre_tube_w + 0.010) if twin_disc else (tyre_tube_w + 0.012,)
    for di, dx in enumerate(disc_xs):
        parts.append(add_cylinder(
            f"{name}_disc_{di}",
            disc_r, 0.009,
            (dx, y_pos, radius),
            (0, math.pi / 2, 0),
            mats["Chrome"], col, segs=16 if thin_spokes else 20,
        ))
        parts.append(add_cylinder(
            f"{name}_carrier_{di}",
            disc_r * 0.48, 0.012,
            (dx, y_pos, radius),
            (0, math.pi / 2, 0),
            mats["Metal_Dark"], col, segs=10,
        ))

    return join_objects(parts, name, col, origin=origin)


def build_rider(spec, wb, grip_l, grip_r, mats, col):
    """Articulated rider joined into ONE object named `Rider`."""
    is_naked = spec["style"] == "naked"
    parts = []

    if is_naked:
        torso_secs = [
            (0.24, 0.27, 0.19, 0.87, 2.3),
            (0.18, 0.30, 0.22, 1.03, 2.2),
            (0.10, 0.37, 0.24, 1.23, 2.1),
            (0.05, 0.33, 0.19, 1.37, 2.1),
        ]
        hump_secs = [
            (0.21, 0.14, 0.05, 1.21, 2.1),
            (0.18, 0.17, 0.08, 1.30, 2.1),
            (0.15, 0.12, 0.05, 1.36, 2.1),
        ]
        head_pos = (0.0, 0.02, 1.52)
        sh_l, sh_r = (0.17, 0.07, 1.32), (-0.17, 0.07, 1.32)
        elbow_l, elbow_r = (0.29, -0.14, 1.16), (-0.29, -0.14, 1.16)
        hip_l, hip_r = (0.13, 0.22, 0.86), (-0.13, 0.22, 0.86)
        knee_l, knee_r = (0.20, -0.05, 0.68), (-0.20, -0.05, 0.68)
        foot_l, foot_r = (0.19, 0.16, 0.42), (-0.19, 0.16, 0.42)
    else:
        torso_secs = [
            (0.29, 0.28, 0.19, 0.89, 2.3),
            (0.14, 0.31, 0.21, 1.00, 2.2),
            (-0.04, 0.36, 0.22, 1.12, 2.1),
            (-0.18, 0.32, 0.18, 1.20, 2.1),
        ]
        hump_secs = [
            (0.20, 0.14, 0.06, 1.08, 2.1),
            (0.06, 0.17, 0.09, 1.18, 2.1),
            (-0.08, 0.13, 0.05, 1.24, 2.1),
        ]
        head_pos = (0.0, -0.26, 1.31)
        sh_l, sh_r = (0.16, -0.14, 1.17), (-0.16, -0.14, 1.17)
        elbow_l, elbow_r = (0.25, -0.26, 1.05), (-0.25, -0.26, 1.05)
        hip_l, hip_r = (0.13, 0.27, 0.87), (-0.13, 0.27, 0.87)
        knee_l, knee_r = (0.21, 0.00, 0.66), (-0.21, 0.00, 0.66)
        foot_l, foot_r = (0.19, 0.25, 0.42), (-0.19, 0.25, 0.42)

    # Torso & smooth aerodynamic hump
    parts.append(loft("rider_torso", torso_secs, mats["Suit"], col, n_verts=12, subsurf=1))
    parts.append(loft("rider_hump", hump_secs, mats["Suit_Accent"], col, n_verts=10, subsurf=1))

    # Helmet + wraparound visor
    parts.append(add_sphere(
        "rider_helmet", 0.132, head_pos,
        mats["Paint_Primary"], col, segs=16, rings=10, scale=(0.94, 1.12, 0.98),
    ))
    parts.append(add_sphere(
        "rider_visor", 0.128,
        (head_pos[0], head_pos[1] - 0.044, head_pos[2] - 0.006),
        mats["Visor"], col, segs=14, rings=8, scale=(0.88, 0.90, 0.42),
    ))

    # Arms + shoulder/elbow/hand joints
    parts.append(tube("rider_arm_l", [sh_l, elbow_l, grip_l], 0.044, mats["Suit"], col, bevel_res=2, res_u=3))
    parts.append(tube("rider_arm_r", [sh_r, elbow_r, grip_r], 0.044, mats["Suit"], col, bevel_res=2, res_u=3))
    for tag, sh, el, gr in (("l", sh_l, elbow_l, grip_l), ("r", sh_r, elbow_r, grip_r)):
        parts.append(add_sphere(f"rider_sh_{tag}", 0.056, sh, mats["Suit_Accent"], col, segs=8, rings=6))
        parts.append(add_sphere(f"rider_el_{tag}", 0.045, el, mats["Suit"], col, segs=8, rings=6))
        parts.append(add_sphere(f"rider_hand_{tag}", 0.038, gr, mats["Suit_Accent"], col, segs=8, rings=6))

    # Legs + knee slider + boots
    for tag, hip, knee, foot in (("l", hip_l, knee_l, foot_l), ("r", hip_r, knee_r, foot_r)):
        parts.append(tube(f"rider_thigh_{tag}", [hip, knee], 0.064, mats["Suit"], col, bevel_res=2, res_u=2))
        parts.append(add_sphere(f"rider_knee_{tag}", 0.058, knee, mats["Suit_Accent"], col, segs=8, rings=6))
        parts.append(tube(f"rider_shin_{tag}", [knee, foot], 0.048, mats["Suit_Accent"], col, bevel_res=2, res_u=2))
        parts.append(add_box(
            f"rider_boot_{tag}", (0.080, 0.20, 0.075),
            (foot[0], foot[1] - 0.05, foot[2] - 0.02), (0.12, 0.0, 0.0),
            mats["Seat"], col, bevel=0.015,
        ))

    return join_objects(parts, "Rider", col, origin=(0.0, 0.0, 0.0))


def build_bike(spec, scene):
    col_name = f"Bike_{spec['id']}"
    col = ensure_collection(scene, col_name, clear=True)
    mats = make_materials_fresh(spec)

    wb = spec["wheelbase"]
    y_front = -wb * 0.5
    y_rear = wb * 0.5
    is_naked = spec["style"] == "naked"
    is_hyper = spec["style"] == "hyper"
    fs = spec["fairing_scale"] or 1.0
    th = spec["tail_height"]

    # ---- Wheels (separate named objects, origin at axle, Z=0 ground contact) ----
    wheel_f = build_wheel("WheelFront", y_front, 0.062, 10 if is_hyper else 5, True, mats, col)
    wheel_r = build_wheel("WheelRear", y_rear, spec["tyre_rear_w"], 10 if is_hyper else 5, False, mats, col)

    body_parts = []

    # ---- Forks / Triple Clamp / Front Fender ----
    triple_top_y = y_front + 0.24
    triple_top_z = 0.86 if is_naked else 0.83
    fork_dx = 0.112
    for sx in (-fork_dx, fork_dx):
        body_parts.append(tube(
            f"fork_{sx}",
            [(sx, y_front, WHEEL_R), (sx, triple_top_y, triple_top_z)],
            0.022, mats["Chrome"], col, bevel_res=2, res_u=2,
        ))
        body_parts.append(tube(
            f"fork_upper_{sx}",
            [(sx, (y_front + triple_top_y) * 0.48, (WHEEL_R + triple_top_z) * 0.50), (sx, triple_top_y, triple_top_z)],
            0.028, mats["Metal_Dark"], col, bevel_res=2, res_u=2,
        ))
    # Front axle
    body_parts.append(add_cylinder("front_axle", 0.022, 0.26, (0.0, y_front, WHEEL_R), (0, math.pi / 2, 0), mats["Metal_Dark"], col, segs=10))
    body_parts.append(add_box("triple_top", (0.27, 0.085, 0.032), (0.0, triple_top_y, triple_top_z), (0.35, 0, 0), mats["Metal_Dark"], col, bevel=0.008))
    body_parts.append(add_box("triple_bot", (0.27, 0.085, 0.032), (0.0, triple_top_y - 0.08, triple_top_z - 0.18), (0.35, 0, 0), mats["Metal_Dark"], col, bevel=0.008))

    # Sleek front fender hugging front wheel radius
    fender_secs = [
        (y_front - 0.18, 0.13, 0.022, WHEEL_R + 0.27, 3.0),
        (y_front - 0.04, 0.15, 0.026, WHEEL_R + 0.34, 3.0),
        (y_front + 0.10, 0.15, 0.024, WHEEL_R + 0.32, 3.0),
        (y_front + 0.21, 0.12, 0.020, WHEEL_R + 0.22, 3.0),
    ]
    body_parts.append(loft("front_fender", fender_secs, mats["Paint_Primary"], col, n_verts=12, subsurf=1))

    # ---- Swingarm & Rear Hugger ----
    for sx in (-0.132, 0.132):
        body_parts.append(add_box(
            f"swingarm_{sx}", (0.040, wb * 0.44, 0.072),
            (sx, y_rear - wb * 0.20, WHEEL_R + 0.062),
            (-0.18, 0.0, 0.0), mats["Metal_Dark"], col, bevel=0.012,
        ))
    body_parts.append(add_cylinder("rear_axle", 0.026, 0.32, (0.0, y_rear, WHEEL_R), (0, math.pi / 2, 0), mats["Metal_Dark"], col, segs=10))
    hugger_secs = [
        (y_rear - 0.25, 0.19, 0.022, WHEEL_R + 0.19, 3.0),
        (y_rear - 0.13, 0.21, 0.024, WHEEL_R + 0.33, 3.0),
        (y_rear + 0.02, 0.20, 0.020, WHEEL_R + 0.35, 3.0),
    ]
    body_parts.append(loft("rear_hugger", hugger_secs, mats["Metal_Dark"], col, n_verts=10, subsurf=1))

    body_parts.append(tube(
        "monoshock",
        [(0.0, y_rear - 0.35, 0.36), (0.0, y_rear - 0.48, 0.63)],
        0.030, mats["Paint_Primary"], col, bevel_res=2, res_u=2,
    ))

    # ---- Engine & Radiator ----
    eng_w = 0.34 if is_naked else 0.30
    eng_h = 0.38 if is_naked else 0.34
    body_parts.append(add_box(
        "engine_block", (eng_w, 0.48, eng_h),
        (0.0, -0.02, 0.46), (-0.12, 0.0, 0.0),
        mats["Metal_Dark"], col, bevel=0.03,
    ))
    body_parts.append(add_box(
        "engine_head", (eng_w + 0.03, 0.28, 0.14),
        (0.0, -0.14, 0.59), (-0.28, 0.0, 0.0),
        mats["Chrome"] if is_naked else mats["Metal_Dark"], col, bevel=0.02,
    ))
    body_parts.append(add_cylinder(
        "clutch_cover", 0.10, eng_w + 0.035,
        (0.0, 0.05, 0.39), (0, math.pi / 2, 0),
        mats["Metal_Dark"], col, segs=14,
    ))
    body_parts.append(add_box(
        "radiator", (0.32 if is_naked else 0.28, 0.055, 0.22),
        (0.0, y_front + 0.36, 0.49), (-0.28, 0.0, 0.0),
        mats["Metal_Dark"], col, bevel=0.01,
    ))

    # ---- Frame (Trellis or Twin-spar) ----
    if spec["trellis"]:
        tmat = mats[spec["trellis"]]
        for sx in (-0.175, 0.175):
            p_head_t = (sx * 0.72, triple_top_y + 0.02, triple_top_z - 0.05)
            p_head_b = (sx * 0.72, triple_top_y - 0.04, triple_top_z - 0.22)
            p_mid_t = (sx, 0.06, 0.74)
            p_mid_b = (sx, 0.02, 0.56)
            p_piv = (sx * 0.90, 0.24, 0.48)
            p_sub_t = (sx * 0.78, 0.58, th - 0.08)
            body_parts.append(tube(f"trel_ut_{sx}", [p_head_t, p_mid_t, p_piv], 0.017, tmat, col, 2, 2))
            body_parts.append(tube(f"trel_ub_{sx}", [p_head_b, p_mid_b, p_piv], 0.015, tmat, col, 2, 2))
            body_parts.append(tube(f"trel_d1_{sx}", [p_head_t, p_mid_b], 0.012, tmat, col, 2, 2))
            body_parts.append(tube(f"trel_d2_{sx}", [p_head_b, p_mid_t], 0.012, tmat, col, 2, 2))
            body_parts.append(tube(f"trel_sub_{sx}", [p_mid_t, p_sub_t], 0.014, tmat, col, 2, 2))
    else:
        for sx in (-0.175, 0.175):
            body_parts.append(tube(
                f"spar_{sx}",
                [(sx * 0.7, triple_top_y + 0.02, triple_top_z - 0.06), (sx, 0.02, 0.69), (sx * 0.85, 0.24, 0.46)],
                0.024, mats["Metal_Dark"], col, 2, 2,
            ))

    # Footpegs
    for sx in (-0.20, 0.20):
        body_parts.append(add_cylinder(
            f"peg_{sx}", 0.013, 0.085,
            (sx, 0.25 if not is_naked else 0.16, 0.40),
            (0, math.pi / 2, 0), mats["Chrome"], col, segs=8,
        ))

    # ---- Sculpted Fuel Tank (crisper superbike creases) ----
    tank_secs = [
        (triple_top_y + 0.05, 0.25 * fs, 0.13, 0.84, 3.2),
        (-0.20, 0.36 * fs, 0.22, 0.89, 3.2),
        (-0.02, 0.34 * fs, 0.22, 0.91, 3.0),
        (0.14, 0.24 * fs, 0.15, 0.82, 3.0),
    ]
    body_parts.append(loft("fuel_tank", tank_secs, mats["Paint_Primary"], col, n_verts=16, subsurf=1))

    # ---- Seat ----
    seat_secs = [
        (0.10, 0.23, 0.055, 0.75, 3.2),
        (0.26, 0.27, 0.070, 0.76, 3.2),
        (0.42, 0.24, 0.070, 0.79, 3.2),
    ]
    body_parts.append(loft("rider_seat", seat_secs, mats["Seat"], col, n_verts=12, subsurf=1))

    # ---- Sleek Sharp Tail Unit ----
    tail_end_y = y_rear + (0.06 if not is_naked else -0.05)
    tail_half_w = 0.125 if not is_naked else 0.115
    tail_secs = [
        (0.32, 0.27, 0.12, 0.76, 3.4),
        (0.50, tail_half_w * 2.0, 0.14, th - 0.03, 3.4),
        (tail_end_y - 0.08, tail_half_w * 1.55, 0.10, th + 0.02, 3.2),
        (tail_end_y, 0.08, 0.045, th + 0.05, 3.0),
    ]
    body_parts.append(loft("tail_unit", tail_secs, mats["Paint_Secondary"], col, n_verts=14, subsurf=1))

    body_parts.append(add_box(
        "pillion_pad", (0.16, 0.20, 0.035),
        (0.0, 0.55, th + 0.04), (-0.18, 0.0, 0.0),
        mats["Seat"], col, bevel=0.010,
    ))
    body_parts.append(add_box(
        "brake_light", (0.13, 0.04, 0.048),
        (0.0, tail_end_y + 0.002, th + 0.032), (-0.26, 0.0, 0.0),
        mats["BrakeLight"], col, bevel=0.006,
    ))

    # Tail number anchors
    add_empty("NumberTailL", (tail_half_w + 0.005, 0.55, th - 0.02), col)
    add_empty("NumberTailR", (-(tail_half_w + 0.005), 0.55, th - 0.02), col)

    # ---- Handlebars ----
    if is_naked:
        grip_l = (0.37, triple_top_y + 0.06, 0.98)
        grip_r = (-0.37, triple_top_y + 0.06, 0.98)
        bar_pts = [grip_l, (0.18, triple_top_y + 0.02, 0.97), (0.0, triple_top_y + 0.01, 0.95), (-0.18, triple_top_y + 0.02, 0.97), grip_r]
        body_parts.append(tube("handlebar", bar_pts, 0.013, mats["Metal_Dark"], col, 2, 2))
    else:
        grip_l = (0.31, triple_top_y + 0.06, 0.85)
        grip_r = (-0.31, triple_top_y + 0.06, 0.85)
        body_parts.append(tube("clipon_l", [(fork_dx, triple_top_y, triple_top_z - 0.02), grip_l], 0.013, mats["Metal_Dark"], col, 2, 2))
        body_parts.append(tube("clipon_r", [(-fork_dx, triple_top_y, triple_top_z - 0.02), grip_r], 0.013, mats["Metal_Dark"], col, 2, 2))

    body_parts.append(add_box(
        "tft_dash", (0.14, 0.02, 0.075),
        (0.0, triple_top_y - 0.13, triple_top_z + (0.08 if is_naked else 0.07)),
        (-0.55, 0.0, 0.0), mats["Metal_Dark"], col, bevel=0.005,
    ))

    # ---- Fairing / Headlight / Windscreen / Winglets ----
    if is_naked:
        hl_y = y_front + 0.10
        hl_z = 0.83
        body_parts.append(add_box("hl_cowl", (0.21, 0.16, 0.19), (0.0, hl_y + 0.04, hl_z + 0.02), (0.22, 0, 0), mats["Metal_Dark"], col, bevel=0.03))
        body_parts.append(add_cylinder("hl_proj", 0.062, 0.065, (0.0, hl_y - 0.04, hl_z), (math.pi / 2, 0, 0), mats["Headlight"], col, segs=16))
        for sx in (-0.08, 0.08):
            body_parts.append(add_box(f"drl_{sx}", (0.055, 0.025, 0.015), (sx, hl_y - 0.035, hl_z + 0.062), (0, 0.30 * (-1 if sx > 0 else 1), 0), mats["Headlight"], col))
        add_empty("NumberNose", (0.0, hl_y - 0.055, hl_z + 0.15), col)
    else:
        nose_tip_y = y_front - 0.06 * fs
        # Sharp aerodynamic sport fairing nose
        nose_secs = [
            (nose_tip_y, 0.18 * fs, 0.10 * fs, 0.75, 3.6),
            (nose_tip_y + 0.13, 0.34 * fs, 0.22 * fs, 0.81, 3.6),
            (nose_tip_y + 0.32, 0.42 * fs, 0.29 * fs, 0.84, 3.4),
            (triple_top_y + 0.14, 0.40 * fs, 0.25 * fs, 0.79, 3.2),
        ]
        body_parts.append(loft("front_fairing", nose_secs, mats["Paint_Primary"], col, n_verts=16, subsurf=1))

        # Sleek sculpted side fairings hugging the engine tightly
        for sx in (-1, 1):
            sf_secs = [
                (y_front + 0.20, 0.042, 0.24 * fs, 0.56, 3.4),
                (-0.18, 0.054, 0.36 * fs, 0.55, 3.4),
                (0.08, 0.048, 0.30 * fs, 0.51, 3.4),
                (0.24, 0.034, 0.18, 0.43, 3.0),
            ]
            sf = loft(f"side_fairing_{sx}", sf_secs, mats["Paint_Secondary"], col, n_verts=12, subsurf=1, loc=(sx * 0.172 * fs, 0.0, 0.0))
            body_parts.append(sf)

        # Compact sleek belly pan
        belly_secs = [
            (y_front + 0.28, 0.30 * fs, 0.09, 0.28, 3.6),
            (-0.08, 0.33 * fs, 0.10, 0.26, 3.6),
            (0.20, 0.28 * fs, 0.08, 0.28, 3.6),
        ]
        body_parts.append(loft("belly_pan", belly_secs, mats["Paint_Secondary"], col, n_verts=12, subsurf=1))

        # Clear tinted curved windscreen
        ws_secs = [
            (nose_tip_y + 0.06, 0.19 * fs, 0.016, 0.85, 3.2),
            (nose_tip_y + 0.22, 0.27 * fs, 0.016, 0.99, 3.2),
            (nose_tip_y + 0.38, 0.30 * fs, 0.016, 1.07, 3.2),
        ]
        body_parts.append(loft("windscreen", ws_secs, mats["Glass"], col, n_verts=12, subsurf=1))

        # Headlight variants recessed into nose
        hl_y = nose_tip_y + 0.018
        hl_type = spec["headlight"]
        if hl_type in ("twin", "twin_small", "twin_sharp", "twin_slim", "twin_intake"):
            w = 0.070 if hl_type == "twin_small" else (0.095 if hl_type == "twin_sharp" else 0.085)
            h = 0.026 if hl_type == "twin_slim" else 0.038
            for sx in (-0.082 * fs, 0.082 * fs):
                body_parts.append(add_box(f"hl_{sx}", (w, 0.026, h), (sx, hl_y + 0.02, 0.76), (0.34, 0, 0.22 * (-1 if sx > 0 else 1)), mats["Headlight"], col, bevel=0.005))
            if hl_type == "twin_intake" or spec["ram_air"]:
                body_parts.append(add_box("ram_air_duct", (0.075, 0.06, 0.048), (0.0, hl_y + 0.01, 0.74), (0.2, 0, 0), mats["Metal_Dark"], col, bevel=0.006))
        elif hl_type == "stacked":
            body_parts.append(add_box("hl_top", (0.085, 0.026, 0.042), (0.0, hl_y + 0.02, 0.79), (0.32, 0, 0), mats["Headlight"], col, bevel=0.006))
            body_parts.append(add_box("hl_bot", (0.065, 0.026, 0.036), (0.0, hl_y + 0.012, 0.73), (0.32, 0, 0), mats["Headlight"], col, bevel=0.006))
        elif hl_type == "triple":
            body_parts.append(add_box("hl_c", (0.062, 0.026, 0.044), (0.0, hl_y + 0.01, 0.75), (0.32, 0, 0), mats["Headlight"], col, bevel=0.006))
            for sx in (-0.095 * fs, 0.095 * fs):
                body_parts.append(add_box(f"hl_{sx}", (0.072, 0.026, 0.038), (sx, hl_y + 0.024, 0.77), (0.32, 0, 0.22 * (-1 if sx > 0 else 1)), mats["Headlight"], col, bevel=0.006))
        elif hl_type == "single_ram":
            body_parts.append(add_cylinder("hl_center", 0.050, 0.05, (0.0, hl_y + 0.008, 0.75), (math.pi / 2, 0, 0), mats["Headlight"], col, segs=16))
            for sx in (-0.125 * fs, 0.125 * fs):
                body_parts.append(add_box(f"ram_h2_{sx}", (0.075, 0.10, 0.056), (sx, hl_y + 0.07, 0.77), (0.14, 0, 0), mats["Metal_Dark"], col, bevel=0.008))

        # Sculpted aerodynamic winglets hugging fairing shoulders
        wing_type = spec["winglets"]
        if wing_type:
            wmat = mats["Metal_Dark"] if wing_type == "carbon" else (mats["Chrome"] if wing_type == "hyper" else mats["Paint_Secondary"])
            span = 0.14 if wing_type == "hyper" else 0.10
            chord = 0.18 if wing_type == "hyper" else 0.13
            for sx in (-1, 1):
                wx = sx * (0.185 * fs + span * 0.42)
                body_parts.append(add_box(
                    f"winglet_{sx}", (span, chord, 0.016),
                    (wx, nose_tip_y + 0.24, 0.75),
                    (0.18, sx * 0.20, sx * -0.14),
                    wmat, col, bevel=0.004,
                ))
                if wing_type == "hyper":
                    body_parts.append(add_box(
                        f"winglet_fin_{sx}", (0.016, 0.12, 0.08),
                        (sx * (0.185 * fs + span * 0.85), nose_tip_y + 0.26, 0.785),
                        (0.12, 0, 0), mats["Chrome"], col, bevel=0.004,
                    ))

        add_empty("NumberNose", (0.0, nose_tip_y - 0.010, 0.84), col)

    # ---- Exhaust System + Anchors ----
    ex_type = spec["exhaust"]
    if ex_type == "underbelly_short" or ex_type == "underbelly":
        tip_y = 0.40 if ex_type == "underbelly_short" else 0.54
        body_parts.append(tube("ex_hdr", [(0.08, -0.18, 0.34), (0.13, 0.08, 0.24), (0.17, tip_y - 0.10, 0.28)], 0.026, mats["Chrome"], col, 2, 3))
        body_parts.append(tube("ex_can", [(0.17, tip_y - 0.12, 0.28), (0.19, tip_y, 0.31)], 0.044, mats["Metal_Dark"], col, 3, 2))
        body_parts.append(add_cylinder("ex_tip", 0.034, 0.04, (0.19, tip_y + 0.01, 0.31), (math.pi / 2 - 0.18, 0, 0), mats["Chrome"], col, segs=12))
        add_empty("ExhaustL", (0.22, tip_y + 0.03, 0.31), col)
        add_empty("ExhaustR", (0.16, tip_y + 0.03, 0.31), col)
    else:
        can_r = 0.062 if ex_type == "side_big" else (0.044 if ex_type == "side_short" else 0.052)
        tip_y = y_rear + (0.04 if ex_type == "side_big" else (-0.09 if ex_type == "side_short" else -0.02))
        tip_z = 0.60 if ex_type == "side_big" else (0.49 if ex_type == "side_short" else 0.56)
        body_parts.append(tube(
            "ex_hdr",
            [(0.09, -0.16, 0.33), (0.16, 0.10, 0.27), (0.22, 0.34, 0.39), (0.24, tip_y - 0.26, tip_z - 0.08)],
            0.028, mats["Chrome"], col, 2, 3,
        ))
        body_parts.append(tube(
            "ex_can",
            [(0.24, tip_y - 0.26, tip_z - 0.08), (0.25, tip_y, tip_z)],
            can_r, mats["Metal_Dark"] if not is_hyper else mats["Chrome"], col, 3, 2,
        ))
        body_parts.append(add_cylinder(
            "ex_cap", can_r * 0.78, 0.045,
            (0.25, tip_y + 0.015, tip_z + 0.005),
            (math.pi / 2 - 0.26, 0, 0), mats["Metal_Dark"], col, segs=12,
        ))
        add_empty("ExhaustL", (0.28, tip_y + 0.04, tip_z + 0.01), col)
        add_empty("ExhaustR", (0.22, tip_y + 0.04, tip_z + 0.01), col)

    body_obj = join_objects(body_parts, "BikeBody", col, origin=(0.0, 0.0, 0.0))
    rider_obj = build_rider(spec, wb, grip_l, grip_r, mats, col)

    return col, [wheel_f, wheel_r, body_obj, rider_obj], mats


def setup_studio(scene):
    env_col = ensure_collection(scene, "StudioEnv", clear=True)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=50.0)
    mesh = bpy.data.meshes.new("StudioGround")
    bm.to_mesh(mesh)
    bm.free()
    gobj = bpy.data.objects.new("StudioGround", mesh)
    gmat = bpy.data.materials.get("StudioGroundMat")
    if gmat is None:
        gmat = bpy.data.materials.new("StudioGroundMat")
    if not gmat.node_tree:
        gmat.use_nodes = True
    bsdf = gmat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.14, 0.16, 0.19, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.72
    gobj.data.materials.append(gmat)
    link_only(gobj, env_col)

    sun_d = bpy.data.lights.new("MotoSun", type="SUN")
    sun_d.energy = 3.2
    sun_d.color = (1.0, 0.96, 0.88)
    sun = bpy.data.objects.new("MotoSun", sun_d)
    sun.rotation_euler = (math.radians(52), math.radians(15), math.radians(-38))
    link_only(sun, env_col)

    fill_d = bpy.data.lights.new("MotoFill", type="AREA")
    fill_d.energy = 200.0
    fill_d.size = 6.0
    fill_d.color = (0.80, 0.90, 1.0)
    fill = bpy.data.objects.new("MotoFill", fill_d)
    fill.location = (-6.0, -5.0, 4.5)
    fill.rotation_euler = (Vector((0.0, 0.0, 0.7)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    link_only(fill, env_col)

    cam_d = bpy.data.cameras.new("MotoCam")
    cam_d.lens = 45.0
    cam = bpy.data.objects.new("MotoCam", cam_d)
    link_only(cam, env_col)
    scene.camera = cam
    return cam


def point_camera(cam, loc, target, lens=45.0):
    cam.location = Vector(loc)
    cam.data.lens = lens
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()


def clear_all_selection_in_scene(scene):
    for obj in scene.objects:
        obj.select_set(False)
    for obj in bpy.data.objects:
        try:
            obj.select_set(False)
        except RuntimeError:
            pass


ARAZI_SPECS = [
    # Stark
    {"id": "stark_varg_mx",      "name": "Stark Varg MX",           "style": "dirt",      "electric": True,  "wheelbase": 1.48, "livery": {"primary": "#f2f4f7", "secondary": "#16191e", "rim": "#1a1d24"}},
    {"id": "stark_varg_ex",      "name": "Stark Varg EX",           "style": "dirt",      "electric": True,  "wheelbase": 1.48, "livery": {"primary": "#181b22", "secondary": "#f2f4f7", "rim": "#20242c"}},
    {"id": "stark_varg_sm",      "name": "Stark Varg SM",           "style": "supermoto", "electric": True,  "wheelbase": 1.46, "livery": {"primary": "#f2f4f7", "secondary": "#ff5500", "rim": "#ff5500"}},
    # Sur-Ron
    {"id": "surron_hyper_bee",   "name": "Sur-Ron Hyper Bee",       "style": "pit",       "electric": True,  "wheelbase": 1.18, "livery": {"primary": "#181c24", "secondary": "#00aaff", "rim": "#00aaff"}},
    {"id": "surron_lbs",         "name": "Sur-Ron Light Bee S",     "style": "dirt",      "electric": True,  "wheelbase": 1.24, "livery": {"primary": "#6f7885", "secondary": "#181b20", "rim": "#1a1d24"}},
    {"id": "surron_lbx",         "name": "Sur-Ron Light Bee X",     "style": "dirt",      "electric": True,  "wheelbase": 1.26, "livery": {"primary": "#1a1e24", "secondary": "#8b94a3", "rim": "#181b22"}},
    {"id": "surron_ultra_bee",   "name": "Sur-Ron Ultra Bee",       "style": "dirt",      "electric": True,  "wheelbase": 1.38, "livery": {"primary": "#6e7682", "secondary": "#ff6a00", "rim": "#ff6a00"}},
    {"id": "surron_storm_bee",   "name": "Sur-Ron Storm Bee",       "style": "dirt",      "electric": True,  "wheelbase": 1.43, "livery": {"primary": "#1a1d24", "secondary": "#e02424", "rim": "#e02424"}},
    # Talaria
    {"id": "talaria_xxx",        "name": "Talaria XXX",             "style": "dirt",      "electric": True,  "wheelbase": 1.24, "livery": {"primary": "#69727f", "secondary": "#ff6a00", "rim": "#ff6a00"}},
    {"id": "talaria_sting_mx4",  "name": "Talaria Sting R MX4",     "style": "dirt",      "electric": True,  "wheelbase": 1.25, "livery": {"primary": "#181b21", "secondary": "#ff7300", "rim": "#22262e"}},
    {"id": "talaria_sting_mx5",  "name": "Talaria Sting MX5 Pro",   "style": "dirt",      "electric": True,  "wheelbase": 1.28, "livery": {"primary": "#6f7782", "secondary": "#ff6600", "rim": "#ff6600"}},
    {"id": "talaria_komodo",     "name": "Talaria Komodo",          "style": "dirt",      "electric": True,  "wheelbase": 1.42, "livery": {"primary": "#171a20", "secondary": "#ff5e00", "rim": "#1e222b"}},
    {"id": "talaria_dragon",     "name": "Talaria Dragon",          "style": "dirt",      "electric": True,  "wheelbase": 1.42, "livery": {"primary": "#5e6673", "secondary": "#14171c", "rim": "#9aa6b8"}},
    # KAYO (gas)
    {"id": "kayo_tsd110",        "name": "KAYO TSD 110",            "style": "pit",       "electric": False, "wheelbase": 1.16, "livery": {"primary": "#d9261c", "secondary": "#f2f4f7", "rim": "#1e222a"}},
    {"id": "kayo_tt125",         "name": "KAYO TT125",              "style": "pit",       "electric": False, "wheelbase": 1.22, "livery": {"primary": "#d9261c", "secondary": "#171a20", "rim": "#c0c8d2"}},
    {"id": "kayo_k1",            "name": "KAYO K1 250",             "style": "dirt",      "electric": False, "wheelbase": 1.38, "livery": {"primary": "#e02424", "secondary": "#f2f4f7", "rim": "#1b1f26"}},
    {"id": "kayo_k2",            "name": "KAYO K2 250",             "style": "dirt",      "electric": False, "wheelbase": 1.40, "livery": {"primary": "#f2f4f7", "secondary": "#d9261c", "rim": "#d9261c"}},
    {"id": "kayo_t4",            "name": "KAYO T4 250",             "style": "dirt",      "electric": False, "wheelbase": 1.43, "livery": {"primary": "#d9261c", "secondary": "#181b21", "rim": "#1b1f26"}},
    {"id": "kayo_k6",            "name": "KAYO K6 250",             "style": "dirt",      "electric": False, "wheelbase": 1.48, "livery": {"primary": "#e02424", "secondary": "#f2f4f7", "rim": "#c0c8d2"}},
    {"id": "kayo_kt250",         "name": "KAYO KT250 2T",           "style": "dirt",      "electric": False, "wheelbase": 1.48, "livery": {"primary": "#f2f4f7", "secondary": "#e02424", "rim": "#1a1e24"}},
    # E-Ride Pro
    {"id": "eride_pro_s",        "name": "E-Ride Pro Pro-S",        "style": "dirt",      "electric": True,  "wheelbase": 1.25, "livery": {"primary": "#171b22", "secondary": "#00c9b7", "rim": "#00c9b7"}},
    {"id": "eride_pro_ss",       "name": "E-Ride Pro Pro-SS 3.0",   "style": "dirt",      "electric": True,  "wheelbase": 1.27, "livery": {"primary": "#14181f", "secondary": "#00e5cc", "rim": "#1f252f"}},
    {"id": "eride_pro_40",       "name": "E-Ride Pro Pro 4.0",      "style": "dirt",      "electric": True,  "wheelbase": 1.29, "livery": {"primary": "#5c6673", "secondary": "#00d9c5", "rim": "#00d9c5"}},
    {"id": "eride_pro_sr",       "name": "E-Ride Pro Pro-SR",       "style": "dirt",      "electric": True,  "wheelbase": 1.32, "livery": {"primary": "#161a21", "secondary": "#27d95b", "rim": "#27d95b"}},
    # Segway
    {"id": "segway_x160",        "name": "Segway X160",             "style": "pit",       "electric": True,  "wheelbase": 1.20, "livery": {"primary": "#7a8391", "secondary": "#ff5c00", "rim": "#22262e"}},
    {"id": "segway_x260",        "name": "Segway X260",             "style": "dirt",      "electric": True,  "wheelbase": 1.26, "livery": {"primary": "#636c7a", "secondary": "#ff5c00", "rim": "#ff5c00"}},
    # 79Bike
    {"id": "bike79_falcon_m",    "name": "79Bike Falcon M",         "style": "dirt",      "electric": True,  "wheelbase": 1.26, "livery": {"primary": "#15191f", "secondary": "#34d146", "rim": "#1d222b"}},
    {"id": "bike79_falcon_pro",  "name": "79Bike Falcon Pro",       "style": "dirt",      "electric": True,  "wheelbase": 1.27, "livery": {"primary": "#13171d", "secondary": "#2ee56e", "rim": "#2ee56e"}},
    # Rfn
    {"id": "rfn_ares_rally",     "name": "Rfn Ares Rally",          "style": "dirt",      "electric": True,  "wheelbase": 1.35, "livery": {"primary": "#181b21", "secondary": "#e02424", "rim": "#1f232b"}},
    {"id": "rfn_ares_rally_pro", "name": "Rfn Ares Rally Pro",      "style": "dirt",      "electric": True,  "wheelbase": 1.35, "livery": {"primary": "#f2f4f7", "secondary": "#e02424", "rim": "#e02424"}},
]

ALL_SPECS = BIKE_SPECS + ARAZI_SPECS


def build_dirt_rider(grip_l, grip_r, mats, col, s=1.0):
    """Adult upright motocross rider (keeps adult proportions even on pit bikes)."""
    parts = []
    seat_z = 0.88 * (0.86 if s < 1.0 else 1.0)
    torso_secs = [
        (0.20, 0.27, 0.19, seat_z, 2.2),
        (0.14, 0.30, 0.22, seat_z + 0.16, 2.2),
        (0.06, 0.36, 0.23, seat_z + 0.36, 2.1),
        (0.02, 0.32, 0.18, seat_z + 0.50, 2.1),
    ]
    hump_secs = [
        (0.18, 0.14, 0.05, seat_z + 0.34, 2.1),
        (0.14, 0.16, 0.07, seat_z + 0.43, 2.1),
        (0.11, 0.12, 0.04, seat_z + 0.49, 2.1),
    ]
    head_pos = (0.0, -0.02, seat_z + 0.65)
    sh_l, sh_r = (0.17, 0.04, seat_z + 0.45), (-0.17, 0.04, seat_z + 0.45)
    elbow_l, elbow_r = (0.31, -0.14, seat_z + 0.32), (-0.31, -0.14, seat_z + 0.32)
    hip_l, hip_r = (0.13, 0.18, seat_z), (-0.13, 0.18, seat_z)
    knee_l, knee_r = (0.21, -0.06, seat_z - 0.18), (-0.21, -0.06, seat_z - 0.18)
    foot_l, foot_r = (0.19, 0.08, 0.38 * s), (-0.19, 0.08, 0.38 * s)

    parts.append(loft("rider_torso", torso_secs, mats["Suit"], col, n_verts=10, subsurf=0))
    parts.append(loft("rider_hump", hump_secs, mats["Suit_Accent"], col, n_verts=8, subsurf=0))
    parts.append(add_sphere("rider_helmet", 0.132, head_pos, mats["Paint_Primary"], col, segs=12, rings=8, scale=(0.94, 1.12, 0.98)))
    parts.append(add_sphere("rider_visor", 0.128, (0.0, head_pos[1] - 0.045, head_pos[2] - 0.008), mats["Visor"], col, segs=10, rings=6, scale=(0.88, 0.88, 0.40)))
    # MX helmet peak (attached flush to helmet brow)
    parts.append(add_box("rider_peak", (0.14, 0.11, 0.018), (0.0, head_pos[1] - 0.105, head_pos[2] + 0.055), (-0.12, 0, 0), mats["Paint_Secondary"], col))

    parts.append(tube("rider_arm_l", [sh_l, elbow_l, grip_l], 0.042, mats["Suit"], col, bevel_res=1, res_u=2))
    parts.append(tube("rider_arm_r", [sh_r, elbow_r, grip_r], 0.042, mats["Suit"], col, bevel_res=1, res_u=2))
    for tag, sh, gr in (("l", sh_l, grip_l), ("r", sh_r, grip_r)):
        parts.append(add_sphere(f"rider_sh_{tag}", 0.052, sh, mats["Suit_Accent"], col, segs=6, rings=5))
        parts.append(add_sphere(f"rider_hand_{tag}", 0.036, gr, mats["Suit_Accent"], col, segs=6, rings=5))

    for tag, hip, knee, foot in (("l", hip_l, knee_l, foot_l), ("r", hip_r, knee_r, foot_r)):
        parts.append(tube(f"rider_thigh_{tag}", [hip, knee], 0.060, mats["Suit"], col, bevel_res=1, res_u=1))
        parts.append(add_sphere(f"rider_knee_{tag}", 0.052, knee, mats["Suit_Accent"], col, segs=6, rings=5))
        parts.append(tube(f"rider_shin_{tag}", [knee, foot], 0.045, mats["Suit_Accent"], col, bevel_res=1, res_u=1))
        parts.append(add_box(f"rider_boot_{tag}", (0.078, 0.19, 0.075), (foot[0], foot[1] - 0.04, foot[2] - 0.02), (0.10, 0, 0), mats["Seat"], col))

    return join_objects(parts, "Rider", col, origin=(0.0, 0.0, 0.0))


def build_dirt_bike(spec, scene):
    """Procedural off-road bike builder for styles: dirt, pit, supermoto (<=7k tris)."""
    col_name = f"Bike_{spec['id']}"
    col = ensure_collection(scene, col_name, clear=True)
    mats = make_materials_fresh(spec)

    style = spec["style"]
    is_pit = style == "pit"
    is_sm = style == "supermoto"
    is_elec = spec.get("electric", True)
    s = 0.80 if is_pit else 1.0

    if is_sm:
        rf, rr = 0.31, 0.31
        tw_f, tw_r = 0.060, 0.078
        knobby = False
    elif is_pit:
        rf, rr = 0.27, 0.25
        tw_f, tw_r = 0.046, 0.054
        knobby = True
    else:
        rf, rr = 0.36, 0.34
        tw_f, tw_r = 0.048, 0.060
        knobby = True

    wb = spec["wheelbase"]
    y_front = -wb * 0.5
    y_rear = wb * 0.5

    # Wheels: 16 thin wire spokes, origin at axle, Z=0 ground contact
    wheel_f = build_wheel("WheelFront", y_front, tw_f, 16, is_sm, mats, col,
                          radius=rf, thin_spokes=True, knobby=knobby, maj_segs=20, min_segs=8)
    wheel_r = build_wheel("WheelRear", y_rear, tw_r, 16, False, mats, col,
                          radius=rr, thin_spokes=True, knobby=knobby, maj_segs=20, min_segs=8)

    body_parts = []
    head_y = y_front + 0.28 * s
    head_z = (0.96 if not is_sm else 0.90) * s
    fork_dx = 0.105 * s
    fork_mat = mats["Chrome"] if is_elec else mats["Paint_Secondary"]

    # Long USD forks
    for sx in (-fork_dx, fork_dx):
        body_parts.append(tube(f"fork_lo_{sx}", [(sx, y_front, rf), (sx, head_y, head_z)], 0.020 * s, mats["Chrome"], col, bevel_res=1, res_u=1))
        body_parts.append(tube(f"fork_up_{sx}", [(sx, (y_front + head_y) * 0.45, (rf + head_z) * 0.45), (sx, head_y, head_z)], 0.026 * s, fork_mat, col, bevel_res=1, res_u=1))

    body_parts.append(add_cylinder("f_axle", 0.018 * s, 0.24 * s, (0, y_front, rf), (0, math.pi / 2, 0), mats["Metal_Dark"], col, segs=8))
    body_parts.append(add_box("tc_top", (0.24 * s, 0.07 * s, 0.028 * s), (0, head_y, head_z), (0.38, 0, 0), mats["Metal_Dark"], col))
    body_parts.append(add_box("tc_bot", (0.24 * s, 0.07 * s, 0.028 * s), (0, head_y - 0.08 * s, head_z - 0.22 * s), (0.38, 0, 0), mats["Metal_Dark"], col))

    # High upswept beak front fender (lower & compact on supermoto)
    fender_z = rf + (0.23 if is_sm else 0.34) * s
    fender_secs = [
        (y_front - 0.24 * s, 0.11 * s, 0.018, fender_z + 0.03 * s, 3.0),
        (y_front - 0.02 * s, 0.14 * s, 0.022, fender_z, 3.0),
        (y_front + 0.20 * s, 0.13 * s, 0.020, fender_z - 0.04 * s, 3.0),
    ]
    body_parts.append(loft("mx_fender_f", fender_secs, mats["Paint_Primary"], col, n_verts=8, subsurf=0))

    # White/light front number plate & headlight hint
    plate_y = y_front + 0.15 * s
    plate_z = head_z - 0.04 * s
    body_parts.append(add_box("num_plate_f", (0.20 * s, 0.028, 0.22 * s), (0, plate_y, plate_z), (0.34, 0, 0), mats["Chrome"] if is_sm else mats["Paint_Secondary"], col))
    body_parts.append(add_box("mx_hl_strip", (0.14 * s, 0.025, 0.032 * s), (0, plate_y - 0.018, plate_z - 0.09 * s), (0.34, 0, 0), mats["Headlight"], col))
    add_empty("NumberNose", (0.0, plate_y - 0.026, plate_z + 0.01), col)

    # Wide handlebar with crossbar
    grip_l = (0.40 * s, head_y + 0.04 * s, head_z + 0.12 * s)
    grip_r = (-0.40 * s, head_y + 0.04 * s, head_z + 0.12 * s)
    bar_pts = [grip_l, (0.18 * s, head_y + 0.01, head_z + 0.08 * s), (-0.18 * s, head_y + 0.01, head_z + 0.08 * s), grip_r]
    body_parts.append(tube("mx_bar", bar_pts, 0.013, mats["Metal_Dark"], col, bevel_res=1, res_u=1))
    body_parts.append(tube("mx_crossbar", [(0.22 * s, head_y + 0.025, head_z + 0.115 * s), (-0.22 * s, head_y + 0.025, head_z + 0.115 * s)], 0.008, mats["Paint_Primary"], col, bevel_res=1, res_u=1))

    # Tall slim twin-cradle frame
    for sx in (-0.115 * s, 0.115 * s):
        body_parts.append(tube(f"fr_top_{sx}", [(0, head_y + 0.02, head_z - 0.06), (sx, 0.02, 0.72 * s), (sx, 0.22 * s, 0.44 * s)], 0.018 * s, mats["Metal_Dark"], col, 1, 1))
        body_parts.append(tube(f"fr_dn_{sx}", [(0, head_y - 0.04, head_z - 0.22 * s), (sx, -0.14 * s, 0.34 * s), (sx, 0.22 * s, 0.38 * s)], 0.016 * s, mats["Metal_Dark"], col, 1, 1))
        body_parts.append(tube(f"fr_sub_{sx}", [(sx, 0.08 * s, 0.74 * s), (sx * 0.9, y_rear - 0.06, 0.88 * s)], 0.014 * s, mats["Metal_Dark"], col, 1, 1))

    # Swingarm & monoshock
    for sx in (-0.12 * s, 0.12 * s):
        body_parts.append(add_box(f"sw_{sx}", (0.032 * s, wb * 0.42, 0.058 * s), (sx, y_rear - wb * 0.20, rr + 0.055 * s), (-0.16, 0, 0), mats["Metal_Dark"], col))
    body_parts.append(add_cylinder("r_axle", 0.020 * s, 0.28 * s, (0, y_rear, rr), (0, math.pi / 2, 0), mats["Metal_Dark"], col, segs=8))
    body_parts.append(tube("shock", [(0, y_rear - 0.30 * s, rr + 0.02), (0, 0.16 * s, 0.72 * s)], 0.028 * s, mats["Paint_Secondary"], col, 1, 1))

    # Powertrain: Electric (battery box + motor cylinder, no exhaust) vs Gas (KAYO engine + high silencer)
    if is_elec:
        body_parts.append(add_box("batt_box", (0.20 * s, 0.34 * s, 0.38 * s), (0, -0.08 * s, 0.54 * s), (-0.18, 0, 0), mats["Metal_Dark"], col))
        body_parts.append(add_cylinder("e_motor", 0.095 * s, 0.24 * s, (0, 0.10 * s, 0.38 * s), (0, math.pi / 2, 0), mats["Chrome"], col, segs=12))
        add_empty("ExhaustL", (0.03, y_rear + 0.10 * s, 0.84 * s), col)
        add_empty("ExhaustR", (-0.03, y_rear + 0.10 * s, 0.84 * s), col)
    else:
        body_parts.append(add_box("gas_eng", (0.22 * s, 0.36 * s, 0.30 * s), (0, -0.02 * s, 0.44 * s), (-0.10, 0, 0), mats["Metal_Dark"], col))
        body_parts.append(add_box("gas_cyl", (0.16 * s, 0.16 * s, 0.20 * s), (0, -0.10 * s, 0.58 * s), (-0.24, 0, 0), mats["Chrome"], col))
        tip_y = y_rear + 0.02
        tip_z = 0.82 * s
        body_parts.append(tube("mx_hdr", [(0.08 * s, -0.16 * s, 0.48 * s), (0.16 * s, 0.02, 0.50 * s), (0.18 * s, 0.28 * s, 0.66 * s), (0.17 * s, tip_y - 0.22 * s, tip_z - 0.06 * s)], 0.020 * s, mats["Chrome"], col, 1, 2))
        body_parts.append(tube("mx_sil", [(0.17 * s, tip_y - 0.24 * s, tip_z - 0.06 * s), (0.17 * s, tip_y, tip_z)], 0.042 * s, mats["Metal_Dark"], col, 2, 1))
        body_parts.append(add_cylinder("mx_tip", 0.030 * s, 0.04, (0.17 * s, tip_y + 0.015, tip_z), (math.pi / 2 - 0.2, 0, 0), mats["Chrome"], col, segs=10))
        add_empty("ExhaustL", (0.20 * s, tip_y + 0.04, tip_z), col)
        add_empty("ExhaustR", (0.14 * s, tip_y + 0.04, tip_z), col)

    # Footpegs
    for sx in (-0.18 * s, 0.18 * s):
        body_parts.append(add_cylinder(f"peg_{sx}", 0.012, 0.08, (sx, 0.08 * s, 0.36 * s), (0, math.pi / 2, 0), mats["Chrome"], col, segs=6))

    # Slim fuel tank / top cover + flanking radiator shrouds
    tank_secs = [
        (head_y + 0.04, 0.19 * s, 0.11 * s, 0.84 * s, 3.0),
        (-0.08 * s, 0.24 * s, 0.14 * s, 0.86 * s, 3.0),
        (0.14 * s, 0.18 * s, 0.10 * s, 0.82 * s, 3.0),
    ]
    body_parts.append(loft("mx_tank", tank_secs, mats["Paint_Primary"], col, n_verts=8, subsurf=0))
    for sx in (-1, 1):
        sh_secs = [
            (head_y + 0.06, 0.032, 0.18 * s, 0.72 * s, 3.4),
            (-0.14 * s, 0.038, 0.22 * s, 0.73 * s, 3.4),
            (0.06 * s, 0.028, 0.12 * s, 0.74 * s, 3.0),
        ]
        body_parts.append(loft(f"shroud_{sx}", sh_secs, mats["Paint_Primary"], col, n_verts=8, subsurf=0, loc=(sx * 0.135 * s, 0, 0)))

    # Long flat motocross seat
    seat_secs = [
        (-0.02 * s, 0.17 * s, 0.055, 0.84 * s, 3.0),
        (0.24 * s, 0.19 * s, 0.062, 0.83 * s, 3.0),
        (0.50 * s, 0.15 * s, 0.055, 0.86 * s, 3.0),
    ]
    body_parts.append(loft("mx_seat", seat_secs, mats["Seat"], col, n_verts=8, subsurf=0))

    # Side number panels (Paint_Secondary) + tail anchors
    panel_hw = 0.125 * s
    for sx in (-1, 1):
        body_parts.append(add_box(f"side_panel_{sx}", (0.025, 0.34 * s, 0.15 * s), (sx * panel_hw, 0.40 * s, 0.76 * s), (0.14, 0, 0), mats["Paint_Secondary"], col))
    add_empty("NumberTailL", (panel_hw + 0.018, 0.40 * s, 0.76 * s), col)
    add_empty("NumberTailR", (-(panel_hw + 0.018), 0.40 * s, 0.76 * s), col)

    # High upswept rear fender + compact brake light
    rf_secs = [
        (0.36 * s, 0.15 * s, 0.026, 0.82 * s, 3.0),
        (y_rear - 0.04, 0.14 * s, 0.024, 0.88 * s, 3.0),
        (y_rear + 0.18 * s, 0.08 * s, 0.020, 0.93 * s, 3.0),
    ]
    body_parts.append(loft("mx_fender_r", rf_secs, mats["Paint_Primary"], col, n_verts=8, subsurf=0))
    body_parts.append(add_box("brake_light", (0.10 * s, 0.035, 0.032), (0, y_rear + 0.18 * s, 0.91 * s), (-0.25, 0, 0), mats["BrakeLight"], col))

    body_obj = join_objects(body_parts, "BikeBody", col, origin=(0.0, 0.0, 0.0))
    rider_obj = build_dirt_rider(grip_l, grip_r, mats, col, s=s)
    return col, [wheel_f, wheel_r, body_obj, rider_obj], mats


def build_all(export_dir=DEFAULT_EXPORT_DIR, render_previews=True, blend_path=DEFAULT_BLEND_PATH,
              ids=None, clear_all=True, lineup_arazi=False):
    os.makedirs(export_dir, exist_ok=True)
    os.makedirs(RENDERS_DIR, exist_ok=True)
    os.makedirs(os.path.dirname(blend_path), exist_ok=True)

    prev_scene = bpy.context.window.scene
    scene = ensure_scene()
    bpy.context.window.scene = scene

    if clear_all:
        for c in list(bpy.data.collections):
            if c.name.startswith("Bike_"):
                ensure_collection(scene, c.name, clear=True)
        for m in list(bpy.data.materials):
            if m.users == 0 and (m.name.startswith("Prev_") or any(m.name.endswith("_" + cn) for cn in CONTRACT_MAT_NAMES)):
                bpy.data.materials.remove(m)

    cam = setup_studio(scene)
    target_specs = [s for s in ALL_SPECS if (ids is None or s["id"] in ids)]
    stats = []
    closeup_ids = {"ktm_rc390", "yam_mt09", "kawa_h2", "stark_varg_mx", "stark_varg_sm", "surron_lbx", "surron_hyper_bee", "kayo_t4"}

    try:
        for spec in target_specs:
            if spec["style"] in ("dirt", "pit", "supermoto"):
                col, _, mats = build_dirt_bike(spec, scene)
            else:
                col, _, mats = build_bike(spec, scene)

            tris = 0
            for o in col.objects:
                if o.type == "MESH":
                    o.data.calc_loop_triangles()
                    tris += len(o.data.loop_triangles)

            clear_all_selection_in_scene(scene)
            for o in col.objects:
                o.select_set(True)
            bpy.context.view_layer.objects.active = next((o for o in col.objects if o.type == "MESH"), None)

            glb_path = os.path.join(export_dir, f"{spec['id']}.glb")
            layer_col = bpy.context.view_layer.layer_collection.children.get(col.name)
            if layer_col:
                bpy.context.view_layer.active_layer_collection = layer_col

            bpy.ops.export_scene.gltf(
                filepath=glb_path,
                export_format="GLB",
                use_selection=True,
                use_active_scene=True,
                use_active_collection=True,
                export_apply=True,
                export_yup=True,
            )
            fsize = os.path.getsize(glb_path)
            stats.append({"id": spec["id"], "tris": tris, "bytes": fsize})

            if render_previews and spec["id"] in closeup_ids:
                hidden = []
                for c in bpy.data.collections:
                    if c.name.startswith("Bike_") and c.name != col.name and not c.hide_render:
                        c.hide_render = True
                        hidden.append(c)
                target_z = 0.84 if spec["style"] in ("naked", "dirt", "pit", "supermoto") else 0.72
                point_camera(cam, (-2.85, -2.75, 1.25), (0.0, 0.0, target_z), lens=44.0)
                scene.render.filepath = os.path.join(RENDERS_DIR, f"closeup_{spec['id']}.png")
                bpy.ops.render.render(write_still=True)
                for c in hidden:
                    c.hide_render = False

            archive_bike_names(col, spec["id"], mats)

        if lineup_arazi:
            # Place all 30 arazi bikes in 3 rows of 10
            for idx, spec in enumerate(ARAZI_SPECS):
                col = bpy.data.collections.get(f"Bike_{spec['id']}")
                if not col:
                    continue
                row = idx // 10
                cidx = idx % 10
                ox = (cidx - 4.5) * 2.15
                oy = (row - 1) * 3.4
                for o in col.objects:
                    o.location.x += ox
                    o.location.y += oy
            # Hide yol bikes for clean arazi lineup
            hidden = []
            for spec in BIKE_SPECS:
                c = bpy.data.collections.get(f"Bike_{spec['id']}")
                if c and not c.hide_render:
                    c.hide_render = True
                    hidden.append(c)
            point_camera(cam, (-9.0, -19.0, 6.2), (0.0, 0.0, 0.8), lens=30.0)
            scene.render.filepath = os.path.join(RENDERS_DIR, "lineup_arazi_30.png")
            bpy.ops.render.render(write_still=True)
            for c in hidden:
                c.hide_render = False

        bpy.ops.wm.save_as_mainfile(filepath=blend_path, copy=True)
    finally:
        bpy.context.window.scene = prev_scene

    return stats


if __name__ == "__main__":
    build_stats = build_all()
    print("MOTOGEN_DONE:", build_stats)
