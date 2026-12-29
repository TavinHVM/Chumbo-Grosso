"""Traz modelo pronto CC0 do Poly Haven (gltf) pro jogo: escolhe as pecas, acerta a posicao, encolhe e guarda as texturas separadas.
pega(arquivo.gltf) -> {no: [(V, N, UV, F, material)]}; grava(destino.glb, {nome: (V, N, UV, F)})"""
import json, os, struct
import numpy as np
from PIL import Image

def _acesso(g, bins, i):
    a = g["accessors"][i]; v = g["bufferViews"][a["bufferView"]]; t = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}[a["componentType"]]; k = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
    o = v.get("byteOffset", 0) + a.get("byteOffset", 0); s = v.get("byteStride", 0); b = bins[v["buffer"]]
    if s and s != k * np.dtype(t).itemsize: return np.stack([np.frombuffer(b, t, k, o + j * s) for j in range(a["count"])])
    return np.frombuffer(b, t, a["count"] * k, o).reshape(-1, k).copy()
def _giro(q):
    x, y, z, w = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
def pega(arq):
    g = json.load(open(arq)); d = os.path.dirname(arq); bins = [open(os.path.join(d, b["uri"]), "rb").read() for b in g["buffers"]]; sai = {}
    def anda(i, M, T):
        n = g["nodes"][i]; R = _giro(n.get("rotation", (0, 0, 0, 1))) * np.array(n.get("scale", (1, 1, 1))); t = np.array(n.get("translation", (0, 0, 0.))); T2 = M @ t + T; M2 = M @ R
        if "mesh" in n:
            for p in g["meshes"][n["mesh"]]["primitives"]:
                at = p["attributes"]; V = _acesso(g, bins, at["POSITION"]).astype(float); N = _acesso(g, bins, at["NORMAL"]).astype(float); uv = _acesso(g, bins, at["TEXCOORD_0"]).astype(float); F = _acesso(g, bins, p["indices"]).reshape(-1, 3).astype(int)
                N2 = N @ np.linalg.inv(M2); N2 /= np.maximum(np.linalg.norm(N2, axis=1, keepdims=True), 1e-9); sai.setdefault(n["name"], []).append((V @ M2.T + T2, N2, uv, F, g["materials"][p["material"]]["name"] if "material" in p else ""))
        for f in n.get("children", []): anda(f, M2, T2)
    for i in g["scenes"][g.get("scene", 0)]["nodes"]: anda(i, np.eye(3), np.zeros(3))
    return sai
def junta(*Ms):
    V, N, U, F, n = [], [], [], [], 0
    for m in Ms: V.append(m[0]); N.append(m[1]); U.append(m[2]); F.append(m[3] + n); n += len(m[0])
    return np.concatenate(V), np.concatenate(N), np.concatenate(U), np.concatenate(F)
def leva(M, desl=(0, 0, 0), esc=1., R=np.eye(3)): return ((M[0] @ R.T) * esc + np.array(desl), M[1] @ R.T, M[2], M[3])
def grava(arq, pecas):
    """pecas: nome -> malha ou lista de malhas (uma superficie cada)"""
    bv, ac, nos, ms, buf = [], [], [], [], bytearray()
    def poe(a, alvo):
        while len(buf) % 4: buf.append(0)
        bv.append(dict(buffer=0, byteOffset=len(buf), byteLength=a.nbytes, target=alvo)); buf.extend(a.tobytes()); return len(bv) - 1
    for nome, L in pecas.items():
        prims = []
        for V, N, U, F in (L if isinstance(L, list) else [L]):
            V = V.astype(np.float32); at = {}
            ac.append(dict(bufferView=poe(V, 34962), componentType=5126, count=len(V), type="VEC3", min=V.min(0).tolist(), max=V.max(0).tolist())); at["POSITION"] = len(ac) - 1
            ac.append(dict(bufferView=poe(N.astype(np.float32), 34962), componentType=5126, count=len(V), type="VEC3")); at["NORMAL"] = len(ac) - 1
            ac.append(dict(bufferView=poe(U.astype(np.float32), 34962), componentType=5126, count=len(V), type="VEC2")); at["TEXCOORD_0"] = len(ac) - 1
            ac.append(dict(bufferView=poe(F.astype(np.uint32).ravel(), 34963), componentType=5125, count=F.size, type="SCALAR")); prims.append(dict(attributes=at, indices=len(ac) - 1, material=0))
        ms.append(dict(name=nome, primitives=prims)); nos.append(dict(name=nome, mesh=len(ms) - 1))
    while len(buf) % 4: buf.append(0)
    j = json.dumps(dict(asset=dict(version="2.0", generator="chumbo grosso"), scene=0, scenes=[dict(nodes=list(range(len(nos))))], nodes=nos, meshes=ms, materials=[dict(name="m")], accessors=ac, bufferViews=bv, buffers=[dict(byteLength=len(buf))])).encode()
    j += b" " * (-len(j) % 4); open(arq, "wb").write(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(j) + 8 + len(buf)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(buf), b"BIN\0") + buf)
def textura(de, para, px=None, q=92, mexe=None):
    im = Image.open(de).convert("RGB")
    if px and im.width > px: im = im.resize((px, px * im.height // im.width), Image.LANCZOS)
    if mexe: im = mexe(im)
    im.save(para, quality=q, subsampling=0)
