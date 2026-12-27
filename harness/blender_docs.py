import bpy, bmesh, mathutils, sys, pydoc
name = sys.argv[sys.argv.index("--") + 1]
try:
    obj = eval(name, {"bpy": bpy, "bmesh": bmesh, "mathutils": mathutils})
    text = pydoc.plain(pydoc.render_doc(obj)) if not hasattr(obj, "bl_rna") else (obj.bl_rna.description + "\n" + "\n".join(
        f"  {p.identifier}: {p.type} {('{'+', '.join(i.identifier for i in p.enum_items)+'}') if p.type=='ENUM' else ''} {p.description}" for p in obj.bl_rna.properties))
    if name.startswith("bpy.ops."):
        text = obj.__doc__ or text
except Exception as e:
    text = f"no help for {name}: {e}"
for l in text[:6000].splitlines(): print("@@" + l)
