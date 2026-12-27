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

**Water jug (curved, organic form).** One part named `jug`, a single watertight solid with one glazed ceramic material.

- Stands on z=0 and is 3.0 tall, with its axis on Z.
- A smooth flowing outer profile: foot radius about 0.6 at z=0, widest radius about 1.0 near z=1.1, neck radius about 0.5 near z=2.3, flaring to a rim radius of about 0.65 at the top.
- Hollow and open at the top: wall about 0.08 to 0.12 thick, floor thickness between 0.08 and 0.25.
- A pouring spout: the rim is pulled out smoothly towards -X to about x=-0.9.
- One loop handle on the +X side, from the shoulder to the upper neck, round or oval in section, reaching to about x=1.3. There is a real opening between handle and body. The handle is fused to the wall and does not poke through to the inside.
- It should look smooth and thrown on a wheel, not faceted.
