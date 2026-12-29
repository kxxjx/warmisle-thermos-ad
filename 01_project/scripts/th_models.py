# -*- coding: utf-8 -*-
"""th_models.py — thermos cup, lid, gooseneck kettle and studio set geometry."""
import bpy, math, os
from mathutils import Vector
import th_util as U

_FONT_CACHE = {}


def _font(path):
    key = os.path.abspath(path)
    if key not in _FONT_CACHE:
        _FONT_CACHE[key] = bpy.data.fonts.load(key, check_existing=True)
    return _FONT_CACHE[key]


def _add_text(name, body, size, coll, mat, font_path, loc, extrude=0.00008, spacing=1.08, rot=(0, 0, 0)):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.font = _font(font_path)
    cu.size = size
    cu.extrude = extrude
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    cu.space_character = spacing
    cu.space_word = 1.0
    cu.resolution_u = 6
    ob = bpy.data.objects.new(name, cu)
    coll.objects.link(ob)
    cu.materials.append(mat)
    ob.location = loc
    ob.rotation_euler = rot
    return ob

# ---- shared dimensions (metres) ----
CUP_H = 0.175
CUP_MOUTH_Z = 0.175
CUP_INNER_R = 0.0348
KETTLE_TIP_LOCAL = Vector((0.165, 0.0, 0.083))
KETTLE_ROOT_REST = Vector((-0.205, 0.0, 0.202))


def kettle_root_pose(tip_target, tilt_deg):
    """Return (root_location, rot_y) so that local spout tip lands at tip_target for tilt_deg around +Y."""
    th = math.radians(tilt_deg)
    L = KETTLE_TIP_LOCAL
    off = Vector((L.x * math.cos(th) + L.z * math.sin(th), 0.0,
                  -L.x * math.sin(th) + L.z * math.cos(th)))
    return Vector(tip_target) - off, th


def build_cup(coll, mats):
    # hollow insulated tumbler: outer body -> rolled rim -> inner wall -> inner bottom
    prof = [
        (0.0, 0.0000), (0.0290, 0.0000), (0.0335, 0.0030), (0.0368, 0.0110),
        (0.0398, 0.0320), (0.0408, 0.0600), (0.0405, 0.0900), (0.0398, 0.1200),
        (0.0390, 0.1420), (0.0382, 0.1580), (0.0376, 0.1680), (0.0374, 0.1730),
        (0.0371, 0.1760), (0.0362, 0.1770), (0.0354, 0.1762), (0.0349, 0.1740),
        (0.0348, 0.1690), (0.0351, 0.1665), (0.0342, 0.1640), (0.0349, 0.1615),
        (0.0346, 0.1300), (0.0342, 0.0900), (0.0338, 0.0500), (0.0328, 0.0220),
        (0.0295, 0.0135), (0.0220, 0.0112), (0.0, 0.0110),
    ]
    body = U.revolve("CUP_Body", prof, coll, mats["steel"], seg=96)
    # fine decorative base band (brushed steel base ring)
    band = U.revolve("CUP_BaseBand", [
        (0.0300, 0.0), (0.0338, 0.0025), (0.0350, 0.0075), (0.0342, 0.0105), (0.0332, 0.0075), (0.0300, 0.0045)
    ], coll, mats["black"], seg=96, loc=(0, 0, 0.0))
    band.parent = body
    return body


def build_lid(c_lid, mats):
    root = bpy.data.objects.new("LID_Root", None)
    root.empty_display_size = 0.05
    c_lid.objects.link(root)
    root.location = (0.0, 0.0, CUP_MOUTH_Z)
    # lid body with internal plug (seated: local z=0 at cup mouth)
    prof = [
        (0.0, -0.0180), (0.0285, -0.0180), (0.0330, -0.0170), (0.0344, -0.0150),
        (0.0346, -0.0020), (0.0382, -0.0015), (0.0391, 0.0005), (0.0392, 0.0135),
        (0.0386, 0.0165), (0.0362, 0.0190), (0.0300, 0.0210), (0.0210, 0.0225),
        (0.0, 0.0230),
    ]
    cap = U.revolve("LID_Cap", prof, c_lid, mats["black"], seg=96)
    cap.parent = root
    # grip ribs
    rib_mat = mats["black"]
    for i in range(36):
        a = 2.0 * math.pi * i / 36.0
        rib = U.box(f"LID_GripRib_{i:02d}", (0.0014, 0.0026, 0.0100),
                    (0.0390 * math.cos(a), 0.0390 * math.sin(a), 0.0072),
                    c_lid, rib_mat, bevel=0.0005, seg=2, rot=(0, 0, a))
        rib.parent = root
    # silicone seal ring
    bpy.ops.mesh.primitive_torus_add(major_radius=0.0347, minor_radius=0.0011,
                                     major_segments=64, minor_segments=8,
                                     location=(0, 0, -0.0085))
    seal = bpy.context.object
    seal.name = "LID_Seal_Silicone"
    seal.data.name = "LID_Seal_Silicone"
    for c in list(seal.users_collection):
        c.objects.unlink(seal)
    c_lid.objects.link(seal)
    seal.data.materials.append(mats["silicone"])
    for p in seal.data.polygons:
        p.use_smooth = True
    seal.parent = root
    # thin steel accent ring on cap top (product detail)
    ring = U.revolve("LID_TopAccent", [
        (0.0220, 0.0222), (0.0226, 0.0226), (0.0190, 0.0232), (0.0185, 0.0226), (0.0220, 0.0222)
    ], c_lid, mats["steel"], seg=96)
    ring.parent = root
    # satin dark inlay disc + raised brand mark on the lid top (rotates with the lid so the twist reads)
    inlay = U.revolve("LID_TopInlay", [
        (0.0, 0.02275), (0.0162, 0.02275), (0.0174, 0.02255), (0.0174, 0.02310), (0.0168, 0.02328), (0.0, 0.02328)
    ], c_lid, mats["steel_dark"], seg=96)
    inlay.parent = root
    cn = _add_text("LID_Brand_CN", "暖屿", 0.0092, c_lid, mats["brand_ink"], U.FONT_SERIF,
                   (0.0, 0.0028, 0.02348), extrude=0.00008, spacing=1.08)
    cn.parent = root
    en = _add_text("LID_Brand_EN", "WARMISLE", 0.00325, c_lid, mats["brand_ink"], U.FONT_SANS,
                   (0.0, -0.0090, 0.02346), extrude=0.00007, spacing=1.22)
    en.parent = root
    return root


def build_kettle(coll, mats):
    root = bpy.data.objects.new("KETTLE_Root", None)
    root.empty_display_size = 0.06
    coll.objects.link(root)
    root.location = KETTLE_ROOT_REST
    # body: round-shouldered gooseneck kettle
    body_prof = [
        (0.0, -0.0680), (0.0520, -0.0680), (0.0680, -0.0640), (0.0770, -0.0520),
        (0.0800, -0.0320), (0.0790, 0.0000), (0.0735, 0.0330), (0.0660, 0.0560),
        (0.0600, 0.0650), (0.0530, 0.0700), (0.0450, 0.0730), (0.0, 0.0740),
    ]
    body = U.revolve("KETTLE_Body", body_prof, coll, mats["black"], seg=72)
    body.parent = root
    # base plate
    base = U.revolve("KETTLE_Base", [
        (0.0, -0.0745), (0.0700, -0.0745), (0.0790, -0.0710), (0.0790, -0.0665), (0.0, -0.0665)
    ], coll, mats["steel_dark"], seg=72)
    base.parent = root
    # lid + knob
    lid = U.revolve("KETTLE_Lid", [
        (0.0, 0.0730), (0.0540, 0.0730), (0.0550, 0.0760), (0.0520, 0.0795),
        (0.0430, 0.0830), (0.0300, 0.0860), (0.0200, 0.0890), (0.0, 0.0905),
    ], coll, mats["black"], seg=72)
    lid.parent = root
    knob = U.uv_sphere("KETTLE_Knob", 0.0140, (0, 0, 0.0990), coll, mats["black"], segs=32, rings=16)
    knob.scale = (1.0, 1.0, 0.82)
    knob.parent = root
    knob.location = (0, 0, 0.0990)
    # handle loop (left side)
    handle_pts = [
        (-0.0580, 0.0, 0.0430), (-0.0980, 0.0, 0.0700), (-0.1320, 0.0, 0.0640),
        (-0.1500, 0.0, 0.0340), (-0.1480, 0.0, -0.0080), (-0.1200, 0.0, -0.0390),
        (-0.0680, 0.0, -0.0460),
    ]
    handle = U.curve_tube("KETTLE_Handle", handle_pts, 0.0095, coll, mats["black"],
                          res=28, bevel_res=8, radii=[1.20, 1.16, 1.08, 1.0, 1.0, 1.0, 1.05])
    handle.parent = root
    # gooseneck spout (right side, tip local (0.165,0,0.083) — keep in sync with KETTLE_TIP_LOCAL)
    spout_pts = [
        (0.0610, 0.0, -0.0200), (0.0890, 0.0, -0.0280), (0.1140, 0.0, -0.0120),
        (0.1300, 0.0, 0.0140), (0.1400, 0.0, 0.0430), (0.1510, 0.0, 0.0680),
        (0.1650, 0.0, 0.0830),
    ]
    spout = U.curve_tube("KETTLE_Spout", spout_pts, 0.0075, coll, mats["black"],
                         res=32, bevel_res=8, radii=[1.40, 1.30, 1.12, 0.98, 0.84, 0.70, 0.58])
    spout.parent = root
    # brass collar where spout meets body
    collar = U.revolve("KETTLE_SpoutCollar", [
        (0.0, 0.0), (0.0150, 0.0), (0.0158, 0.0040), (0.0150, 0.0080), (0.0, 0.0080)
    ], coll, mats["steel"], seg=32)
    collar.location = (0.0640, 0.0, -0.0260)
    collar.rotation_euler = Vector((0.94, 0.0, -0.34)).to_track_quat("Z", "Y").to_euler()
    collar.parent = root
    return root


def build_set(coll, mats):
    # round travertine pedestal (top at z=0)
    ped = U.revolve("SET_Pedestal", [
        (0.0, -0.0300), (0.1960, -0.0300), (0.2030, -0.0280), (0.2050, -0.0245),
        (0.2050, -0.0040), (0.2025, -0.0005), (0.1990, 0.0), (0.0, 0.0),
    ], coll, mats["stone"], seg=96)
    plinth = U.revolve("SET_Plinth", [
        (0.0, -0.0560), (0.2640, -0.0560), (0.2700, -0.0535), (0.2700, -0.0335),
        (0.2660, -0.0300), (0.0, -0.0300),
    ], coll, mats["plinth"], seg=96)
    # studio ground & curved-looking backdrop wall
    ground = U.box("SET_Ground", (4.2, 4.2, 0.020), (0.0, 0.45, -0.066), coll, mats["table"], bevel=0.0)
    wall = U.box("SET_Backdrop", (4.2, 0.060, 1.80), (0.0, 0.62, 0.84), coll, mats["backdrop"], bevel=0.0)
    # brushed-metal brand badge inlaid on the front of the cup (faces -Y, camera side)
    badge = U.box("BRAND_CupBadge", (0.0276, 0.0014, 0.0120),
                  (0.0, -0.0408, 0.1088), coll, mats["black"], bevel=0.0013, seg=3)
    cn = _add_text("BRAND_Cup_CN", "暖屿", 0.0041, coll, mats["brand_ink"], U.FONT_SERIF,
                   (0.0, -0.04172, 0.1108), extrude=0.00008, spacing=1.06, rot=(math.pi / 2.0, 0.0, 0.0))
    en = _add_text("BRAND_Cup_EN", "WARMISLE", 0.00285, coll, mats["brand_ink"], U.FONT_SANS,
                   (0.0, -0.04172, 0.1055), extrude=0.00007, spacing=1.16, rot=(math.pi / 2.0, 0.0, 0.0))
    # subtle large stone block at camera-left/back for depth (kept dark, out of focus)
    return {"ped": ped, "plinth": plinth, "ground": ground, "wall": wall,
            "badge": badge, "brand_cn": cn, "brand_en": en}