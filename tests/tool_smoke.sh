#!/bin/bash
# Exercises build / preview / docs for one engine with a trivial model. usage: tool_smoke.sh <engine> <python>
set -u; H="$(cd "$(dirname "$0")/../harness" && pwd -W 2>/dev/null || pwd)"; D=$(mktemp -d); W=$(cd $D && (pwd -W 2>/dev/null || pwd)); mkdir $D/ws $D/art
echo "{\"ws\":\"$W/ws\",\"artifacts\":\"$W/art\",\"engine\":\"$1\",\"t0\":$(date +%s)}" > $D/ctx.json
case $1 in
 blender) printf 'import bpy\nbpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,.5)); o=bpy.context.object; o.name="case_a"; o.scale=(1,2,1)\nm=bpy.data.materials.new("r"); m.use_nodes=True; m.node_tree.nodes["Principled BSDF"].inputs[0].default_value=(.8,.1,.1,1); o.data.materials.append(m)\n' > $D/ws/model.py; T=bpy.ops.mesh.primitive_cylinder_add; BAD='import bpy\nfoo()\n'; F=model.py;;
 *) printf 'case_a = box(1,2,1,z0=0) | mat("r",color=(0.8,0.1,0.1))\n' | tee $D/ws/model.sculta > $D/ws/model.pipe; T=scene; BAD='a = foo(1)\n'; [ $1 = sculta ] && F=model.sculta || F=model.pipe;;
esac
t() { "$2" -B "$H/agent_tool.py" "$W/ctx.json" "${@:3}"; }
t x "$2" build; t x "$2" preview; t x "$2" docs $T | head -5; printf "$BAD" > $D/ws/$F; t x "$2" build; cat $D/art/tool_log.jsonl | cut -c1-230; ls $D/art/*; echo $W
