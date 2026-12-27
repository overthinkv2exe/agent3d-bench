"""Minimal GLB reader: one welded mesh per named node, Z-up, no dependence on any tested engine."""
import json, struct, numpy as np, trimesh
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
def load(p):
    d = open(p, "rb").read()
    if d[:4] != b"glTF": raise ValueError("not a GLB")
    n = struct.unpack("<I", d[12:16])[0]; j = json.loads(d[20:20 + n]); bin_ = d[28 + n:]
    if any(x in j.get("extensionsRequired", []) for x in ("KHR_draco_mesh_compression", "EXT_meshopt_compression")): raise ValueError("compressed GLB")
    def acc(i):
        a = j["accessors"][i]; bv = j["bufferViews"][a["bufferView"]]; t = CT[a["componentType"]]; c = NC[a["type"]]
        off = bv.get("byteOffset", 0) + a.get("byteOffset", 0); st = bv.get("byteStride") or c * np.dtype(t).itemsize
        r = np.ndarray((a["count"], c), t, bin_, off, (st, np.dtype(t).itemsize)).copy()
        if a.get("normalized"): r = r / np.iinfo(t).max
        return r
    mats = [m.get("name", f"mat{i}") for i, m in enumerate(j.get("materials", []))]
    cols = [tuple(np.round(m.get("pbrMetallicRoughness", {}).get("baseColorFactor", [1, 1, 1, 1]), 3)) for m in j.get("materials", [])]
    parts = []
    def visit(i, M, names):
        nd = j["nodes"][i]
        if "matrix" in nd: L = np.array(nd["matrix"], float).reshape(4, 4).T
        else:
            L = np.eye(4)
            if "rotation" in nd: x, y, z, w = nd["rotation"]; L = trimesh.transformations.quaternion_matrix([w, x, y, z])
            L[:3, :3] = L[:3, :3] * np.array(nd.get("scale", [1, 1, 1])); L[:3, 3] = nd.get("translation", [0, 0, 0])
        M = M @ L; nm = nd.get("name", f"node{i}"); names = names + [nm]
        if "mesh" in nd:
            V, F, ms, k = [], [], set(), 0
            for pr in j["meshes"][nd["mesh"]]["primitives"]:
                if pr.get("mode", 4) != 4: continue
                v = acc(pr["attributes"]["POSITION"]).astype(float); f = acc(pr["indices"]).reshape(-1, 3).astype(int) if "indices" in pr else np.arange(len(v)).reshape(-1, 3)
                V.append(v); F.append(f + k); k += len(v)
                if "material" in pr: ms.add(pr["material"])
            if V:
                v = np.vstack(V); v = v @ M[:3, :3].T + M[:3, 3]; v = np.c_[v[:, 0], -v[:, 2], v[:, 1]]   # Y-up to Z-up
                f = np.vstack(F)
                if np.linalg.det(M[:3, :3]) < 0: f = f[:, ::-1]
                parts.append({"name": nm, "names": names, "v": v, "f": f, "materials": ms})
        for c in nd.get("children", []): visit(c, M, names)
    for r in j["scenes"][j.get("scene", 0)]["nodes"]: visit(r, np.eye(4), [])
    ext = max((np.ptp(np.vstack([p["v"] for p in parts]), axis=0)).max(), 1e-9) if parts else 1
    for p in parts:
        q = np.round(p["v"] / (ext * 2e-6)).astype(np.int64); _, idx, inv = np.unique(q, axis=0, return_index=True, return_inverse=True); inv = inv.ravel()
        f = inv[p["f"]]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0])]
        p["mesh"] = trimesh.Trimesh(p["v"][idx], f, process=False)
    return {"parts": parts, "materials": mats, "colors": cols, "textures": len(j.get("textures", [])), "tris": sum(len(p["f"]) for p in parts)}
