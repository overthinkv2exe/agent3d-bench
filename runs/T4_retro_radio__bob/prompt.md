You are modelling one 3D object with Bob. Work autonomously; nobody will answer questions.

Your working directory is empty except for three commands:
- `./build` runs your model file `model.pipe` with Bob, writes `out.glb`, and prints the engine's report. At most 8 builds.
- `./preview` renders the current `out.glb` in a neutral renderer to `preview.png` (front, right, top, three-quarter). Read that image to look at it. At most 4 previews.
- `./docs <topic>` prints engine reference material.
These are the only shell commands that are permitted. Create and edit `model.pipe` with the file tools.

Conventions for every task:
- Z is up, the front of the object faces -Y, and right means +X. One script unit is one unit in the GLB; do not rescale.
- Give parts exactly the names in the task. If a named part needs several meshes, add a suffix (`knob_left_cap`, `knob_left_ring`).
- Export geometry only for the object itself: no ground plane, backdrop or leftover construction helpers.
- Every mesh should be a closed, watertight solid. Give parts sensible base-colour materials. No textures, UVs, lights, cameras or animation.

The deliverable is the `out.glb` from your last successful build. An independent validator checks dimensions, named parts, topology, contact and materials, and people compare renders for visual quality. Hard limit: 10 minutes. When you are satisfied, stop and reply with one short sentence.

## Bob notes

`model.pipe` is a Bob-Pipe script run with `bob eval --scene`. Every top-level name that does not start with `_` is exported as a part under that name, so prefix helpers with `_`. The report lists each part and any warnings.

`./docs <topic>` prints `bob spec <topic>`: materials, scene, anim, rig, sculta, cli. The core language, from `bob spec`:

```
Bob-Pipe (Sculta-Pipe compatible): Z up, metres, degrees, # comments. More: bob spec materials|scene|anim|rig|sculta|cli|all
name = shape(...) | op(...) | ...  (a line starting with | continues; _name: not exported)
 x = 0.5; def f(a, b=a*2) = expr; [e for i in range(n) if c]; a if c else b; points (x,y,z)
 + - * / // % ** sqrt sin cos tan (these take radians: sin(radians(90)) is 1) asin acos atan atan2 exp log pow int float abs floor ceil round min max len sum range linspace zip str pi radians degrees
 rand(i,seed=0) clamp(x,lo,hi) spline(pts,n=8)
Args by position or name. Shapes are centred on the origin; all take at=(x,y,z)|[points] (a copy at each), z0= (bottom at z0, then at= adds), rot=(rx,ry,rz)
 box(sx,sy=sx,sz=sy) cyl(r,h,axis=z) cone(r0,r1,h) sphere(r) icosphere(r,subdiv) torus(R,r) (in XY) pipe(ro,ri,h): round ones take segs=32
 polygon(n,r,h) plane(sx,sy) extrude2d([(x,y),...],h|z0,z1,holes=) (z 0..h) revolve([(r,z),...],segs=32) (about z; last=first: a ring)
 tube([(x,y,z),...],r=0.08|[r,...]) arc_tube(center,rx,rz=rx,start=-90,end=90,r=0.08) sweep(profile2d,path3d)
Ops: add(b,at=) cut(b,at=) intersect(b) (or a+b a-b a*b) mirror(x|y|z) (keeps the original too) array(n,(dx,dy,dz)) radial(n,r=,axis=)
 move(x,y,z) rot(rx,ry,rz,origin=) scale(s|sx,sy,sz) align(x|y|z,min|center|max,val) on(base) align_z0(z)
 bevel(vertical|horizontal|top_rim|bottom_rim|outer_rim|rim|convex|all,w,segs=1) (segs=1 chamfers) fillet(same,segs=4)
 shell(t,open_top=true) offset(t) subsurf(levels) smooth(angle=35) flat() units("mm") del("name")
 2D: extrude2d(rect2d(60,40) | fillet2d(6) | cut2d(circle2d(5)), 0,5); more (circle2d slot2d regpoly2d offset2d union2d ...): sculta
 More: solidify gear thread text3d loft sheet bezier nurbs deform inst group pivot join inset bisect remesh decimate unwrap smooth_add smooth_cut (sculta); terrain (scene); volume bbox section clearance print assert (cli)
Look: mat("preset"|color=(r,g,b),metallic=,roughness=), presets:
 steel brushed_steel chrome aluminum gold brass copper glass water plastic rubber ceramic wood walnut marble concrete fabric neon leather skin brick clay leaf; colours in names count: red_plastic
 light("area"|"point"|"spot"|"sun",at=,look=|dir=,power=W,size=) camera(at,look,fov=40) render(size=(w,h),spp=32)
 Defaults: studio lights, a camera framing the parts, ground. Add photo() for a photograph. Of parts with a face in one plane the later one shows, and any part over the ground.
Check: bob eval f.pipe: per part F faces, WT watertight, pieces if not 1, g genus if not 0, vol, bbox; warnings. bob-live f.pipe: live view
 Look: -q (no report) --preview --render f.png. Final: -q --render f.png --out f.glb|.stl|.obj|.3mf (only the last part; --scene: all)
Pitfalls: cyl(1,2) spans z -1..1. A cutter must pass right through or it leaves a skin.
 Solids touching only along an edge are not watertight: overlap them. Cut a hollow body's cavity after adding a handle.
Example:
 _leg = cyl(0.03, 0.72, z0=0)
 table = box(1.2, 0.8, 0.04, z0=0.7) | bevel(vertical, 0.05, segs=6)
  | add(_leg, at=[(x,y,0) for x in (-0.5,0.5) for y in (-0.3,0.3)]) | mat("walnut")
 light("area", at=(-2,-3,4), look=(0,0,0), power=600, size=1)
 camera((2,-2.5,1.8), (0,0,0.4), fov=35)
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
