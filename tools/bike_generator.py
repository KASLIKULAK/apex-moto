"""Procedural motorcycle generator v2 (High-Realism) for APEX MOTO (Blender 5.x).

Conventions:
- Units: meters, Z up.
- Bike faces -Y so glTF export (export_yup=True) maps front to Three.js +Z,
  +Z up to Three.js +Y, +X to Rider's Left, and -X to Rider's Right.
- Tyres touch Z = 0.0 exact at axle height = wheel_radius.
- Each bike lives in its own collection `Bike_<id>`.
- Contract object names (no spaces/dots): WheelFront, WheelRear, BikeBody, Rider,
  NumberNose, NumberTailL, NumberTailR, ExhaustL, ExhaustR.
- Contract material names (all 4 required mats guaranteed present on every bike):
  Paint_Primary, Paint_Secondary, Rim, BrakeLight, plus Tyre, Metal_Dark, Chrome,
  Glass, Headlight, Seat, Suit, Suit_Accent, Visor, Gold_Fork, Carbon,
  Alloy_Silver, Rotor_Steel, Number_Plate.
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
    "Gold_Fork",
    "Carbon",
    "Alloy_Silver",
    "Rotor_Steel",
    "Number_Plate",
]


def hex_to_rgba(hex_str, alpha=1.0):
    h = hex_str.lstrip("#")
    r = int(h[0:2], 16) / 255.0
    g = int(h[2:4], 16) / 255.0
    b = int(h[4:6], 16) / 255.0

    def srgb_to_lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    return (srgb_to_lin(r), srgb_to_lin(g), srgb_to_lin(b), alpha)


# ==============================================================================
# 40 BIKE SPECIFICATIONS (10 YOL + 30 ARAZI) WITH BRAND-AUTHENTIC SIGNATURES
# ==============================================================================
BIKE_SPECS = [
    {
        "id": "ktm_rc390",
        "name": "KTM RC 390",
        "style": "sport",
        "wheelbase": 1.345,
        "trellis": "Paint_Primary",
        "headlight": "rc_shield",
        "exhaust": "underbelly_short",
        "winglets": None,
        "ram_air": False,
        "single_sided": False,
        "aero_tail": False,
        "tail_height": 0.90,
        "fairing_scale": 0.91,
        "tyre_rear_w": 0.076,
        "livery": {"primary": "#ff6a00", "secondary": "#1a1a1a", "rim": "#ff6a00"},
    },
    {
        "id": "kawa_zx6r",
        "name": "Kawasaki Ninja ZX-6R",
        "style": "sport",
        "wheelbase": 1.400,
        "trellis": None,
        "headlight": "twin_sharp",
        "exhaust": "side_can",
        "winglets": None,
        "ram_air": True,
        "single_sided": False,
        "aero_tail": True,
        "tail_height": 0.88,
        "fairing_scale": 0.97,
        "tyre_rear_w": 0.088,
        "livery": {"primary": "#3dbb2b", "secondary": "#111111", "rim": "#3dbb2b"},
    },
    {
        "id": "yam_mt09",
        "name": "Yamaha MT-09",
        "style": "naked",
        "wheelbase": 1.430,
        "trellis": None,
        "headlight": "projector",
        "exhaust": "underbelly_short",
        "winglets": None,
        "ram_air": False,
        "single_sided": False,
        "aero_tail": False,
        "tail_height": 0.86,
        "fairing_scale": 0.0,
        "tyre_rear_w": 0.088,
        "livery": {"primary": "#1b2a6b", "secondary": "#8a9099", "rim": "#00b4ff"},
    },
    {
        "id": "suz_gsxr",
        "name": "Suzuki GSX-R1000R",
        "style": "sport",
        "wheelbase": 1.420,
        "trellis": None,
        "headlight": "stacked",
        "exhaust": "side_can",
        "winglets": None,
        "ram_air": True,
        "single_sided": False,
        "aero_tail": False,
        "tail_height": 0.87,
        "fairing_scale": 1.00,
        "tyre_rear_w": 0.092,
        "livery": {"primary": "#1f4fd6", "secondary": "#ffffff", "rim": "#c0c0c0"},
    },
    {
        "id": "yam_r1",
        "name": "Yamaha YZF-R1",
        "style": "sport",
        "wheelbase": 1.405,
        "trellis": None,
        "headlight": "r1_m1",
        "exhaust": "side_short",
        "winglets": "sport",
        "ram_air": True,
        "single_sided": False,
        "aero_tail": True,
        "tail_height": 0.89,
        "fairing_scale": 0.99,
        "tyre_rear_w": 0.094,
        "livery": {"primary": "#0b3cc8", "secondary": "#ffffff", "rim": "#0b3cc8"},
    },
    {
        "id": "honda_cbr",
        "name": "Honda CBR1000RR-R Fireblade SP",
        "style": "sport",
        "wheelbase": 1.455,
        "trellis": None,
        "headlight": "twin_sharp",
        "exhaust": "side_high",
        "winglets": "box_duct",
        "ram_air": True,
        "single_sided": False,
        "aero_tail": False,
        "tail_height": 0.89,
        "fairing_scale": 1.01,
        "tyre_rear_w": 0.095,
        "livery": {"primary": "#c8102e", "secondary": "#ffffff", "rim": "#1d3d8f"},
    },
    {
        "id": "aprilia_rsv4",
        "name": "Aprilia RSV4 Factory",
        "style": "sport",
        "wheelbase": 1.435,
        "trellis": None,
        "headlight": "triple",
        "exhaust": "side_can",
        "winglets": "biplane",
        "ram_air": True,
        "single_sided": False,
        "alloy_frame": True,
        "aero_tail": True,
        "tail_height": 0.89,
        "fairing_scale": 1.01,
        "tyre_rear_w": 0.095,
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
        "winglets": "m_carbon",
        "ram_air": True,
        "single_sided": False,
        "aero_tail": False,
        "tail_height": 0.89,
        "fairing_scale": 1.02,
        "tyre_rear_w": 0.095,
        "livery": {"primary": "#f2f4f7", "secondary": "#1c69d4", "rim": "#e2231a"},
    },
    {
        "id": "ducati_v4s",
        "name": "Ducati Panigale V4 S",
        "style": "sport",
        "wheelbase": 1.469,
        "trellis": None,
        "headlight": "twin_slim",
        "exhaust": "underbelly_twin",
        "winglets": "biplane",
        "ram_air": True,
        "single_sided": True,
        "aero_tail": True,
        "tail_height": 0.91,
        "fairing_scale": 1.00,
        "tyre_rear_w": 0.098,
        "livery": {"primary": "#d40000", "secondary": "#ffffff", "rim": "#181b20"},
    },
    {
        "id": "kawa_h2",
        "name": "Kawasaki Ninja H2",
        "style": "hyper",
        "wheelbase": 1.455,
        "trellis": "Paint_Secondary",
        "headlight": "single_ram",
        "exhaust": "side_big_slash",
        "winglets": "hyper",
        "ram_air": True,
        "single_sided": True,
        "aero_tail": True,
        "tail_height": 0.90,
        "fairing_scale": 1.05,
        "tyre_rear_w": 0.100,
        "livery": {"primary": "#2b2f36", "secondary": "#3dbb2b", "rim": "#c0c0c0"},
    },
]

ARAZI_SPECS = [
    # Stark (Full-size Electric MX / Enduro / Supermoto)
    {"id": "stark_varg_mx",      "name": "Stark Varg MX",           "style": "dirt",      "arch": "emx_full",   "electric": True,  "wheelbase": 1.48, "headlight_mask": False, "handguards": False, "livery": {"primary": "#f2f4f7", "secondary": "#16191e", "rim": "#1a1d24"}},
    {"id": "stark_varg_ex",      "name": "Stark Varg EX",           "style": "dirt",      "arch": "emx_full",   "electric": True,  "wheelbase": 1.48, "headlight_mask": True,  "handguards": True,  "livery": {"primary": "#181b22", "secondary": "#f2f4f7", "rim": "#20242c"}},
    {"id": "stark_varg_sm",      "name": "Stark Varg SM",           "style": "supermoto", "arch": "emx_full",   "electric": True,  "wheelbase": 1.46, "headlight_mask": True,  "handguards": True,  "livery": {"primary": "#f2f4f7", "secondary": "#ff5500", "rim": "#ff5500"}},
    # Sur-Ron (Light forged e-moto + mid/full enduro)
    {"id": "surron_hyper_bee",   "name": "Sur-Ron Hyper Bee",       "style": "pit",       "arch": "emoto_lite", "electric": True,  "wheelbase": 1.18, "headlight_mask": False, "handguards": False, "livery": {"primary": "#181c24", "secondary": "#00aaff", "rim": "#00aaff"}},
    {"id": "surron_lbs",         "name": "Sur-Ron Light Bee S",     "style": "dirt",      "arch": "emoto_lite", "electric": True,  "wheelbase": 1.24, "headlight_mask": True,  "handguards": False, "livery": {"primary": "#6f7885", "secondary": "#181b20", "rim": "#1a1d24"}},
    {"id": "surron_lbx",         "name": "Sur-Ron Light Bee X",     "style": "dirt",      "arch": "emoto_lite", "electric": True,  "wheelbase": 1.26, "headlight_mask": True,  "handguards": False, "livery": {"primary": "#1a1e24", "secondary": "#8b94a3", "rim": "#181b22"}},
    {"id": "surron_ultra_bee",   "name": "Sur-Ron Ultra Bee",       "style": "dirt",      "arch": "emx_full",   "electric": True,  "wheelbase": 1.38, "headlight_mask": True,  "handguards": True,  "livery": {"primary": "#6e7682", "secondary": "#ff6a00", "rim": "#ff6a00"}},
    {"id": "surron_storm_bee",   "name": "Sur-Ron Storm Bee",       "style": "dirt",      "arch": "emx_full",   "electric": True,  "wheelbase": 1.43, "headlight_mask": True,  "handguards": True,  "livery": {"primary": "#1a1d24", "secondary": "#e02424", "rim": "#e02424"}},
    # Talaria
    {"id": "talaria_xxx",        "name": "Talaria XXX",             "style": "dirt",      "arch": "emoto_xxx",  "electric": True,  "wheelbase": 1.24, "headlight_mask": True,  "handguards": False, "livery": {"primary": "#69727f", "secondary": "#ff6a00", "rim": "#ff6a00"}},
    {"id": "talaria_sting_mx4",  "name": "Talaria Sting R MX4",     "style": "dirt",      "arch": "emoto_lite", "electric": True,  "wheelbase": 1.25, "headlight_mask": True,  "handguards": False, "livery": {"primary": "#181b21", "secondary": "#ff7300", "rim": "#22262e"}},
    {"id": "talaria_sting_mx5",  "name": "Talaria Sting MX5 Pro",   "style": "dirt",      "arch": "emoto_lite", "electric": True,  "wheelbase": 1.28, "headlight_mask": True,  "handguards": True,  "livery": {"primary": "#6f7782", "secondary": "#ff6600", "rim": "#ff6600"}},
    {"id": "talaria_komodo",     "name": "Talaria Komodo",          "style": "dirt",      "arch": "emx_full",   "electric": True,  "wheelbase": 1.42, "headlight_mask": False, "handguards": False, "livery": {"primary": "#171a20", "secondary": "#ff5e00", "rim": "#1e222b"}},
    {"id": "talaria_dragon",     "name": "Talaria Dragon",          "style": "dirt",      "arch": "emx_full",   "electric": True,  "wheelbase": 1.42, "headlight_mask": True,  "handguards": True,  "livery": {"primary": "#5e6673", "secondary": "#14171c", "rim": "#9aa6b8"}},
    # KAYO (Gas 4T & 2T Pit / MX / Enduro)
    {"id": "kayo_tsd110",        "name": "KAYO TSD 110",            "style": "pit",       "arch": "gas_pit",    "electric": False, "wheelbase": 1.16, "headlight_mask": False, "handguards": False, "livery": {"primary": "#d9261c", "secondary": "#f2f4f7", "rim": "#1e222a"}},
    {"id": "kayo_tt125",         "name": "KAYO TT125",              "style": "pit",       "arch": "gas_pit",    "electric": False, "wheelbase": 1.22, "headlight_mask": False, "handguards": False, "livery": {"primary": "#d9261c", "secondary": "#171a20", "rim": "#c0c8d2"}},
    {"id": "kayo_k1",            "name": "KAYO K1 250",             "style": "dirt",      "arch": "gas_4t",     "electric": False, "wheelbase": 1.38, "headlight_mask": False, "handguards": False, "livery": {"primary": "#e02424", "secondary": "#f2f4f7", "rim": "#1b1f26"}},
    {"id": "kayo_k2",            "name": "KAYO K2 250",             "style": "dirt",      "arch": "gas_4t",     "electric": False, "wheelbase": 1.40, "headlight_mask": False, "handguards": False, "livery": {"primary": "#f2f4f7", "secondary": "#d9261c", "rim": "#d9261c"}},
    {"id": "kayo_t4",            "name": "KAYO T4 250",             "style": "dirt",      "arch": "gas_4t",     "electric": False, "wheelbase": 1.43, "headlight_mask": True,  "handguards": True,  "livery": {"primary": "#d9261c", "secondary": "#181b21", "rim": "#1b1f26"}},
    {"id": "kayo_k6",            "name": "KAYO K6 250",             "style": "dirt",      "arch": "gas_4t",     "electric": False, "wheelbase": 1.48, "headlight_mask": False, "handguards": True,  "livery": {"primary": "#e02424", "secondary": "#f2f4f7", "rim": "#c0c8d2"}},
    {"id": "kayo_kt250",         "name": "KAYO KT250 2T",           "style": "dirt",      "arch": "gas_2t",     "electric": False, "wheelbase": 1.48, "headlight_mask": True,  "handguards": True,  "livery": {"primary": "#f2f4f7", "secondary": "#e02424", "rim": "#1a1e24"}},
    # E-Ride Pro
    {"id": "eride_pro_s",        "name": "E-Ride Pro Pro-S",        "style": "dirt",      "arch": "emoto_lite", "electric": True,  "wheelbase": 1.25, "headlight_mask": True,  "handguards": False, "livery": {"primary": "#171b22", "secondary": "#00c9b7", "rim": "#00c9b7"}},
    {"id": "eride_pro_ss",       "name": "E-Ride Pro Pro-SS 3.0",   "style": "dirt",      "arch": "emoto_lite", "electric": True,  "wheelbase": 1.27, "headlight_mask": True,  "handguards": False, "livery": {"primary": "#14181f", "secondary": "#00e5cc", "rim": "#1f252f"}},
    {"id": "eride_pro_40",       "name": "E-Ride Pro Pro 4.0",      "style": "dirt",      "arch": "emoto_lite", "electric": True,  "wheelbase": 1.29, "headlight_mask": True,  "handguards": True,  "livery": {"primary": "#5c6673", "secondary": "#00d9c5", "rim": "#00d9c5"}},
    {"id": "eride_pro_sr",       "name": "E-Ride Pro Pro-SR",       "style": "dirt",      "arch": "emoto_lite", "electric": True,  "wheelbase": 1.32, "headlight_mask": True,  "handguards": True,  "livery": {"primary": "#161a21", "secondary": "#27d95b", "rim": "#27d95b"}},
    # Segway
    {"id": "segway_x160",        "name": "Segway X160",             "style": "pit",       "arch": "emoto_lite", "electric": True,  "wheelbase": 1.20, "headlight_mask": True,  "handguards": False, "livery": {"primary": "#7a8391", "secondary": "#ff5c00", "rim": "#22262e"}},
    {"id": "segway_x260",        "name": "Segway X260",             "style": "dirt",      "arch": "emoto_lite", "electric": True,  "wheelbase": 1.26, "headlight_mask": True,  "handguards": False, "livery": {"primary": "#636c7a", "secondary": "#ff5c00", "rim": "#ff5c00"}},
    # 79Bike
    {"id": "bike79_falcon_m",    "name": "79Bike Falcon M",         "style": "dirt",      "arch": "emoto_lite", "electric": True,  "wheelbase": 1.26, "headlight_mask": True,  "handguards": False, "livery": {"primary": "#15191f", "secondary": "#34d146", "rim": "#1d222b"}},
    {"id": "bike79_falcon_pro",  "name": "79Bike Falcon Pro",       "style": "dirt",      "arch": "emoto_lite", "electric": True,  "wheelbase": 1.27, "headlight_mask": True,  "handguards": True,  "livery": {"primary": "#13171d", "secondary": "#2ee56e", "rim": "#2ee56e"}},
    # Rfn (Rally Tower E-Motos)
    {"id": "rfn_ares_rally",     "name": "Rfn Ares Rally",          "style": "dirt",      "arch": "emx_rally",  "electric": True,  "wheelbase": 1.35, "headlight_mask": True,  "handguards": True,  "livery": {"primary": "#181b21", "secondary": "#e02424", "rim": "#1f232b"}},
    {"id": "rfn_ares_rally_pro", "name": "Rfn Ares Rally Pro",      "style": "dirt",      "arch": "emx_rally",  "electric": True,  "wheelbase": 1.35, "headlight_mask": True,  "handguards": True,  "livery": {"primary": "#f2f4f7", "secondary": "#e02424", "rim": "#e02424"}},
]

ALL_SPECS = BIKE_SPECS + ARAZI_SPECS


# ==============================================================================
# SCENE, COLLECTION & PBR MATERIAL UTILITIES
# ==============================================================================
def local_matrix(obj):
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
    sc.render.resolution_x = 1360
    sc.render.resolution_y = 768
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    if sc.world is None:
        sc.world = bpy.data.worlds.new("MotoGenWorld")
    w = sc.world
    if not w.node_tree:
        w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.20, 0.26, 0.34, 1.0)
        bg.inputs["Strength"].default_value = 1.15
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


def set_smooth(mesh, auto_angle_deg=None):
    for p in mesh.polygons:
        p.use_smooth = True


def make_materials_fresh(spec):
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
            if "Coat Roughness" in bsdf.inputs:
                bsdf.inputs["Coat Roughness"].default_value = 0.06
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
            metallic=0.92 if is_hyper else 0.56,
            roughness=0.11 if is_hyper else 0.21,
            clearcoat=0.92,
        ),
        "Paint_Secondary": make_bsdf(
            "Paint_Secondary",
            liv["secondary"],
            metallic=0.46,
            roughness=0.25,
            clearcoat=0.65,
        ),
        "Rim": make_bsdf("Rim", liv["rim"], metallic=0.84, roughness=0.22, clearcoat=0.4),
        "Tyre": make_bsdf("Tyre", "#15171b", metallic=0.0, roughness=0.86),
        "Metal_Dark": make_bsdf("Metal_Dark", "#1b2028", metallic=0.76, roughness=0.36),
        "Chrome": make_bsdf("Chrome", "#e0e7f0", metallic=0.97, roughness=0.09),
        "Glass": make_bsdf("Glass", "#8bc6ff", metallic=0.15, roughness=0.05, alpha=0.42, clearcoat=0.9, blend=True),
        "Headlight": make_bsdf("Headlight", "#ffffff", metallic=0.0, roughness=0.08, emission="#fff5dc", em_strength=3.8),
        "BrakeLight": make_bsdf("BrakeLight", "#6b0608", metallic=0.1, roughness=0.20, emission="#ff1818", em_strength=1.8),
        "Seat": make_bsdf("Seat", "#17181c", metallic=0.0, roughness=0.86),
        "Suit": make_bsdf("Suit", "#1c2029", metallic=0.04, roughness=0.52),
        "Suit_Accent": make_bsdf("Suit_Accent", liv["secondary"], metallic=0.12, roughness=0.38, clearcoat=0.3),
        "Visor": make_bsdf("Visor", "#090d14", metallic=0.95, roughness=0.05, clearcoat=1.0),
        "Gold_Fork": make_bsdf("Gold_Fork", "#d49a2a", metallic=0.88, roughness=0.19, clearcoat=0.35),
        "Carbon": make_bsdf("Carbon", "#14171d", metallic=0.34, roughness=0.28, clearcoat=0.55),
        "Alloy_Silver": make_bsdf("Alloy_Silver", "#b5bfcb", metallic=0.88, roughness=0.25),
        "Rotor_Steel": make_bsdf("Rotor_Steel", "#c6ced8", metallic=0.92, roughness=0.22),
        "Number_Plate": make_bsdf("Number_Plate", "#edf1f6", metallic=0.05, roughness=0.38, clearcoat=0.4),
    }


def archive_bike_names(col, bike_id, mats):
    for obj in col.objects:
        if obj.data and not obj.data.name.startswith(f"{bike_id}_"):
            obj.data.name = f"{bike_id}_{obj.data.name}"
        obj.name = f"{bike_id}_{obj.name}"
    for mname, mat in mats.items():
        if mat and mat.name == mname:
            mat.name = f"{bike_id}_{mname}"


# ==============================================================================
# PROCEDURAL GEOMETRY PRIMITIVES & 3D PATH LOFTER
# ==============================================================================
def superellipse_ring(y, width, height, z_center, squareness=2.8, n_verts=16, x_center=0.0, top_pinch=1.0, bot_pinch=1.0):
    hw = max(width * 0.5, 0.003)
    hh = max(height * 0.5, 0.003)
    p = max(1.2, min(squareness, 8.0))
    exp = 2.0 / p
    pts = []
    for i in range(n_verts):
        a = (i / n_verts) * math.tau
        ca = math.cos(a)
        sa = math.sin(a)
        pinch = top_pinch if sa >= 0 else bot_pinch
        x = x_center + math.copysign(abs(ca) ** exp, ca) * hw * pinch
        z = z_center + math.copysign(abs(sa) ** exp, sa) * hh
        pts.append((x, y, z))
    return pts


def loft(name, sections, mat, col, n_verts=16, subsurf=0, rot_x=0.0, loc=None):
    """Loft Y-ordered cross-sections: (y, w, h, zc, sq[, xc, top_pinch, bot_pinch])."""
    bm = bmesh.new()
    rings = []
    for sec in sections:
        y, w, h, zc, sq = sec[:5]
        xc = sec[5] if len(sec) > 5 else 0.0
        tp = sec[6] if len(sec) > 6 else 1.0
        bp = sec[7] if len(sec) > 7 else 1.0
        ring_pts = superellipse_ring(y, w, h, zc, sq, n_verts, xc, tp, bp)
        rings.append([bm.verts.new(p) for p in ring_pts])

    bm.verts.ensure_lookup_table()
    side_faces = []
    for ri in range(len(rings) - 1):
        r0 = rings[ri]
        r1 = rings[ri + 1]
        for vi in range(n_verts):
            vn = (vi + 1) % n_verts
            side_faces.append(bm.faces.new((r0[vi], r0[vn], r1[vn], r1[vi])))
    cap0 = bm.faces.new(list(reversed(rings[0])))
    cap1 = bm.faces.new(rings[-1])

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if subsurf == 0:
        sharp_edges = [
            e for e in bm.edges
            if len(e.link_faces) == 2 and e.link_faces[0].normal.angle(e.link_faces[1].normal, 0.0) > math.radians(52)
        ]
        if sharp_edges:
            bmesh.ops.split_edges(bm, edges=sharp_edges)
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


def loft_path(name, stations, mat, col, n_verts=12, cap_start=True, cap_end=True, up_hint=(1.0, 0.0, 0.0)):
    """Loft shaped superellipse cross-sections along an arbitrary 3D curve using parallel transport.

    Each station: (pos_tuple, width_u, height_v, squareness)
      where `u` starts aligned as closely as possible with `up_hint` orthogonal to tangent.
    """
    bm = bmesh.new()
    n_st = len(stations)
    centers = [Vector(st[0]) for st in stations]

    # Tangents
    tangents = []
    for i in range(n_st):
        if i == 0:
            d = centers[1] - centers[0]
        elif i == n_st - 1:
            d = centers[-1] - centers[-2]
        else:
            d = centers[i + 1] - centers[i - 1]
        if d.length < 1e-6:
            d = Vector((0.0, 0.0, 1.0))
        tangents.append(d.normalized())

    # Initial frame
    t0 = tangents[0]
    hint = Vector(up_hint)
    if abs(t0.dot(hint)) > 0.94:
        hint = Vector((0.0, 1.0, 0.0)) if abs(t0.y) < 0.9 else Vector((0.0, 0.0, 1.0))
    u_vec = (hint - t0 * t0.dot(hint)).normalized()
    v_vec = t0.cross(u_vec).normalized()

    rings = []
    for i in range(n_st):
        if i > 0:
            t_prev = tangents[i - 1]
            t_cur = tangents[i]
            axis = t_prev.cross(t_cur)
            if axis.length > 1e-6:
                ang = math.atan2(axis.length, max(-1.0, min(1.0, t_prev.dot(t_cur))))
                rot_q = Matrix.Rotation(ang, 3, axis.normalized())
                u_vec = (rot_q @ u_vec).normalized()
            u_vec = (u_vec - t_cur * t_cur.dot(u_vec)).normalized()
            v_vec = t_cur.cross(u_vec).normalized()

        c = centers[i]
        hu = max(stations[i][1] * 0.5, 0.0025)
        hv = max(stations[i][2] * 0.5, 0.0025)
        sq = max(1.3, min(stations[i][3] if len(stations[i]) > 3 else 2.2, 8.0))
        exp = 2.0 / sq
        ring = []
        for k in range(n_verts):
            a = (k / n_verts) * math.tau
            ca, sa = math.cos(a), math.sin(a)
            du = math.copysign(abs(ca) ** exp, ca) * hu
            dv = math.copysign(abs(sa) ** exp, sa) * hv
            pt = c + u_vec * du + v_vec * dv
            ring.append(bm.verts.new((pt.x, pt.y, pt.z)))
        rings.append(ring)

    bm.verts.ensure_lookup_table()
    for ri in range(len(rings) - 1):
        r0 = rings[ri]
        r1 = rings[ri + 1]
        for vi in range(n_verts):
            vn = (vi + 1) % n_verts
            bm.faces.new((r0[vi], r0[vn], r1[vn], r1[vi]))
    if cap_start:
        bm.faces.new(list(reversed(rings[0])))
    if cap_end:
        bm.faces.new(rings[-1])

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    sharp_edges = [
        e for e in bm.edges
        if len(e.link_faces) == 2 and e.link_faces[0].normal.angle(e.link_faces[1].normal, 0.0) > math.radians(52)
    ]
    if sharp_edges:
        bmesh.ops.split_edges(bm, edges=sharp_edges)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    set_smooth(mesh)

    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    link_only(obj, col)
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


def tube(name, points, radius, mat, col, bevel_res=3, res_u=3, caps=True):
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
    if bevel > 0:
        set_smooth(mesh)
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.rotation_euler = rot
    obj.data.materials.append(mat)
    link_only(obj, col)
    return obj


def add_cylinder(name, radius, depth, loc, rot, mat, col, segs=16, smooth=True, r2=None):
    bm = bmesh.new()
    rad2 = radius if r2 is None else r2
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=radius, radius2=rad2, depth=depth)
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


def add_empty(name, loc, col):
    emp = bpy.data.objects.new(name, None)
    emp.empty_display_type = "PLAIN_AXES"
    emp.empty_display_size = 0.08
    emp.location = loc
    emp.rotation_euler = (0.0, 0.0, 0.0)
    link_only(emp, col)
    return emp


def join_objects(objs, name, col, origin=None):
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


# ==============================================================================
# REALISTIC WHEELS, PROFILED TYRES, HOLLOW WAVE ROTORS & SPROCKETS
# ==============================================================================
def make_revolved_x_mesh(name, profile_xr, segs, mat, col, origin, wave_amp=0.0, wave_freq=12, wave_min_r=0.0):
    """Revolve a closed 2D profile [(x_off, r), ...] around the X axis at `origin`."""
    bm = bmesh.new()
    n_p = len(profile_xr)
    rings = []
    for i in range(segs):
        a = (i / segs) * math.tau
        ca, sa = math.cos(a), math.sin(a)
        w_mod = wave_amp * math.sin(wave_freq * a) if wave_amp != 0.0 else 0.0
        ring = []
        for (px, pr) in profile_xr:
            rr = pr + (w_mod if pr >= wave_min_r else 0.0)
            ring.append(bm.verts.new((px, rr * ca, rr * sa)))
        rings.append(ring)

    for i in range(segs):
        r0 = rings[i]
        r1 = rings[(i + 1) % segs]
        for j in range(n_p):
            jn = (j + 1) % n_p
            bm.faces.new((r0[j], r1[j], r1[jn], r0[jn]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    set_smooth(mesh)
    obj = bpy.data.objects.new(name, mesh)
    obj.location = origin
    obj.data.materials.append(mat)
    link_only(obj, col)
    return obj


def build_knobby_lugs(name, origin, r_crown, half_w, pitches, mat, col):
    """3D staggered center + shoulder MX tread blocks touching Z=0 exact at r_crown.

    Note: In make_revolved_x_mesh at angle=0, +Y is radial outward and +Z is tangential!
    So cube scale is (width_X, radial_height_Y, tangential_arc_Z).
    """
    bm = bmesh.new()
    lug_h = 0.0085
    r_base = r_crown - lug_h + 0.0025

    def add_oriented_lug(angle, x_c, w_x, len_arc, h_rad, tilt_x=0.0):
        b_tmp = bmesh.new()
        bmesh.ops.create_cube(b_tmp, size=1.0)
        bmesh.ops.scale(b_tmp, vec=(w_x, h_rad, len_arc), verts=b_tmp.verts)
        if tilt_x != 0.0:
            bmesh.ops.rotate(b_tmp, cent=(0, 0, 0), matrix=Matrix.Rotation(tilt_x, 3, "Z"), verts=b_tmp.verts)
        bmesh.ops.translate(b_tmp, vec=(x_c, r_base + h_rad * 0.45, 0.0), verts=b_tmp.verts)
        bmesh.ops.rotate(b_tmp, cent=(0, 0, 0), matrix=Matrix.Rotation(angle, 3, "X"), verts=b_tmp.verts)
        vmap = {v.index: bm.verts.new(v.co) for v in b_tmp.verts}
        for f in b_tmp.faces:
            bm.faces.new([vmap[v.index] for v in f.verts])
        b_tmp.free()

    for i in range(pitches):
        a = (i / pitches) * math.tau
        if i % 2 == 0:
            add_oriented_lug(a, 0.0, half_w * 0.66, 0.026, lug_h)
            for sx in (-1, 1):
                add_oriented_lug(a + 0.02, sx * half_w * 0.78, half_w * 0.34, 0.025, lug_h * 0.90, sx * -0.32)
        else:
            for sx in (-1, 1):
                add_oriented_lug(a, sx * half_w * 0.44, half_w * 0.38, 0.026, lug_h * 0.96, sx * -0.14)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = origin
    obj.data.materials.append(mat)
    link_only(obj, col)
    return obj


def build_wave_brake_rotor(name, x_pos, y_pos, z_pos, disc_r, mats, col, petals=12, carrier_mat_key="Metal_Dark"):
    """True hollow annular wave brake disc + 6-arm inner spider carrier (see-through wheel!)."""
    origin = (x_pos, y_pos, z_pos)
    parts = []
    r_in = disc_r * 0.66
    half_t = 0.0028
    ring_prof = [
        (-half_t, r_in),
        (half_t, r_in),
        (half_t, disc_r),
        (-half_t, disc_r),
    ]
    parts.append(make_revolved_x_mesh(
        f"{name}_ring", ring_prof, segs=36, mat=mats["Rotor_Steel"], col=col,
        origin=origin, wave_amp=disc_r * 0.038, wave_freq=petals, wave_min_r=disc_r * 0.90,
    ))
    # Inner hub mounting ring
    r_hub = disc_r * 0.30
    hub_prof = [
        (-0.004, r_hub * 0.65),
        (0.004, r_hub * 0.65),
        (0.004, r_hub),
        (-0.004, r_hub),
    ]
    cmat = mats[carrier_mat_key]
    parts.append(make_revolved_x_mesh(f"{name}_hubring", hub_prof, segs=18, mat=cmat, col=col, origin=origin))

    # 6 angled spider carrier arms + floating rotor bobbins
    arm_len = (r_in - r_hub * 0.85)
    r_mid = (r_in + r_hub * 0.85) * 0.5
    for i in range(6):
        ang = (i / 6) * math.tau
        sweep = ang + 0.32
        cy = y_pos + math.cos(ang) * r_mid
        cz = z_pos + math.sin(ang) * r_mid
        parts.append(add_box(
            f"{name}_carm_{i}", (0.006, arm_len * 1.08, 0.013),
            (x_pos, cy, cz), (sweep, 0.0, 0.0), cmat, col,
        ))
        # Floating bobbin button at r_in
        by = y_pos + math.cos(ang + 0.16) * r_in
        bz = z_pos + math.sin(ang + 0.16) * r_in
        parts.append(add_cylinder(
            f"{name}_bob_{i}", 0.0065, 0.008,
            (x_pos, by, bz), (0.0, math.pi / 2, 0.0), mats["Gold_Fork"], col, segs=8,
        ))
    return parts


def build_rear_sprocket(name, x_pos, y_pos, z_pos, spr_r, mats, col):
    """Hollow 6-spoke toothed rear chain sprocket on Rider's Left (+X)."""
    origin = (x_pos, y_pos, z_pos)
    parts = []
    r_in = spr_r * 0.68
    prof = [
        (-0.0035, r_in),
        (0.0035, r_in),
        (0.0022, spr_r),
        (-0.0022, spr_r),
    ]
    parts.append(make_revolved_x_mesh(
        f"{name}_ring", prof, segs=40, mat=mats["Gold_Fork"], col=col,
        origin=origin, wave_amp=0.0045, wave_freq=20, wave_min_r=spr_r * 0.92,
    ))
    arm_len = r_in - 0.032
    r_mid = (r_in + 0.032) * 0.5
    for i in range(6):
        ang = (i / 6) * math.tau
        parts.append(add_box(
            f"{name}_arm_{i}", (0.006, arm_len, 0.014),
            (x_pos, y_pos + math.cos(ang) * r_mid, z_pos + math.sin(ang) * r_mid),
            (ang, 0.0, 0.0), mats["Gold_Fork"], col,
        ))
    return parts


def build_wheel(name, y_pos, tyre_half_w, num_spokes, twin_disc, mats, col,
                radius=WHEEL_R, thin_spokes=False, knobby=False, is_rear=False, single_sided=False):
    """High-realism motorcycle wheel joined into ONE object with origin at (0, y_pos, radius)."""
    origin = (0.0, y_pos, radius)
    parts = []

    # Rim radius & realistic contoured motorcycle tire profile
    rim_r = radius * (0.71 if not knobby else 0.73)
    t_crown = radius - (0.009 if knobby else 0.0)
    hw = tyre_half_w
    rim_hw = hw * 0.74

    tyre_prof = [
        (-rim_hw * 0.88, rim_r - 0.006),
        (-rim_hw * 1.02, rim_r + 0.010),
        (-hw * 0.98, rim_r + (t_crown - rim_r) * 0.44),
        (-hw * 1.00, rim_r + (t_crown - rim_r) * 0.72),
        (-hw * 0.62, rim_r + (t_crown - rim_r) * 0.93),
        (0.0, t_crown),
        (hw * 0.62, rim_r + (t_crown - rim_r) * 0.93),
        (hw * 1.00, rim_r + (t_crown - rim_r) * 0.72),
        (hw * 0.98, rim_r + (t_crown - rim_r) * 0.44),
        (rim_hw * 1.02, rim_r + 0.010),
        (rim_hw * 0.88, rim_r - 0.006),
        (0.0, rim_r - 0.010),
    ]
    segs = 26 if knobby else 34
    parts.append(make_revolved_x_mesh(f"{name}_tyre", tyre_prof, segs=segs, mat=mats["Tyre"], col=col, origin=origin))

    if knobby:
        parts.append(build_knobby_lugs(f"{name}_lugs", origin, radius, hw, pitches=28, mat=mats["Tyre"], col=col))

    # Contoured drop-center alloy rim barrel
    rim_in = rim_r - 0.024
    rim_prof = [
        (-rim_hw * 1.03, rim_r + 0.006),
        (-rim_hw * 1.05, rim_r - 0.008),
        (-rim_hw * 0.52, rim_in),
        (rim_hw * 0.52, rim_in),
        (rim_hw * 1.05, rim_r - 0.008),
        (rim_hw * 1.03, rim_r + 0.006),
        (rim_hw * 0.78, rim_r - 0.007),
        (-rim_hw * 0.78, rim_r - 0.007),
    ]
    parts.append(make_revolved_x_mesh(f"{name}_rimbarrel", rim_prof, segs=segs, mat=mats["Rim"], col=col, origin=origin))

    # Machined central hub + axle flanges
    hub_r = 0.036 if thin_spokes else 0.048
    hub_w = hw * 1.55
    parts.append(add_cylinder(f"{name}_hub", hub_r, hub_w, origin, (0, math.pi / 2, 0), mats["Metal_Dark"], col, segs=14))
    for sx in (-hub_w * 0.36, hub_w * 0.36):
        parts.append(add_cylinder(
            f"{name}_flange_{sx:.3f}", hub_r * 1.24, 0.012,
            (sx, y_pos, radius), (0, math.pi / 2, 0),
            mats["Alloy_Silver"] if thin_spokes else mats["Rim"], col, segs=14,
        ))
    if single_sided and is_rear:
        # Exposed billet center-lock wheel nut on Rider's Right (-X)
        parts.append(add_cylinder(
            f"{name}_centerlock", 0.028, 0.026,
            (-rim_hw * 0.52, y_pos, radius), (0, math.pi / 2, 0), mats["Gold_Fork"], col, segs=6,
        ))

    if thin_spokes:
        # 24 Tangential Cross-Laced Stainless Wire Spokes (12 left + 12 right)
        n_wire = 24
        flange_x = hub_w * 0.34
        r_flange = hub_r * 1.15
        r_nipple = rim_in + 0.003
        for i in range(n_wire):
            side = 1 if (i % 2 == 0) else -1
            cross_dir = 1 if ((i // 2) % 2 == 0) else -1
            a_rim = (i / n_wire) * math.tau
            a_hub = a_rim + cross_dir * 0.62  # tangential 2-cross lace angle
            p_hub = Vector((side * flange_x, y_pos + math.cos(a_hub) * r_flange, radius + math.sin(a_hub) * r_flange))
            p_rim = Vector((side * 0.007, y_pos + math.cos(a_rim) * r_nipple, radius + math.sin(a_rim) * r_nipple))
            parts.append(tube(f"{name}_wsp_{i}", [p_hub, p_rim], 0.0024, mats["Chrome"], col, bevel_res=1, res_u=1))
    else:
        # 5-Split-Y Hollow Marchesini / M-Sport Cast Alloy Spokes (10 angled branches)
        n_y = 5
        r_start = hub_r * 0.92
        r_end = rim_in + 0.004
        for i in range(n_y):
            base_a = (i / n_y) * math.tau
            for branch in (-1, 1):
                a_hub = base_a + branch * 0.07
                a_rim = base_a + branch * 0.27
                p0 = Vector((0.0, y_pos + math.cos(a_hub) * r_start, radius + math.sin(a_hub) * r_start))
                pmid = Vector(((0.010 if single_sided and is_rear else 0.0),
                               y_pos + math.cos(base_a + branch * 0.16) * ((r_start + r_end) * 0.5),
                               radius + math.sin(base_a + branch * 0.16) * ((r_start + r_end) * 0.5)))
                p1 = Vector((0.0, y_pos + math.cos(a_rim) * r_end, radius + math.sin(a_rim) * r_end))
                parts.append(loft_path(
                    f"{name}_ysp_{i}_{branch}",
                    [(p0, 0.022, 0.019, 2.6), (pmid, 0.017, 0.015, 2.6), (p1, 0.015, 0.018, 2.8)],
                    mats["Rim"], col, n_verts=8, up_hint=(1.0, 0.0, 0.0),
                ))

    # Hollow Annular Wave Brake Rotors
    if is_rear:
        disc_r = min(rim_in * 0.68, 0.118)
        disc_x = (hw + 0.012) if single_sided else -(hw + 0.012)
        parts.extend(build_wave_brake_rotor(f"{name}_rdisc", disc_x, y_pos, radius, disc_r, mats, col, petals=10))
        # Left-side (+X) toothed rear drive sprocket
        spr_r = min(rim_in * 0.76, 0.128 if knobby else 0.112)
        parts.extend(build_rear_sprocket(f"{name}_sprocket", hw + 0.022, y_pos, radius, spr_r, mats, col))
    else:
        disc_r = rim_in * (0.76 if not thin_spokes else 0.70)
        if twin_disc:
            for di, dx in enumerate((-(hw + 0.012), hw + 0.012)):
                parts.extend(build_wave_brake_rotor(
                    f"{name}_fdisc_{di}", dx, y_pos, radius, disc_r, mats, col,
                    petals=12, carrier_mat_key="Gold_Fork" if not thin_spokes else "Metal_Dark",
                ))
        else:
            # Standard single front wave rotor on Rider's Left (+X) — or Right (-X) if desired; Left (+X) is authentic MX/SM
            parts.extend(build_wave_brake_rotor(f"{name}_fdisc", hw + 0.011, y_pos, radius, disc_r, mats, col, petals=12))

    return join_objects(parts, name, col, origin=origin)


def build_radial_caliper(name, x_pos, y_pos, z_pos, rot_x, mats, col, scale=1.0, mat_key="Gold_Fork"):
    """3D Radial 4-piston Brembo-style brake caliper mounted on fork lower / swingarm."""
    parts = []
    parts.append(add_box(
        f"{name}_body", (0.044 * scale, 0.105 * scale, 0.056 * scale),
        (x_pos, y_pos, z_pos), (rot_x, 0.0, 0.0), mats[mat_key], col, bevel=0.008 * scale,
    ))
    parts.append(add_box(
        f"{name}_bridge", (0.048 * scale, 0.055 * scale, 0.024 * scale),
        (x_pos, y_pos, z_pos + 0.018 * scale), (rot_x, 0.0, 0.0), mats["Metal_Dark"], col, bevel=0.004 * scale,
    ))
    for off in (-0.024 * scale, 0.024 * scale):
        parts.append(add_cylinder(
            f"{name}_pist_{off:.3f}", 0.014 * scale, 0.048 * scale,
            (x_pos, y_pos + math.cos(rot_x) * off, z_pos + math.sin(rot_x) * off),
            (0.0, math.pi / 2, 0.0), mats["Alloy_Silver"], col, segs=10,
        ))
    return parts


def build_drive_chain(name, x_pos, front_yz, front_r, rear_yz, rear_r, mats, col):
    """Continuous 3D drive chain stadium loop wrapping countershaft to rear sprocket."""
    fy, fz = front_yz
    ry, rz = rear_yz
    pts = []
    # Wrap rear sprocket (+Y half)
    for k in range(7):
        a = -math.pi * 0.48 + (k / 6) * math.pi * 0.96
        pts.append((x_pos, ry + math.cos(a) * rear_r, rz + math.sin(a) * rear_r))
    # Wrap front countershaft (-Y half)
    for k in range(6):
        a = math.pi * 0.52 + (k / 5) * math.pi * 0.96
        pts.append((x_pos, fy + math.cos(a) * front_r, fz + math.sin(a) * front_r))
    pts.append(pts[0])

    stations = [(p, 0.013, 0.016, 3.6) for p in pts]
    return loft_path(name, stations, mats["Gold_Fork"], col, n_verts=8, cap_start=False, cap_end=False, up_hint=(1.0, 0.0, 0.0))


def build_coil_shock(name, p_bot, p_top, spring_mat, mats, col, r_spring=0.032, turns=6.5):
    """Realistic rear monoshock: damper shaft, anodized piggyback reservoir, and 3D helical coil spring!"""
    parts = []
    vb = Vector(p_bot)
    vt = Vector(p_top)
    axis = vt - vb
    length = axis.length
    u_dir = axis.normalized()
    perp1 = Vector((1.0, 0.0, 0.0))
    perp2 = u_dir.cross(perp1).normalized()

    # Central chrome damper rod + upper body
    parts.append(tube(f"{name}_rod", [vb, vt], r_spring * 0.42, mats["Chrome"], col, bevel_res=2, res_u=1))
    p_mid = vb.lerp(vt, 0.52)
    parts.append(tube(f"{name}_body", [p_mid, vt], r_spring * 0.68, mats["Metal_Dark"], col, bevel_res=2, res_u=1))

    # Gold piggyback nitrogen canister at top
    pig_a = vt - perp1 * (r_spring * 1.15) - u_dir * (length * 0.05)
    pig_b = pig_a - u_dir * (length * 0.34)
    parts.append(tube(f"{name}_piggy", [pig_a, pig_b], r_spring * 0.56, mats["Gold_Fork"], col, bevel_res=2, res_u=1))

    # Helical coil spring
    helix_pts = []
    n_steps = int(turns * 10)
    for i in range(n_steps + 1):
        f = i / n_steps
        ang = f * turns * math.tau
        c = vb.lerp(vt, 0.14 + f * 0.70)
        pt = c + perp1 * (math.cos(ang) * r_spring) + perp2 * (math.sin(ang) * r_spring)
        helix_pts.append((pt.x, pt.y, pt.z))
    parts.append(tube(f"{name}_coil", helix_pts, r_spring * 0.21, spring_mat, col, bevel_res=1, res_u=1))
    return parts


# ==============================================================================
# SCULPTED ANATOMICAL RIDER (ROAD LEATHERS & MOTOCROSS GEAR + HELMETS)
# ==============================================================================
def build_helmet(head_pos, pitch_rad, is_offroad, mats, col):
    """Sculpted modern aerodynamic full-face / MX helmet (zero bowling-ball look!)."""
    hx, hy, hz = head_pos
    parts = []

    # Sculpted outer shell with forward-jutting chin bar & tapered crown
    if is_offroad:
        shell_secs = [
            # (y_local, width, height, z_local, sq, xc, top_pinch, bot_pinch)
            (-0.165, 0.105, 0.078, -0.058, 3.2, 0.0, 0.85, 1.0),  # Pointed MX chin vent bar
            (-0.115, 0.188, 0.165, -0.015, 2.5, 0.0, 0.92, 1.0),  # Cheek pads + open goggle port
            (-0.030, 0.228, 0.242,  0.018, 2.3, 0.0, 0.95, 1.0),  # Mid cranium
            ( 0.065, 0.222, 0.232,  0.022, 2.3, 0.0, 0.94, 0.98), # Rear skull
            ( 0.140, 0.155, 0.148,  0.012, 2.6, 0.0, 0.88, 0.95), # Rear aero ridge
        ]
    else:
        shell_secs = [
            (-0.148, 0.130, 0.095, -0.045, 2.8, 0.0, 0.90, 1.0),  # Road aero chin bar
            (-0.102, 0.205, 0.195, -0.008, 2.4, 0.0, 0.94, 1.0),  # Visor aperture brow/cheeks
            (-0.020, 0.230, 0.244,  0.016, 2.2, 0.0, 0.96, 1.0),  # Crown
            ( 0.072, 0.222, 0.230,  0.020, 2.2, 0.0, 0.94, 0.98), # Occipital
            ( 0.152, 0.140, 0.125,  0.024, 2.8, 0.0, 0.84, 0.92), # MotoGP rear aero spoiler tail!
        ]

    shell = loft("helm_shell", shell_secs, mats["Paint_Primary"], col, n_verts=16, subsurf=1, rot_x=pitch_rad, loc=head_pos)
    parts.append(shell)

    # Dark padded neck roll base
    neck = add_cylinder(
        "helm_neck", 0.092, 0.055,
        (hx, hy + 0.015, hz - 0.105), (pitch_rad + 0.15, 0.0, 0.0),
        mats["Seat"], col, segs=14,
    )
    parts.append(neck)

    if is_offroad:
        # MX mouth vent grill
        parts.append(add_box(
            "mx_chin_vent", (0.054, 0.022, 0.036),
            (hx, hy - 0.164, hz - 0.056), (pitch_rad + 0.18, 0.0, 0.0),
            mats["Carbon"], col, bevel=0.004,
        ))
        # Curved multi-ribbed MX Sun Peak Visor attached smoothly to helmet brow
        peak_secs = [
            (hy - 0.225, 0.095, 0.010, hz + 0.088, 3.4),
            (hy - 0.145, 0.175, 0.014, hz + 0.104, 3.2),
            (hy - 0.045, 0.215, 0.016, hz + 0.098, 2.8),
        ]
        parts.append(loft("mx_peak", peak_secs, mats["Paint_Secondary"], col, n_verts=12, subsurf=0))

        # 3D MX Goggles (colored outer frame + reflective iridium lens + wrap-around elastic strap)
        parts.append(add_box(
            "mx_goggle_frame", (0.172, 0.055, 0.072),
            (hx, hy - 0.105, hz + 0.006), (pitch_rad, 0.0, 0.0),
            mats["Paint_Secondary"], col, bevel=0.012,
        ))
        parts.append(add_box(
            "mx_goggle_lens", (0.154, 0.028, 0.054),
            (hx, hy - 0.124, hz + 0.006), (pitch_rad, 0.0, 0.0),
            mats["Visor"], col, bevel=0.008,
        ))
        # Elastic goggle strap wrapping around left/right/back of helmet
        strap_pts = [
            (hx + 0.085, hy - 0.090, hz + 0.008),
            (hx + 0.117, hy - 0.010, hz + 0.012),
            (hx + 0.095, hy + 0.105, hz + 0.015),
            (hx,         hy + 0.146, hz + 0.016),
            (hx - 0.095, hy + 0.105, hz + 0.015),
            (hx - 0.117, hy - 0.010, hz + 0.012),
            (hx - 0.085, hy - 0.090, hz + 0.008),
        ]
        parts.append(tube("mx_goggle_strap", strap_pts, 0.012, mats["Carbon"], col, bevel_res=1, res_u=2))
    else:
        # Wraparound full-face AGV/Shoei visor shield + side pivot pods + carbon rear Venturi wing
        visor_secs = [
            (-0.146, 0.162, 0.094,  0.008, 2.5),
            (-0.105, 0.218, 0.116,  0.014, 2.3),
            (-0.032, 0.236, 0.104,  0.018, 2.3),
        ]
        parts.append(loft("road_visor", visor_secs, mats["Visor"], col, n_verts=14, subsurf=1, rot_x=pitch_rad, loc=head_pos))
        for sx in (-0.114, 0.114):
            parts.append(add_cylinder(f"visor_piv_{sx}", 0.022, 0.012, (hx + sx, hy - 0.042, hz + 0.016), (0, math.pi / 2, 0), mats["Carbon"], col, segs=10))
        parts.append(add_box(
            "road_spoiler", (0.155, 0.070, 0.020),
            (hx, hy + 0.136, hz + 0.050), (pitch_rad - 0.24, 0.0, 0.0),
            mats["Carbon"], col, bevel=0.004,
        ))
        parts.append(add_box(
            "road_chin_vent", (0.048, 0.018, 0.022),
            (hx, hy - 0.148, hz - 0.052), (pitch_rad + 0.2, 0.0, 0.0),
            mats["Carbon"], col, bevel=0.003,
        ))

    return parts


def build_realistic_rider(posture, grip_l, grip_r, peg_l, peg_r, seat_y, seat_z, mats, col, s=1.0):
    """Anatomically sculpted rider joined into ONE `Rider` object at origin (0,0,0).

    posture: 'tuck' (sport/hyper), 'street' (naked), 'mx' (dirt/pit/supermoto/emoto)
    """
    is_offroad = posture == "mx"
    is_tuck = posture == "tuck"
    parts = []

    # Key anatomical landmarks along natural rider spine
    if is_tuck:
        pelvis = Vector((0.0, seat_y + 0.06, seat_z + 0.055))
        waist  = Vector((0.0, seat_y - 0.04, seat_z + 0.165))
        chest  = Vector((0.0, seat_y - 0.22, seat_z + 0.295))
        neck   = Vector((0.0, seat_y - 0.36, seat_z + 0.385))
        head_p = (0.0, seat_y - 0.44, seat_z + 0.515)
        helm_pitch = 0.24
        sh_w = 0.195
        sh_l = Vector(( sh_w, chest.y - 0.06, chest.z + 0.045))
        sh_r = Vector((-sh_w, chest.y - 0.06, chest.z + 0.045))
        el_l = Vector(( 0.275, (sh_l.y + grip_l[1]) * 0.54 + 0.05, (sh_l.z + grip_l[2]) * 0.48 - 0.04))
        el_r = Vector((-0.275, (sh_r.y + grip_r[1]) * 0.54 + 0.05, (sh_r.z + grip_r[2]) * 0.48 - 0.04))
        knee_x = 0.205
        knee_y = seat_y - 0.25
        knee_z = seat_z - 0.11
    elif posture == "street":
        pelvis = Vector((0.0, seat_y + 0.03, seat_z + 0.055))
        waist  = Vector((0.0, seat_y - 0.02, seat_z + 0.205))
        chest  = Vector((0.0, seat_y - 0.11, seat_z + 0.395))
        neck   = Vector((0.0, seat_y - 0.18, seat_z + 0.525))
        head_p = (0.0, seat_y - 0.22, seat_z + 0.680)
        helm_pitch = 0.08
        sh_w = 0.200
        sh_l = Vector(( sh_w, chest.y - 0.03, chest.z + 0.065))
        sh_r = Vector((-sh_w, chest.y - 0.03, chest.z + 0.065))
        el_l = Vector(( 0.305, (sh_l.y + grip_l[1]) * 0.52 + 0.05, (sh_l.z + grip_l[2]) * 0.48 - 0.04))
        el_r = Vector((-0.305, (sh_r.y + grip_r[1]) * 0.52 + 0.05, (sh_r.z + grip_r[2]) * 0.48 - 0.04))
        knee_x = 0.195
        knee_y = seat_y - 0.23
        knee_z = seat_z - 0.10
    else:
        # MX / E-Moto forward-leaning athletic attack posture (natural height, elbows up & out!)
        pelvis = Vector((0.0, seat_y + 0.03, seat_z + 0.045))
        waist  = Vector((0.0, seat_y - 0.04, seat_z + 0.180))
        chest  = Vector((0.0, seat_y - 0.16, seat_z + 0.345))
        neck   = Vector((0.0, seat_y - 0.25, seat_z + 0.460))
        head_p = (0.0, seat_y - 0.31, seat_z + 0.600)
        helm_pitch = 0.15
        sh_w = 0.195
        sh_l = Vector(( sh_w, chest.y - 0.03, chest.z + 0.058))
        sh_r = Vector((-sh_w, chest.y - 0.03, chest.z + 0.058))
        el_l = Vector(( max(0.32, grip_l[0] * 0.88), (sh_l.y + grip_l[1]) * 0.52 + 0.04, (sh_l.z + grip_l[2]) * 0.52 + 0.02))
        el_r = Vector((-max(0.32, abs(grip_r[0]) * 0.88), (sh_r.y + grip_r[1]) * 0.52 + 0.04, (sh_r.z + grip_r[2]) * 0.52 + 0.02))
        knee_x = 0.175 * (0.94 if s < 1.0 else 1.0)
        knee_y = seat_y - 0.24
        knee_z = seat_z - 0.11

    # 1. Sculpted Pelvis -> Waist -> Ribcage -> Shoulders -> Collar
    torso_stations = [
        (pelvis - Vector((0, -0.05, 0.03)), 0.27, 0.18, 2.5),
        (pelvis,                            0.31, 0.21, 2.4),
        (waist,                             0.28, 0.20, 2.3),
        (chest,                             0.38, 0.24, 2.4),
        (neck,                              0.32, 0.18, 2.4),
        (neck + (neck - chest).normalized() * 0.045, 0.16, 0.14, 2.2),
    ]
    parts.append(loft_path("rider_torso", torso_stations, mats["Suit"], col, n_verts=14, up_hint=(1.0, 0.0, 0.0)))

    # 2. MotoGP Aero Hump (road) OR Sculpted MX Chest & Spine Roost Protector (off-road)
    back_n = (Vector((0, 1, 0.45)) if not is_tuck else Vector((0, 0.65, 0.76))).normalized()
    if is_offroad:
        # Front & back MX chest armor roost plate in Suit_Accent
        p_ch_a = waist.lerp(chest, 0.35)
        p_ch_b = chest.lerp(neck, 0.55)
        armor_st = [
            (p_ch_a, 0.31, 0.245, 3.0),
            (chest,  0.40, 0.270, 3.0),
            (p_ch_b, 0.34, 0.210, 3.0),
        ]
        parts.append(loft_path("mx_roost_guard", armor_st, mats["Suit_Accent"], col, n_verts=12, up_hint=(1.0, 0.0, 0.0)))
    else:
        h0 = waist + back_n * 0.085
        h1 = chest + back_n * 0.115
        h2 = neck + back_n * 0.075
        parts.append(loft_path(
            "aero_hump",
            [(h0, 0.13, 0.06, 2.4), (h1, 0.18, 0.10, 2.3), (h2, 0.12, 0.06, 2.4)],
            mats["Suit_Accent"], col, n_verts=10, up_hint=(1.0, 0.0, 0.0),
        ))

    # 3. Helmet + Visor / MX Goggles
    parts.extend(build_helmet(head_p, helm_pitch, is_offroad, mats, col))

    # 4. Continuous Sculpted Arms + Shoulder Armor Cups + Gauntlet Gloves & Fingers
    for side, sh, el, gr_t in ((1, sh_l, el_l, grip_l), (-1, sh_r, el_r, grip_r)):
        gr = Vector(gr_t)
        wrist = el.lerp(gr, 0.80)
        bicep = sh.lerp(el, 0.48)
        forearm = el.lerp(wrist, 0.45)
        arm_st = [
            (sh - (el - sh).normalized() * 0.03, 0.118, 0.115, 2.2),
            (sh,                                  0.122, 0.118, 2.2),
            (bicep,                               0.102, 0.098, 2.2),
            (el,                                  0.092, 0.094, 2.3),
            (forearm,                             0.086, 0.084, 2.2),
            (wrist,                               0.068, 0.064, 2.4),
        ]
        parts.append(loft_path(f"rider_arm_{side}", arm_st, mats["Suit"], col, n_verts=10, up_hint=(1.0, 0.0, 0.0)))

        # Integrated contoured shoulder armor slider cap (NOT a floating ball!)
        sh_dir = (el - sh).normalized()
        parts.append(loft_path(
            f"sh_armor_{side}",
            [
                (sh - sh_dir * 0.035 + Vector((side * 0.012, 0, 0.015)), 0.095, 0.085, 2.8),
                (sh + Vector((side * 0.016, 0, 0.008)),                  0.126, 0.118, 2.6),
                (sh + sh_dir * 0.055 + Vector((side * 0.010, 0, 0)),     0.098, 0.092, 2.6),
            ],
            mats["Suit_Accent"], col, n_verts=10, up_hint=(1.0, 0.0, 0.0),
        ))

        # Flared gauntlet glove cuff + sculpted palm & fingers wrapped around grip
        glove_st = [
            (el.lerp(wrist, 0.62), 0.096, 0.092, 2.8),
            (wrist,                0.082, 0.074, 2.8),
            (gr,                   0.086, 0.056, 3.2),
            (gr + (gr - wrist).normalized() * 0.035, 0.076, 0.044, 3.2),
        ]
        parts.append(loft_path(
            f"glove_{side}", glove_st,
            mats["Suit_Accent"] if is_offroad else mats["Seat"],
            col, n_verts=10, up_hint=(1.0, 0.0, 0.0),
        ))

    # 5. Continuous Sculpted Legs (Hip -> Quad -> Knee -> Calf -> Ankle) + Knee Sliders + Hinged Racing/MX Boots
    for side, peg_t in ((1, peg_l), (-1, peg_r)):
        hip = Vector((side * 0.115, pelvis.y - 0.01, pelvis.z - 0.015))
        knee = Vector((side * knee_x, knee_y, knee_z))
        peg = Vector(peg_t)
        ankle = Vector((side * (abs(peg.x) - 0.015), peg.y + 0.045, peg.z + 0.085))
        quad = hip.lerp(knee, 0.46) + Vector((side * 0.012, 0.0, 0.014))
        calf = knee.lerp(ankle, 0.42) + Vector((0.0, 0.025, 0.0))

        leg_st = [
            (hip,   0.148, 0.155, 2.3),
            (quad,  0.138, 0.146, 2.3),
            (knee,  0.108, 0.114, 2.4),
            (calf,  0.112, 0.118, 2.3),
            (ankle, 0.082, 0.088, 2.5),
        ]
        parts.append(loft_path(f"rider_leg_{side}", leg_st, mats["Suit"], col, n_verts=10, up_hint=(1.0, 0.0, 0.0)))

        # Outer thigh accent stripe / knee puck or MX knee brace
        puck_pos = knee + Vector((side * 0.052, -0.012, 0.005))
        parts.append(add_box(
            f"knee_puck_{side}", (0.028, 0.095, 0.078),
            (puck_pos.x, puck_pos.y, puck_pos.z), (0.35, 0.0, side * -0.18),
            mats["Suit_Accent"] if not is_offroad else mats["Carbon"], col, bevel=0.010,
        ))

        # Sculpted Multi-Section Racing / MX Boot (shin plate -> ankle hinge -> arch -> toe slider on footpeg!)
        shin_top = knee.lerp(ankle, 0.36)
        heel = Vector((ankle.x, peg.y + 0.075, peg.z + 0.018))
        arch = Vector((ankle.x, peg.y - 0.005, peg.z + 0.016))
        toe  = Vector((ankle.x * 0.96, peg.y - 0.115, peg.z + 0.005))
        boot_mat = mats["Suit_Accent"] if is_offroad else mats["Seat"]
        boot_st = [
            (shin_top, 0.118, 0.124, 2.8),
            (ankle,    0.098, 0.110, 2.8),
            (heel,     0.092, 0.096, 3.2),
            (arch,     0.094, 0.078, 3.2),
            (toe,      0.078, 0.050, 3.4),
        ]
        parts.append(loft_path(f"boot_{side}", boot_st, boot_mat, col, n_verts=10, up_hint=(1.0, 0.0, 0.0)))
        # Boot rubber sole & MX buckle / toe slider accent
        parts.append(add_box(
            f"boot_sole_{side}", (0.088, 0.215, 0.018),
            (arch.x, (heel.y + toe.y) * 0.5, peg.z - 0.010), (0.08, 0.0, 0.0),
            mats["Carbon"], col, bevel=0.004,
        ))

    return join_objects(parts, "Rider", col, origin=(0.0, 0.0, 0.0))


# ==============================================================================
# BUILDER 1: ROAD SUPERBIKES, HYPERBIKE (H2) & HYPER-NAKED (MT-09)
# ==============================================================================
def build_road_bike(spec, scene):
    col_name = f"Bike_{spec['id']}"
    col = ensure_collection(scene, col_name, clear=True)
    mats = make_materials_fresh(spec)

    wb = spec["wheelbase"]
    y_front = -wb * 0.5
    y_rear = wb * 0.5
    is_naked = spec["style"] == "naked"
    is_hyper = spec["style"] == "hyper"
    single_sided = bool(spec.get("single_sided", False))
    fs = spec["fairing_scale"] or 1.0
    th = spec["tail_height"]

    # ---- Wheels (Profiled sport tires, 5-Y hollow cast alloy rims, hollow wave rotors & rear sprocket) ----
    wheel_f = build_wheel("WheelFront", y_front, 0.060, 5, True, mats, col, radius=WHEEL_R, thin_spokes=False, knobby=False, is_rear=False)
    wheel_r = build_wheel("WheelRear", y_rear, spec["tyre_rear_w"], 5, False, mats, col, radius=WHEEL_R, thin_spokes=False, knobby=False, is_rear=True, single_sided=single_sided)

    body_parts = []

    # ---- Gold Öhlins USD Front Forks, Radial Brembo Calipers, CNC Triple Clamps & Levers ----
    triple_top_y = y_front + 0.235
    triple_top_z = 0.865 if is_naked else 0.835
    fork_dx = 0.108
    outer_fork_mat = mats["Metal_Dark"] if spec["id"] in ("ktm_rc390", "kawa_h2") else mats["Gold_Fork"]

    for sx in (-fork_dx, fork_dx):
        p_bot = Vector((sx, y_front, WHEEL_R))
        p_top = Vector((sx, triple_top_y, triple_top_z))
        p_split = p_bot.lerp(p_top, 0.42)
        # Chrome inner stanchion (lower half of USD fork)
        body_parts.append(tube(f"fork_in_{sx}", [p_bot, p_split + (p_top - p_bot).normalized() * 0.05], 0.020, mats["Chrome"], col, 2, 1))
        # Anodized gold/black outer USD fork tube (upper half)
        body_parts.append(tube(f"fork_out_{sx}", [p_split, p_top + (p_top - p_bot).normalized() * 0.02], 0.027, outer_fork_mat, col, 2, 1))
        # Top preload cap
        body_parts.append(add_cylinder(f"fork_cap_{sx}", 0.024, 0.016, p_top + Vector((0, 0.004, 0.012)), (0.35, 0, 0), mats["Gold_Fork"], col, segs=10))
        # CNC bottom axle lug + Radial 4-Piston Brembo Caliper
        body_parts.append(add_box(f"fork_lug_{sx}", (0.044, 0.075, 0.072), (sx, y_front + 0.024, WHEEL_R + 0.008), (0.35, 0, 0), mats["Metal_Dark"], col, bevel=0.008))
        cal_x = sx * 0.68 if abs(sx) > 0.08 else sx
        disc_x = -0.072 if sx < 0 else 0.072
        body_parts.extend(build_radial_caliper(f"fcal_{sx}", disc_x, y_front + 0.108, WHEEL_R + 0.038, -0.35, mats, col, scale=0.95))

    body_parts.append(add_cylinder("front_axle", 0.018, 0.25, (0.0, y_front, WHEEL_R), (0, math.pi / 2, 0), mats["Alloy_Silver"], col, segs=12))
    body_parts.append(add_box("triple_top", (0.255, 0.080, 0.026), (0.0, triple_top_y, triple_top_z), (0.35, 0, 0), mats["Alloy_Silver"], col, bevel=0.007))
    body_parts.append(add_box("triple_bot", (0.260, 0.085, 0.030), (0.0, triple_top_y - 0.076, triple_top_z - 0.175), (0.35, 0, 0), mats["Metal_Dark"], col, bevel=0.007))

    # Sculpted aerodynamic front fender with fork-leg side skirts
    fender_secs = [
        (y_front - 0.19, 0.115, 0.018, WHEEL_R + 0.265, 3.2),
        (y_front - 0.04, 0.152, 0.024, WHEEL_R + 0.332, 3.2),
        (y_front + 0.11, 0.156, 0.024, WHEEL_R + 0.312, 3.2),
        (y_front + 0.21, 0.125, 0.020, WHEEL_R + 0.210, 3.2),
    ]
    body_parts.append(loft("front_fender", fender_secs, mats["Paint_Primary"] if not is_hyper else mats["Carbon"], col, n_verts=12, subsurf=1))

    # ---- Swingarm (Single-Sided on Ducati V4S / Ninja H2, Braced Gull-Wing on others), Shock & Drivetrain ----
    piv_y = 0.18
    piv_z = 0.43
    if single_sided:
        # Beefy sculpted left-side (+X) single-sided cast swingarm leaving right wheel face completely exposed!
        sw_st = [
            ((0.105, piv_y, piv_z),              0.085, 0.135, 2.8),
            ((0.145, (piv_y + y_rear) * 0.5, 0.37), 0.068, 0.145, 2.8),
            ((0.135, y_rear, WHEEL_R),           0.058, 0.110, 2.8),
        ]
        body_parts.append(loft_path("single_swingarm", sw_st, mats["Alloy_Silver"] if spec["id"] == "ducati_v4s" else mats["Metal_Dark"], col, n_verts=10))
    else:
        sw_mat = mats["Alloy_Silver"] if spec.get("alloy_frame") else mats["Metal_Dark"]
        for sx in (-1, 1):
            sw_st = [
                ((sx * 0.125, piv_y, piv_z),                   0.036, 0.095, 3.0),
                ((sx * 0.140, (piv_y + y_rear) * 0.52, 0.375), 0.034, 0.112, 3.0),
                ((sx * 0.136, y_rear + 0.02, WHEEL_R),         0.030, 0.062, 3.2),
            ]
            body_parts.append(loft_path(f"swingarm_{sx}", sw_st, sw_mat, col, n_verts=10))
        body_parts.append(add_cylinder("rear_axle", 0.018, 0.31, (0.0, y_rear, WHEEL_R), (0, math.pi / 2, 0), mats["Alloy_Silver"], col, segs=10))

    # Rear brake caliper + Carbon rear hugger + Helical coil monoshock + 3D Drive Chain!
    rcal_x = (spec["tyre_rear_w"] + 0.014) if single_sided else -(spec["tyre_rear_w"] + 0.014)
    body_parts.extend(build_radial_caliper("rcal", rcal_x, y_rear - 0.085, WHEEL_R + 0.065, 0.55, mats, col, scale=0.72, mat_key="Metal_Dark"))

    hugger_secs = [
        (y_rear - 0.27, 0.18, 0.018, WHEEL_R + 0.18, 3.2),
        (y_rear - 0.14, 0.21, 0.020, WHEEL_R + 0.33, 3.2),
        (y_rear + 0.01, 0.19, 0.016, WHEEL_R + 0.355, 3.2),
    ]
    body_parts.append(loft("rear_hugger", hugger_secs, mats["Carbon"], col, n_verts=10, subsurf=1))

    body_parts.extend(build_coil_shock("rear_shock", (0.0, y_rear - 0.34, 0.35), (0.0, 0.10, 0.62), mats["Gold_Fork"], mats, col, r_spring=0.032))
    body_parts.append(build_drive_chain("drive_chain", spec["tyre_rear_w"] + 0.022, (0.14, 0.42), 0.045, (y_rear, WHEEL_R), 0.112, mats, col))

    # ---- Detailed Multi-Cylinder Engine, Clutch/Stator Covers, Radiator & Headers ----
    eng_w = 0.31 if is_naked else 0.28
    # Lower crankcase
    body_parts.append(add_box("crankcase", (eng_w, 0.36, 0.22), (0.0, 0.02, 0.39), (-0.06, 0, 0), mats["Metal_Dark"], col, bevel=0.028))
    # Forward-inclined multi-cylinder bank & DOHC valve cover
    body_parts.append(add_box("cyl_bank", (eng_w + 0.02, 0.20, 0.22), (0.0, -0.13, 0.54), (-0.52, 0, 0), mats["Alloy_Silver"] if is_naked else mats["Metal_Dark"], col, bevel=0.020))
    body_parts.append(add_box("valve_cover", (eng_w + 0.03, 0.16, 0.065), (0.0, -0.19, 0.64), (-0.52, 0, 0), mats["Gold_Fork"] if is_naked else mats["Alloy_Silver"], col, bevel=0.012))
    # Sculpted right clutch cover (-X) & left stator cover (+X)
    body_parts.append(add_cylinder("clutch_cov", 0.098, 0.055, (-eng_w * 0.52, 0.06, 0.38), (0, math.pi / 2, 0), mats["Carbon"] if is_hyper else mats["Metal_Dark"], col, segs=16))
    body_parts.append(add_cylinder("clutch_inner", 0.068, 0.064, (-eng_w * 0.53, 0.06, 0.38), (0, math.pi / 2, 0), mats["Gold_Fork"] if spec["id"] in ("ducati_v4s", "yam_mt09") else mats["Alloy_Silver"], col, segs=14))
    body_parts.append(add_cylinder("stator_cov", 0.082, 0.050, (eng_w * 0.52, -0.03, 0.39), (0, math.pi / 2, 0), mats["Alloy_Silver"], col, segs=14))
    if is_hyper:
        # Ninja H2 centrifugal supercharger scroll housing on left side!
        body_parts.append(add_cylinder("h2_supercharger", 0.068, 0.065, (eng_w * 0.56, 0.08, 0.53), (0, math.pi / 2, 0), mats["Paint_Secondary"], col, segs=16))

    # Curved radiator behind front wheel
    body_parts.append(add_box("radiator", (0.33 if is_naked else 0.29, 0.045, 0.24), (0.0, y_front + 0.34, 0.49), (-0.34, 0, 0), mats["Metal_Dark"], col, bevel=0.008))
    for sx in (-0.168, 0.168):
        if is_naked:
            body_parts.append(add_box(f"rad_guard_{sx}", (0.022, 0.08, 0.23), (sx, y_front + 0.34, 0.49), (-0.34, 0, 0), mats["Alloy_Silver"], col, bevel=0.005))

    # 3/4-into-1 Swept Titanium Exhaust Header Pipes out of front cylinder bank!
    n_hdr = 3 if spec["id"] == "yam_mt09" else (2 if spec["id"] in ("ktm_rc390", "ducati_v4s") else 4)
    for hi in range(n_hdr):
        hx = (hi - (n_hdr - 1) * 0.5) * (0.068 if n_hdr == 4 else 0.085)
        h_pts = [
            (hx, -0.22, 0.50),
            (hx * 0.85, -0.31, 0.37),
            (hx * 0.45 - 0.04, -0.18, 0.24),
            (-0.07, 0.06, 0.23),
        ]
        body_parts.append(tube(f"hdr_pipe_{hi}", h_pts, 0.015, mats["Rotor_Steel"], col, bevel_res=2, res_u=2))

    # ---- Frame (Signature Exposed Trellis OR Sculpted Twin-Spar Cast Aluminum Perimeter Frame) ----
    if spec["trellis"]:
        tmat = mats[spec["trellis"]]
        for sx in (-1, 1):
            p_ht = (sx * 0.115, triple_top_y + 0.03, triple_top_z - 0.05)
            p_hb = (sx * 0.115, triple_top_y - 0.03, triple_top_z - 0.20)
            p_mt = (sx * 0.172, -0.02, 0.72)
            p_mb = (sx * 0.168, -0.04, 0.55)
            p_pv = (sx * 0.148, piv_y, piv_z + 0.03)
            p_st = (sx * 0.125, 0.56, th - 0.07)
            body_parts.append(tube(f"tr_1_{sx}", [p_ht, p_mt, p_pv], 0.015, tmat, col, 2, 1))
            body_parts.append(tube(f"tr_2_{sx}", [p_hb, p_mb, p_pv], 0.014, tmat, col, 2, 1))
            body_parts.append(tube(f"tr_3_{sx}", [p_ht, p_mb], 0.011, tmat, col, 2, 1))
            body_parts.append(tube(f"tr_4_{sx}", [p_hb, p_mt], 0.011, tmat, col, 2, 1))
            body_parts.append(tube(f"tr_5_{sx}", [p_mt, p_st], 0.013, tmat, col, 2, 1))
            body_parts.append(tube(f"tr_6_{sx}", [p_pv, p_st], 0.012, tmat, col, 2, 1))
    else:
        fmat = mats["Alloy_Silver"] if (spec.get("alloy_frame") or spec["id"] in ("honda_cbr", "suz_gsxr")) else mats["Metal_Dark"]
        for sx in (-1, 1):
            spar_st = [
                ((sx * 0.105, triple_top_y + 0.02, triple_top_z - 0.09), 0.028, 0.105, 3.2),
                ((sx * 0.170, -0.05, 0.66),                              0.032, 0.115, 3.2),
                ((sx * 0.150, piv_y, piv_z + 0.04),                      0.034, 0.125, 3.0),
            ]
            body_parts.append(loft_path(f"twin_spar_{sx}", spar_st, fmat, col, n_verts=10))

    # CNC Rearset Footpegs + Heel Guards
    peg_y = 0.16 if is_naked else 0.24
    peg_z = 0.40
    peg_l = (0.195, peg_y, peg_z)
    peg_r = (-0.195, peg_y, peg_z)
    for sx in (-1, 1):
        body_parts.append(add_cylinder(f"peg_{sx}", 0.012, 0.082, (sx * 0.195, peg_y, peg_z), (0, math.pi / 2, 0), mats["Alloy_Silver"], col, segs=8))
        body_parts.append(add_box(f"heel_guard_{sx}", (0.010, 0.11, 0.075), (sx * 0.158, peg_y + 0.05, peg_z + 0.045), (-0.25, 0, 0), mats["Carbon"], col, bevel=0.003))

    # ---- Sculpted Creased Fuel Tank + Filler Cap ----
    tank_secs = [
        (triple_top_y + 0.04, 0.22 * (fs if not is_naked else 1.0), 0.12, 0.83, 3.4, 0.0, 0.88, 1.0),
        (-0.21,               0.37 * (fs if not is_naked else 1.02), 0.22, 0.89, 3.0, 0.0, 0.82, 1.0),
        (-0.04,               0.34 * (fs if not is_naked else 0.98), 0.23, 0.91, 2.8, 0.0, 0.84, 0.92),
        ( 0.13,               0.22,                                  0.14, 0.81, 3.0, 0.0, 0.90, 0.95),
    ]
    body_parts.append(loft("fuel_tank", tank_secs, mats["Paint_Primary"], col, n_verts=16, subsurf=1))
    body_parts.append(add_cylinder("fuel_cap", 0.042, 0.012, (0.0, -0.14, 0.995), (0.14, 0, 0), mats["Alloy_Silver"], col, segs=14))

    if is_naked:
        # MT-09 signature side tank air-intake scoops in Paint_Secondary!
        for sx in (-1, 1):
            scoop_secs = [
                (triple_top_y - 0.01, 0.055, 0.14, 0.77, 3.4),
                (-0.18,               0.068, 0.19, 0.79, 3.4),
                (-0.03,               0.038, 0.11, 0.77, 3.2),
            ]
            body_parts.append(loft(f"mt_scoop_{sx}", scoop_secs, mats["Paint_Secondary"], col, n_verts=10, loc=(sx * 0.185, 0, 0)))

    # ---- Contoured Rider Seat & Sharp Vented MotoGP Tail ----
    seat_y = 0.24 if not is_naked else 0.20
    seat_z = 0.775
    seat_secs = [
        (0.08, 0.20, 0.048, 0.765, 3.2),
        (0.25, 0.26, 0.062, 0.765, 3.2),
        (0.41, 0.23, 0.068, 0.795, 3.4),
    ]
    body_parts.append(loft("rider_seat", seat_secs, mats["Seat"], col, n_verts=12, subsurf=1))

    tail_end_y = y_rear + (0.05 if not is_naked else -0.05)
    tail_half_w = 0.122 if not is_naked else 0.110
    tail_secs = [
        (0.33,              0.25,             0.11, 0.77,      3.4, 0.0, 0.90, 0.85),
        (0.50,              tail_half_w * 2.0, 0.13, th - 0.03, 3.4, 0.0, 0.88, 0.82),
        (tail_end_y - 0.09, tail_half_w * 1.4, 0.09, th + 0.02, 3.4, 0.0, 0.85, 0.85),
        (tail_end_y,        0.070,            0.042, th + 0.045, 3.2, 0.0, 0.85, 0.85),
    ]
    body_parts.append(loft("tail_unit", tail_secs, mats["Paint_Secondary"], col, n_verts=14, subsurf=1))

    if spec.get("aero_tail"):
        # R1 / Ducati V4 / RSV4 / H2 open aero-tunnel tail flying buttress fins!
        for sx in (-1, 1):
            body_parts.append(add_box(
                f"tail_wing_{sx}", (0.022, 0.24, 0.075),
                (sx * (tail_half_w + 0.022), 0.56, th + 0.015), (-0.22, sx * 0.22, 0),
                mats["Paint_Primary"], col, bevel=0.004,
            ))

    # Twin-blade glowing LED BrakeLight + sleek tail tidy fender
    for sx in (-0.038, 0.038):
        body_parts.append(add_box(
            f"brake_blade_{sx}", (0.052, 0.035, 0.024),
            (sx, tail_end_y + 0.005, th + 0.036), (-0.25, 0, sx * -2.2),
            mats["BrakeLight"], col, bevel=0.004,
        ))
    body_parts.append(tube("tail_tidy", [(0.0, tail_end_y - 0.10, th - 0.03), (0.0, tail_end_y + 0.04, th - 0.14)], 0.010, mats["Carbon"], col, 1, 1))

    add_empty("NumberTailL", (tail_half_w + 0.028, 0.54, th - 0.01), col)
    add_empty("NumberTailR", (-(tail_half_w + 0.028), 0.54, th - 0.01), col)

    # ---- Cockpit: Handlebars / Clip-ons, Levers, Master Cylinder, TFT Screen & Mirrors ----
    if is_naked:
        grip_l = (0.375, triple_top_y + 0.055, 0.985)
        grip_r = (-0.375, triple_top_y + 0.055, 0.985)
        bar_pts = [grip_l, (0.17, triple_top_y + 0.015, 0.965), (0.0, triple_top_y + 0.005, 0.945), (-0.17, triple_top_y + 0.015, 0.965), grip_r]
        body_parts.append(tube("fatbar", bar_pts, 0.013, mats["Metal_Dark"], col, 2, 2))
        # Bar-end streetfighter mirrors
        for sx, gr in ((1, grip_l), (-1, grip_r)):
            mx = gr[0] + sx * 0.025
            body_parts.append(tube(f"bem_stem_{sx}", [gr, (mx + sx * 0.02, gr[1] - 0.02, gr[2] + 0.08)], 0.006, mats["Metal_Dark"], col, 1, 1))
            body_parts.append(add_box(f"bem_head_{sx}", (0.075, 0.018, 0.048), (mx + sx * 0.04, gr[1] - 0.025, gr[2] + 0.095), (0.2, 0, sx * -0.2), mats["Carbon"], col, bevel=0.006))
    else:
        grip_l = (0.310, triple_top_y + 0.055, 0.840)
        grip_r = (-0.310, triple_top_y + 0.055, 0.840)
        body_parts.append(tube("clipon_l", [(fork_dx, triple_top_y - 0.01, triple_top_z - 0.025), grip_l], 0.013, mats["Metal_Dark"], col, 2, 1))
        body_parts.append(tube("clipon_r", [(-fork_dx, triple_top_y - 0.01, triple_top_z - 0.025), grip_r], 0.013, mats["Metal_Dark"], col, 2, 1))

    # Rubber grips, brake/clutch levers & front brake fluid reservoir cup
    for sx, gr in ((1, grip_l), (-1, grip_r)):
        body_parts.append(add_cylinder(f"grip_{sx}", 0.017, 0.11, (gr[0] - sx * 0.03, gr[1] - 0.01, gr[2]), (0.0, math.pi / 2 + sx * 0.12, -sx * 0.22), mats["Seat"], col, segs=10))
        body_parts.append(add_box(f"lever_{sx}", (0.105, 0.010, 0.012), (gr[0] - sx * 0.02, gr[1] - 0.055, gr[2] - 0.008), (0.0, 0.0, -sx * 0.28), mats["Alloy_Silver"], col, bevel=0.002))
    body_parts.append(add_cylinder("brake_res", 0.017, 0.034, (grip_r[0] + 0.08, grip_r[1] - 0.03, grip_r[2] + 0.042), (0, 0, 0), mats["Glass"], col, segs=10))

    # Full-color TFT instrument cluster
    body_parts.append(add_box("tft_case", (0.145, 0.022, 0.082), (0.0, triple_top_y - 0.125, triple_top_z + 0.072), (-0.58, 0, 0), mats["Carbon"], col, bevel=0.006))
    body_parts.append(add_box("tft_screen", (0.126, 0.008, 0.066), (0.0, triple_top_y - 0.118, triple_top_z + 0.076), (-0.58, 0, 0), mats["Visor"], col, bevel=0.002))

    # ---- Front Fairing / Headlight Mask / Double-Bubble Windscreen / Aero Winglets ----
    if is_naked:
        # MT-09 angular cyber-LED streetfighter mask (no boxy cube!)
        hl_y = y_front + 0.125
        hl_z = 0.835
        mask_secs = [
            (hl_y - 0.055, 0.15, 0.11, hl_z - 0.01, 2.8, 0.0, 0.78, 1.0),
            (hl_y + 0.015, 0.24, 0.19, hl_z + 0.02, 2.6, 0.0, 0.88, 0.92),
            (hl_y + 0.095, 0.20, 0.16, hl_z + 0.04, 2.8, 0.0, 0.92, 0.90),
        ]
        body_parts.append(loft("mt_mask", mask_secs, mats["Paint_Primary"], col, n_verts=12, subsurf=1))
        body_parts.append(add_cylinder("mt_proj", 0.038, 0.045, (0.0, hl_y - 0.048, hl_z - 0.012), (math.pi / 2, 0, 0), mats["Headlight"], col, segs=16))
        for sx in (-1, 1):
            body_parts.append(add_box(f"mt_drl_{sx}", (0.062, 0.022, 0.014), (sx * 0.072, hl_y - 0.045, hl_z + 0.042), (0.15, sx * -0.34, sx * -0.18), mats["Headlight"], col, bevel=0.003))
        add_empty("NumberNose", (0.0, hl_y - 0.058, hl_z + 0.115), col)
    else:
        nose_tip_y = y_front - 0.055 * fs
        # Sharp Shark-Nose Upper Fairing (pinched pointed snout widening into twin upper shoulders)
        nose_secs = [
            (nose_tip_y,          0.13 * fs, 0.072 * fs, 0.765, 3.0, 0.0, 0.75, 1.0),
            (nose_tip_y + 0.11,   0.31 * fs, 0.175 * fs, 0.805, 3.0, 0.0, 0.84, 0.95),
            (nose_tip_y + 0.27,   0.42 * fs, 0.210 * fs, 0.845, 3.0, 0.0, 0.88, 0.85),
            (triple_top_y + 0.12, 0.39 * fs, 0.155 * fs, 0.855, 3.2, 0.0, 0.92, 0.80),
        ]
        body_parts.append(loft("upper_cowl", nose_secs, mats["Paint_Primary"], col, n_verts=16, subsurf=1))

        # Open Sculpted Side Fairing Panels with Gill Extractor Cutouts (wrapping engine cleanly, NOT blobs!)
        for sx in (-1, 1):
            sf_upper = [
                ((sx * 0.175 * fs, nose_tip_y + 0.20, 0.73), 0.036, 0.15, 3.4),
                ((sx * 0.195 * fs, -0.22,             0.64), 0.042, 0.24, 3.4),
                ((sx * 0.182 * fs,  0.02,             0.56), 0.036, 0.18, 3.4),
            ]
            body_parts.append(loft_path(f"side_cowl_up_{sx}", sf_upper, mats["Paint_Primary"], col, n_verts=10))
            sf_mid = [
                ((sx * 0.170 * fs, y_front + 0.25, 0.52), 0.034, 0.20, 3.4),
                ((sx * 0.188 * fs, -0.14,          0.47), 0.038, 0.22, 3.4),
                ((sx * 0.165 * fs,  0.14,          0.42), 0.030, 0.13, 3.4),
            ]
            body_parts.append(loft_path(f"side_cowl_lo_{sx}", sf_mid, mats["Paint_Secondary"], col, n_verts=10))

        # Sharp V-Keel Racing Bellypan
        belly_secs = [
            (y_front + 0.30, 0.25 * fs, 0.085, 0.265, 2.8, 0.0, 1.0, 0.65),
            (-0.04,          0.31 * fs, 0.105, 0.245, 2.8, 0.0, 1.0, 0.68),
            ( 0.24,          0.25 * fs, 0.085, 0.268, 3.0, 0.0, 1.0, 0.72),
        ]
        body_parts.append(loft("race_bellypan", belly_secs, mats["Paint_Secondary"] if not is_hyper else mats["Carbon"], col, n_verts=12, subsurf=1))

        # Curved Double-Bubble Clear Windscreen
        ws_secs = [
            (nose_tip_y + 0.07, 0.17 * fs, 0.032, 0.835, 2.6, 0.0, 0.78, 1.0),
            (nose_tip_y + 0.23, 0.27 * fs, 0.055, 0.955, 2.4, 0.0, 0.80, 1.0),
            (nose_tip_y + 0.39, 0.29 * fs, 0.045, 1.045, 2.4, 0.0, 0.82, 1.0),
        ]
        body_parts.append(loft("windscreen", ws_secs, mats["Glass"], col, n_verts=14, subsurf=1))

        # Aerodynamic Winglet Fairing Mirrors
        for sx in (-1, 1):
            m_root = (sx * 0.165 * fs, nose_tip_y + 0.22, 0.875)
            m_tip  = (sx * 0.315 * fs, nose_tip_y + 0.25, 0.955)
            body_parts.append(tube(f"mir_stalk_{sx}", [m_root, m_tip], 0.008, mats["Carbon"], col, 1, 1))
            body_parts.append(add_box(f"mir_head_{sx}", (0.095, 0.036, 0.042), (m_tip[0] + sx * 0.03, m_tip[1] + 0.01, m_tip[2]), (0.12, 0, sx * -0.18), mats["Carbon"], col, bevel=0.006))

        # Brand-Specific Headlight & Ram-Air Nose Signatures
        hl_y = nose_tip_y + 0.022
        hl_type = spec["headlight"]
        if hl_type == "r1_m1":
            # Yamaha R1: Central MotoGP M1 intake + razor DRL eyebrows + underslung twin LED pods
            body_parts.append(add_box("m1_intake", (0.072, 0.07, 0.058), (0.0, hl_y + 0.015, 0.765), (0.20, 0, 0), mats["Carbon"], col, bevel=0.008))
            for sx in (-1, 1):
                body_parts.append(add_box(f"r1_drl_{sx}", (0.088, 0.022, 0.012), (sx * 0.095 * fs, hl_y + 0.035, 0.785), (0.28, sx * -0.22, sx * -0.24), mats["Headlight"], col, bevel=0.002))
                body_parts.append(add_cylinder(f"r1_pod_{sx}", 0.022, 0.045, (sx * 0.092 * fs, hl_y + 0.045, 0.735), (math.pi / 2, 0, 0), mats["Headlight"], col, segs=12))
        elif hl_type == "rc_shield":
            # KTM RC 390 wide translucent LED shield + side turn blades
            body_parts.append(add_box("rc_hl", (0.155, 0.032, 0.068), (0.0, hl_y + 0.018, 0.775), (0.36, 0, 0), mats["Headlight"], col, bevel=0.010))
        elif hl_type == "stacked":
            # Suzuki GSX-R1000R stacked diamond LED + twin SRAD intakes
            body_parts.append(add_box("gsxr_hl", (0.082, 0.028, 0.072), (0.0, hl_y + 0.014, 0.775), (0.34, 0.78, 0), mats["Headlight"], col, bevel=0.008))
            for sx in (-1, 1):
                body_parts.append(add_box(f"srad_{sx}", (0.062, 0.06, 0.038), (sx * 0.105 * fs, hl_y + 0.04, 0.765), (0.22, 0, sx * -0.18), mats["Carbon"], col, bevel=0.005))
        elif hl_type == "triple":
            # Aprilia RSV4 signature triple headlamp + perimeter DRL
            body_parts.append(add_box("rsv_hl_c", (0.064, 0.028, 0.046), (0.0, hl_y + 0.012, 0.765), (0.32, 0, 0), mats["Headlight"], col, bevel=0.006))
            for sx in (-1, 1):
                body_parts.append(add_box(f"rsv_hl_{sx}", (0.078, 0.028, 0.038), (sx * 0.102 * fs, hl_y + 0.032, 0.782), (0.32, sx * -0.18, sx * -0.22), mats["Headlight"], col, bevel=0.006))
        elif hl_type == "single_ram":
            # Kawasaki Ninja H2 central projector + twin carbon Ram-Air ducts & chin spoilers
            body_parts.append(add_cylinder("h2_hl", 0.044, 0.048, (0.0, hl_y + 0.010, 0.770), (math.pi / 2, 0, 0), mats["Headlight"], col, segs=16))
            for sx in (-1, 1):
                body_parts.append(add_box(f"h2_ram_{sx}", (0.072, 0.09, 0.052), (sx * 0.118 * fs, hl_y + 0.055, 0.775), (0.18, 0, sx * -0.15), mats["Carbon"], col, bevel=0.007))
        else:
            # Sharp twin slant LED eyes (ZX-6R, Fireblade, M1000RR, Panigale V4 S)
            h_slim = 0.022 if hl_type == "twin_slim" else 0.036
            for sx in (-1, 1):
                if hl_type == "twin_slim":
                    body_parts.append(add_box(f"v4_int_{sx}", (0.076, 0.045, 0.040), (sx * 0.082 * fs, hl_y + 0.058, 0.772), (0.28, 0, sx * -0.22), mats["Carbon"], col, bevel=0.005))
                body_parts.append(add_box(f"hl_eye_{sx}", (0.082, 0.024, h_slim), (sx * 0.085 * fs, hl_y + 0.052, 0.784), (0.32, sx * -0.18, sx * -0.24), mats["Headlight"], col, bevel=0.004))
            if spec["ram_air"] and hl_type != "twin_slim":
                body_parts.append(add_box("ram_mouth", (0.068, 0.05, 0.040), (0.0, hl_y + 0.030, 0.752), (0.20, 0, 0), mats["Carbon"], col, bevel=0.006))

        # MotoGP / WSBK Aerodynamic Winglets (M-Box, Fireblade Duct, Ducati/Aprilia Biplane, H2 Hyper)
        wtype = spec["winglets"]
        if wtype:
            wmat = mats["Carbon"] if wtype in ("m_carbon", "hyper", "biplane") else mats["Paint_Primary"]
            for sx in (-1, 1):
                base_x = sx * 0.190 * fs
                if wtype in ("m_carbon", "box_duct"):
                    # Enclosed MotoGP box-loop winglet (BMW M1000RR / Honda CBR1000RR-R)
                    body_parts.append(add_box(f"w_top_{sx}", (0.115, 0.16, 0.012), (base_x + sx * 0.052, nose_tip_y + 0.25, 0.765), (0.20, 0, sx * -0.14), wmat, col, bevel=0.003))
                    body_parts.append(add_box(f"w_bot_{sx}", (0.105, 0.15, 0.012), (base_x + sx * 0.048, nose_tip_y + 0.27, 0.695), (0.20, 0, sx * 0.10), wmat, col, bevel=0.003))
                    body_parts.append(add_box(f"w_end_{sx}", (0.012, 0.15, 0.078), (base_x + sx * 0.105, nose_tip_y + 0.26, 0.730), (0.20, 0, 0), wmat, col, bevel=0.003))
                elif wtype == "biplane":
                    # Ducati V4 S / Aprilia RSV4 twin stacked biplane aero blades
                    body_parts.append(add_box(f"bp_1_{sx}", (0.120, 0.15, 0.012), (base_x + sx * 0.055, nose_tip_y + 0.24, 0.775), (0.22, sx * 0.15, sx * -0.16), wmat, col, bevel=0.003))
                    body_parts.append(add_box(f"bp_2_{sx}", (0.095, 0.13, 0.011), (base_x + sx * 0.045, nose_tip_y + 0.28, 0.715), (0.22, sx * 0.15, sx * -0.14), wmat, col, bevel=0.003))
                else:
                    span = 0.145 if wtype == "hyper" else 0.095
                    body_parts.append(add_box(f"wing_{sx}", (span, 0.17, 0.014), (base_x + sx * span * 0.45, nose_tip_y + 0.25, 0.765), (0.18, sx * 0.18, sx * -0.15), wmat, col, bevel=0.004))
                    if wtype == "hyper":
                        body_parts.append(add_box(f"wing_fin_{sx}", (0.014, 0.13, 0.085), (base_x + sx * span * 0.92, nose_tip_y + 0.26, 0.795), (0.14, 0, 0), mats["Chrome"], col, bevel=0.003))

        add_empty("NumberNose", (0.0, nose_tip_y + 0.025, 0.848), col)

    # ---- Right-Side (-X) / Underbelly Exhaust Muffler Systems + Flame Anchors ----
    ex_type = spec["exhaust"]
    if ex_type in ("underbelly_short", "underbelly_twin"):
        tip_y = 0.29 if ex_type == "underbelly_short" else 0.31
        body_parts.append(add_box("ub_box", (0.14, 0.22, 0.075), (0.0, 0.14, 0.255), (-0.06, 0, 0), mats["Metal_Dark"], col, bevel=0.016))
        if ex_type == "underbelly_twin":
            for sx in (-0.115, 0.115):
                body_parts.append(add_cylinder(f"ub_tip_{sx}", 0.024, 0.075, (sx, tip_y, 0.268), (math.pi / 2 - 0.18, 0, sx * -1.8), mats["Rotor_Steel"], col, segs=12))
            add_empty("ExhaustL", (0.125, tip_y + 0.04, 0.27), col)
            add_empty("ExhaustR", (-0.125, tip_y + 0.04, 0.27), col)
        else:
            body_parts.append(add_cylinder("ub_tip_r", 0.028, 0.080, (-0.135, tip_y, 0.275), (math.pi / 2 - 0.24, 0, 0.25), mats["Rotor_Steel"], col, segs=12))
            add_empty("ExhaustL", (-0.115, tip_y + 0.04, 0.28), col)
            add_empty("ExhaustR", (-0.155, tip_y + 0.04, 0.28), col)
    else:
        # Authentic Rider's Right (-X) Akrapovic-style Hexagonal / Titanium Megaphone Muffler!
        is_big = ex_type == "side_big_slash"
        is_short = ex_type == "side_short"
        is_high = ex_type == "side_high"
        tip_y = y_rear + (0.05 if is_big else (-0.10 if is_short else (-0.01 if not is_high else 0.02)))
        tip_z = 0.61 if (is_big or is_high) else (0.48 if is_short else 0.55)
        can_x = -0.225
        body_parts.append(tube("mid_pipe", [(-0.07, 0.06, 0.23), (-0.16, 0.26, 0.30), (can_x, tip_y - 0.30, tip_z - 0.11)], 0.026, mats["Rotor_Steel"], col, 2, 2))
        can_st = [
            ((can_x, tip_y - 0.31, tip_z - 0.115), 0.065, 0.085, 3.2),
            ((can_x, tip_y - 0.24, tip_z - 0.088), 0.092 if not is_big else 0.115, 0.125 if not is_big else 0.145, 3.0),
            ((can_x, tip_y - 0.03, tip_z - 0.010), 0.095 if not is_big else 0.122, 0.128 if not is_big else 0.152, 3.0),
            ((can_x, tip_y + 0.03, tip_z + 0.012), 0.068, 0.092, 3.2),
        ]
        body_parts.append(loft_path("muffler_can", can_st, mats["Chrome"] if is_big else mats["Rotor_Steel"], col, n_verts=10))
        body_parts.append(add_cylinder("muffler_cap", 0.038, 0.055, (can_x, tip_y + 0.038, tip_z + 0.016), (math.pi / 2 - 0.34, 0, 0), mats["Carbon"], col, segs=10))
        add_empty("ExhaustL", (can_x + 0.025, tip_y + 0.06, tip_z + 0.02), col)
        add_empty("ExhaustR", (can_x - 0.025, tip_y + 0.06, tip_z + 0.02), col)

    body_obj = join_objects(body_parts, "BikeBody", col, origin=(0.0, 0.0, 0.0))
    rider_obj = build_realistic_rider("street" if is_naked else "tuck", grip_l, grip_r, peg_l, peg_r, seat_y, seat_z, mats, col)
    return col, [wheel_f, wheel_r, body_obj, rider_obj], mats


# ==============================================================================
# BUILDER 2: OFF-ROAD / E-MOTO / FULL-SIZE EMX / RALLY / GAS 4T & 2T MX / PIT
# ==============================================================================
def build_offroad_bike(spec, scene):
    col_name = f"Bike_{spec['id']}"
    col = ensure_collection(scene, col_name, clear=True)
    mats = make_materials_fresh(spec)

    style = spec["style"]
    arch = spec.get("arch", "emx_full")
    is_pit = style == "pit"
    is_sm = style == "supermoto"
    is_lite = arch in ("emoto_lite", "emoto_xxx")
    is_rally = arch == "emx_rally"
    is_elec = spec.get("electric", True)
    s = 0.82 if is_pit else (0.93 if is_lite else 1.0)

    if is_sm:
        rf, rr = 0.31, 0.31
        tw_f, tw_r = 0.060, 0.080
        knobby = False
    elif is_pit:
        rf, rr = 0.27, 0.25
        tw_f, tw_r = 0.046, 0.055
        knobby = True
    elif is_lite:
        rf, rr = 0.335, 0.325
        tw_f, tw_r = 0.042, 0.050
        knobby = True
    else:
        rf, rr = 0.36, 0.34
        tw_f, tw_r = 0.046, 0.062
        knobby = True

    wb = spec["wheelbase"]
    y_front = -wb * 0.5
    y_rear = wb * 0.5

    # Cross-laced 24-spoke wire wheels (with 3D knobby tread on dirt/pit, street slicks on Varg SM!)
    wheel_f = build_wheel("WheelFront", y_front, tw_f, 24, False, mats, col, radius=rf, thin_spokes=True, knobby=knobby, is_rear=False)
    wheel_r = build_wheel("WheelRear", y_rear, tw_r, 24, False, mats, col, radius=rr, thin_spokes=True, knobby=knobby, is_rear=True)

    body_parts = []
    head_y = y_front + 0.27 * s
    head_z = (0.96 if not is_sm else 0.91) * s
    fork_dx = (0.092 if is_lite else 0.105) * s
    upper_fork_mat = mats["Metal_Dark"] if (is_lite and "eride" not in spec["id"]) else mats["Gold_Fork"]

    # ---- Long-Travel USD Forks + Wrap-Around Lower Fork Guards + Front Radial Caliper ----
    for sx in (-fork_dx, fork_dx):
        p_bot = Vector((sx, y_front, rf))
        p_top = Vector((sx, head_y, head_z))
        p_mid = p_bot.lerp(p_top, 0.45)
        body_parts.append(tube(f"mx_fork_lo_{sx}", [p_bot, p_mid + (p_top - p_bot).normalized() * 0.04], 0.018 * s, mats["Chrome"], col, 2, 1))
        body_parts.append(tube(f"mx_fork_up_{sx}", [p_mid, p_top + (p_top - p_bot).normalized() * 0.02], 0.025 * s, upper_fork_mat, col, 2, 1))
        # Molded lower plastic fork guard protecting chrome stanchion!
        g_bot = p_bot + Vector((0, -0.020, 0.01))
        g_top = p_mid + Vector((0, -0.024, -0.01))
        body_parts.append(loft_path(
            f"fork_guard_{sx}",
            [(g_bot, 0.042 * s, 0.022 * s, 3.2), (g_bot.lerp(g_top, 0.5), 0.046 * s, 0.026 * s, 3.2), (g_top, 0.036 * s, 0.018 * s, 3.2)],
            mats["Carbon"] if is_lite else mats["Paint_Primary"], col, n_verts=8,
        ))
    # Front brake caliper on Rider's Left (+X)
    body_parts.extend(build_radial_caliper("mx_fcal", tw_f + 0.012, y_front + 0.085, rf + 0.032, -0.35, mats, col, scale=0.82 if not is_sm else 0.95, mat_key="Gold_Fork" if is_sm else "Metal_Dark"))

    body_parts.append(add_cylinder("f_axle", 0.015 * s, 0.23 * s, (0, y_front, rf), (0, math.pi / 2, 0), mats["Alloy_Silver"], col, segs=10))
    body_parts.append(add_box("tc_top", (fork_dx * 2.35, 0.068 * s, 0.024 * s), (0, head_y, head_z), (0.38, 0, 0), mats["Alloy_Silver"], col, bevel=0.005))
    body_parts.append(add_box("tc_bot", (fork_dx * 2.35, 0.072 * s, 0.026 * s), (0, head_y - 0.075 * s, head_z - 0.20 * s), (0.38, 0, 0), mats["Alloy_Silver"], col, bevel=0.005))

    # ---- High Upswept Sculpted MX Front Fender ----
    fz_base = head_z - (0.23 if not is_sm else 0.26) * s
    fender_secs = [
        (y_front - 0.27 * s, 0.085 * s, 0.014, fz_base - 0.01 * s, 3.2),
        (y_front - 0.08 * s, 0.135 * s, 0.020, fz_base + 0.02 * s, 3.0),
        (head_y - 0.08 * s,  0.145 * s, 0.024, fz_base + 0.01 * s, 3.0),
        (head_y + 0.09 * s,  0.125 * s, 0.018, fz_base - 0.06 * s, 3.0),
    ]
    body_parts.append(loft("mx_fender_f", fender_secs, mats["Carbon"] if (is_lite and spec["id"].startswith("surron")) else mats["Paint_Primary"], col, n_verts=10))

    # ---- Front Number Plate / Enduro Headlight Mask / Dakar Rally Tower ----
    plate_y = head_y - 0.075 * s
    plate_z = head_z - 0.035 * s
    if is_rally:
        # Rfn Ares Rally: Tall clear Dakar Navigation Tower + stacked twin LED Rally Projectors!
        tower_secs = [
            (plate_y - 0.09, 0.18, 0.04, plate_z - 0.08, 3.2),
            (plate_y - 0.07, 0.24, 0.05, plate_z + 0.08, 3.0),
            (plate_y - 0.02, 0.21, 0.03, plate_z + 0.27, 2.8),
        ]
        body_parts.append(loft("rally_tower_ws", tower_secs, mats["Glass"], col, n_verts=10))
        body_parts.append(add_box("rally_cowl", (0.21, 0.09, 0.22), (0, plate_y - 0.03, plate_z - 0.02), (0.20, 0, 0), mats["Paint_Primary"], col, bevel=0.015))
        for rz in (-0.045, 0.025):
            body_parts.append(add_cylinder(f"rally_hl_{rz}", 0.036, 0.045, (0, plate_y - 0.08, plate_z + rz), (math.pi / 2, 0, 0), mats["Headlight"], col, segs=14))
        add_empty("NumberNose", (0.0, plate_y - 0.085, plate_z + 0.14), col)
    elif spec.get("headlight_mask"):
        # Sculpted hexagonal Enduro / E-Moto LED Headlight Mask
        mask_secs = [
            (plate_y - 0.025, 0.15 * s, 0.035, plate_z - 0.10 * s, 3.2),
            (plate_y - 0.032, 0.22 * s, 0.048, plate_z - 0.01 * s, 3.0),
            (plate_y - 0.012, 0.19 * s, 0.036, plate_z + 0.10 * s, 3.2),
        ]
        body_parts.append(loft("enduro_mask", mask_secs, mats["Paint_Primary"] if not is_lite else mats["Carbon"], col, n_verts=10))
        body_parts.append(add_box("enduro_led", (0.135 * s, 0.028, 0.052 * s), (0, plate_y - 0.050, plate_z - 0.03 * s), (0.32, 0, 0), mats["Headlight"], col, bevel=0.006))
        add_empty("NumberNose", (0.0, plate_y - 0.048, plate_z + 0.045 * s), col)
    else:
        # Crisp White Curved Motocross Front Number Plate (NEVER a dark block!)
        np_secs = [
            (plate_y - 0.020, 0.15 * s, 0.018, plate_z - 0.10 * s, 3.4),
            (plate_y - 0.028, 0.22 * s, 0.022, plate_z,            3.2),
            (plate_y - 0.008, 0.19 * s, 0.018, plate_z + 0.11 * s, 3.4),
        ]
        body_parts.append(loft("mx_front_plate", np_secs, mats["Number_Plate"], col, n_verts=10))
        # Subtle hidden daytime LED accent bar under plate so night mode Headlight material exists
        body_parts.append(add_box("mx_led_bar", (0.09 * s, 0.020, 0.016), (0, plate_y - 0.022, plate_z - 0.115 * s), (0.30, 0, 0), mats["Headlight"], col))
        add_empty("NumberNose", (0.0, plate_y - 0.042, plate_z + 0.01), col)

    # ---- High-Rise Tapered MX/MTB Handlebar, Bar Pad, Levers & Optional Handguards ----
    bar_rise = 0.135 if is_lite else 0.115
    grip_l = (0.395 * s, head_y + 0.035 * s, head_z + bar_rise * s)
    grip_r = (-0.395 * s, head_y + 0.035 * s, head_z + bar_rise * s)
    bar_pts = [
        grip_l,
        (0.20 * s, head_y + 0.015, head_z + (bar_rise - 0.015) * s),
        (0.08 * s, head_y + 0.005, head_z + 0.045 * s),
        (-0.08 * s, head_y + 0.005, head_z + 0.045 * s),
        (-0.20 * s, head_y + 0.015, head_z + (bar_rise - 0.015) * s),
        grip_r,
    ]
    body_parts.append(tube("mx_bar", bar_pts, 0.012, mats["Metal_Dark"], col, 2, 1))
    body_parts.append(add_cylinder("bar_pad", 0.024 * s, 0.16 * s, (0, head_y + 0.01, head_z + 0.068 * s), (0, math.pi / 2, 0), mats["Paint_Secondary"], col, segs=10))
    for sx, gr in ((1, grip_l), (-1, grip_r)):
        body_parts.append(add_cylinder(f"mxgrip_{sx}", 0.016, 0.115 * s, (gr[0] - sx * 0.04, gr[1], gr[2]), (0, math.pi / 2, 0), mats["Seat"], col, segs=8))
        body_parts.append(add_box(f"mxlever_{sx}", (0.10 * s, 0.010, 0.011), (gr[0] - sx * 0.06, gr[1] - 0.048, gr[2] - 0.005), (0, 0, -sx * 0.22), mats["Alloy_Silver"], col, bevel=0.002))
        if spec.get("handguards"):
            body_parts.append(add_box(
                f"handguard_{sx}", (0.13 * s, 0.035, 0.068 * s),
                (gr[0] - sx * 0.04, gr[1] - 0.072, gr[2] + 0.005), (0.12, 0, -sx * 0.18),
                mats["Paint_Primary"], col, bevel=0.006,
            ))

    # ---- Swingarm, Rear Caliper, Linkage Helical Monoshock & 3D Drive Chain ----
    piv_y = 0.17 * s
    piv_z = 0.42 * s
    sw_mat = mats["Metal_Dark"] if is_lite else mats["Alloy_Silver"]
    for sx in (-1, 1):
        sw_st = [
            ((sx * 0.108 * s, piv_y, piv_z),                       0.028 * s, 0.072 * s, 3.2),
            ((sx * 0.118 * s, (piv_y + y_rear) * 0.52, rr + 0.04), 0.026 * s, 0.082 * s, 3.2),
            ((sx * 0.114 * s, y_rear + 0.02, rr),                  0.024 * s, 0.052 * s, 3.2),
        ]
        body_parts.append(loft_path(f"mx_sw_{sx}", sw_st, sw_mat, col, n_verts=8))
    body_parts.append(add_cylinder("r_axle", 0.015 * s, 0.26 * s, (0, y_rear, rr), (0, math.pi / 2, 0), mats["Alloy_Silver"], col, segs=10))
    body_parts.extend(build_radial_caliper("mx_rcal", -(tw_r + 0.012), y_rear - 0.075, rr + 0.055, 0.5, mats, col, scale=0.68, mat_key="Metal_Dark"))
    body_parts.extend(build_coil_shock("mx_shock", (0.0, y_rear - 0.34 * s, rr + 0.01), (0.0, 0.10 * s, 0.68 * s), mats["Paint_Secondary"], mats, col, r_spring=0.030 * s))
    body_parts.append(build_drive_chain("mx_chain", tw_r + 0.022, (0.12 * s, 0.41 * s), 0.038 * s, (y_rear, rr), min(rr * 0.73 * 0.76, 0.128), mats, col))
    # Rear lower chain guide block under rear sprocket
    body_parts.append(add_box("chain_guide", (0.032, 0.10 * s, 0.075 * s), (tw_r + 0.022, y_rear - 0.08 * s, rr - 0.10 * s), (-0.25, 0, 0), mats["Paint_Secondary"], col, bevel=0.005))

    peg_l = (0.175 * s, 0.09 * s, 0.36 * s)
    peg_r = (-0.175 * s, 0.09 * s, 0.36 * s)
    for sx in (-1, 1):
        body_parts.append(add_cylinder(f"mx_peg_{sx}", 0.014, 0.082 * s, (sx * 0.175 * s, 0.09 * s, 0.36 * s), (0, math.pi / 2, 0), mats["Alloy_Silver"], col, segs=8))

    # ==========================================================================
    # DISTINCT ARCHITECTURE BODYWORK & POWERTRAINS
    # ==========================================================================
    if is_lite:
        # ---- SUR-RON / TALARIA STING & XXX / E-RIDE PRO / SEGWAY / 79BIKE ----
        # Authentic Open Forged Twin-Beam Aluminum E-Moto Frame + Exposed Vertical 72V Battery Pack!
        for sx in (-1, 1):
            upper_spar = [
                ((sx * 0.055, head_y + 0.02, head_z - 0.05), 0.026, 0.072, 3.2),
                ((sx * 0.108, -0.04 * s,     0.67 * s),      0.030, 0.088, 3.2),
                ((sx * 0.102, piv_y,         piv_z + 0.04),  0.032, 0.095, 3.2),
            ]
            lower_loop = [
                ((sx * 0.052, head_y - 0.04, head_z - 0.18), 0.022, 0.056, 3.2),
                ((sx * 0.096, -0.15 * s,     0.42 * s),      0.024, 0.062, 3.2),
                ((sx * 0.098,  0.06 * s,     0.32 * s),      0.026, 0.065, 3.2),
                ((sx * 0.100, piv_y,         piv_z - 0.03),  0.028, 0.068, 3.2),
            ]
            body_parts.append(loft_path(f"emoto_uspar_{sx}", upper_spar, mats["Paint_Primary"], col, n_verts=8))
            body_parts.append(loft_path(f"emoto_lspar_{sx}", lower_loop, mats["Paint_Primary"], col, n_verts=8))
            # Open triangulated rear subframe tubes
            body_parts.append(tube(f"emoto_sub1_{sx}", [(sx * 0.095, 0.04 * s, 0.68 * s), (sx * 0.078, 0.48 * s, 0.80 * s)], 0.013, mats["Metal_Dark"], col, 1, 1))
            body_parts.append(tube(f"emoto_sub2_{sx}", [(sx * 0.098, piv_y, piv_z + 0.05), (sx * 0.078, 0.42 * s, 0.77 * s)], 0.012, mats["Metal_Dark"], col, 1, 1))

        # Exposed removable vertical 60V/72V Battery Pack + Hinged Top Battery Lid + Accent Badge!
        body_parts.append(add_box("emoto_battery", (0.148 * s, 0.195 * s, 0.37 * s), (0, -0.06 * s, 0.56 * s), (-0.34, 0, 0), mats["Carbon"], col, bevel=0.014))
        body_parts.append(add_box("batt_badge", (0.156 * s, 0.12 * s, 0.08 * s), (0, -0.07 * s, 0.60 * s), (-0.34, 0, 0), mats["Paint_Secondary"], col, bevel=0.006))
        body_parts.append(add_box("batt_lid", (0.158 * s, 0.21 * s, 0.045 * s), (0, -0.12 * s, 0.74 * s), (-0.28, 0, 0), mats["Paint_Primary"], col, bevel=0.012))
        # Finned controller heatsink in front of battery + bottom PMSM electric motor + bash skidplate
        body_parts.append(add_box("esc_controller", (0.125 * s, 0.055 * s, 0.17 * s), (0, -0.20 * s, 0.53 * s), (-0.38, 0, 0), mats["Alloy_Silver"], col, bevel=0.008))
        body_parts.append(add_cylinder("pmsm_motor", 0.082 * s, 0.185 * s, (0, 0.05 * s, 0.35 * s), (0, math.pi / 2, 0), mats["Metal_Dark"], col, segs=16))
        body_parts.append(add_cylinder("motor_cover", 0.064 * s, 0.198 * s, (0, 0.05 * s, 0.35 * s), (0, math.pi / 2, 0), mats["Paint_Secondary"], col, segs=14))
        body_parts.append(add_box("skid_plate", (0.16 * s, 0.26 * s, 0.020), (0, -0.02 * s, 0.285 * s), (-0.20, 0, 0), mats["Carbon"], col, bevel=0.006))

        # Slim flat e-moto saddle & sleek compact rear mudguard + LED tail bar
        seat_y = 0.22 * s
        seat_z = 0.80 * s
        seat_secs = [
            (-0.02 * s, 0.14 * s, 0.048, 0.79 * s, 3.2),
            ( 0.24 * s, 0.165 * s, 0.058, 0.80 * s, 3.2),
            ( 0.48 * s, 0.13 * s, 0.048, 0.82 * s, 3.2),
        ]
        body_parts.append(loft("emoto_seat", seat_secs, mats["Seat"], col, n_verts=10))
        rf_secs = [
            (0.42 * s,        0.13 * s, 0.018, 0.80 * s, 3.2),
            (y_rear + 0.02,   0.11 * s, 0.016, 0.85 * s, 3.2),
            (y_rear + 0.20 * s, 0.07 * s, 0.014, 0.88 * s, 3.2),
        ]
        body_parts.append(loft("emoto_rfender", rf_secs, mats["Carbon"] if arch == "emoto_lite" else mats["Paint_Primary"], col, n_verts=8))
        body_parts.append(add_box("brake_light", (0.085 * s, 0.030, 0.024), (0, y_rear + 0.16 * s, 0.855 * s), (-0.28, 0, 0), mats["BrakeLight"], col, bevel=0.004))

        for sx in (-1, 1):
            body_parts.append(add_box(f"emoto_numpanel_{sx}", (0.016, 0.22 * s, 0.10 * s), (sx * 0.088 * s, 0.36 * s, 0.75 * s), (0.15, 0, 0), mats["Paint_Secondary"], col, bevel=0.004))
        add_empty("NumberTailL", (0.102 * s, 0.36 * s, 0.75 * s), col)
        add_empty("NumberTailR", (-0.102 * s, 0.36 * s, 0.75 * s), col)
        add_empty("ExhaustL", (0.04, y_rear + 0.14 * s, 0.84 * s), col)
        add_empty("ExhaustR", (-0.04, y_rear + 0.14 * s, 0.84 * s), col)

    else:
        # ---- FULL-SIZE ELECTRIC MX (STARK VARG / STORM BEE / KOMODO) & GAS 4T / 2T / PIT MX (KAYO) ----
        # Perimeter twin-spar aluminum / chromoly cradle frame
        fmat = mats["Alloy_Silver"] if spec["id"] in ("kayo_k6", "stark_varg_mx", "stark_varg_sm") else mats["Metal_Dark"]
        for sx in (-1, 1):
            body_parts.append(tube(f"mx_fr_up_{sx}", [(sx * 0.045, head_y + 0.02, head_z - 0.06), (sx * 0.125 * s, -0.02 * s, 0.68 * s), (sx * 0.118 * s, piv_y, piv_z + 0.03)], 0.018 * s, fmat, col, 2, 1))
            body_parts.append(tube(f"mx_fr_lo_{sx}", [(0.0, head_y - 0.04, head_z - 0.20 * s), (0.0, -0.18 * s, 0.34 * s), (sx * 0.105 * s, 0.08 * s, 0.30 * s), (sx * 0.115 * s, piv_y, piv_z - 0.03)], 0.015 * s, fmat, col, 2, 1))
            body_parts.append(tube(f"mx_sub_{sx}", [(sx * 0.110 * s, 0.08 * s, 0.68 * s), (sx * 0.095 * s, y_rear - 0.06, 0.84 * s)], 0.013 * s, mats["Metal_Dark"], col, 1, 1))

        if is_elec:
            # Stark Varg / Storm Bee / Komodo: Honeycomb finned structural battery pack + coaxial Carbon/Alloy drive unit
            body_parts.append(add_box("emx_batt_case", (0.195 * s, 0.30 * s, 0.33 * s), (0, -0.08 * s, 0.54 * s), (-0.24, 0, 0), mats["Alloy_Silver"] if "stark" in spec["id"] else mats["Carbon"], col, bevel=0.018))
            for ri in range(4):
                rz = (0.44 + ri * 0.055) * s
                body_parts.append(add_box(f"batt_rib_{ri}", (0.208 * s, 0.25 * s, 0.012), (0, -0.08 * s, rz), (-0.24, 0, 0), mats["Metal_Dark"], col))
            body_parts.append(add_cylinder("emx_motor", 0.092 * s, 0.22 * s, (0, 0.09 * s, 0.38 * s), (0, math.pi / 2, 0), mats["Carbon"], col, segs=16))
            add_empty("ExhaustL", (0.04, y_rear + 0.16 * s, 0.88 * s), col)
            add_empty("ExhaustR", (-0.04, y_rear + 0.16 * s, 0.88 * s), col)
        else:
            # KAYO Gas Powertrains: Pit Horizontal Cylinder vs Full-Size 4-Stroke DOHC vs 2-Stroke Expansion Chamber!
            body_parts.append(add_box("gas_cases", (0.195 * s, 0.25 * s, 0.20 * s), (0, 0.04 * s, 0.39 * s), (-0.06, 0, 0), mats["Metal_Dark"], col, bevel=0.022))
            body_parts.append(add_cylinder("gas_clutch", 0.078 * s, 0.045 * s, (-0.105 * s, 0.06 * s, 0.38 * s), (0, math.pi / 2, 0), mats["Alloy_Silver"], col, segs=14))

            if arch == "gas_pit":
                # Horizontal forward-pointing finned pit-bike cylinder (TSD 110 / TT125)!
                body_parts.append(add_box("pit_cyl", (0.135 * s, 0.21 * s, 0.13 * s), (0, -0.14 * s, 0.39 * s), (0.14, 0, 0), mats["Alloy_Silver"], col, bevel=0.014))
                for fi in range(4):
                    fy = (-0.08 - fi * 0.036) * s
                    body_parts.append(add_box(f"pit_fin_{fi}", (0.155 * s, 0.008, 0.148 * s), (0, fy, 0.39 * s), (0.14, 0, 0), mats["Alloy_Silver"], col))
                hdr_pts = [(-0.04 * s, -0.22 * s, 0.35 * s), (-0.12 * s, -0.12 * s, 0.32 * s), (-0.15 * s, 0.16 * s, 0.56 * s), (-0.155 * s, y_rear - 0.22 * s, 0.76 * s)]
                body_parts.append(tube("pit_hdr", hdr_pts, 0.016 * s, mats["Rotor_Steel"], col, 2, 2))
            else:
                # Upright 250cc cylinder + DOHC red/silver valve head + twin radiators
                body_parts.append(add_box("mx_cyl", (0.145 * s, 0.145 * s, 0.17 * s), (0, -0.05 * s, 0.54 * s), (-0.16, 0, 0), mats["Alloy_Silver"], col, bevel=0.016))
                body_parts.append(add_box("mx_head", (0.155 * s, 0.155 * s, 0.065 * s), (0, -0.07 * s, 0.64 * s), (-0.16, 0, 0), mats["Paint_Primary"], col, bevel=0.012))
                for sx in (-0.105 * s, 0.105 * s):
                    body_parts.append(add_box(f"mx_rad_{sx}", (0.045 * s, 0.095 * s, 0.23 * s), (sx, -0.19 * s, 0.68 * s), (-0.28, 0, 0), mats["Alloy_Silver"], col, bevel=0.005))

                if arch == "gas_2t":
                    # KAYO KT250 2T: Iconic Fat Hydroformed 2-Stroke Expansion Chamber ("Fatty Pipe")!
                    pipe_st = [
                        ((-0.03, -0.14, 0.50), 0.036, 0.036, 2.0),
                        ((-0.11, -0.26, 0.44), 0.062, 0.062, 2.0),
                        ((-0.18, -0.20, 0.43), 0.112, 0.112, 2.0),  # Fat expansion belly cone!
                        ((-0.19, -0.04, 0.49), 0.105, 0.105, 2.0),
                        ((-0.17,  0.14, 0.60), 0.054, 0.054, 2.0),
                        ((-0.16, y_rear - 0.24, 0.77), 0.026, 0.026, 2.0),  # Stinger pipe
                    ]
                    body_parts.append(loft_path("kt250_expansion_chamber", pipe_st, mats["Chrome"], col, n_verts=12))
                else:
                    # 4-Stroke swept stainless header + MegaBomb resonator bulge on right side (-X)
                    hdr_pts = [(0.02, -0.14 * s, 0.54 * s), (-0.13 * s, -0.22 * s, 0.52 * s), (-0.165 * s, 0.02, 0.53 * s), (-0.165 * s, 0.26 * s, 0.67 * s), (-0.16 * s, y_rear - 0.24 * s, 0.78 * s)]
                    body_parts.append(tube("mx_4t_hdr", hdr_pts, 0.019 * s, mats["Rotor_Steel"], col, 2, 2))
                    body_parts.append(add_cylinder("megabomb", 0.032 * s, 0.14 * s, (-0.165 * s, -0.05 * s, 0.525 * s), (math.pi / 2, 0, 0), mats["Rotor_Steel"], col, segs=10))

            # Tucked Pro-Circuit Aluminum Silencer under right (-X) rear number plate!
            tip_y = y_rear + 0.04 * s
            tip_z = (0.83 if not is_pit else 0.79) * s
            sil_x = -0.155 * s
            sil_st = [
                ((sil_x, tip_y - 0.28 * s, tip_z - 0.07 * s), 0.055 * s, 0.082 * s, 3.0),
                ((sil_x, tip_y,            tip_z),            0.058 * s, 0.086 * s, 3.0),
            ]
            body_parts.append(loft_path("mx_silencer", sil_st, mats["Alloy_Silver"], col, n_verts=10))
            body_parts.append(add_cylinder("mx_sil_tip", 0.026 * s, 0.045, (sil_x, tip_y + 0.02, tip_z + 0.006), (math.pi / 2 - 0.24, 0, 0), mats["Carbon"], col, segs=10))
            add_empty("ExhaustL", (sil_x + 0.02, tip_y + 0.05, tip_z + 0.01), col)
            add_empty("ExhaustR", (sil_x - 0.02, tip_y + 0.05, tip_z + 0.01), col)

        # ---- Razor-Sharp Modern MX Tank, Flowing Radiator Shrouds, Flat Gripper Seat & Number Panels ----
        tank_secs = [
            (head_y + 0.03, 0.13 * s, 0.08 * s, 0.84 * s, 3.2),
            (-0.12 * s,     0.18 * s, 0.12 * s, 0.86 * s, 3.0),
            ( 0.08 * s,     0.15 * s, 0.09 * s, 0.82 * s, 3.0),
        ]
        body_parts.append(loft("mx_slim_tank", tank_secs, mats["Carbon"] if not is_elec else mats["Paint_Primary"], col, n_verts=10))
        if not is_elec:
            body_parts.append(add_cylinder("mx_gas_cap", 0.028 * s, 0.018, (0, -0.13 * s, 0.925 * s), (0.15, 0, 0), mats["Metal_Dark"], col, segs=10))

        # Sculpted swept MX radiator shrouds flowing cleanly from front forks back into seat!
        for sx in (-1, 1):
            sh_st = [
                ((sx * 0.145 * s, head_y - 0.04 * s, 0.81 * s), 0.020, 0.11 * s, 3.4),
                ((sx * 0.158 * s, -0.18 * s,         0.73 * s), 0.026, 0.24 * s, 3.4),
                ((sx * 0.122 * s,  0.04 * s,         0.77 * s), 0.022, 0.13 * s, 3.4),
                ((sx * 0.105 * s,  0.22 * s,         0.79 * s), 0.018, 0.08 * s, 3.4),
            ]
            body_parts.append(loft_path(f"mx_shroud_{sx}", sh_st, mats["Paint_Primary"], col, n_verts=8))

        # Long slim flat MX gripper seat
        seat_y = 0.20 * s
        seat_z = 0.84 * s
        seat_secs = [
            (-0.08 * s, 0.13 * s, 0.042, 0.855 * s, 3.2),
            ( 0.20 * s, 0.165 * s, 0.058, 0.835 * s, 3.2),
            ( 0.48 * s, 0.14 * s, 0.050, 0.865 * s, 3.2),
        ]
        body_parts.append(loft("mx_seat", seat_secs, mats["Seat"], col, n_verts=10))

        # Sleek contoured side number panels + pointed upswept rear fender + LED BrakeLight
        panel_x = 0.122 * s
        for sx in (-1, 1):
            np_st = [
                ((sx * (panel_x - 0.01), 0.22 * s, 0.78 * s), 0.018, 0.10 * s, 3.4),
                ((sx * panel_x,          0.40 * s, 0.79 * s), 0.022, 0.15 * s, 3.4),
                ((sx * (panel_x - 0.02), 0.57 * s, 0.84 * s), 0.016, 0.09 * s, 3.4),
            ]
            body_parts.append(loft_path(f"mx_side_panel_{sx}", np_st, mats["Paint_Secondary"], col, n_verts=8))
        add_empty("NumberTailL", (panel_x + 0.022, 0.40 * s, 0.79 * s), col)
        add_empty("NumberTailR", (-(panel_x + 0.022), 0.40 * s, 0.79 * s), col)

        rf_secs = [
            (0.40 * s,          0.145 * s, 0.022, 0.84 * s, 3.2),
            (y_rear - 0.02,     0.130 * s, 0.020, 0.89 * s, 3.2),
            (y_rear + 0.22 * s, 0.068 * s, 0.016, 0.93 * s, 3.4),
        ]
        body_parts.append(loft("mx_fender_r", rf_secs, mats["Paint_Primary"], col, n_verts=10))
        body_parts.append(add_box("brake_light", (0.088 * s, 0.032, 0.024), (0, y_rear + 0.18 * s, 0.905 * s), (-0.26, 0, 0), mats["BrakeLight"], col, bevel=0.004))

    body_obj = join_objects(body_parts, "BikeBody", col, origin=(0.0, 0.0, 0.0))
    rider_obj = build_realistic_rider("mx", grip_l, grip_r, peg_l, peg_r, seat_y, seat_z, mats, col, s=s)
    return col, [wheel_f, wheel_r, body_obj, rider_obj], mats


# ==============================================================================
# STUDIO LIGHTING, BATCH GLB EXPORT & VERIFICATION RENDERS
# ==============================================================================
def setup_studio(scene):
    env_col = ensure_collection(scene, "StudioEnv", clear=True)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=60.0)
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
        bsdf.inputs["Base Color"].default_value = (0.09, 0.11, 0.14, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.55
        bsdf.inputs["Metallic"].default_value = 0.15
    gobj.data.materials.append(gmat)
    link_only(gobj, env_col)

    # 3-Point Automotive Studio Lighting (Key Sun + Cool Softbox Fill + Rim Backlight)
    sun_d = bpy.data.lights.new("MotoSun", type="SUN")
    sun_d.energy = 3.4
    sun_d.color = (1.0, 0.96, 0.90)
    sun = bpy.data.objects.new("MotoSun", sun_d)
    sun.rotation_euler = (math.radians(48), math.radians(16), math.radians(-42))
    link_only(sun, env_col)

    fill_d = bpy.data.lights.new("MotoFill", type="AREA")
    fill_d.energy = 280.0
    fill_d.size = 7.0
    fill_d.color = (0.78, 0.88, 1.0)
    fill = bpy.data.objects.new("MotoFill", fill_d)
    fill.location = (-5.5, -5.5, 4.2)
    fill.rotation_euler = (Vector((0.0, 0.0, 0.75)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    link_only(fill, env_col)

    rim_d = bpy.data.lights.new("MotoRim", type="AREA")
    rim_d.energy = 340.0
    rim_d.size = 5.0
    rim_d.color = (1.0, 0.92, 0.82)
    rim_l = bpy.data.objects.new("MotoRim", rim_d)
    rim_l.location = (4.5, 4.8, 3.8)
    rim_l.rotation_euler = (Vector((0.0, 0.0, 0.85)) - rim_l.location).to_track_quat("-Z", "Y").to_euler()
    link_only(rim_l, env_col)

    cam_d = bpy.data.cameras.new("MotoCam")
    cam_d.lens = 48.0
    cam = bpy.data.objects.new("MotoCam", cam_d)
    link_only(cam, env_col)
    scene.camera = cam
    return cam


def point_camera(cam, loc, target, lens=48.0):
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


def build_all(export_dir=DEFAULT_EXPORT_DIR, render_previews=True, blend_path=DEFAULT_BLEND_PATH,
              ids=None, clear_all=True, lineup_renders=True):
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
    closeup_ids = {
        "ktm_rc390", "yam_mt09", "ducati_v4s", "kawa_h2",
        "stark_varg_mx", "stark_varg_sm", "surron_lbx", "kayo_kt250", "rfn_ares_rally_pro",
    }

    try:
        for spec in target_specs:
            if spec["style"] in ("dirt", "pit", "supermoto"):
                col, _, mats = build_offroad_bike(spec, scene)
            else:
                col, _, mats = build_road_bike(spec, scene)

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
                target_z = 0.85 if spec["style"] in ("naked", "dirt", "pit", "supermoto") else 0.74
                point_camera(cam, (-2.82, -2.72, 1.24), (0.0, 0.02, target_z), lens=45.0)
                scene.render.filepath = os.path.join(RENDERS_DIR, f"v2_closeup_{spec['id']}.png")
                bpy.ops.render.render(write_still=True)
                for c in hidden:
                    c.hide_render = False

            archive_bike_names(col, spec["id"], mats)

        if lineup_renders and ids is None:
            # 1) Road 10 lineup (2 rows of 5)
            hidden = []
            for spec in ARAZI_SPECS:
                c = bpy.data.collections.get(f"Bike_{spec['id']}")
                if c and not c.hide_render:
                    c.hide_render = True
                    hidden.append(c)
            for idx, spec in enumerate(BIKE_SPECS):
                col = bpy.data.collections.get(f"Bike_{spec['id']}")
                if not col:
                    continue
                ox = ((idx % 5) - 2.0) * 2.15
                oy = ((idx // 5) - 0.5) * 3.2
                for o in col.objects:
                    o.location.x += ox
                    o.location.y += oy
            point_camera(cam, (-5.5, -10.5, 3.6), (0.0, 0.0, 0.75), lens=36.0)
            scene.render.filepath = os.path.join(RENDERS_DIR, "v2_lineup_yol_10.png")
            bpy.ops.render.render(write_still=True)
            for idx, spec in enumerate(BIKE_SPECS):
                col = bpy.data.collections.get(f"Bike_{spec['id']}")
                if not col:
                    continue
                ox = ((idx % 5) - 2.0) * 2.15
                oy = ((idx // 5) - 0.5) * 3.2
                for o in col.objects:
                    o.location.x -= ox
                    o.location.y -= oy
            for c in hidden:
                c.hide_render = False

            # 2) Off-road 30 lineup (3 rows of 10)
            hidden = []
            for spec in BIKE_SPECS:
                c = bpy.data.collections.get(f"Bike_{spec['id']}")
                if c and not c.hide_render:
                    c.hide_render = True
                    hidden.append(c)
            for idx, spec in enumerate(ARAZI_SPECS):
                col = bpy.data.collections.get(f"Bike_{spec['id']}")
                if not col:
                    continue
                ox = ((idx % 10) - 4.5) * 2.10
                oy = ((idx // 10) - 1.0) * 3.3
                for o in col.objects:
                    o.location.x += ox
                    o.location.y += oy
            point_camera(cam, (-8.5, -18.5, 6.0), (0.0, 0.0, 0.80), lens=31.0)
            scene.render.filepath = os.path.join(RENDERS_DIR, "v2_lineup_arazi_30.png")
            bpy.ops.render.render(write_still=True)
            for c in hidden:
                c.hide_render = False

        bpy.ops.wm.save_as_mainfile(filepath=blend_path, copy=True)
    finally:
        bpy.context.window.scene = prev_scene

    return stats


if __name__ == "__main__":
    build_stats = build_all()
    print("MOTOGEN_V2_DONE:", len(build_stats))
