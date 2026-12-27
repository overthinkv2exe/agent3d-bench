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

**Portable retro radio (detailed appliance).** Original design in the style of a 1960s portable receiver, without any brand name, logo or lettering.

- `body`: a case 3.0 wide (X), 0.9 deep (Y) and 1.8 high (Z), centred on X=0 and Y=0, with clearly rounded edges. It stands on four `foot_1` to `foot_4`, so that the feet touch z=0 and the case starts at z=0.1.
- `grille`: speaker grille on the left part of the front face, about 1.3 by 1.2, with at least 12 separate slats, or a panel with at least 40 holes.
- `dial`: tuning window on the upper right of the front, with a bezel, at least 9 tick marks and a red pointer (`dial_pointer`).
- `knob_left` and `knob_right`: two round control knobs on the front below the dial, axis along Y, protruding at least 0.12, each with at least 12 grip ribs or grooves.
- `handle`: a carrying handle over the top that spans at least 2.0 in X, with a gap for fingers.
- `antenna`: a telescopic antenna of at least three segments of decreasing radius, starting at the rear right of the top and rising to between z=3.0 and z=4.0.
- At least five distinct materials. All parts touch or are embedded in their neighbours; nothing floats.
