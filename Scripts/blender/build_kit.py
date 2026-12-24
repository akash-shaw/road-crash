"""Rebuild one group of a kit file, check it, export the FBX files and make its contact sheet."""
import os

import bpy

import studio


def open_target(rel):
    path = os.path.join(studio.ROOT, "SourceArt", rel)
    if os.path.normcase(bpy.data.filepath) == os.path.normcase(path):
        return
    if os.path.exists(path):
        bpy.ops.wm.open_mainfile(filepath=path, load_ui=False)
    else:
        studio.reset()


def run(group, spec, rel, row, spacing=3, export=True, save=True, tile=200, views=None):
    open_target(rel)
    old = bpy.data.collections.get(group)
    if old:
        for o in list(old.objects):
            me = o.data
            bpy.data.objects.remove(o)
            bpy.data.meshes.remove(me)
        bpy.data.collections.remove(old)
    obs = spec[0]()
    coll = bpy.data.collections.new(group)
    bpy.context.scene.collection.children.link(coll)
    x = 0
    for o in obs:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        coll.objects.link(o)
        w = o.dimensions.x
        o.location = (x + w / 2 if o.bound_box[0][0] < -.01 else x, row, 0)     # export puts them back on the origin
        x += w + spacing
    studio.report(obs, dict(zip((o.name for o in obs), spec[1])))
    bpy.context.view_layer.update()
    if export:
        for o in obs:
            studio.export(o)
    if tile:
        studio.sheet(obs, os.path.basename(rel)[:-6] + "_" + group + ".png", views=views, size=tile, cols=4)
    if save:
        studio.save(rel)
    return obs
