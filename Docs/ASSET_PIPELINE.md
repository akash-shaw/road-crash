# Asset pipeline

Standards for taking assets from Blender to Unreal. No production asset has been through this yet. **Test the export settings with the first static mesh and the first animated mesh, and correct this page if needed.**

Budgets for the whole frame are in [PERFORMANCE.md](PERFORMANCE.md#budgets), folders are in [PROJECT_MAP.md](PROJECT_MAP.md#content-folders), and the art direction is in [GAME_DESIGN.md](GAME_DESIGN.md).

## Decide the cost first

Spend detail where the player looks. Before modelling, write down where the asset appears, how tall it is on a phone screen, and how many are visible.

| Seen as | Triangles at LOD 0 | Texture |
|---|---|---|
| Main character or vehicle | Up to 12,000 | 1024, or 2048 if it fills the screen |
| Close, important object | 1,500 to 4,000 | 512 to 1024 |
| Repeated obstacle, prop or road piece | 200 to 1,500 | Shared atlas, 512 to 1024 |
| Background scenery | Under 500 | Shared atlas or vertex colour |

These are provisional. Do not make variants, animations or details that nobody will see during play.

## Units and direction

| | Blender | Unreal |
|---|---|---|
| Unit | 1 metre, scale 1.0 | 100 centimetres |
| Up | +Z | +Z |
| Front of the object | +X | +X |

- Apply rotation and scale before exporting.
- Pivots: bottom centre for props and characters; the centre of the starting edge for road pieces, so that they join end to end.
- Road pieces use one fixed length and width, and match exactly at the edges. Choose the size when the road system is designed.

## Meshes

- Clean, closed shapes with no hidden faces, loose points or duplicate vertices. Smooth shading, with sharp edges only where needed.
- Shape comes first, then colour, then normal maps, and only where the light shows them.
- One material for each prop where possible, and two at most.
- UV channel 0 is for textures, with padding of at least 4 pixels at 1024. No lightmap UVs, because the game has no baked lighting.

## Textures and materials

- Sizes are powers of two. Author in `SourceArt/`, and import `.png` or `.tga`.
- Pack roughness, metallic and occlusion masks into one texture, with sRGB off. Skip masks that a constant can replace.
- Compression: Default for colour, Normal map for normals, Masks for packed data, UI for interface art. Keep mipmaps on, except for UI.
- Use instances of a few master materials. Opaque first; masked and translucent need a reason.

## LODs and collision

- Every repeated or distant mesh needs LODs. Let Unreal reduce the mesh first: about 100%, 50% and 20% of the triangles, and check the outline of each. Model LODs by hand only where that looks wrong.
- Nanite stays off.
- Collision uses simple boxes, capsules or spheres, or convex shapes named `UCX_<mesh name>_01`. Never use the full mesh. Turn collision off for scenery that nothing touches.

## Rigs and animation

- Share a skeleton between similar characters. Keep to the bone and influence limits in the budgets.
- The root bone is at the origin. Name bones clearly, and use `_l` and `_r` for sides.
- Animate at 30 frames per second. Loops start and end on the same pose.
- Moving parts without deformation, such as a spinning drill bit, should be separate meshes or material motion, not a skeleton.
- Unreal compresses animation with ACL by default.

## Export and import

FBX is the standard format. It covers meshes, skeletons and animation, and Unreal's import is well tested. glTF is acceptable for a static mesh if FBX causes a problem.

| Blender FBX export | Value |
|---|---|
| Objects | Selected objects only |
| Scale | 1.0, with Apply Unit on |
| Forward and up | -Z forward, Y up |
| Smoothing | Face |
| Triangulate | On |
| Leaf bones | Off |
| Animation | Only for animation files, one action in each file |

| Unreal import | Value |
|---|---|
| Uniform scale | 1.0 |
| Create materials and textures | Off; assign existing instances |
| Normals | Import normals, compute tangents |
| Generate missing collision | Off when the file has `UCX_` shapes |
| Build Nanite, lightmap UVs | Off |

Exported FBX files go to `Saved/Export/` and are not committed, because the `.blend` can recreate them. Commit the `.blend` and the `.uasset` together. Git LFS types and locking are in [GIT_WORKFLOW.md](GIT_WORKFLOW.md#git-lfs).

## Naming

`Prefix_Name_Detail`, for example `SM_Road_Straight` or `T_Drill_BaseColor`. Use English words and no version numbers.

| Prefix | Asset | Prefix | Asset |
|---|---|---|---|
| `SM_` | Static mesh | `BP_` | Blueprint |
| `SK_` | Skeletal mesh | `WBP_` | Widget Blueprint |
| `SKEL_` | Skeleton | `ABP_` | Animation Blueprint |
| `PHYS_` | Physics asset | `DA_`, `DT_` | Data asset, data table |
| `A_`, `AM_` | Animation, montage | `NS_` | Niagara system |
| `M_`, `MI_`, `MF_` | Material, instance, function | `SW_`, `SC_`, `MS_` | Sound wave, cue, MetaSound |
| `T_` | Texture | `IA_`, `IMC_` | Input action, mapping context |
| `L_` | Level | `S_`, `E_` | Struct, enum |

Texture endings: `_BaseColor`, `_Normal`, `_Masks`, `_Emissive`. The commit check warns about a missing prefix. If you add a prefix, add it to `Scripts/check_project.py` too.

## Before an asset is finished

- It has a purpose in the game, and it fits its budget.
- Size, direction and pivot are right in Unreal.
- LODs, collision, material slots and texture settings are set.
- It imports without warnings and passes Data Validation.
- It looks right at gameplay distance in portrait, on Low and High.
- Outside material has passed the licence check and is recorded.
