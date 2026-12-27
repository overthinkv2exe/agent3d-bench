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

**Compact passenger car (exterior only).** A generic five-door hatchback of original design, no brand marks. The front of the car faces -Y, so its length runs along Y.

- Overall 4.0 long (Y), 1.75 wide (X, without mirrors) and 1.5 high (Z), centred on X=0 and Y=0, tyres touching z=0.
- `body`: a car-like shape with bonnet, raked windscreen, roof and tailgate, not a plain box. It has wheel arches cut out or recessed around all four wheels, and ground clearance of 0.12 to 0.30.
- `wheel_fl`, `wheel_fr`, `wheel_rl`, `wheel_rr`: radius 0.31, axle along X, wheelbase 2.5 (axles at y=-1.25 and y=1.25). Each has a dark tyre and a lighter rim with visible spokes or holes. Left is -X, right is +X.
- `windshield`, `window_rear`, and side windows `window_fl`, `window_fr`, `window_rl`, `window_rr` in a dark glass material.
- `door_fl`, `door_fr`, `door_rl`, `door_rr`: distinct door panels, separated by visible gaps or raised from the body, each with a handle (`handle_fl` and so on).
- `headlight_l`, `headlight_r`, `taillight_l`, `taillight_r`, `bumper_front`, `bumper_rear`, `mirror_l`, `mirror_r`.
- At least five distinct materials. All parts are attached; nothing floats.
