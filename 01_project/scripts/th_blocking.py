# -*- coding: utf-8 -*-
"""th_blocking.py — clay-previz look override + fast 960x540 blocking render settings (never saves)."""
import bpy


def apply_blocking_look(mats=None):
    """Swap final materials for layered clay (product vs stage); keep water/stream/steam readable."""
    mats = mats or {m.name: m for m in bpy.data.materials}
    clay_prod = mats.get("BLK_Clay_Product")
    clay_stage = mats.get("BLK_Clay_Stage")
    water = mats.get("MAT_BLK_Water")
    stream = mats.get("MAT_BLK_Stream")
    foam = mats.get("MAT_BLK_Foam")
    steam = mats.get("MAT_Vol_BlockSteam")
    if clay_prod is None or clay_stage is None:
        # build.py saves the .blend before the blocking look, so zero-user clay materials are
        # purged from the file; recreate them on the fly (session-only, never saved).
        import th_materials as MAT
        clay_prod = MAT.mat_clay("BLK_Clay_Product", (0.46, 0.455, 0.44), rough=0.55)
        clay_stage = MAT.mat_clay("BLK_Clay_Stage", (0.215, 0.210, 0.202), rough=0.62)
        water = MAT.mat_principled("MAT_BLK_Water", base=(0.30, 0.62, 0.76), metallic=0.0, rough=0.12,
                                   emission=(0.30, 0.64, 0.82), emission_strength=0.22)
        stream = MAT.mat_principled("MAT_BLK_Stream", base=(0.42, 0.76, 0.90), metallic=0.0, rough=0.08,
                                    emission=(0.38, 0.76, 0.95), emission_strength=0.32)
        foam = MAT.mat_principled("MAT_BLK_Foam", base=(0.82, 0.94, 0.98), metallic=0.0, rough=0.25,
                                  emission=(0.72, 0.90, 1.0), emission_strength=0.60)
        mats["BLK_Clay_Product"] = clay_prod
        mats["BLK_Clay_Stage"] = clay_stage
        mats["MAT_BLK_Water"] = water
        mats["MAT_BLK_Stream"] = stream
        mats["MAT_BLK_Foam"] = foam

    for ob in bpy.data.objects:
        if ob.type not in {"MESH", "CURVE", "SURFACE", "FONT"}:
            continue
        name = ob.name
        if name.startswith("FX_Water_Stream"):
            mat = stream
        elif name.startswith("FX_Water_Surface"):
            mat = water
        elif name.startswith("FX_Ripple"):
            mat = foam
        elif name.startswith("FX_Steam"):
            mat = steam
        elif name.startswith(("CUP_", "KETTLE_", "LID_")):
            mat = clay_prod
        else:
            mat = clay_stage
        if mat is None:
            continue
        data = ob.data
        if hasattr(data, "materials"):
            data.materials.clear()
            data.materials.append(mat)


def setup_blocking_render(sc, samples=20, width=960, height=540):
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x = width
    sc.render.resolution_y = height
    sc.render.resolution_percentage = 100
    sc.render.fps = 24
    sc.render.fps_base = 1.0
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.render.image_settings.color_depth = "8"
    sc.render.image_settings.compression = 25
    try:
        sc.render.use_motion_blur = False
        sc.eevee.use_motion_blur = False
    except Exception:
        pass
    ee = sc.eevee
    ee.taa_render_samples = samples
    try:
        ee.volumetric_samples = 32
        ee.volumetric_tile_size = "8"
        ee.use_volumetric_shadows = True
    except Exception:
        pass
    try:
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - High Contrast"
        sc.view_settings.exposure = -0.50
    except Exception:
        pass
    return sc