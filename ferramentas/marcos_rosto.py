"""468 pontos do rosto numa imagem, com a rede do MediaPipe (Apache 2.0) rodando direto. So a ferramenta usa; nada disto vai no jogo."""
import numpy as np, cv2, os
from ai_edge_litert.interpreter import Interpreter
REDE = os.environ.get("REDE_ROSTO", "/tmp/mp/x/mediapipe/modules/face_landmark/face_landmark.tflite")
_i = None
def _rede():
    global _i
    if _i is None: _i = Interpreter(REDE); _i.allocate_tensors()
    return _i
def marcos(im, olho_a, olho_b, voltas=4):
    """im RGB uint8; olho_a = olho da esquerda da imagem, olho_b = da direita (mais ou menos). Devolve (468,3) em pixel e a nota"""
    r = _rede(); ent, sai = r.get_input_details()[0], r.get_output_details(); a, b = np.array(olho_a, float), np.array(olho_b, float); P = None
    for v in range(voltas):
        if P is None: d = np.linalg.norm(b - a); ang = np.arctan2(*(b - a)[::-1]); c = (a + b) / 2 + np.array([-np.sin(ang), np.cos(ang)]) * d * .55; lado = d * 3.3
        else:
            a, b = P[33, :2], P[263, :2]; ang = np.arctan2(*(b - a)[::-1]); R = np.array([[np.cos(ang), np.sin(ang)], [-np.sin(ang), np.cos(ang)]]); q = P[:, :2] @ R.T; m0, m1 = q.min(0), q.max(0); c = R.T @ ((m0 + m1) / 2); lado = (m1 - m0).max() * 1.5
        s = 192 / lado; C, S = np.cos(ang) * s, np.sin(ang) * s; M = np.array([[C, S, 96 - C * c[0] - S * c[1]], [-S, C, 96 + S * c[0] - C * c[1]]]); q = cv2.warpAffine(im, M, (192, 192), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        r.set_tensor(ent["index"], (q[None].astype(np.float32) / 255)); r.invoke(); o = [r.get_tensor(x["index"]) for x in sai]; L = next(x for x in o if x.size == 1404).reshape(468, 3); nota = float(next(x for x in o if x.size == 1).ravel()[0]); I = cv2.invertAffineTransform(M); P = np.column_stack([L[:, :2] @ I[:, :2].T + I[:, 2], L[:, 2] / s])
    return P, nota
