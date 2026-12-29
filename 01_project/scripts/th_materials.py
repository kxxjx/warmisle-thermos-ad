# -*- coding: utf-8 -*-
"""th_materials.py — PBR, blocking-clay and procedural steam materials for the WARMISLE thermos ad."""
import bpy


def _set(node, name, value):
    try:
        node.inputs[name].default_value = value
    except Exception:
        pass


def mat_principled(name, base=(0.5, 0.5, 0.5), metallic=0.0, rough=0.45, coat=0.0,
                   coat_rough=0.05, emission=None, emission_strength=0.0, alpha=1.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (300, 0)
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.location = (0, 0)
    _set(bs, "Base Color", (base[0], base[1], base[2], 1.0))
    _set(bs, "Metallic", metallic)
    _set(bs, "Roughness", rough)
    _set(bs, "Coat Weight", coat)
    _set(bs, "Coat Roughness", coat_rough)
    _set(bs, "Alpha", alpha)
    if emission is not None:
        _set(bs, "Emission Color", (emission[0], emission[1], emission[2], 1.0))
        _set(bs, "Emission Strength", emission_strength)
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
    return m


def mat_clay(name, color, rough=0.58):
    """Matte clay diffuse shader for clean white-model previz (no specular highlights)."""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (280, 0)
    diff = nt.nodes.new("ShaderNodeBsdfDiffuse")
    diff.location = (0, 0)
    _set(diff, "Color", (color[0], color[1], color[2], 1.0))
    _set(diff, "Roughness", rough)
    nt.links.new(diff.outputs["BSDF"], out.inputs["Surface"])
    return m


def mat_steam_volume_simple(name="MAT_Vol_BlockSteam"):
    """Procedural wispy steam volume for the blocking previz (and base for final).
    Node names DensityScale / SteamNoise / SteamDrift are keyframed by th_anim.py."""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (950, 0)
    pv = nt.nodes.new("ShaderNodeVolumePrincipled")
    pv.location = (650, 0)
    _set(pv, "Color", (0.97, 0.985, 1.0, 1.0))
    _set(pv, "Anisotropy", 0.38)
    _set(pv, "Emission Color", (1.0, 0.97, 0.92, 1.0))
    _set(pv, "Emission Strength", 0.035)
    nt.links.new(pv.outputs[0], out.inputs["Volume"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    tc.location = (-1100, 0)
    gen = tc.outputs["Generated"]

    # height envelope (Generated Z 0..1 over the cone volume)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    sep.location = (-880, 260)
    nt.links.new(gen, sep.inputs[0])
    hramp = nt.nodes.new("ShaderNodeValToRGB")
    hramp.location = (-640, 260)
    hramp.color_ramp.interpolation = "EASE"
    e = hramp.color_ramp.elements
    e[0].position = 0.0
    e[0].color = (0.0, 0.0, 0.0, 1.0)
    e[1].position = 1.0
    e[1].color = (0.0, 0.0, 0.0, 1.0)
    for pos, val in ((0.035, 0.85), (0.18, 1.0), (0.48, 0.78), (0.76, 0.32), (0.93, 0.05)):
        el = e.new(pos)
        el.color = (val, val, val, 1.0)
    nt.links.new(sep.outputs["Z"], hramp.inputs["Fac"])

    # drifting 4D noise (macro + fibre)
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.name = "SteamDrift"
    mp.label = "SteamDrift"
    mp.location = (-880, -80)
    mp.vector_type = "POINT"
    mp.inputs["Scale"].default_value = (2.6, 2.6, 1.45)
    nt.links.new(gen, mp.inputs["Vector"])

    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.name = "SteamNoise"
    nz.location = (-620, -80)
    nz.noise_dimensions = "4D"
    nz.inputs["Scale"].default_value = 1.9
    nz.inputs["Detail"].default_value = 5.2
    nz.inputs["Roughness"].default_value = 0.62
    nz.inputs["Distortion"].default_value = 1.25
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])

    nramp = nt.nodes.new("ShaderNodeValToRGB")
    nramp.location = (-380, -80)
    nramp.color_ramp.interpolation = "EASE"
    er = nramp.color_ramp.elements
    er[0].position = 0.41
    er[0].color = (0.0, 0.0, 0.0, 1.0)
    er[1].position = 0.68
    er[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(nz.outputs["Fac"], nramp.inputs["Fac"])

    def math_node(op, loc, a=None, b=None, clampv=False):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = op
        n.location = loc
        n.use_clamp = clampv
        if a is not None:
            n.inputs[0].default_value = a
        if b is not None:
            n.inputs[1].default_value = b
        return n

    dens = math_node("MULTIPLY", (80, -80))
    nt.links.new(nramp.outputs["Color"], dens.inputs[0])
    nt.links.new(hramp.outputs["Color"], dens.inputs[1])

    val = nt.nodes.new("ShaderNodeValue")
    val.name = "DensityScale"
    val.label = "DensityScale"
    val.location = (80, 140)
    val.outputs[0].default_value = 0.0
    dens2 = math_node("MULTIPLY", (320, 20))
    nt.links.new(dens.outputs[0], dens2.inputs[0])
    nt.links.new(val.outputs[0], dens2.inputs[1])
    nt.links.new(dens2.outputs[0], pv.inputs["Density"])
    return m


def mat_steam_volume(name="MAT_Vol_BlockSteam"):
    """v1.3-grade wispy steam: domain-warped snake plume + two drifting noise layers
    (macro billows + fine fibres) + height-driven erosion so the column dissolves into
    tendrils above the cup.  Uses Object coords in metres (plume local z 0..0.24 m).
    Nodes keyframed by th_anim: DensityScale, SteamDrift, SteamDriftFine."""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (950, 0)
    pv = nt.nodes.new("ShaderNodeVolumePrincipled")
    pv.location = (650, 0)
    _set(pv, "Color", (0.985, 0.965, 0.935, 1.0))
    _set(pv, "Anisotropy", 0.45)
    _set(pv, "Emission Color", (1.0, 0.94, 0.86, 1.0))
    _set(pv, "Emission Strength", 0.045)
    nt.links.new(pv.outputs[0], out.inputs["Volume"])

    def mth(op, loc, a=None, b=None, clampv=False):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = op
        n.location = loc
        n.use_clamp = clampv
        if a is not None:
            n.inputs[0].default_value = a
        if b is not None:
            n.inputs[1].default_value = b
        return n

    tc = nt.nodes.new("ShaderNodeTexCoord")
    tc.location = (-1500, 0)

    def mpn(nm, loc, scale):
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.name = nm
        mp.label = nm
        mp.location = loc
        mp.inputs["Scale"].default_value = scale
        mp.vector_type = "POINT"
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        return mp

    # organic domain warp: noise vector displaces xy (and a touch of z) so the plume snakes & curls
    wn = nt.nodes.new("ShaderNodeTexNoise")
    wn.location = (-1280, -40)
    wn.inputs["Scale"].default_value = 6.5
    wn.inputs["Detail"].default_value = 3.5
    wn.inputs["Roughness"].default_value = 0.55
    wn.inputs["Distortion"].default_value = 0.8
    nt.links.new(tc.outputs["Object"], wn.inputs["Vector"])
    wsub = nt.nodes.new("ShaderNodeVectorMath")
    wsub.operation = "SUBTRACT"
    wsub.location = (-1080, -40)
    nt.links.new(wn.outputs["Color"], wsub.inputs[0])
    wsub.inputs[1].default_value = (0.5, 0.5, 0.5)
    wmul = nt.nodes.new("ShaderNodeVectorMath")
    wmul.operation = "MULTIPLY"
    wmul.location = (-900, -40)
    nt.links.new(wsub.outputs[0], wmul.inputs[0])
    wmul.inputs[1].default_value = (0.085, 0.085, 0.022)
    wadd = nt.nodes.new("ShaderNodeVectorMath")
    wadd.operation = "ADD"
    wadd.location = (-720, -40)
    nt.links.new(tc.outputs["Object"], wadd.inputs[0])
    nt.links.new(wmul.outputs[0], wadd.inputs[1])
    sepp = nt.nodes.new("ShaderNodeSeparateXYZ")
    sepp.location = (-540, -40)
    nt.links.new(wadd.outputs[0], sepp.inputs[0])

    # radial distance from the snaking centreline
    x2 = mth("POWER", (-360, 120)); nt.links.new(sepp.outputs["X"], x2.inputs[0]); x2.inputs[1].default_value = 2.0
    y2 = mth("POWER", (-360, 0)); nt.links.new(sepp.outputs["Y"], y2.inputs[0]); y2.inputs[1].default_value = 2.0
    r2 = mth("ADD", (-180, 60)); nt.links.new(x2.outputs[0], r2.inputs[0]); nt.links.new(y2.outputs[0], r2.inputs[1])
    rr = mth("SQRT", (-20, 60)); nt.links.new(r2.outputs[0], rr.inputs[0])
    # growing radius rmax(z) = 0.015 + 0.30*z
    sep0 = nt.nodes.new("ShaderNodeSeparateXYZ"); sep0.location = (-540, 260)
    nt.links.new(tc.outputs["Object"], sep0.inputs[0])
    rmax = mth("MULTIPLY_ADD", (-180, -100))
    nt.links.new(sep0.outputs["Z"], rmax.inputs[0])
    rmax.inputs[1].default_value = 0.30
    rmax.inputs[2].default_value = 0.015
    norm = mth("DIVIDE", (160, 60)); nt.links.new(rr.outputs[0], norm.inputs[0]); nt.links.new(rmax.outputs[0], norm.inputs[1])
    rad0 = mth("SUBTRACT", (340, 60), a=1.0, clampv=True); nt.links.new(norm.outputs[0], rad0.inputs[1])
    rad = mth("POWER", (520, 60)); nt.links.new(rad0.outputs[0], rad.inputs[0]); rad.inputs[1].default_value = 1.35

    # height envelope: 0 at rim, full by 1 cm, thinning, gone by 24 cm
    hz = nt.nodes.new("ShaderNodeValToRGB")
    hz.location = (-360, -300)
    hz.color_ramp.interpolation = "EASE"
    eh = hz.color_ramp.elements
    eh[0].position = 0.0; eh[0].color = (0, 0, 0, 1)
    eh[1].position = 0.240; eh[1].color = (0, 0, 0, 1)
    e = eh.new(0.010); e.color = (1, 1, 1, 1)
    e = eh.new(0.090); e.color = (0.92, 0.92, 0.92, 1)
    e = eh.new(0.180); e.color = (0.60, 0.60, 0.60, 1)
    nt.links.new(sep0.outputs["Z"], hz.inputs["Fac"])

    # macro billows (advected by SteamDrift)
    mpm = mpn("SteamDrift", (-980, -420), (14.0, 19.0, 5.5))
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.name = "SteamNoise"; nz.location = (-780, -420)
    nz.inputs["Scale"].default_value = 2.4; nz.inputs["Detail"].default_value = 5.0
    nz.inputs["Roughness"].default_value = 0.63; nz.inputs["Distortion"].default_value = 2.0
    nt.links.new(mpm.outputs["Vector"], nz.inputs["Vector"])
    nr = nt.nodes.new("ShaderNodeValToRGB"); nr.location = (-560, -420)
    nr.color_ramp.interpolation = "EASE"
    en = nr.color_ramp.elements
    en[0].position = 0.37; en[0].color = (0, 0, 0, 1)
    en[1].position = 0.65; en[1].color = (1, 1, 1, 1)
    nt.links.new(nz.outputs["Fac"], nr.inputs["Fac"])

    # fine fibres (advected faster by SteamDriftFine)
    mpf = mpn("SteamDriftFine", (-980, -700), (38.0, 38.0, 13.0))
    nzf = nt.nodes.new("ShaderNodeTexNoise"); nzf.location = (-780, -700)
    nzf.inputs["Scale"].default_value = 2.8; nzf.inputs["Detail"].default_value = 8.0
    nzf.inputs["Roughness"].default_value = 0.72; nzf.inputs["Distortion"].default_value = 3.6
    nt.links.new(mpf.outputs["Vector"], nzf.inputs["Vector"])
    nrf = nt.nodes.new("ShaderNodeValToRGB"); nrf.location = (-560, -700)
    nrf.color_ramp.interpolation = "EASE"
    ef = nrf.color_ramp.elements
    ef[0].position = 0.42; ef[0].color = (0, 0, 0, 1)
    ef[1].position = 0.70; ef[1].color = (1, 1, 1, 1)
    nt.links.new(nzf.outputs["Fac"], nrf.inputs["Fac"])

    # wisp = 0.45*macro + 0.55*macro*fine
    mf = mth("MULTIPLY", (-280, -520)); nt.links.new(nr.outputs["Color"], mf.inputs[0]); nt.links.new(nrf.outputs["Color"], mf.inputs[1])
    w1 = mth("MULTIPLY", (-100, -460)); nt.links.new(nr.outputs["Color"], w1.inputs[0]); w1.inputs[1].default_value = 0.45
    w2 = mth("MULTIPLY", (-100, -580)); nt.links.new(mf.outputs[0], w2.inputs[0]); w2.inputs[1].default_value = 0.55
    wisp = mth("ADD", (80, -520)); nt.links.new(w1.outputs[0], wisp.inputs[0]); nt.links.new(w2.outputs[0], wisp.inputs[1])

    # height-driven erosion: upper steam only survives in isolated thin tendrils
    zk = mth("MULTIPLY", (80, -700)); nt.links.new(sep0.outputs["Z"], zk.inputs[0]); zk.inputs[1].default_value = 1.35
    ero = mth("SUBTRACT", (260, -600), clampv=True); nt.links.new(wisp.outputs[0], ero.inputs[0]); nt.links.new(zk.outputs[0], ero.inputs[1])

    d1 = mth("MULTIPLY", (440, 100)); nt.links.new(rad.outputs[0], d1.inputs[0]); nt.links.new(hz.outputs["Color"], d1.inputs[1])
    d2 = mth("MULTIPLY", (620, 100)); nt.links.new(d1.outputs[0], d2.inputs[0]); nt.links.new(ero.outputs[0], d2.inputs[1])

    val = nt.nodes.new("ShaderNodeValue")
    val.name = "DensityScale"; val.label = "DensityScale"; val.location = (620, -160)
    val.outputs[0].default_value = 0.0
    m3 = mth("MULTIPLY", (820, 0)); nt.links.new(d2.outputs[0], m3.inputs[0]); nt.links.new(val.outputs[0], m3.inputs[1])
    nt.links.new(m3.outputs[0], pv.inputs["Density"])
    return m


def _pbr_proc(name, base, metallic=0.0, rough=0.4, coat=0.0, coat_rough=0.05):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (520, 0)
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled"); bs.location = (240, 0)
    _set(bs, "Base Color", (base[0], base[1], base[2], 1.0))
    _set(bs, "Metallic", metallic)
    _set(bs, "Roughness", rough)
    _set(bs, "Coat Weight", coat)
    _set(bs, "Coat Roughness", coat_rough)
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
    return m, nt, out, bs


def _mnode(nt, op, loc, a=None, b=None):
    n = nt.nodes.new("ShaderNodeMath"); n.operation = op; n.location = loc
    if a is not None: n.inputs[0].default_value = a
    if b is not None: n.inputs[1].default_value = b
    return n


def mat_steel_brushed():
    """Satin brushed stainless: vertical micro-grooves (noise stretched along Z) drive roughness + bump."""
    m, nt, out, bs = _pbr_proc("MAT_Steel_Brushed", (0.62, 0.64, 0.67), metallic=1.0, rough=0.27, coat=0.20, coat_rough=0.10)
    _set(bs, "Anisotropic", 0.55)
    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-900, 0)
    mp = nt.nodes.new("ShaderNodeMapping"); mp.location = (-700, 0)
    mp.vector_type = "POINT"
    mp.inputs["Scale"].default_value = (170.0, 170.0, 3.5)   # long vertical brushing on the cup wall
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.location = (-480, 0)
    nz.inputs["Scale"].default_value = 1.0; nz.inputs["Detail"].default_value = 4.0
    nz.inputs["Roughness"].default_value = 0.62; nz.inputs["Distortion"].default_value = 0.15
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    rp = nt.nodes.new("ShaderNodeValToRGB"); rp.location = (-240, 100)
    rp.color_ramp.interpolation = "EASE"
    er = rp.color_ramp.elements
    er[0].position = 0.28; er[0].color = (0.205, 0.205, 0.205, 1)
    er[1].position = 0.74; er[1].color = (0.33, 0.33, 0.33, 1)
    nt.links.new(nz.outputs["Fac"], rp.inputs["Fac"])
    nt.links.new(rp.outputs["Color"], bs.inputs["Roughness"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.location = (-40, -260)
    bp.inputs["Strength"].default_value = 0.065; bp.inputs["Distance"].default_value = 0.00022
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    return m


def mat_black_matte():
    """Satin powder-coated black (kettle + lid): soft sheen, fine orange-peel micro bump."""
    m, nt, out, bs = _pbr_proc("MAT_MatteBlack", (0.014, 0.014, 0.016), metallic=0.12, rough=0.36, coat=0.22, coat_rough=0.16)
    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-800, 0)
    mp = nt.nodes.new("ShaderNodeMapping"); mp.location = (-620, 0)
    mp.vector_type = "POINT"; mp.inputs["Scale"].default_value = (95.0, 95.0, 95.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.location = (-420, 0)
    nz.inputs["Scale"].default_value = 1.0; nz.inputs["Detail"].default_value = 3.0; nz.inputs["Roughness"].default_value = 0.6
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    rp = nt.nodes.new("ShaderNodeValToRGB"); rp.location = (-200, 100)
    er = rp.color_ramp.elements
    er[0].position = 0.3; er[0].color = (0.31, 0.31, 0.31, 1)
    er[1].position = 0.74; er[1].color = (0.43, 0.43, 0.43, 1)
    nt.links.new(nz.outputs["Fac"], rp.inputs["Fac"])
    nt.links.new(rp.outputs["Color"], bs.inputs["Roughness"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.location = (-40, -240)
    bp.inputs["Strength"].default_value = 0.07; bp.inputs["Distance"].default_value = 0.00022
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    return m


def mat_stone_travertine():
    """Warm honed travertine: horizontal strata + mottled cream/tan, satin polished."""
    m, nt, out, bs = _pbr_proc("MAT_Stone_Travertine", (0.55, 0.47, 0.37), metallic=0.0, rough=0.48, coat=0.10, coat_rough=0.25)
    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-980, 0)
    mp = nt.nodes.new("ShaderNodeMapping"); mp.location = (-800, 0)
    mp.vector_type = "POINT"; mp.inputs["Scale"].default_value = (2.0, 2.0, 9.0)   # stretched horizontally = stone strata
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.location = (-600, 0)
    nz.inputs["Scale"].default_value = 1.0; nz.inputs["Detail"].default_value = 6.0
    nz.inputs["Roughness"].default_value = 0.62; nz.inputs["Distortion"].default_value = 1.0
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    cp = nt.nodes.new("ShaderNodeValToRGB"); cp.location = (-360, 120)
    cp.color_ramp.interpolation = "EASE"
    ec = cp.color_ramp.elements
    ec[0].position = 0.30; ec[0].color = (0.335, 0.27, 0.20, 1)
    ec[1].position = 0.72; ec[1].color = (0.58, 0.50, 0.40, 1)
    e = ec.new(0.50); e.color = (0.465, 0.39, 0.305, 1)
    nt.links.new(nz.outputs["Fac"], cp.inputs["Fac"])
    nt.links.new(cp.outputs["Color"], bs.inputs["Base Color"])
    rp = nt.nodes.new("ShaderNodeValToRGB"); rp.location = (-360, -120)
    er = rp.color_ramp.elements
    er[0].position = 0.28; er[0].color = (0.42, 0.42, 0.42, 1)
    er[1].position = 0.74; er[1].color = (0.58, 0.58, 0.58, 1)
    nt.links.new(nz.outputs["Fac"], rp.inputs["Fac"])
    nt.links.new(rp.outputs["Color"], bs.inputs["Roughness"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.location = (-40, -260)
    bp.inputs["Strength"].default_value = 0.10; bp.inputs["Distance"].default_value = 0.0008
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    return m


def mat_dark_stone(name="MAT_Plinth_Dark", base=(0.030, 0.027, 0.024), rough=0.48, scale=(90, 90, 90), bump=0.06):
    m, nt, out, bs = _pbr_proc(name, base, metallic=0.0, rough=rough, coat=0.10, coat_rough=0.25)
    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-700, 0)
    mp = nt.nodes.new("ShaderNodeMapping"); mp.location = (-520, 0)
    mp.vector_type = "POINT"; mp.inputs["Scale"].default_value = scale
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.location = (-340, 0)
    nz.inputs["Scale"].default_value = 1.0; nz.inputs["Detail"].default_value = 4.0; nz.inputs["Roughness"].default_value = 0.58
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.location = (-60, -220)
    bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.0005
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    return m


def mat_table_stone():
    """Warm grey-brown honed stone tabletop: mottled, soft satin sheen."""
    m, nt, out, bs = _pbr_proc("MAT_Table_Stone", (0.19, 0.16, 0.13), metallic=0.0, rough=0.50, coat=0.08, coat_rough=0.30)
    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-900, 0)
    mp = nt.nodes.new("ShaderNodeMapping"); mp.location = (-720, 0)
    mp.vector_type = "POINT"; mp.inputs["Scale"].default_value = (9.0, 9.0, 9.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.location = (-540, 0)
    nz.inputs["Scale"].default_value = 1.0; nz.inputs["Detail"].default_value = 4.0
    nz.inputs["Roughness"].default_value = 0.55; nz.inputs["Distortion"].default_value = 0.6
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    cp = nt.nodes.new("ShaderNodeValToRGB"); cp.location = (-320, 100)
    cp.color_ramp.interpolation = "EASE"
    ec = cp.color_ramp.elements
    ec[0].position = 0.30; ec[0].color = (0.17, 0.143, 0.117, 1)
    ec[1].position = 0.72; ec[1].color = (0.205, 0.173, 0.142, 1)
    nt.links.new(nz.outputs["Fac"], cp.inputs["Fac"])
    nt.links.new(cp.outputs["Color"], bs.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.location = (-40, -240)
    bp.inputs["Strength"].default_value = 0.05; bp.inputs["Distance"].default_value = 0.0006
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    return m


def mat_backdrop_warm():
    """Deep warm taupe plaster wall for studio depth."""
    m, nt, out, bs = _pbr_proc("MAT_Backdrop_Warm", (0.20, 0.15, 0.108), metallic=0.0, rough=0.86)
    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-900, 0)
    mp = nt.nodes.new("ShaderNodeMapping"); mp.location = (-720, 0)
    mp.vector_type = "POINT"; mp.inputs["Scale"].default_value = (2.0, 2.0, 2.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.location = (-540, 0)
    nz.inputs["Scale"].default_value = 1.0; nz.inputs["Detail"].default_value = 5.0
    nz.inputs["Roughness"].default_value = 0.58; nz.inputs["Distortion"].default_value = 0.8
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    cp = nt.nodes.new("ShaderNodeValToRGB"); cp.location = (-320, 100)
    cp.color_ramp.interpolation = "EASE"
    ec = cp.color_ramp.elements
    ec[0].position = 0.28; ec[0].color = (0.135, 0.10, 0.072, 1)
    ec[1].position = 0.72; ec[1].color = (0.26, 0.195, 0.14, 1)
    nt.links.new(nz.outputs["Fac"], cp.inputs["Fac"])
    nt.links.new(cp.outputs["Color"], bs.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.location = (-40, -240)
    bp.inputs["Strength"].default_value = 0.05; bp.inputs["Distance"].default_value = 0.0012
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    return m


def _water_real_material(name, ripples=False, absorption_color=(0.38, 0.84, 1.0), absorption_density=1.5):
    """Cycles physical water: pure-white Principled surface (rough 0, IOR 1.33, transmission 1.0)
    + Volume Absorption volume.  All colour comes from very low-density absorption (thin = clear,
    thick = barely cool cyan); no fake emission, no coat, no opaque body tint."""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (520, 0)
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled"); bs.location = (120, 80)
    _set(bs, "Weight", 1.0)
    _set(bs, "Base Color", (1.0, 1.0, 1.0, 1.0))
    _set(bs, "Metallic", 0.0)
    _set(bs, "Roughness", 0.0)
    _set(bs, "IOR", 1.33)
    _set(bs, "Transmission Weight", 1.0)
    _set(bs, "Coat Weight", 0.0)
    _set(bs, "Specular IOR Level", 0.5)   # Fresnel dielectric reflection
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])

    va = nt.nodes.new("ShaderNodeVolumeAbsorption"); va.name = "WaterAbsorption"; va.location = (120, -220)
    _set(va, "Weight", 1.0)
    _set(va, "Color", (absorption_color[0], absorption_color[1], absorption_color[2], 1.0))
    _set(va, "Density", absorption_density)
    nt.links.new(va.outputs[0], out.inputs["Volume"])

    if ripples:
        # subtle heat-shimmer 4D noise + slow concentric impact ripple (Bump only: ~sub-mm normal perturbation)
        tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-980, -180)
        mp = nt.nodes.new("ShaderNodeMapping"); mp.location = (-780, -180)
        mp.vector_type = "POINT"
        mp.inputs["Scale"].default_value = (1.0, 1.0, 1.0)
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.name = "WaterRippleNoise"; nz.location = (-560, -80)
        nz.noise_dimensions = "4D"
        nz.inputs["Scale"].default_value = 52.0
        nz.inputs["Detail"].default_value = 2.0
        nz.inputs["Roughness"].default_value = 0.46
        nz.inputs["Distortion"].default_value = 0.25
        nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
        wv = nt.nodes.new("ShaderNodeTexWave"); wv.name = "WaterRippleWave"; wv.location = (-560, -340)
        try:
            wv.wave_type = "RINGS"
            wv.rings_direction = "SPHERICAL"
        except Exception:
            pass
        wv.inputs["Scale"].default_value = 38.0
        wv.inputs["Distortion"].default_value = 0.85
        wv.inputs["Detail"].default_value = 2.0
        wv.inputs["Detail Scale"].default_value = 1.10
        wv.inputs["Detail Roughness"].default_value = 0.55
        nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
        mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "ADD"; mx.location = (-300, -200)
        nt.links.new(nz.outputs["Fac"], mx.inputs[0])
        nt.links.new(wv.outputs["Fac"], mx.inputs[1])
        bp = nt.nodes.new("ShaderNodeBump"); bp.location = (-80, -220)
        bp.inputs["Strength"].default_value = 0.018
        bp.inputs["Distance"].default_value = 0.00055
        nt.links.new(mx.outputs[0], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    return m


def mat_water_stream():
    """Cycles physical water for the pouring stream & condensation beads: pure white Principled
    surface (rough 0, IOR 1.33, transmission 1.0) + very low-density Volume Absorption."""
    return _water_real_material("MAT_Water_Stream", ripples=False,
                                absorption_color=(0.38, 0.84, 1.0), absorption_density=1.5)


def mat_water_surface():
    """Cycles physical water body (closed meniscus volume) with Principled + Volume Absorption
    and subtle 4D heat-shimmer + ring-ripple bump (nodes keyed by th_anim.animate_water_materials)."""
    return _water_real_material("MAT_Water_Surface", ripples=True,
                                absorption_color=(0.38, 0.84, 1.0), absorption_density=1.5)


def mat_microbubble():
    """Microscopic dissolved-air bubbles: tiny clear vapour pockets inside the water body."""
    m = bpy.data.materials.get("MAT_Water_MicroBubble") or bpy.data.materials.new("MAT_Water_MicroBubble")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (300, 0)
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled"); bs.location = (0, 0)
    _set(bs, "Weight", 1.0)
    _set(bs, "Base Color", (1.0, 1.0, 1.0, 1.0))
    _set(bs, "Metallic", 0.0)
    _set(bs, "Roughness", 0.0)
    _set(bs, "IOR", 0.752)          # air (1.0) / water (1.33): convex bubble seen from inside water
    _set(bs, "Transmission Weight", 1.0)
    _set(bs, "Coat Weight", 0.0)
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
    return m


def mat_water_foam():
    """Legacy EEVEE ripple-ring material; rings are hidden in the Cycles look-dev (kept for fallback)."""
    m, nt, out, bs = _pbr_proc("MAT_Water_Foam", (0.86, 0.95, 0.99), metallic=0.0, rough=0.18, coat=0.30, coat_rough=0.05)
    _set(bs, "IOR", 1.33)
    _set(bs, "Emission Color", (0.72, 0.88, 0.97, 1.0))
    _set(bs, "Emission Strength", 0.34)
    return m


def mat_softbox(name, color, strength):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (320, 0)
    em = nt.nodes.new("ShaderNodeEmission"); em.location = (60, 0)
    em.inputs["Color"].default_value = (color[0], color[1], color[2], 1.0)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], out.inputs[0])
    return m


def build_all():
    mats = {}
    # ---- final-look materials (used on the edit-ready scene; overridden by clay for blocking)
    mats["steel"] = mat_steel_brushed()
    mats["steel_dark"] = mat_principled("MAT_Steel_Dark", base=(0.22, 0.23, 0.25), metallic=1.0, rough=0.32, coat=0.15)
    mats["black"] = mat_black_matte()
    mats["brand_ink"] = mat_principled("MAT_Brand_Ink", base=(0.86, 0.82, 0.74), metallic=0.0,
                                       rough=0.42, coat=0.18, coat_rough=0.22)
    mats["silicone"] = mat_principled("MAT_Silicone", base=(0.022, 0.021, 0.020), metallic=0.0, rough=0.58)
    mats["stone"] = mat_stone_travertine()
    mats["plinth"] = mat_dark_stone("MAT_Plinth_Dark", (0.018, 0.016, 0.014), 0.46)
    mats["table"] = mat_table_stone()
    mats["backdrop"] = mat_backdrop_warm()
    mats["bulb"] = mat_principled("MAT_Bulb", base=(1.0, 0.82, 0.58), emission=(1.0, 0.74, 0.42), emission_strength=4.0)
    mats["water_stream"] = mat_water_stream()
    mats["water_surface"] = mat_water_surface()
    mats["water_foam"] = mat_water_foam()
    mats["water_bubble"] = mat_microbubble()
    mats["softbox_warm"] = mat_softbox("MAT_Softbox_Warm", (1.0, 0.82, 0.62), 6.0)
    mats["softbox_cool"] = mat_softbox("MAT_Softbox_Cool", (0.58, 0.76, 1.0), 4.2)
    mats["softbox_strip"] = mat_softbox("MAT_Softbox_Strip", (1.0, 0.90, 0.78), 5.2)
    mats["softbox_fill"] = mat_softbox("MAT_Softbox_Fill", (1.0, 0.88, 0.76), 3.4)
    # ---- blocking clays (temporary override, not saved into .blend)
    mats["blk_product"] = mat_clay("BLK_Clay_Product", (0.46, 0.455, 0.44), rough=0.55)
    mats["blk_stage"] = mat_clay("BLK_Clay_Stage", (0.215, 0.210, 0.202), rough=0.62)
    # ---- blocking water / steam keep colour so the three beats read in previz
    mats["blk_water"] = mat_principled("MAT_BLK_Water", base=(0.30, 0.62, 0.76), metallic=0.0, rough=0.12,
                                       emission=(0.30, 0.64, 0.82), emission_strength=0.22)
    mats["blk_stream"] = mat_principled("MAT_BLK_Stream", base=(0.42, 0.76, 0.90), metallic=0.0, rough=0.08,
                                        emission=(0.38, 0.76, 0.95), emission_strength=0.32)
    mats["blk_foam"] = mat_principled("MAT_BLK_Foam", base=(0.82, 0.94, 0.98), metallic=0.0, rough=0.25,
                                      emission=(0.72, 0.90, 1.0), emission_strength=0.60)
    mats["steam"] = mat_steam_volume("MAT_Vol_BlockSteam")
    return mats