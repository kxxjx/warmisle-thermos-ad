# -*- coding: utf-8 -*-
"""th_fx.py — water surface, pouring stream, ripples and steam plume for the thermos ad."""
import bpy, math, random
import th_util as U

WATER_START_Z = 0.100
WATER_END_Z = 0.156
STREAM_TOP = (-0.022, 0.0, 0.2296)

# cup inner-wall profile (r, z) from th_models.build_cup, valid for the water column zone
_INNER_Z = [0.0220, 0.0500, 0.0900, 0.1300, 0.1615, 0.1640, 0.1665, 0.1690, 0.1740]
_INNER_R = [0.0328, 0.0338, 0.0342, 0.0346, 0.0349, 0.0342, 0.0351, 0.0348, 0.0349]
_WATER_BOT_Z = 0.01125
_MEN_H = 0.0018      # capillary rise at the wall (natural concave meniscus)
_MEN_W = 0.0034      # meniscus fillet width


def _inner_radius(z):
    if z <= _INNER_Z[0]:
        return _INNER_R[0]
    for i in range(len(_INNER_Z) - 1):
        z0, z1 = _INNER_Z[i], _INNER_Z[i + 1]
        if z0 <= z <= z1:
            t = (z - z0) / (z1 - z0)
            return _INNER_R[i] * (1 - t) + _INNER_R[i + 1] * t
    return _INNER_R[-1]


def _water_body_geo(level, seg=112):
    """Closed manifold water volume inside the cup (radius follows inner cup wall with 0.3 mm
    clearance) with a wetted concave meniscus where the free surface meets the wall."""
    rings = []  # (radius, z) for rings with constant seg vertices, ordered bottom -> top
    # rounded bottom corner of the water plug (hugs the cup's inner bottom within ~0.2 mm)
    rings += [(0.0100, _WATER_BOT_Z), (0.0213, 0.01140), (0.0289, 0.01370),
              (0.0322, 0.02220), (0.0334, 0.04000), (0.0338, 0.05100)]
    top_contact_z = level + _MEN_H
    # cylindrical side, directly contacting the inner cup wall (60 µm film clearance only)
    for q in (0.07, 0.15, 0.24, 0.33, 0.42, 0.51, 0.60, 0.70, 0.80, 0.90, 0.97):
        z = 0.051 + (top_contact_z - 0.051) * q
        rings.append((_inner_radius(z) - 0.00006, z))
    # wall contact ring (meniscus climbs the cup wall)
    Rc = _inner_radius(top_contact_z) - 0.00004
    rings.append((Rc, top_contact_z))
    # concave meniscus fillet: z falls smoothly from level+_MEN_H at wall to level at Rc-_MEN_W
    for u in (0.22, 0.45, 0.68, 0.85, 1.0):
        wz = level + _MEN_H * 0.5 * (1.0 + math.cos(math.pi * u))
        rings.append((Rc - _MEN_W * u, wz))
    Rflat = Rc - _MEN_W
    for f in (0.86, 0.72, 0.58, 0.45, 0.33, 0.22, 0.13, 0.06):
        rings.append((Rflat * f, level))
    verts, faces = [], []
    n = len(rings)
    for (r, z) in rings:
        for i in range(seg):
            a = 2.0 * math.pi * i / seg
            verts.append((r * math.cos(a), r * math.sin(a), z))
    # bottom center & top center poles
    bot_c = len(verts); verts.append((0.0, 0.0, _WATER_BOT_Z))
    top_c = len(verts); verts.append((0.0, 0.0, level))
    for k in range(n - 1):
        a0 = k * seg; a1 = (k + 1) * seg
        for i in range(seg):
            j = (i + 1) % seg
            faces.append((a0 + i, a0 + j, a1 + j, a1 + i))
    for i in range(seg):
        j = (i + 1) % seg
        faces.append((bot_c, i, j))
        base = (n - 1) * seg
        faces.append((top_c, base + j, base + i))
    return verts, faces


def build_water(coll, mats, parent_coll):
    # low-mist / UI controller: its Z follows the water level
    level = bpy.data.objects.new("FX_Water_Level", None)
    level.empty_display_size = 0.03
    level.location = (0, 0, WATER_START_Z)
    parent_coll.objects.link(level)

    # closed water volume with animated level shape key (Basis = 0.100 m, WaterLevel = 0.156 m)
    vb, faces = _water_body_geo(WATER_START_Z)
    vh, _ = _water_body_geo(WATER_END_Z)
    body = U.add_mesh("FX_Water_Body", vb, faces, coll, mats["water_surface"], smooth=True, recalc=True)
    body.shape_key_add(name="Basis", from_mix=False)
    kb = body.shape_key_add(name="WaterLevel", from_mix=False)
    for i, co in enumerate(vh):
        kb.data[i].co = co
    kb.value = 0.0

    # legacy ripple rings: hidden in Cycles (surface ripple now lives in the water Bump shader)
    ripples = []
    for i, (r0, r1) in enumerate(((0.0075, 0.0092), (0.0055, 0.0072))):
        ring = U.ring_mesh(f"FX_Ripple_{i+1:02d}", r0, r1, 0.0006, coll, mats["water_foam"], seg=56)
        ring.parent = level
        ring.location = (0.0, 0.0, 0.0)
        ring.scale = (0.01, 0.01, 1.0)
        ring.hide_render = True
        ripples.append(ring)
    return {"level": level, "body": body, "ripples": ripples}


def _sphere_island(cx, cy, cz, r, segs, rings):
    """One UV-sphere island appended to shared vert/face lists (used for micro-bubbles / droplets)."""
    vs = [(cx, cy, cz + r)]
    for j in range(1, rings):
        th = math.pi * j / rings
        zz = math.cos(th) * r
        rr = math.sin(th) * r
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            vs.append((cx + rr * math.cos(a), cy + rr * math.sin(a), cz + zz))
    vs.append((cx, cy, cz - r))
    fs = []
    # top cap
    for i in range(segs):
        fs.append((0, 1 + i, 1 + (i + 1) % segs))
    for j in range(rings - 2):
        b0 = 1 + j * segs
        b1 = 1 + (j + 1) * segs
        for i in range(segs):
            t = (i + 1) % segs
            fs.append((b0 + i, b1 + i, b1 + t, b0 + t))
    last = len(vs) - 1
    b = 1 + (rings - 2) * segs
    for i in range(segs):
        fs.append((last, b + (i + 1) % segs, b + i))
    return vs, fs


def _append_spheres(spheres, segs=8, rings=4):
    verts, faces = [], []
    for (cx, cy, cz, r) in spheres:
        vs, fs = _sphere_island(cx, cy, cz, r, segs, rings)
        off = len(verts)
        verts.extend(vs)
        faces.extend([tuple(off + k for k in f) for f in fs])
    return verts, faces


def build_microbubbles(coll, mats):
    """Extremely sparse, sub-millimetre dissolved-air bubbles spread evenly through the water
    (no large bubbles).  They sit in the always-submerged zone z 0.018-0.093 m."""
    rng = random.Random(7)
    spheres = []
    for _ in range(72):
        ang = rng.random() * 2.0 * math.pi
        rr = 0.0300 * math.sqrt(rng.random())
        z = 0.018 + rng.random() * 0.074
        rad = 0.000075 + rng.random() * 0.000085      # Ø 0.15–0.32 mm: sub-pixel micro-glints
        spheres.append((rr * math.cos(ang), rr * math.sin(ang), z, rad))
    v, f = _append_spheres(spheres, segs=8, rings=4)
    ob = U.add_mesh("FX_Water_MicroBubbles", v, f, coll, mats["water_bubble"], smooth=True, recalc=True)
    return ob


def build_condensation(coll, mats):
    """Fine bead-like condensation on the cup's INNER wall above the final water line
    (band z 0.1585–0.1735 m): ~320 water-clear micro droplets, denser near the water surface."""
    rng = random.Random(23)
    spheres = []
    for _ in range(340):
        ang = rng.random() * 2.0 * math.pi
        # denser toward the lower (hotter / nearer water) edge of the band
        z = 0.1725 - 0.0140 * (rng.random() ** 1.45)
        rad = 0.00035 + 0.00060 * (rng.random() ** 2.0)   # Ø 0.7–1.9 mm beads
        R = _inner_radius(z) - 0.00002
        rc = R - rad * 0.55       # mostly bulging inward into the cup, outer cap embedded in wall
        spheres.append((rc * math.cos(ang), rc * math.sin(ang), z, rad))
    v, f = _append_spheres(spheres, segs=8, rings=4)
    ob = U.add_mesh("FX_Condensation_Drops", v, f, coll, mats["water_stream"], smooth=True, recalc=True)
    ob.hide_render = True
    return ob


def build_stream(coll, mats):
    # Single smooth ballistic pour arc from the gooseneck tip (-0.022, 0, 0.2296) into the cup centre (0, 0, 0.100):
    # x(s) = x0 + m0*s - k*s^2 with s = distance dropped (m), m0=0.35, k=1.39  =>  dx/ds falls smoothly
    # from +0.35 at the spout to 0 at the landing point (vertical tangent, no S-bend, no overshoot).
    z_top = STREAM_TOP[2]
    x0 = STREAM_TOP[0]
    m0, k = 0.35, 1.39
    pts = []
    for s in (0.000, 0.005, 0.012, 0.022, 0.035, 0.050, 0.067, 0.086, 0.104, 0.120, 0.134, 0.150, 0.175):
        z = z_top - s
        x = x0 + m0 * s - k * s * s
        if s >= 0.126:
            x = 0.0
        pts.append((x, 0.0, z))
    st = U.curve_tube("FX_Water_Stream", pts, 0.0026, coll, mats["water_stream"],
                      res=40, bevel_res=10, radii=[1.00, 1.00, 0.99, 0.97, 0.95, 0.93, 0.91, 0.89, 0.87, 0.85, 0.84, 0.83, 0.82])
    st.data.bevel_factor_end = 0.0
    return st


def build_steam(coll, mats):
    seg = 48
    zs = [0.000, 0.050, 0.100, 0.150, 0.200, 0.245]
    rs = [0.024, 0.040, 0.058, 0.078, 0.098, 0.118]
    verts, faces = [], []
    for z, r in zip(zs, rs):
        for k in range(seg):
            a = 2.0 * math.pi * k / seg
            verts.append((r * math.cos(a), r * math.sin(a), z))
    for j in range(len(zs) - 1):
        for k in range(seg):
            a = j * seg + k
            b = j * seg + (k + 1) % seg
            c = (j + 1) * seg + (k + 1) % seg
            d = (j + 1) * seg + k
            faces.append((a, b, c, d))
    bot_c = len(verts); verts.append((0, 0, zs[0]))
    top_c = len(verts); verts.append((0, 0, zs[-1]))
    for k in range(seg):
        faces.append((bot_c, (k + 1) % seg, k))
        faces.append((top_c, (len(zs) - 1) * seg + k, (len(zs) - 1) * seg + (k + 1) % seg))
    me = bpy.data.meshes.new("FX_Steam_Plume")
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new("FX_Steam_Plume", me)
    ob.location = (0.0, 0.0, 0.1725)
    coll.objects.link(ob)
    me.materials.append(mats["steam"])
    return ob


def build_last_drops(coll, mats):
    """Three residual droplets that fall from the lifted spout after the stream pinches off."""
    drops = []
    for i, r in enumerate((0.0023, 0.0020, 0.0017)):
        ob = U.uv_sphere("FX_LastDrop_%02d" % (i + 1), r, (0, 0, -1), coll, mats["water_stream"], segs=20, rings=12)
        ob.scale = (1.0, 1.0, 1.32)   # mild teardrop stretch along the fall axis
        ob.hide_render = True
        drops.append(ob)
    return drops


def build_all(c_water, c_steam, c_helpers, mats):
    w = build_water(c_water, mats, c_helpers)
    stream = build_stream(c_water, mats)
    steam = build_steam(c_steam, mats)
    bubbles = build_microbubbles(c_water, mats)
    condensation = build_condensation(c_water, mats)
    drops = build_last_drops(c_water, mats)
    return {"level": w["level"], "body": w["body"], "ripples": w["ripples"],
            "stream": stream, "steam": steam,
            "bubbles": bubbles, "condensation": condensation, "last_drops": drops}