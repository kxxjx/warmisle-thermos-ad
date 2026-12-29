# -*- coding: utf-8 -*-
"""th_util.py — scene, mesh and animation helpers for the WARMISLE thermos ad (Blender 5.3)."""
import bpy, bmesh, math, os
from mathutils import Vector, Matrix, Euler

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
FONT_SERIF = os.path.join(ROOT, "02_assets", "fonts", "NotoSerifSC-SemiBold.otf")
FONT_SANS = os.path.join(ROOT, "02_assets", "fonts", "NotoSansSC-VF.ttf")


def get_coll(name, parent=None):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        (parent if parent is not None else bpy.context.scene.collection).children.link(c)
    return c


def look_at_quat(loc, target, track="-Z", up="Y"):
    d = Vector(target) - Vector(loc)
    return d.to_track_quat(track, up)


def look_at(ob, target, track="-Z", up="Y"):
    ob.rotation_euler = look_at_quat(ob.location, target, track, up).to_euler()


def add_mesh(name, verts, faces, coll, mat=None, smooth=True, recalc=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.validate()
    if recalc:
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
    me.update()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    if mat is not None:
        me.materials.append(mat)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    return ob


_BOX_FACES = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]


def box(name, size, loc, coll, mat=None, bevel=0.0, seg=3, rot=(0, 0, 0), smooth=True, angle=40):
    sx, sy, sz = size
    hx, hy, hz = sx / 2.0, sy / 2.0, sz / 2.0
    verts = [(x, y, z) for z in (-hz, hz) for y in (-hy, hy) for x in (-hx, hx)]
    ob = add_mesh(name, verts, _BOX_FACES, coll, mat, smooth)
    ob.location = loc
    ob.rotation_euler = rot
    if bevel > 0:
        b = ob.modifiers.new("Bevel", "BEVEL")
        b.width = bevel
        b.segments = seg
        b.limit_method = "ANGLE"
        b.angle_limit = math.radians(angle)
        b.harden_normals = False
        if smooth:
            wn = ob.modifiers.new("WeightedNormal", "WEIGHTED_NORMAL")
            wn.keep_sharp = True
            wn.weight = 60
    return ob


def revolve(name, profile, coll, mat=None, seg=96, loc=(0, 0, 0), rot=(0, 0, 0), smooth=True):
    """Lathe an ordered (r,z) profile around +Z, bottom -> top (both ends may be poles r=0)."""
    verts, faces, rings = [], [], []
    for (r, z) in profile:
        if r <= 1e-9:
            idx = len(verts)
            verts.append((0.0, 0.0, z))
            rings.append((idx, 0))
        else:
            start = len(verts)
            for i in range(seg):
                a = 2.0 * math.pi * i / seg
                verts.append((r * math.cos(a), r * math.sin(a), z))
            rings.append((start, seg))
    for k in range(len(rings) - 1):
        a0, n0 = rings[k]
        a1, n1 = rings[k + 1]
        if n0 == 0 and n1 == 0:
            continue
        for i in range(seg):
            j = (i + 1) % seg
            if n0 == 0:
                faces.append((a0, a1 + i, a1 + j))
            elif n1 == 0:
                faces.append((a0 + i, a0 + j, a1))
            else:
                faces.append((a0 + i, a0 + j, a1 + j, a1 + i))
    ob = add_mesh(name, verts, faces, coll, mat, smooth, recalc=True)
    ob.location = loc
    ob.rotation_euler = rot
    return ob


def curve_tube(name, pts, radius, coll, mat=None, res=24, bevel_res=6, radii=None,
               handle="AUTO", caps=True, spline="BEZIER", loc=(0, 0, 0)):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.resolution_u = res
    cu.bevel_depth = radius
    cu.bevel_resolution = bevel_res
    cu.use_fill_caps = caps
    if spline == "BEZIER":
        sp = cu.splines.new("BEZIER")
        sp.bezier_points.add(len(pts) - 1)
        for i, (bp, p) in enumerate(zip(sp.bezier_points, pts)):
            bp.co = Vector(p)
            bp.handle_left_type = handle
            bp.handle_right_type = handle
            if radii is not None:
                bp.radius = radii[i]
    else:
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for i, (pt, p) in enumerate(zip(sp.points, pts)):
            pt.co = (p[0], p[1], p[2], 1.0)
            if radii is not None:
                pt.radius = radii[i]
    ob = bpy.data.objects.new(name, cu)
    coll.objects.link(ob)
    cu.materials.append(mat) if mat is not None else None
    ob.location = loc
    return ob


def disc_grid(name, radius, rings, segs, coll, mat=None):
    """Concentric disc mesh in XY at z=0 with center pole; supports radial wave modifiers."""
    verts = [(0.0, 0.0, 0.0)]
    ring_idx = []
    for r_i in range(1, rings + 1):
        r = radius * (r_i / rings) ** 0.92
        start = len(verts)
        for s in range(segs):
            a = 2.0 * math.pi * s / segs
            verts.append((r * math.cos(a), r * math.sin(a), 0.0))
        ring_idx.append((start, segs))
    faces = []
    s0, n0 = ring_idx[0]
    for s in range(n0):
        faces.append((0, s0 + s, s0 + (s + 1) % n0))
    for k in range(len(ring_idx) - 1):
        a0, n = ring_idx[k]
        a1, _ = ring_idx[k + 1]
        for s in range(n):
            t = (s + 1) % n
            faces.append((a0 + s, a0 + t, a1 + t, a1 + s))
    return add_mesh(name, verts, faces, coll, mat, smooth=True, recalc=False)


def ring_mesh(name, r_in, r_out, z, coll, mat=None, seg=64):
    verts = []
    for zz in (z - 0.00018, z + 0.00018):
        for r in (r_in, r_out):
            for s in range(seg):
                a = 2.0 * math.pi * s / seg
                verts.append((r * math.cos(a), r * math.sin(a), zz))
    faces = []
    # top & bottom faces; rings are so thin sides not important
    for s in range(seg):
        t = (s + 1) % seg
        # bottom layer offsets: 0..seg-1 r_in; seg..2seg-1 r_out; top layer +2seg
        faces.append((2 * seg + s, 2 * seg + t, 3 * seg + t, 3 * seg + s))
        faces.append((s, seg + s, seg + t, t))
        faces.append((seg + s, 3 * seg + s, 3 * seg + t, seg + t))
    return add_mesh(name, verts, faces, coll, mat, smooth=True, recalc=True)


def uv_sphere(name, radius, loc, coll, mat=None, segs=32, rings=16):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=rings, radius=radius, location=loc)
    ob = bpy.context.object
    ob.name = name
    ob.data.name = name
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    coll.objects.link(ob)
    if mat is not None:
        ob.data.materials.append(mat)
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def set_key(obj, data_path, value, frame, index=-1):
    if index >= 0:
        getattr(obj, data_path)[index] = value
    else:
        setattr(obj, data_path, value)
    obj.keyframe_insert(data_path=data_path, frame=frame, index=index)


def all_fcurves(ob_or_nt):
    ad = ob_or_nt.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    if hasattr(act, "fcurves") and len(getattr(act, "fcurves", [])) > 0:
        return list(act.fcurves)
    out = []
    try:
        for layer in act.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    out.extend(bag.fcurves)
    except Exception:
        pass
    return out


def smooth_action(ob_or_nt, mode="BEZIER", handle="AUTO_CLAMPED"):
    for fc in all_fcurves(ob_or_nt):
        for kp in fc.keyframe_points:
            kp.interpolation = mode
            if mode == "BEZIER":
                kp.handle_left_type = handle
                kp.handle_right_type = handle
        fc.update()


def smootherstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * t * (t * (t * 6.0 - 15.0) + 10.0)


def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def lerp(a, b, t):
    return a + (b - a) * t