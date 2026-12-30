"""478 pontos do rosto numa imagem (MediaPipe FaceLandmarker, Apache 2.0), rodando na maquina. So a ferramenta usa, nada disto vai no jogo."""
import os, numpy as np, cv2
REDE = os.environ.get("REDE_ROSTO", "/home/claude/src/vrm/web/vendor/mediapipe-tasks-vision-1.1.1/face_landmarker.task")
_d = None
def _det():
    global _d
    if _d is None:
        from mediapipe.tasks import python as p; from mediapipe.tasks.python import vision as v
        _d = v.FaceLandmarker.create_from_options(v.FaceLandmarkerOptions(base_options=p.BaseOptions(model_asset_path=REDE), output_face_blendshapes=True, min_face_detection_confidence=.2, min_face_presence_confidence=.2, num_faces=1))
    return _d
def marcos(im):
    """im RGB uint8 ou 0..1. Devolve (478,3) em pixel e o dicionario de expressoes, ou None"""
    import mediapipe as mp
    if im.dtype != np.uint8: im = (np.clip(im, 0, 1) * 255).astype(np.uint8)
    r = _det().detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(im)))
    if not r.face_landmarks: return None
    h, w = im.shape[:2]; return np.array([[q.x * w, q.y * h, q.z * w] for q in r.face_landmarks[0]]), {c.category_name: c.score for c in r.face_blendshapes[0]}
OVAL = [10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377, 152, 148, 176, 149, 150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109]
OLHO = {"d": [33, 246, 161, 160, 159, 158, 157, 173, 133, 155, 154, 153, 145, 144, 163, 7], "e": [263, 466, 388, 387, 386, 385, 384, 398, 362, 382, 381, 380, 374, 373, 390, 249]}      # d = direito da pessoa (esquerda da foto)
BOCA_F = [61, 185, 40, 39, 37, 0, 267, 269, 270, 409, 291, 375, 321, 405, 314, 17, 84, 181, 91, 146]
BOCA_D = [78, 191, 80, 81, 82, 13, 312, 311, 310, 415, 308, 324, 318, 402, 317, 14, 87, 178, 88, 95]
SOBR = {"d": [70, 63, 105, 66, 107, 55, 65, 52, 53, 46], "e": [300, 293, 334, 296, 336, 285, 295, 282, 283, 276]}
NARIZ = [168, 6, 197, 195, 5, 4, 1, 19, 94, 2, 98, 97, 326, 327, 64, 294, 48, 278, 115, 344, 220, 440]
