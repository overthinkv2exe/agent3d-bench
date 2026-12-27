You are modelling one 3D object with Sculta. Work autonomously; nobody will answer questions.

Your working directory is empty except for three commands:
- `./build` runs your model file `model.sculta` with Sculta, writes `out.glb`, and prints the engine's report. At most 8 builds.
- `./preview` renders the current `out.glb` in a neutral renderer to `preview.png` (front, right, top, three-quarter). Read that image to look at it. At most 4 previews.
- `./docs <topic>` prints engine reference material.
These are the only shell commands that are permitted. Create and edit `model.sculta` with the file tools.

Conventions for every task:
- Z is up, the front of the object faces -Y, and right means +X. One script unit is one unit in the GLB; do not rescale.
- Give parts exactly the names in the task. If a named part needs several meshes, add a suffix (`knob_left_cap`, `knob_left_ring`).
- Export geometry only for the object itself: no ground plane, backdrop or leftover construction helpers.
- Every mesh should be a closed, watertight solid. Give parts sensible base-colour materials. No textures, UVs, lights, cameras or animation.

The deliverable is the `out.glb` from your last successful build. An independent validator checks dimensions, named parts, topology, contact and materials, and people compare renders for visual quality. Hard limit: 10 minutes. When you are satisfied, stop and reply with one short sentence.

## Sculta notes

`model.sculta` is a Sculta-Pipe script run with `sculta eval --strict --critique --scene`. Every top-level name that does not start with `_` is exported as a part under that name, so prefix helpers with `_`. The report lists each part and any lint findings.

`./docs <topic>` prints `sculta spec --topic <topic>`: patterns, deform, curves, uv, remesh, scene, stdlib, limits. The core language, from `sculta spec`:

```
Sculta-Pipe (Z-up, watertight, default m; scalars persist; # comment, // floor-div):
name = expr | op (multi-line |; _tmp local; del("name"); def f(a=1)=expr; a if c else b; [e for i in range(n) if c], [e for i in xs], [e for (x,z) in pairs]; mesh lists union; [..]+[..]; add/cut/union([..]); len/sum; math +-*/ // % < <= > >= == != and or not sqrt sin cos tan asin acos atan atan2 abs pi; "+" joins str+num; last exports, pass --scene/scene=true for all).
Prims (at=(x,y,z)|[...], z0=Z, rot=(rx,ry,rz)):
box(sx,sy,sz) cyl(r,h,segs=32,axis=z) [6:k*60deg] cone(r0,r1,h,segs=32) sphere(r,segs=32,rings=) icosphere(r,subdiv=1) torus(R,r,segs=32,rings=) pipe(ro,ri,h)
revolve([(r,z),...],segs=32) extrude2d([(x,y),...],d0,d1,holes=,plane="xy"|"xz"|"yz") loft([(z,[(x,y),...]),...],t=0) sheet([[(x,y,z),...],...],t=0.02,closed=false) gear(z,m=,h=,bore=)
arc_tube(center=,rx=,rz=,start=-90,end=90,r=) tube([(x,y,z),...],r=) thread(r0,r1,pitch,turns) text3d("T",height=,depth=)
Ops (| or op(m,...); add/cut take at=):
add(b,at=) cut(b,at=) intersect(b) mirror(x|y|z) array(n,step) radial(n,r=,axis=z) shell(t,open_top=true) subsurf(levels=1,crease=false)
bevel(edges,w,segs=1) [vertical|top_rim|bottom_rim|outer_rim|sharp|seam|between(a,b)|all] extrude(faces,d) inset(faces,amt,depth=0) [top|bottom|sides|all]
move(x,y,z) rot(rx,ry,rz) scale(sx,sy,sz) align(x|y|z,min|center|max,val) on(base) align_z0(z)
mat(name,color=(r,g,b[,a]),metallic=0,roughness=0.5,alpha=1,emissive=(r,g,b),transmission=0,double_sided=false) color(r,g,b[,a]) smooth(angle=35) flat() group(path) inst(p,at=,rot=,group=) units("mm") [m|cm|mm|um|in|ft] clearance(a,b) section(part,z) features(part)
Limits: 4096 stmts, 200k faces/part, 512 range/at/batch, 8192 comp, 16/2048 macro, 256 array (64 overlap); inst() for copies.
Topics: patterns(multi-part hero props,visual refinement) deform(solidify,deform,map_surface,smooth_add/cut) curves(bezier,nurbs,sweep,rect2d/fillet2d/cut2d) uv(unwrap,tangents,decimate,vcolor) remesh(remesh,repair,bisect,load) scene(group,inst,assert,swing_clear) stdlib(cbore,heatset,snap,gusset,hinge,d_shaft,oring) limits
```

## Task

**Clevis hinge joint (four-part assembly with fits).** Parts `base`, `arm`, `pin`, `clip`, each a single watertight solid. The pivot axis is parallel to Y through (x=0, z=1.5).

- `base`: a plate X[-2, 2], Y[-1, 1], Z[0, 0.3] with four vertical through-holes of radius 0.15 at (±1.7, ±0.7). Two upright lugs are fused to it, occupying Y[0.35, 0.65] and Y[-0.65, -0.35]. Each lug is X[-0.5, 0.5] from the plate up to z=1.5 and is capped by a half-disc of radius 0.5 around the pivot axis (top at z=2.0). A pivot hole of radius 0.26 runs through both lugs.
- `arm`: Y[-0.3, 0.3]. An eye (disc of radius 0.45 around the pivot axis) fused to a bar X[0, 3], Z[1.3, 1.7] with a square end. A pivot hole of radius 0.26, and a second hole of radius 0.15 along Y at (x=2.7, z=1.5).
- `pin`: a shaft of radius 0.25 along the pivot axis, Y[-0.8, 0.9], with a coaxial head of radius 0.4, Y[-0.95, -0.8], fused to it.
- `clip`: a ring around the pin, outer radius 0.38, inner radius 0.26, Y[0.70, 0.80].
- Sharp edges, no fillets. Parts must not intersect each other: the pin has 0.01 radial clearance in every hole, so give round parts at least 48 segments. Use at least three different materials.
