"""Exports the analytic references of the two CAD tasks (built with manifold3d) and renders them."""
import sys; from common import REPO; import trimesh, numpy as np, validate as V, subprocess, pathlib
O = REPO / "tasks" / "references"; O.mkdir(exist_ok=True); COL = [(150, 160, 175), (200, 110, 60), (90, 95, 100), (190, 160, 70)]
for t in ("T1_flange_plate", "T2_clevis_joint"):
    sc = trimesh.Scene()
    for (k, m), c in zip(V.ref(t).items(), COL):
        q = V.tm(m); q.apply_transform(trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0])); q.visual = trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(name=k, baseColorFactor=[*c, 255])); sc.add_geometry(q, node_name=k, geom_name=k)
    g = O / f"{t}.glb"; sc.export(g); print(t, V.run(t, str(g))["pass"]); subprocess.run([sys.executable, "-B", str(REPO / "harness/render.py"), "sheet", str(g), str(O / f"{t}.png")])
