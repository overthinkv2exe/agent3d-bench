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

**Clevis hinge joint (four-part assembly with fits).** Parts `base`, `arm`, `pin`, `clip`, each a single watertight solid. The pivot axis is parallel to Y through (x=0, z=1.5).

- `base`: a plate X[-2, 2], Y[-1, 1], Z[0, 0.3] with four vertical through-holes of radius 0.15 at (±1.7, ±0.7). Two upright lugs are fused to it, occupying Y[0.35, 0.65] and Y[-0.65, -0.35]. Each lug is X[-0.5, 0.5] from the plate up to z=1.5 and is capped by a half-disc of radius 0.5 around the pivot axis (top at z=2.0). A pivot hole of radius 0.26 runs through both lugs.
- `arm`: Y[-0.3, 0.3]. An eye (disc of radius 0.45 around the pivot axis) fused to a bar X[0, 3], Z[1.3, 1.7] with a square end. A pivot hole of radius 0.26, and a second hole of radius 0.15 along Y at (x=2.7, z=1.5).
- `pin`: a shaft of radius 0.25 along the pivot axis, Y[-0.8, 0.9], with a coaxial head of radius 0.4, Y[-0.95, -0.8], fused to it.
- `clip`: a ring around the pin, outer radius 0.38, inner radius 0.26, Y[0.70, 0.80].
- Sharp edges, no fillets. Parts must not intersect each other: the pin has 0.01 radial clearance in every hole, so give round parts at least 48 segments. Use at least three different materials.
