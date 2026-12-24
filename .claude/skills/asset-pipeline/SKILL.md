---
name: asset-pipeline
description: Takes a game asset from Blender to Unreal, covering modelling, UVs, textures, rigging, animation, LODs, collision, export, import and validation. Use when creating, changing, exporting or importing a model, texture or animation.
---

# Asset pipeline

The standards (units, axes, naming, budgets, folders) are in `Docs/ASSET_PIPELINE.md`. Read it first. This is the working order.

1. **Justify it.** Say where the asset appears, how tall it is on a phone screen, how many are visible, and whether an existing asset could serve. Set triangle, texture and material limits from that.
2. **Lock** existing binary files with `git lfs lock`.
3. **Blender.** Call `get_addon_status`, then `get_scene_info`. If the scene has unsaved work that is not yours, stop and ask. Work in a file under `SourceArt/`, build with `execute_blender_code`, and look at the result with `look` at a small size.
   - Look up shader nodes by type, and read enum values instead of assuming them.
   - Apply rotation and scale, recalculate normals, remove hidden faces and loose geometry.
   - Animate only what the player sees. Share one skeleton between similar characters.
4. **Export** only the finished objects to FBX, into `Saved/Export/`. That folder is ignored by Git, because the `.blend` can recreate the file.
5. **Import** through the static or skeletal mesh toolset (see the `unreal-editor` skill) into the matching `Content/` folder. Turn off automatic material creation and assign existing material instances.
6. **Set up** LODs, simple collision, texture size and compression, and streaming.
7. **Validate** in Unreal:
   - Size in centimetres, the front along +X, and the pivot where the document says.
   - Triangles for each LOD, material slots and UVs within the limits set in step 1.
   - Collision exists and is simple, or is off on purpose.
   - No import warnings, and Data Validation passes.
   - Looks right in a portrait screenshot at gameplay distance, on Low and High.
8. **Save** both the `.blend` and the `.uasset` files, then follow the `finish-task` skill. A helper agent stops here and reports to the lead.

Downloaded assets need the `third-party-review` skill first. Blender's `generate_*` and `render_cloud` tools can cost money, so ask the owner before using them.
