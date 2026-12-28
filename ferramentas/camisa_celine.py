"""Poe uma camiseta escura por baixo da jaqueta da Celine: pinta na textura do corpo so a pele do tronco.
Uso: python3.13 camisa_celine.py [ver]"""
import bpy, numpy as np, cv2, sys, os
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "gente"); T = A + "/tex/corpo_celine.jpg"; G = T + ".antes.png"
im = cv2.imread(T); H, W = im.shape[:2]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=A + "/celine.glb")
M = np.zeros((H, W), np.uint8); alt = np.zeros((H, W), np.float32)
for ob in [o for o in bpy.data.objects if o.type == "MESH"]:
    me = ob.data; uv = me.uv_layers.active.data; mats = [m.name if m else "" for m in me.materials]; print(ob.name, mats, len(me.polygons)); P = np.array([ob.matrix_world @ v.co for v in me.vertices])
    for p in me.polygons:
        n = mats[p.material_index].lower() if mats else ""
        if "corpo" not in n and "body" not in n: continue
        q = P[list(p.vertices)]
        if q[:, 2].min() > .92 and q[:, 2].max() < 1.43 and abs(q[:, 0]).max() < .21:
            t = np.array([[uv[i].uv[0] * W, (1 - uv[i].uv[1]) * H] for i in p.loop_indices]); cv2.fillPoly(M, [t.round().astype(np.int32)], 255); cv2.fillPoly(alt, [t.round().astype(np.int32)], float(q[:, 2].mean()))
M = cv2.dilate(M, np.ones((5, 5))); hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); b, g, r = [im[..., k].astype(int) for k in range(3)]
pele = ((r > g + 14) & (g > b + 4) & (r > 70) & (hsv[..., 1] > 38)).astype(np.uint8) * 255; pele = cv2.morphologyEx(pele, cv2.MORPH_CLOSE, np.ones((9, 9))); pele = cv2.morphologyEx(pele, cv2.MORPH_OPEN, np.ones((5, 5)))
sel = cv2.dilate(cv2.bitwise_and(M, pele), np.ones((23, 23))); n, lab, st, _ = cv2.connectedComponentsWithStats(sel); print("manchas", sorted([(int(s[4]), int(s[0]), int(s[1])) for s in st[1:]], reverse=True)[:6])
k = cv2.GaussianBlur(sel.astype(np.float32) / 255, (0, 0), 1.6)[..., None]; L = cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32), (0, 0), 3) / 255; tr = np.random.default_rng(1).normal(1, .06, (H, W)); cam = np.array([40, 34, 34], np.float32) * ((.55 + .8 * L) * tr)[..., None]
o = im * (1 - k) + cam * k; print("pintado", int((sel > 0).sum()))
if "ver" in sys.argv: cv2.imwrite("/tmp/celine_tex.jpg", np.hstack([cv2.resize(im, (900, 900)), cv2.resize(o.clip(0, 255).astype(np.uint8), (900, 900))]))
else: cv2.imwrite(T, o.clip(0, 255).astype(np.uint8), [1, 92])
