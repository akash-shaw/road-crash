"""Checks, FBX export and small EEVEE previews for the ROAD CRASH kits."""
import contextlib
import io
import math
import os

import bpy
import numpy as np
from mathutils import Vector

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
OUT = os.path.join(ROOT, "Saved", "Export")
PREV = os.path.join(OUT, "previews")


def reset():
    """Empty the open file. Only call this on a file that this script owns."""
    for coll in (bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.cameras, bpy.data.lights,
                 bpy.data.collections, bpy.data.worlds, bpy.data.images):
        for d in list(coll):
            coll.remove(d)
    sc = bpy.context.scene
    sc.unit_settings.system = "METRIC"
    sc.unit_settings.scale_length = 1
    w = bpy.data.worlds.new("Preview")
    sc.world = w
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (.50, .72, .95, 1)
    bg.inputs[1].default_value = .75
    sun = bpy.data.objects.new("PreviewSun", bpy.data.lights.new("PreviewSun", "SUN"))
    sun.data.energy = 3.2
    sun.data.angle = .1
    sun.data.color = (1, .95, .86)
    sun.rotation_euler = (math.radians(38), math.radians(-28), 0)
    cam = bpy.data.objects.new("PreviewCam", bpy.data.cameras.new("PreviewCam"))
    for o in (sun, cam):
        sc.collection.objects.link(o)
    sc.camera = cam
    for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            sc.render.engine = e
            break
        except TypeError:
            pass
    sc.eevee.taa_render_samples = 12
    sc.view_settings.view_transform = "Standard"
    sc.render.image_settings.file_format = "PNG"


def check(ob):
    me = ob.data
    me.calc_loop_triangles()
    used = np.zeros(len(me.vertices), bool)
    vi = np.empty(len(me.loops), int); me.loops.foreach_get("vertex_index", vi); used[vi] = True
    cnt = np.zeros(len(me.edges), int)
    ei = np.empty(len(me.loops), int); me.loops.foreach_get("edge_index", ei); np.add.at(cnt, ei, 1)
    area = np.empty(len(me.loop_triangles)); me.loop_triangles.foreach_get("area", area)
    c = np.array([v.co for v in me.vertices], np.float64)
    a = me.color_attributes.get("Col")
    lo, hi = c.min(0), c.max(0)
    ok = (len(me.materials) == 1 and me.materials[0].name.startswith("M_") and a is not None and a.domain == "CORNER"
          and a.data_type == "BYTE_COLOR" and used.all() and (cnt > 0).all() and (cnt <= 2).all()
          and len(me.uv_layers) == 1 and (area > 1e-9).all())
    return dict(name=ob.name, tris=len(me.loop_triangles), lo=lo.round(2).tolist(), hi=hi.round(2).tolist(),
                size=(hi - lo).round(2).tolist(), ok=bool(ok), loose=int((~used).sum()), multi=int((cnt > 2).sum()),
                tiny=int((area <= 1e-9).sum()))


def report(obs, limits):
    for o in obs:
        r = check(o)
        lim = limits.get(o.name, 0)
        print(f"{r['name']:22} {r['tris']:5}/{lim:<5} {'OK ' if r['ok'] and r['tris'] <= lim else 'BAD'} size {r['size']} "
              f"lo {r['lo']} hi {r['hi']}" + ("" if r["ok"] else f" loose {r['loose']} multi {r['multi']} tiny {r['tiny']}"))


def export(ob):
    loc = ob.location.copy()
    ob.location = (0, 0, 0)
    bpy.context.view_layer.update()
    for o in list(bpy.context.scene.objects):
        o.select_set(o == ob)
    bpy.context.view_layer.objects.active = ob
    bpy.context.view_layer.update()
    # Right after a script has opened a file, Blender has no window in its context, and the exporter needs one.
    windows = bpy.context.window_manager.windows
    window = bpy.context.temp_override(window=windows[0]) if windows and not bpy.context.window else contextlib.nullcontext()
    with window, contextlib.redirect_stdout(io.StringIO()):
        bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, ob.name + ".fbx"), use_selection=True, global_scale=1.0,
                                 apply_unit_scale=True, axis_forward="-Z", axis_up="Y", mesh_smooth_type="FACE",
                                 use_triangles=True, add_leaf_bones=False, bake_anim=False, object_types={"MESH"},
                                 use_mesh_modifiers=True, colors_type="SRGB", prioritize_active_color=True,
                                 use_custom_props=False, path_mode="AUTO")
    ob.location = loc


def aim(eye, target, fov=42):
    """Point the camera. fov is the horizontal field of view."""
    cam = bpy.context.scene.camera
    cam.data.sensor_fit = "HORIZONTAL"
    cam.data.angle = math.radians(fov)
    cam.data.clip_end = 1000
    cam.data.clip_start = .02
    cam.location = eye
    cam.rotation_euler = (Vector(target) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()


def shoot(path, w, h):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def sheet(obs, name, views=None, size=250, cols=5):
    """One tile for each mesh, seen from behind and above, joined into one image."""
    views = views or {}
    tiles = []
    allobs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    was = {o: o.hide_render for o in allobs}
    tmp = os.path.join(PREV, f"_tile{os.getpid()}.png")
    for ob in obs:
        for o in allobs:
            o.hide_render = o != ob
        c = [ob.matrix_world @ Vector(b) for b in ob.bound_box]
        mid = sum(c, Vector()) / 8
        rad = max((p - mid).length for p in c)
        d = Vector(views.get(ob.name, (-1, -.55, .65))).normalized()
        aim(mid + d * rad / math.sin(math.radians(15)) * .92, mid, 30)
        shoot(tmp, size, size)
        im = bpy.data.images.load(tmp, check_existing=False)
        px = np.empty(size * size * 4, np.float32); im.pixels.foreach_get(px)
        bpy.data.images.remove(im)
        tiles.append(px.reshape(size, size, 4))
    for o, v in was.items():
        o.hide_render = v
    rows = math.ceil(len(tiles) / cols)
    big = np.ones((rows * size, cols * size, 4), np.float32)
    for i, t in enumerate(tiles):
        r, c = rows - 1 - i // cols, i % cols
        big[r * size:(r + 1) * size, c * size:(c + 1) * size] = t
    im = bpy.data.images.new("sheet", cols * size, rows * size)
    im.pixels.foreach_set(big.ravel())
    im.filepath_raw = os.path.join(PREV, name)
    im.file_format = "PNG"
    im.save()
    bpy.data.images.remove(im)
    os.remove(tmp)


def save(rel):
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "SourceArt", rel))


def stage(items, path, eye, target, w=300, h=660, fov=42):
    """Preview several meshes together: items = [(object name, location)]. Leaves nothing behind."""
    sc = bpy.context.scene
    was = {o: o.hide_render for o in sc.objects if o.type == "MESH"}
    for o in was:
        o.hide_render = True
    tmp = []
    for n, p in items:
        o = bpy.data.objects.new("stage", bpy.data.meshes[n])
        o.location = p
        sc.collection.objects.link(o)
        tmp.append(o)
    aim(eye, target, fov)
    shoot(os.path.join(PREV, path), w, h)
    for o in tmp:
        bpy.data.objects.remove(o)
    for o, v in was.items():
        o.hide_render = v
