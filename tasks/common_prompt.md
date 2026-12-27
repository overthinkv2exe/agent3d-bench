You are modelling one 3D object with {ENGINE_NAME}. Work autonomously; nobody will answer questions.

Your working directory is empty except for three commands:
- `./build` runs your model file `{MODEL_FILE}` with {ENGINE_NAME}, writes `out.glb`, and prints the engine's report. At most {MAX_BUILDS} builds.
- `./preview` renders the current `out.glb` in a neutral renderer to `preview.png` (front, right, top, three-quarter). Read that image to look at it. At most {MAX_PREVIEWS} previews.
- `./docs <topic>` prints engine reference material.
These are the only shell commands that are permitted. Create and edit `{MODEL_FILE}` with the file tools.

Conventions for every task:
- Z is up, the front of the object faces -Y, and right means +X. One script unit is one unit in the GLB; do not rescale.
- Give parts exactly the names in the task. If a named part needs several meshes, add a suffix (`knob_left_cap`, `knob_left_ring`).
- Export geometry only for the object itself: no ground plane, backdrop or leftover construction helpers.
- Every mesh should be a closed, watertight solid. Give parts sensible base-colour materials. No textures, UVs, lights, cameras or animation.

The deliverable is the `out.glb` from your last successful build. An independent validator checks dimensions, named parts, topology, contact and materials, and people compare renders for visual quality. Hard limit: {MAX_MINUTES} minutes. When you are satisfied, stop and reply with one short sentence.

## {ENGINE_NAME} notes

{ENGINE_NOTES}

## Task

{TASK_SPEC}
