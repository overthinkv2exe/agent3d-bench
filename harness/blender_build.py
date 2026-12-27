"""Runs the agent's model.py in an empty scene, prints a per-object report, exports out.glb."""
import bpy, bmesh, sys, time, runpy, traceback
src, out = sys.argv[sys.argv.index("--") + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
t0 = time.perf_counter()
try:
    runpy.run_path(src, run_name="__main__")
except BaseException:
    tb = traceback.format_exc().splitlines()
    keep = [l for l in tb if "runpy" not in l and "blender_build" not in l]
    print("@@ERROR"); print("\n".join("@@" + l for l in keep[-12:])); sys.stdout.flush()
    import os; os._exit(3)
t1 = time.perf_counter()
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
objs = [o for o in bpy.context.scene.objects if o.type in {"MESH", "CURVE", "SURFACE", "FONT", "META"}]
print(f"@@OK objects={len(objs)}")
for o in objs:
    ev = o.evaluated_get(dg); me = ev.to_mesh(); bm = bmesh.new(); bm.from_mesh(me); bm.transform(o.matrix_world)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bad = sum(1 for e in bm.edges if len(e.link_faces) != 2)
    seen, pieces = set(), 0  # vertex objects
    for v in bm.verts:
        if v in seen: continue
        pieces += 1; st = [v]
        while st:
            w = st.pop()
            if w in seen: continue
            seen.add(w); st += [e.other_vert(w) for e in w.link_edges if e.other_vert(w) not in seen]

    if len(bm.verts):
        lo = [min(v.co[i] for v in bm.verts) for i in range(3)]; hi = [max(v.co[i] for v in bm.verts) for i in range(3)]
        f = lambda a: "[" + ",".join(f"{x:.3f}" for x in a) + "]"
        print(f"@@- {o.name}: F={len(bm.faces)} open_or_nonmanifold_edges={bad} pieces={pieces} vol={bm.calc_volume():.4f} bbox={f(lo)}..{f(hi)}")
    else:
        print(f"@@- {o.name}: EMPTY MESH")
    bm.free(); ev.to_mesh_clear()
t2 = time.perf_counter()
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_apply=True)
t3 = time.perf_counter()
print(f"@@TIMING script_ms={1000*(t1-t0):.1f} report_ms={1000*(t2-t1):.1f} export_ms={1000*(t3-t2):.1f}")
