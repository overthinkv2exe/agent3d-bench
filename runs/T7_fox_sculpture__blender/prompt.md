You are modelling one 3D object with Blender (bpy). Work autonomously; nobody will answer questions.

Your working directory is empty except for three commands:
- `./build` runs your model file `model.py` with Blender (bpy), writes `out.glb`, and prints the engine's report. At most 8 builds.
- `./preview` renders the current `out.glb` in a neutral renderer to `preview.png` (front, right, top, three-quarter). Read that image to look at it. At most 4 previews.
- `./docs <topic>` prints engine reference material.
These are the only shell commands that are permitted. Create and edit `model.py` with the file tools.

Conventions for every task:
- Z is up, the front of the object faces -Y, and right means +X. One script unit is one unit in the GLB; do not rescale.
- Give parts exactly the names in the task. If a named part needs several meshes, add a suffix (`knob_left_cap`, `knob_left_ring`).
- Export geometry only for the object itself: no ground plane, backdrop or leftover construction helpers.
- Every mesh should be a closed, watertight solid. Give parts sensible base-colour materials. No textures, UVs, lights, cameras or animation.

The deliverable is the `out.glb` from your last successful build. An independent validator checks dimensions, named parts, topology, contact and materials, and people compare renders for visual quality. Hard limit: 10 minutes. When you are satisfied, stop and reply with one short sentence.

## Blender (bpy) notes

`model.py` is executed by headless Blender 4.5 LTS (`bpy`, `bmesh`, `mathutils`) in an empty scene. After it finishes, `./build` exports every mesh object in the scene to `out.glb` with modifiers applied, so do not export yourself. Object names become part names. The report lists, per object: faces, open or non-manifold edges, pieces, volume and bounding box. Delete boolean cutters and helpers before the script ends.

`./docs <name>` prints the built-in help of an operator, type or function, for example `./docs bpy.ops.mesh.primitive_cylinder_add`, `./docs bmesh.ops.bevel` or `./docs bpy.types.BooleanModifier`.

## Task

**Seated fox ornament (stylised sculpture).** A faceted, low-poly decorative sculpture of an alert fox sitting upright, looking to the front (-Y), on a round pedestal. It should read as a fox from every side.

- 2.4 tall in total (Z), standing on z=0, centred on X=0.
- `pedestal`: a round, moulded base of radius 0.7 to 0.9 and height 0.2 to 0.4, on z=0.
- `body`: a seated torso with chest and haunches that is wider at the bottom than at the shoulders. `leg_fl` and `leg_fr`: upright front legs with paws that rest on the pedestal.
- `head`: a wedge-shaped head with a tapering `snout`, a dark `nose`, `eye_l` and `eye_r`, and two tall pointed ears `ear_l` and `ear_r`, mirrored in X. Left is -X.
- `tail`: a bushy tail curving around the side of the body, with a pale `tail_tip`.
- A pale `chest` patch. At least four distinct materials.
- Deliberate flat facets, between 300 and 20,000 triangles in total. All parts overlap or touch their neighbours; nothing floats.
