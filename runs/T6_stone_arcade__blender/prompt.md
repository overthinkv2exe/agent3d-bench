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

**Small stone arcade (architecture).** A free-standing three-bay arcade of round arches on four columns, structurally believable and physically connected from ground to top. The long side faces the front (-Y).

- `plinth`: a stepped base of two steps on z=0, lower step 7.2 (X) by 1.8 (Y), total height 0.4, centred on X=0 and Y=0.
- `column_1` to `column_4`: at x=-3, -1, 1 and 3, y=0, standing on the plinth. Each has a square or moulded base, a round shaft of radius about 0.2 with a slight taper, and a capital that is wider than the shaft. The top of the capital is at z=2.5.
- `arch_1` to `arch_3`: semicircular arches that spring from the capitals at z=2.5, each made of at least 9 wedge-shaped stones with readable joints and a larger keystone (`arch_1_keystone` and so on). Clear inner radius 0.75 to 0.85.
- `wall`: masonry filling the spandrels above the arches, up to z=3.8, about 0.5 to 0.7 deep.
- `cornice`: a projecting moulded cornice on the wall, top at z=4.1.
- The three bays are open: one can look straight through under each arch. Every part rests on or touches its support. At least two stone tones.
