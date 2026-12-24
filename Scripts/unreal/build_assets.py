"""Builds the game's Unreal assets from SourceArt/ and Saved/Export/. Run it inside the Unreal Editor:

  import sys; sys.path.insert(0, unreal.Paths.project_dir() + "Scripts/unreal")
  import build_assets as b; b.run("palette", "materials", "meshes", "machines")      # also "textures", "screen_dust", "sounds", "blueprints", "map"

Each step can run again. It replaces what it made before, so hand edits to these assets are lost: change the values here,
or stop using the step. Make the .fbx files first with Scripts/blender/run_group.py.
"""
import ast
import math
import os

import unreal

ROOT = os.path.normpath(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
tools = unreal.AssetToolsHelpers.get_asset_tools()
library = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

MESHES = {   # mesh name: (folder, material)
    **{f"SM_Badger_{n}": ("/Game/Vehicles/Badger", "MI_Badger") for n in ("Body", "Wheel", "Auger", "Water")},
    **{f"SM_Jackrabbit_{n}": ("/Game/Vehicles/Jackrabbit", "MI_Jackrabbit") for n in ("Body", "Wheel", "Hammer", "Water")},
    **{f"SM_Mammoth_{n}": ("/Game/Vehicles/Mammoth", "MI_Mammoth") for n in ("Body", "Drum", "Link", "Water")},
    "SM_Road_Segment": ("/Game/Road", "MI_Road"),
    **{f"SM_Road_Damage_{n}": ("/Game/Road", "MI_Broken") for n in "ABCD"},
    "SM_Road_Impact": ("/Game/Road", "MI_Prop"),
    "SM_Finish_Arch": ("/Game/Road", "MI_Prop"),
    **{f"SM_Obs_{n}": ("/Game/Obstacles", "MI_" + n) for n in ("Pothole", "Barrier", "Pipes", "Van")},
    **{f"SM_{n}": ("/Game/Collectibles", "MI_" + n) for n in ("Star", "Bottle", "Crown", "Toolbox")},
    **{f"SM_FX_{n}": ("/Game/VFX", "MI_Prop") for n in ("Rubble_A", "Rubble_B", "Rubble_C", "Rubble_D", "Smoke", "Drop")},
    "SM_FX_Spark": ("/Game/VFX", "MI_Spark"),
    "SM_FX_Puff": ("/Game/VFX", "MI_Dust"),
    "SM_Ground_Segment": ("/Game/Environments/Countryside", "MI_Ground"),
    **{f"SM_Env_{n}": ("/Game/Environments/Countryside", "MI_Prop") for n in (
        "Tree_Round", "Tree_Tall", "Bush", "Rock", "Fence", "Sign", "HayBale", "Barn", "Windmill", "Hills")},
    "SM_Env_Cloud": ("/Game/Environments/Countryside", "MI_Cloud"),
}
PALETTE = {  # instances of M_Palette: (folder, row in Scripts/blender/palette.py)
    "MI_Badger": ("/Game/Vehicles/Badger", 0), "MI_Badger_Polar": ("/Game/Vehicles/Badger", 1), "MI_Badger_NightShift": ("/Game/Vehicles/Badger", 2),
    "MI_Jackrabbit": ("/Game/Vehicles/Jackrabbit", 3), "MI_Jackrabbit_Bubblegum": ("/Game/Vehicles/Jackrabbit", 4),
    "MI_Mammoth": ("/Game/Vehicles/Mammoth", 6), "MI_Mammoth_Jungle": ("/Game/Vehicles/Mammoth", 7),
    "MI_Van": ("/Game/Obstacles", 10), "MI_Barrier": ("/Game/Obstacles", 13), "MI_Pothole": ("/Game/Obstacles", 13), "MI_Pipes": ("/Game/Obstacles", 14),
    "MI_Star": ("/Game/Collectibles", 18), "MI_Bottle": ("/Game/Collectibles", 19), "MI_Crown": ("/Game/Collectibles", 20), "MI_Toolbox": ("/Game/Collectibles", 21),
}
SIMPLER = {name: (.45, .18) if name.startswith("SM_Obs") else (.45,)      # triangles kept in each LOD. Low uses LOD 1; things far down the road use the last one
           for name in MESHES if name.startswith(("SM_Badger", "SM_Jackrabbit", "SM_Mammoth", "SM_Obs", "SM_Star"))}
MACHINES = {  # provisional numbers; see Docs/GAME_DESIGN.md. parts come from Scripts/blender/machines.py
    "Badger": dict(stats={}, skins={"Sunflower": "MI_Badger", "Polar": "MI_Badger_Polar", "Night Shift": "MI_Badger_NightShift"}),
    "Jackrabbit": dict(stats=dict(health=.75, water_tank=.8, water_use=.9, lane_change_time=.8), skins={"Mint": "MI_Jackrabbit", "Bubblegum": "MI_Jackrabbit_Bubblegum"},
                       wheel_radius=48, drill_tip=(106, 34, 5), track_width=.8, strokes_per_second=7, stroke=14, liveliness=1.35),
    "Mammoth": dict(stats=dict(health=1.5, water_tank=1.3, water_use=1.2, lane_change_time=1.25), skins={"Amethyst": "MI_Mammoth", "Jungle": "MI_Mammoth_Jungle"},
                    drill_tip=(112, 55, 5), track_width=1.05, turns_per_second=1.6, strokes_per_second=6, stroke=0, liveliness=.55),
}
SKY_HORIZON = (.36, .68, .95)   # equals the clear air colour of ARunFeedback, so the hills melt into the sky
SKY_TOP = (.03, .22, .78)
DUST = (.76, .52, .29)


def load(path):
    asset = library.load_asset(path)
    if not asset:
        raise RuntimeError(f"Missing asset: {path}")
    return asset


def mesh(name):
    return load(f"{MESHES[name][0]}/{name}")


def save(asset):
    if not library.save_loaded_asset(asset, False):
        raise RuntimeError(f"Could not save {asset.get_path_name()}")


def import_files(files, folder, options=None):
    tasks = []
    for path in files:
        task = unreal.AssetImportTask()
        task.filename, task.destination_path = path, folder
        task.automated = task.replace_existing = True
        task.save = False
        if options:
            task.options = options
        tasks.append(task)
    tools.import_asset_tasks(tasks)
    for task in tasks:
        if not task.imported_object_paths:
            raise RuntimeError(f"Import failed: {task.filename}")


def meshes(*prefixes):
    """All meshes, or those whose names start with one of the prefixes."""
    chosen = {n: v for n, v in MESHES.items() if not prefixes or n.startswith(prefixes)}
    options = unreal.FbxImportUI()
    options.import_mesh, options.import_as_skeletal = True, False
    options.import_materials = options.import_textures = options.import_animations = False
    options.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
    data = options.static_mesh_import_data
    data.combine_meshes = True
    data.auto_generate_collision = False
    data.generate_lightmap_u_vs = False
    data.build_nanite = False
    data.normal_import_method = unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
    data.vertex_color_import_option = unreal.VertexColorImportOption.REPLACE
    for folder in {f for f, _ in chosen.values()}:
        import_files([os.path.join(ROOT, "Saved", "Export", n + ".fbx") for n, (f, _) in chosen.items() if f == folder], folder, options)
    for name in chosen:
        m = mesh(name)
        box = m.get_bounding_box()
        size = box.max.subtract(box.min)
        print(f"MESH {name}: {size.x:.0f} x {size.y:.0f} x {size.z:.0f} cm, from ({box.min.x:.0f}, {box.min.y:.0f}, {box.min.z:.0f}), "
              f"{m.get_num_triangles(0)} triangles, {len(m.static_materials)} materials")
        m.set_material(0, load(material_path(MESHES[name][1])))
        if name in SIMPLER:
            options = unreal.EditorScriptingMeshReductionOptions()
            options.set_editor_property("auto_compute_lod_screen_size", False)
            options.set_editor_property("reduction_settings", [unreal.EditorScriptingMeshReductionSettings(1, 1)]
                                        + [unreal.EditorScriptingMeshReductionSettings(kept, .001 / (n + 1)) for n, kept in enumerate(SIMPLER[name])])
            if unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).set_lods(m, options) != 1 + len(SIMPLER[name]):
                raise RuntimeError(f"Missing LODs for {name}")
            print(f"LOD {name}: {[m.get_num_triangles(n + 1) for n in range(len(SIMPLER[name]))]} triangles")
        save(m)


def material_path(name):
    return f"{PALETTE[name][0] if name in PALETTE else '/Game/Materials'}/{name}"


def palette():
    import_files([os.path.join(ROOT, "SourceArt", "Materials", "T_Palette.png")], "/Game/Materials")
    texture = load("/Game/Materials/T_Palette")
    # Every pixel is one paint. Compression, filtering or mipmaps would mix neighbours.
    for key, value in dict(srgb=False, compression_settings=unreal.TextureCompressionSettings.TC_VECTOR_DISPLACEMENTMAP, mip_gen_settings=unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS,
                           filter=unreal.TextureFilter.TF_NEAREST, never_stream=True, address_x=unreal.TextureAddress.TA_CLAMP, address_y=unreal.TextureAddress.TA_CLAMP).items():
        texture.set_editor_property(key, value)
    save(texture)


def textures():
    import_files([os.path.join(ROOT, "SourceArt", "Materials", "T_Surface_Masks.png")], "/Game/Materials")
    masks = load("/Game/Materials/T_Surface_Masks")
    masks.set_editor_property("srgb", False)
    masks.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
    save(masks)
    names = ("Star", "Water", "Health", "Pause")
    import_files([os.path.join(ROOT, "SourceArt", "UI", f"T_UI_{n}.png") for n in names], "/Game/UI")
    for n in names:
        icon = load(f"/Game/UI/T_UI_{n}")
        icon.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_EDITOR_ICON)
        icon.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
        icon.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)
        icon.set_editor_property("never_stream", True)
        save(icon)


class Graph:
    """Short names for building a material."""

    def __init__(self, path):
        folder, name = path.rsplit("/", 1)
        self.material = library.load_asset(path) if library.does_asset_exist(path) else tools.create_asset(name, folder, unreal.Material, unreal.MaterialFactoryNew())
        mel.delete_all_material_expressions(self.material)
        self.y = 0

    def node(self, kind, inputs=(), **properties):
        self.y += 140
        node = mel.create_material_expression(self.material, getattr(unreal, "MaterialExpression" + kind), -900, self.y)
        for key, value in properties.items():
            node.set_editor_property(key, value)
        for pin, source in dict(inputs).items():
            source, output = source if isinstance(source, tuple) else (source, "")
            if not mel.connect_material_expressions(source, output, node, pin):
                raise RuntimeError(f"Cannot connect {output} to {pin} of {kind}")
        return node

    def number(self, value):
        return self.node("Constant", r=value)

    def scalar(self, name, value):
        return self.node("ScalarParameter", parameter_name=name, default_value=value)

    def color(self, name, rgb):
        return self.node("VectorParameter", parameter_name=name, default_value=unreal.LinearColor(*rgb, 1))

    def out(self, source, prop):
        source, output = source if isinstance(source, tuple) else (source, "")
        if not mel.connect_material_property(source, output, getattr(unreal.MaterialProperty, "MP_" + prop)):
            raise RuntimeError(f"Cannot connect {prop}")

    def finish(self):
        mel.layout_material_expressions(self.material)
        mel.recompile_material(self.material)
        save(self.material)
        return self.material


def instance(name, parent, scalars=None, switches=None):
    path = material_path(name)
    mi = library.load_asset(path) if library.does_asset_exist(path) else tools.create_asset(name, path.rsplit("/", 1)[0], unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, parent)
    mel.clear_all_material_instance_parameters(mi)
    for key, value in (scalars or {}).items():
        mel.set_material_instance_scalar_parameter_value(mi, key, value)
    for key, value in (switches or {}).items():
        mel.set_material_instance_static_switch_parameter_value(mi, key, value)
    mel.update_material_instance(mi)
    save(mi)
    return mi


def master():
    """Vertex colour, optional surface detail from one shared texture, and a white flash for the damaged machine."""
    g = Graph("/Game/Materials/M_Stylized")
    g.material.set_editor_property("used_with_instanced_static_meshes", True)
    vertex = g.node("VertexColor")
    # Vertex colours are stored as sRGB, for even steps between dark tones. The shader needs linear values.
    linear = g.node("Power", {"Base": vertex}, const_exponent=2.2)
    uv = g.node("TextureCoordinate")
    masks = load("/Game/Materials/T_Surface_Masks")
    linear_sampler = unreal.MaterialSamplerType.SAMPLERTYPE_MASKS
    fine = g.node("TextureSample", {"UVs": g.node("Multiply", {"A": uv, "B": g.scalar("DetailTiling", .25)})}, texture=masks, sampler_type=linear_sampler)
    wide = g.node("TextureSample", {"UVs": g.node("Multiply", {"A": uv, "B": g.scalar("PatchTiling", .031)})}, texture=masks, sampler_type=linear_sampler)
    channel = g.node("StaticSwitchParameter", {"True": (fine, "G"), "False": (fine, "R")}, parameter_name="Grass", default_value=False)
    # Both masks average one half, so twice their product keeps the brightness.
    around = lambda source, strength: g.node("Add", {"A": g.node("Multiply", {"A": g.node("Subtract", {"A": source}, const_b=.5), "B": strength})}, const_b=1)
    detail = g.node("Multiply", {"A": around(channel, g.scalar("DetailStrength", .9)), "B": around((wide, "B"), g.scalar("PatchStrength", .7))})
    base = g.node("StaticSwitchParameter", {"True": g.node("Multiply", {"A": linear, "B": detail}), "False": linear}, parameter_name="SurfaceDetail", default_value=False)
    flash = g.node("ScalarParameter", parameter_name="Flash", default_value=0, use_custom_primitive_data=True, primitive_data_index=0)
    glow = g.node("Add", {"A": g.node("Multiply", {"A": base, "B": g.scalar("Glow", 0)}), "B": flash})
    g.out(base, "BASE_COLOR")
    g.out(glow, "EMISSIVE_COLOR")
    # Pieces of broken road follow the path of the drills: ARoadView gives each one a slope and a curve, in cm for 1 m.
    along = g.node("Divide", {"A": g.node("ComponentMask", {"": g.node("PreSkinnedPosition")}, r=True, g=False, b=False, a=False)}, const_b=100)
    curve = g.node("Multiply", {"A": along, "B": g.node("PerInstanceCustomData", data_index=1, const_default_value=0)})
    aside = g.node("Multiply", {"A": along, "B": g.node("Add", {"A": g.node("PerInstanceCustomData", data_index=0, const_default_value=0), "B": curve})})
    bent = g.node("Multiply", {"A": g.node("Constant3Vector", constant=unreal.LinearColor(0, 1, 0, 0)), "B": aside})
    g.out(g.node("StaticSwitchParameter", {"True": bent, "False": g.node("Constant3Vector", constant=unreal.LinearColor(0, 0, 0, 0))}, parameter_name="Bend", default_value=False), "WORLD_POSITION_OFFSET")
    g.out(g.scalar("Roughness", .8), "ROUGHNESS")
    g.out(g.scalar("Specular", .25), "SPECULAR")
    return g.finish()


def palette_master():
    """Paint from one row of the palette, times the shading in the vertex colours. Slots are along U, see palette.py."""
    g = Graph("/Game/Materials/M_Palette")
    g.material.set_editor_property("used_with_instanced_static_meshes", True)
    rows = 32
    # Items with colour variants add the number of their variant to the row.
    row = g.node("Add", {"A": g.scalar("Row", 0), "B": g.node("VertexInterpolator", {"VS": g.node("PerInstanceCustomData", data_index=0, const_default_value=0)})})
    v = g.node("Divide", {"A": g.node("Add", {"A": row}, const_b=.5)}, const_b=rows)
    u = g.node("ComponentMask", {"": g.node("TextureCoordinate")}, r=True, g=False, b=False, a=False)

    def look(offset):
        at = g.node("AppendVector", {"A": g.node("Add", {"A": u}, const_b=offset) if offset else u, "B": v})
        return g.node("TextureSampleParameter2D", {"UVs": at}, parameter_name="Palette", texture=load("/Game/Materials/T_Palette"), sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    paint, surface = look(0), look(.5)
    shaded = g.node("Multiply", {"A": g.node("Multiply", {"A": paint, "B": g.node("VertexColor")}), "B": g.number(1.11)})     # the meshes keep 10% in reserve for light edges
    base = g.node("Power", {"Base": g.node("Saturate", {"": shaded})}, const_exponent=2.2)
    # A soft light along the outline lifts the object off the road. Low goes without it.
    fresnel = g.node("Fresnel", exponent=3.5, base_reflect_fraction=0)
    rim = g.node("Multiply", {"A": g.node("Multiply", {"A": fresnel, "B": g.scalar("Rim", .22)}), "B": g.color("RimColor", (.62, .82, 1.0))})
    rim = g.node("QualitySwitch", {"Default": rim, "Low": g.node("Constant3Vector", constant=unreal.LinearColor(0, 0, 0, 1))})
    flash = g.node("ScalarParameter", parameter_name="Flash", default_value=0, use_custom_primitive_data=True, primitive_data_index=0)
    # A hit lights the machine up in its own colours, so its shape stays readable.
    hit = g.node("Multiply", {"A": flash, "B": g.node("Add", {"A": base}, const_b=.22)})
    glow = g.node("Multiply", {"A": g.node("Multiply", {"A": base, "B": (surface, "B")}), "B": g.scalar("GlowStrength", 1)})
    g.out(base, "BASE_COLOR")
    g.out(g.node("Add", {"A": g.node("Add", {"A": glow, "B": rim}), "B": hit}), "EMISSIVE_COLOR")
    g.out((surface, "R"), "ROUGHNESS")
    g.out((surface, "G"), "METALLIC")
    g.out(g.scalar("Specular", .45), "SPECULAR")
    return g.finish()


def shadow():
    g = Graph("/Game/Materials/M_BlobShadow")
    g.material.set_editor_property("used_with_instanced_static_meshes", True)
    g.material.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    g.material.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    centre = g.node("Constant2Vector", r=.5, g=.5)
    away = g.node("Multiply", {"A": g.node("Distance", {"A": g.node("TextureCoordinate"), "B": centre})}, const_b=2)
    soft = g.node("SmoothStep", {"Min": g.number(1), "Max": g.number(.35), "Value": away})
    g.out(g.node("Constant3Vector", constant=unreal.LinearColor(.02, .025, .05, 1)), "EMISSIVE_COLOR")
    g.out(g.node("Multiply", {"A": soft}, const_b=.5), "OPACITY")
    return g.finish()


def sky():
    g = Graph("/Game/Materials/M_Sky")
    g.material.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    g.material.set_editor_property("two_sided", True)
    g.material.set_editor_property("use_translucency_vertex_fog", False)
    # Height above the horizon, seen from the middle of the dome
    ray = g.node("Subtract", {"A": g.node("WorldPosition"), "B": g.node("CameraPositionWS")})
    up = g.node("Saturate", {"": g.node("ComponentMask", {"": g.node("Normalize", {"VectorInput": ray})}, r=False, g=False, b=True, a=False)})
    height = g.node("Power", {"Base": up}, const_exponent=.62)
    clear = g.node("LinearInterpolate", {"A": g.color("Horizon", SKY_HORIZON), "B": g.color("Top", SKY_TOP), "Alpha": height})
    amount = g.node("Saturate", {"": g.node("Multiply", {"A": g.scalar("Dust", 0)}, const_b=2.5)})
    g.out(g.node("LinearInterpolate", {"A": clear, "B": g.color("DustColor", DUST), "Alpha": amount}), "EMISSIVE_COLOR")
    return g.finish()


def screen_dust():
    """Dust on the glass: thick at the edges, thin and moving in the middle, where the player needs to see."""
    g = Graph("/Game/UI/M_UI_Dust")
    g.material.set_editor_property("material_domain", unreal.MaterialDomain.MD_UI)
    g.material.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    masks = load("/Game/Materials/T_Surface_Masks")
    uv = g.node("TextureCoordinate")

    def cloud(tiling, x, y):
        coordinates = g.node("Multiply", {"A": uv, "B": g.node("Constant2Vector", r=tiling, g=tiling * 2)})
        moving = g.node("Panner", {"Coordinate": coordinates}, speed_x=x, speed_y=y)
        return g.node("TextureSample", {"UVs": moving}, texture=masks, sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_MASKS), "B"
    pattern = g.node("Multiply", {"A": g.node("Add", {"A": cloud(.45, .03, -.11), "B": cloud(.8, -.05, -.19)})}, const_b=.5)
    away = g.node("Distance", {"A": uv, "B": g.node("Constant2Vector", r=.5, g=.45)})
    edge = g.node("SmoothStep", {"Min": g.number(.22), "Max": g.number(.72), "Value": away})
    thick = g.node("Add", {"A": g.node("Multiply", {"A": pattern}, const_b=.42), "B": g.node("Multiply", {"A": edge}, const_b=.62)})
    opacity = g.node("Saturate", {"": g.node("Multiply", {"A": thick, "B": g.scalar("Dust", 0)})})
    g.out(g.color("DustColor", (.72, .47, .24)), "EMISSIVE_COLOR")
    g.out(opacity, "OPACITY")
    return g.finish()


def materials():
    parent = master()
    detail = {"SurfaceDetail": True}
    instance("MI_Prop", parent)
    instance("MI_Broken", parent, switches={"Bend": True})
    instance("MI_Spark", parent, {"Roughness": .4, "Specular": .4, "Glow": .8})
    instance("MI_Cloud", parent, {"Glow": .5, "Specular": 0})
    instance("MI_Dust", parent, {"Glow": .55, "Specular": 0, "Roughness": 1})
    instance("MI_Road", parent, {"DetailTiling": .4, "DetailStrength": .75, "PatchStrength": .22, "Roughness": .85, "Specular": .15}, detail)
    instance("MI_Ground", parent, {"DetailTiling": .22, "DetailStrength": 1.1, "PatchTiling": .037, "PatchStrength": .8, "Specular": .1}, {**detail, "Grass": True})
    blob = shadow()
    sky()
    painted = palette_master()
    for name, (_, row) in PALETTE.items():
        instance(name, painted, {"Row": row})
    if not library.does_asset_exist("/Game/VFX/SM_FX_Shadow"):
        library.duplicate_asset("/Engine/BasicShapes/Plane", "/Game/VFX/SM_FX_Shadow")
    plane = load("/Game/VFX/SM_FX_Shadow")
    plane.set_material(0, blob)
    unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).remove_collisions(plane)
    save(plane)


SOUNDS = ("Drill_Loop", "Crumble_Loop", "Star", "Water", "Crash", "LowHealth", "LowWater", "Failed", "Completed")


def sounds():
    import_files([os.path.join(ROOT, "SourceArt", "Audio", f"SW_{n}.wav") for n in SOUNDS], "/Game/Audio")
    for n in SOUNDS:
        wave = load(f"/Game/Audio/SW_{n}")
        wave.set_editor_property("looping", n.endswith("Loop"))
        # Short sounds stay in memory, so the first one played does not cause a hitch.
        wave.set_editor_property("loading_behavior", unreal.SoundWaveLoadingBehavior.RETAIN_ON_LOAD)
        save(wave)


def blueprint(name, folder, parent):
    path = f"{folder}/{name}"
    if not library.does_asset_exist(path):
        factory = unreal.WidgetBlueprintFactory() if name.startswith("WBP_") else unreal.BlueprintFactory()
        factory.set_editor_property("parent_class", parent)
        tools.create_asset(name, folder, None, factory)
    return load(path)


def defaults(bp, **values):
    cdo = unreal.get_default_object(bp.generated_class())
    for key, value in values.items():
        cdo.set_editor_property(key, value)
    return cdo


def finish(bp):
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    save(bp)


def scenery(name, per_segment, near, far, low=.8, high=1.25, chance=1., line=False, reduce=True):   # bInLine keeps its C++ name in Python
    kind = unreal.SceneryKind()
    for key, value in dict(mesh=mesh(name), per_segment=per_segment, near=near, far=far, min_scale=low, max_scale=high,
                           chance=chance, bInLine=line, reduce_on_lower_quality=reduce).items():
        kind.set_editor_property(key, value)
    return kind


def ground_heights(step=2.5, half_width=60):
    """The same height formula as the ground mesh. Unreal's Y points the other way."""
    with open(os.path.join(ROOT, "Scripts", "blender", "road.py")) as f:
        source = f.read()
    source = source[source.index("def ground_height("):]
    space = {"math": math, "TAU": math.tau, "smoothstep": lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))}
    exec(source[:source.index("\n\n\n")], space)
    columns = int(2 * half_width / step) + 1
    return [100 * space["ground_height"](row * step, -(column * step - half_width)) for row in range(int(30 / step)) for column in range(columns)]


def plan():
    """The lists of parts in machines.py, which cannot be imported here because it needs Blender."""
    with open(os.path.join(ROOT, "Scripts", "blender", "machines.py")) as f:
        tree = ast.parse(f.read())
    names = ("BADGER", "JACKRABBIT", "MAMMOTH", "BELT")
    found = [n for n in tree.body if isinstance(n, ast.Assign) and n.targets[0].id in names]
    space = {}
    exec(compile(ast.Module(found, []), "machines.py", "exec"), {"dict": dict}, space)
    return space


def machines():
    layout = plan()
    made = []
    for name, spec in MACHINES.items():
        path = f"/Game/Vehicles/{name}/DA_Machine_{name}"
        factory = unreal.DataAssetFactory()
        factory.set_editor_property("data_asset_class", unreal.MachineDefinition)
        asset = library.load_asset(path) if library.does_asset_exist(path) else tools.create_asset(path.rsplit("/", 1)[1], path.rsplit("/", 1)[0], unreal.MachineDefinition, factory)
        parts = []
        for part_mesh, at, yaw, scale, kind in [(f"SM_{name}_Body", (0, 0, 0), 0, 1, "fixed")] + [p[1:] for p in layout[name.upper()]]:
            part = unreal.MachinePart()
            for key, value in dict(mesh=mesh(part_mesh), location=unreal.Vector(*(100 * v for v in at)), yaw=yaw, scale=scale).items():
                part.set_editor_property(key, value)
            part.import_text(f"(Type={kind.capitalize()})")      # Python gives the enum and the struct the same name, so the enum is out of reach
            if f"Type={kind.capitalize()}" not in part.export_text() and kind != "fixed":
                raise RuntimeError(f"{part_mesh} did not become a {kind}")
            parts.append(part)
        skins = []
        for title, material in spec["skins"].items():
            skin = unreal.MachineSkin()
            skin.set_editor_property("name", title)
            skin.set_editor_property("material", load(material_path(material)))
            skins.append(skin)
        stats = unreal.MachineStats()
        for key, value in spec["stats"].items():
            stats.set_editor_property(key, value)
        belt = unreal.MachineBelt()
        if name == "Mammoth":
            b = layout["BELT"]
            belt.set_editor_property("link", mesh(b["mesh"]))
            belt.set_editor_property("links_on_each_side", b["links"])
            for key in ("side", "front", "back", "height", "radius"):
                belt.set_editor_property(key, 100 * b[key])
        fresh = unreal.get_default_object(unreal.MachineDefinition)      # so that a number removed from MACHINES goes back to its default
        for key in ("wheel_radius", "drill_tip", "track_width", "turns_per_second", "strokes_per_second", "stroke", "liveliness"):
            asset.set_editor_property(key, fresh.get_editor_property(key))
        values = {k: unreal.Vector(*v) if k == "drill_tip" else v for k, v in spec.items() if k not in ("stats", "skins")}
        for key, value in dict(name=title_of(name), parts=parts, skins=skins, stats=stats, belt=belt, **values).items():
            asset.set_editor_property(key, value)
        save(asset)
        made.append(asset)

    pawn = blueprint("BP_DrillMachine", "/Game/Vehicles/Drill", unreal.DrillMachine)
    unreal.get_default_object(pawn.generated_class()).get_editor_property("impact").set_editor_property("static_mesh", mesh("SM_Road_Impact"))
    finish(pawn)
    mode = blueprint("BP_GameMode", "/Game/Core", unreal.RoadCrashGameMode)
    defaults(mode, machines=made)
    finish(mode)
    road = blueprint("BP_Road", "/Game/Road", unreal.RoadView)
    defaults(road, item_variants={unreal.TrackItem.VAN: 3})
    finish(road)
    feedback = blueprint("BP_RunFeedback", "/Game/VFX", unreal.RunFeedback)
    bits(unreal.get_default_object(feedback.generated_class()))
    finish(feedback)


def title_of(name):
    return unreal.TextLibrary.conv_string_to_text(name)


def bits(cdo):
    """Meshes and limits of everything that flies. The limits come from the C++ class."""
    fresh = unreal.get_default_object(unreal.RunFeedback)
    for key, n in dict(rubble_a="Rubble_A", rubble_b="Rubble_B", rubble_c="Rubble_C", slab="Rubble_D", dust="Puff", smoke="Smoke", drop="Drop", spark="Spark").items():
        kind = fresh.get_editor_property(key).copy()
        kind.set_editor_property("mesh", mesh("SM_FX_" + n))
        cdo.set_editor_property(key, kind)


def blueprints():
    if not library.does_asset_exist("/Game/Core/DA_RunBalance"):   # never replaced: designers tune this one
        factory = unreal.DataAssetFactory()
        factory.set_editor_property("data_asset_class", unreal.RunBalance)
        save(tools.create_asset("DA_RunBalance", "/Game/Core", unreal.RunBalance, factory))

    road = blueprint("BP_Road", "/Game/Road", unreal.RoadView)
    item = unreal.TrackItem
    clouds = [((21000, -9000, 6500), 5), ((22500, 5500, 7800), 6), ((16000, 14000, 6000), 5), ((14000, -17000, 7500), 6), ((24000, -1500, 9800), 4.5)]
    defaults(road,
             segment_meshes=[mesh("SM_Road_Segment"), mesh("SM_Ground_Segment")],
             damage_meshes=[mesh(f"SM_Road_Damage_{n}") for n in "ABCD"],
             item_meshes={item.POTHOLE: mesh("SM_Obs_Pothole"), item.BARRIER: mesh("SM_Obs_Barrier"), item.PIPES: mesh("SM_Obs_Pipes"),
                          item.VAN: mesh("SM_Obs_Van"), item.STAR: mesh("SM_Star"), item.WATER: mesh("SM_Bottle")},
             ground_heights=ground_heights(),
             item_variants={item.VAN: 3},
             finish_mesh=mesh("SM_Finish_Arch"), shadow_mesh=load("/Game/VFX/SM_FX_Shadow"),
             hills_mesh=mesh("SM_Env_Hills"), cloud_mesh=mesh("SM_Env_Cloud"),
             clouds=[unreal.Transform(unreal.Vector(*at), unreal.Rotator(0, 0, i * 70), unreal.Vector(s, s, s)) for i, (at, s) in enumerate(clouds)],
             sky_mesh=load("/Engine/BasicShapes/Sphere"), sky_material=load("/Game/Materials/M_Sky"),
             scenery=[
                 scenery("SM_Env_Fence", 20, 640, 640, 1, 1, line=True, reduce=False),
                 scenery("SM_Env_Tree_Round", 6, 1000, 3600, chance=.75),
                 scenery("SM_Env_Tree_Tall", 4, 950, 3000, .85, 1.3, chance=.7),
                 scenery("SM_Env_Bush", 8, 800, 2600, .8, 1.6, chance=.8),
                 scenery("SM_Env_Rock", 4, 780, 2800, .6, 1.5, chance=.6),
                 scenery("SM_Env_HayBale", 4, 1000, 2800, .9, 1.3, chance=.35),
                 scenery("SM_Env_Sign", 2, 560, 560, 1, 1, chance=.3, line=True, reduce=False),
                 scenery("SM_Env_Barn", 2, 2100, 3000, 1, 1.15, chance=.16, reduce=False),
                 scenery("SM_Env_Windmill", 2, 1900, 3400, .95, 1.2, chance=.14, reduce=False)])
    finish(road)

    feedback = blueprint("BP_RunFeedback", "/Game/VFX", unreal.RunFeedback)
    cdo = defaults(feedback, **{key: load(f"/Game/Audio/SW_{n}") for key, n in dict(
        drill_loop="Drill_Loop", crumble_loop="Crumble_Loop", star_sound="Star", water_sound="Water", crash_sound="Crash",
        low_health_sound="LowHealth", low_water_sound="LowWater", failed_sound="Failed", completed_sound="Completed").items()})
    bits(cdo)
    fog = cdo.get_editor_property("fog")
    fog.set_editor_property("fog_height_falloff", .001)
    fog.set_editor_property("fog_cutoff_distance", 28000)   # the sky has its own dust colour
    finish(feedback)

    actions = {}
    for n in ("Left", "Right", "Pause"):
        path = f"/Game/Core/Input/IA_{n}"
        actions[n] = library.load_asset(path) if library.does_asset_exist(path) else tools.create_asset(f"IA_{n}", "/Game/Core/Input", unreal.InputAction, unreal.InputAction_Factory())
        actions[n].set_editor_property("trigger_when_paused", True)
        save(actions[n])
    path = "/Game/Core/Input/IMC_Run"
    keys = library.load_asset(path) if library.does_asset_exist(path) else tools.create_asset("IMC_Run", "/Game/Core/Input", unreal.InputMappingContext, unreal.InputMappingContext_Factory())
    keys.unmap_all()
    for key, action in (("A", "Left"), ("Left", "Left"), ("D", "Right"), ("Right", "Right"), ("P", "Pause"), ("Android_Back", "Pause")):
        name = unreal.Key()
        name.import_text(key)
        keys.map_key(actions[action], name)
    save(keys)

    screens = blueprint("WBP_RunScreens", "/Game/UI", unreal.RunScreens)
    defaults(screens, font=load("/Engine/EngineFonts/Roboto"), health_icon=load("/Game/UI/T_UI_Health"), water_icon=load("/Game/UI/T_UI_Water"),
             star_icon=load("/Game/UI/T_UI_Star"), pause_icon=load("/Game/UI/T_UI_Pause"), dust_material=load("/Game/UI/M_UI_Dust"))
    finish(screens)

    controller = blueprint("BP_PlayerController", "/Game/Core", unreal.RoadCrashPlayerController)
    defaults(controller, screens_class=screens.generated_class(), keys=keys, left_action=actions["Left"], right_action=actions["Right"], pause_action=actions["Pause"])
    finish(controller)

    mode = blueprint("BP_GameMode", "/Game/Core", unreal.RoadCrashGameMode)
    defaults(mode, balance=load("/Game/Core/DA_RunBalance"), default_pawn_class=load("/Game/Vehicles/Drill/BP_DrillMachine").generated_class(),
             player_controller_class=controller.generated_class())
    finish(mode)


def game_map():
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    path = "/Game/Maps/L_Game"
    if library.does_asset_exist(path):
        levels.load_level(path)
        for actor in actors.get_all_level_actors():
            actors.destroy_actor(actor)
    else:
        levels.new_level(path)

    def spawn(kind, label, at=(0, 0, 0), rotation=(0, 0, 0)):
        actor = actors.spawn_actor_from_class(kind, unreal.Vector(*at), unreal.Rotator(rotation[2], rotation[0], rotation[1]))
        actor.set_actor_label(label)
        return actor
    spawn(unreal.PlayerStart, "PlayerStart", (0, 0, 100))
    sun = spawn(unreal.DirectionalLight, "Sun", (0, 0, 1000), (-46, -52, 0)).get_component_by_class(unreal.DirectionalLightComponent)
    sun.set_mobility(unreal.ComponentMobility.MOVABLE)
    for key, value in dict(intensity=3.0, light_color=unreal.Color(b=214, g=240, r=255, a=255), dynamic_shadow_distance_movable_light=4500, dynamic_shadow_cascades=2).items():
        sun.set_editor_property(key, value)
    ambient = spawn(unreal.SkyLight, "Ambient", (0, 0, 1000)).get_component_by_class(unreal.SkyLightComponent)
    ambient.set_mobility(unreal.ComponentMobility.MOVABLE)
    for key, value in dict(source_type=unreal.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP, cubemap=load("/Engine/MapTemplates/Sky/DaylightAmbientCubemap"), intensity=.6).items():
        ambient.set_editor_property(key, value)
    volume = spawn(unreal.PostProcessVolume, "PostProcess")
    volume.set_editor_property("unbound", True)
    settings = volume.get_editor_property("settings")
    for key, value in dict(bloom_intensity=.25, bloom_threshold=1.0, vignette_intensity=.15, color_saturation=unreal.Vector4(1.06, 1.06, 1.06, 1)).items():
        settings.set_editor_property("override_" + key, True)
        settings.set_editor_property(key, value)
    volume.set_editor_property("settings", settings)
    spawn(load("/Game/Road/BP_Road").generated_class(), "Road")
    spawn(load("/Game/VFX/BP_RunFeedback").generated_class(), "RunFeedback")
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    world.get_world_settings().set_editor_property("default_game_mode", load("/Game/Core/BP_GameMode").generated_class())
    if not levels.save_current_level():
        raise RuntimeError("Could not save the map")


def run(*steps):
    known = {"palette": palette, "meshes": meshes, "textures": textures, "screen_dust": screen_dust, "materials": materials, "machines": machines, "sounds": sounds, "blueprints": blueprints, "map": game_map}
    for step in steps:
        name, _, choice = step.partition(":")      # "meshes:SM_Obs,SM_Star" builds only those
        known[name](*filter(None, choice.split(",")))
        print(f"BUILD STEP {step} finished")
    return "finished"
