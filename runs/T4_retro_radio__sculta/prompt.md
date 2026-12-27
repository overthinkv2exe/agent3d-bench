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

**Portable retro radio (detailed appliance).** Original design in the style of a 1960s portable receiver, without any brand name, logo or lettering.

- `body`: a case 3.0 wide (X), 0.9 deep (Y) and 1.8 high (Z), centred on X=0 and Y=0, with clearly rounded edges. It stands on four `foot_1` to `foot_4`, so that the feet touch z=0 and the case starts at z=0.1.
- `grille`: speaker grille on the left part of the front face, about 1.3 by 1.2, with at least 12 separate slats, or a panel with at least 40 holes.
- `dial`: tuning window on the upper right of the front, with a bezel, at least 9 tick marks and a red pointer (`dial_pointer`).
- `knob_left` and `knob_right`: two round control knobs on the front below the dial, axis along Y, protruding at least 0.12, each with at least 12 grip ribs or grooves.
- `handle`: a carrying handle over the top that spans at least 2.0 in X, with a gap for fingers.
- `antenna`: a telescopic antenna of at least three segments of decreasing radius, starting at the rear right of the top and rising to between z=3.0 and z=4.0.
- At least five distinct materials. All parts touch or are embedded in their neighbours; nothing floats.
