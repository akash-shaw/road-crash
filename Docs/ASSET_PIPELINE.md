# Asset pipeline

Standards for taking assets from Blender to Unreal. The static mesh settings are proven by every mesh in the game. No skeletal mesh has been through this yet. **Test the settings with the first animated mesh, and correct this page if needed.**

Budgets for the whole frame are in [PERFORMANCE.md](PERFORMANCE.md#budgets), folders are in [PROJECT_MAP.md](PROJECT_MAP.md#content-folders), and how things should look is in [ART_DIRECTION.md](ART_DIRECTION.md).

## Decide the cost first

Spend detail where the player looks. Before modelling, write down where the asset appears, how tall it is on a phone screen, and how many are visible.

| Seen as | Triangles at LOD 0 | Texture |
|---|---|---|
| Main character or vehicle | Up to 17,000 for the whole machine | The shared palette |
| Close, important object | 1,500 to 4,500 | The shared palette |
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
- Road segments are 30 m long, with three lanes of 2.5 m (centres at y -2.5, 0 and 2.5), and match exactly at both ends. Subdivide them along the road, because fog is computed for each vertex.
- Blender's +Y becomes -Y in Unreal, so left and right are swapped in asymmetric objects.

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

- Objects drawn as instances share one LOD for the whole group, and unused ones still cost triangles. Things on the road are therefore split into a near group with LOD 0, or LOD 1 on Low, and a far group with the last LOD. Obstacles have three LODs, stars two.
- Machines have two: LOD 1 is for Low.
- Every other repeated or distant mesh needs LODs. Let Unreal reduce the mesh first: about 100%, 50% and 20% of the triangles, and check the outline of each. Model LODs by hand only where that looks wrong.
- Nanite stays off.
- Collision uses simple boxes, capsules or spheres, or convex shapes named `UCX_<mesh name>_01`. Never use the full mesh. Turn collision off for scenery that nothing touches.

## The two kinds of material

| | Palette objects | Vertex-colour objects |
|---|---|---|
| Used for | Machines, obstacles, collectibles | Road, scenery, effects |
| Master | `M_Palette` | `M_Stylized` |
| Colour | A row of `T_Palette`: 16 paints, each with roughness, metal and glow | Painted into the vertices |
| Vertex colour `Col` | Shading only | Colour and shading |
| New look without a new model | Yes, another row | No |

- Every face of a palette object has the U coordinate of its paint. The material adds the row. One 64 × 64 texture serves all machines and skins. It is uncompressed, unfiltered and without mipmaps, because every pixel is one paint.
- `Col` is a byte colour attribute exported as sRGB; the material converts it. Soft shading is painted in: darker near the ground and in corners, lighter on top and on edges.
- Every object has one material slot. `MI_Prop` suits most vertex-colour objects.

## Rebuilding the assets

All assets are generated, so they can be changed as text. Hand edits are lost when a step runs again.

1. Meshes: `blender --background --python Scripts/blender/run_group.py -- <group>`, with `Badger`, `Jackrabbit`, `Mammoth`, `Camel`, `Rhino`, `road`, `obstacles`, `collectibles`, `fx`, `scenery` or `landmarks`. Each other environment has groups that begin with its name: `snow`, `beach`, `village`, `city`, `desert` or `mountain`, followed by `_road`, `_ground`, `_plants`, `_props`, `_landmarks` or `_obstacles`. `preview:snow` renders a whole scene from the game camera, without the editor. This writes the `.blend` in `SourceArt/` and the `.fbx` files in `Saved/Export/`, and checks size, triangles, colours and materials.
2. Sounds, icons, surface texture: `python Scripts/make_audio_and_icons.py`.
3. In the editor, run the steps of `Scripts/unreal/build_assets.py`; its header shows how. `meshes:SM_Obs,SM_Star` imports only those. For one environment: `palette`, `env_materials:Snow`, `meshes:SM_Snow`, `environment:Snow`, `campaign`. Lock the files it will change first. It never replaces `DA_RunBalance`.
4. Look at the result from the game camera with `Scripts/unreal/capture_play.py`, which plays by itself and saves the same pictures each time.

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
| Vertex colours | Replace |
| Generate missing collision | Off when the file has `UCX_` shapes, and for everything on the road, where collision is arithmetic |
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

Fonts keep the name of the font. Texture endings: `_BaseColor`, `_Normal`, `_Masks`, `_Emissive`. The commit check warns about a missing prefix. If you add a prefix, add it to `Scripts/check_project.py` too.

## Before an asset is finished

- It has a purpose in the game, and it fits its budget.
- Size, direction and pivot are right in Unreal.
- LODs, collision, material slots and texture settings are set.
- It imports without warnings and passes Data Validation.
- It looks right at gameplay distance in portrait, on Low and High.
- Outside material has passed the licence check and is recorded.
