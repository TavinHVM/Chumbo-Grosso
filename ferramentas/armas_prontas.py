"""Pistola, fuzil de precisao e facao: modelos CC0 do Poly Haven, encaixados na mao do jogo. Uso: python armas_prontas.py <pasta polyhaven-models-weapons>"""
import sys, os
import numpy as np
from pronto import *
DE = sys.argv[1]; AQUI = os.path.dirname(os.path.abspath(__file__)); P = AQUI + "/../assets/armas/"; os.makedirs(P + "tex", exist_ok=True)
def tex(mod, mat, nome, px=2048):
    for a, b in (("diff", ""), ("arm", "_r"), ("nor_gl", "_n")): textura(f"{DE}/{mod}/2k/textures/{mat}_{a}_2k.jpg", f"{P}tex/{nome}{b}.jpg", px)
# pistola de servico: trilho, cao e gatilho andam sozinhos. A origem fica no alto do cabo, onde a mao fecha
A = pega(DE + "/service_pistol/2k/service_pistol_2k.gltf"); p = lambda n: A["service_pistol_" + n][0]; D = np.array([-.008, -.0185, 0])
cao = leva(p("hammer_a"), D); pc = np.array([-.029, .049, 0]) + D; gat = leva(p("trigger_a"), D)
grava(P + "pistola.glb", {"corpo": leva(junta(p("pistol_a")), D), "gatilho": gat, "move": leva(p("slide_a"), D), "cao": leva(cao, -pc), "pente": leva(p("magazine_loaded"), D + (.1, 0, 0))}); tex("service_pistol", "service_pistol", "pistola")
print("cao em", pc, "ponta", (p("pistol_a")[0] + D).max(0), "corpo", (p("pistol_a")[0] + D).min(0)); V = p("pistol_a")[0] + D; print("altura do cano", V[V[:, 0] > V[:, 0].max() - .004].mean(0))
# fuzil de ferrolho com luneta de lado e pano amarrado na coronha
A = pega(DE + "/bolt_action_rifle_7_62/2k/bolt_action_rifle_7_62_2k.gltf"); q = lambda n: A["bolt_action_rifle_7_62" + n]; D = np.array([.334, .010, 0]); f0 = np.array([-.237, .051, 0]) + D
lun = q("_scope"); corpo = junta(q("")[0], q("_trigger")[0])
grava(P + "awm.glb", {"corpo": leva(corpo, D), "luneta": leva(lun[0], D), "lente": leva(lun[1], D), "pano": leva(q("_wrap")[0], D), "move": leva(junta(q("_bolt_a")[0], q("_bolt_b")[0]), D - f0), "pente": leva(q("_bullet_54mm")[0], D + (0, .05, 0))})
tex("bolt_action_rifle_7_62", "bolt_action_rifle_7_62", "awm"); tex("bolt_action_rifle_7_62", "bolt_action_rifle_7_62_accesories", "awm_luneta", 1024)
V = corpo[0] + D; print("ferrolho em", f0, "x", V.min(0), V.max(0), "cano", V[V[:, 0] > V[:, 0].max() - .004].mean(0))
# facao: lamina no +X, fio pra baixo
M = pega(DE + "/machete/2k/machete_2k.gltf")["machete"][0]; R = np.array([[0, 1, 0], [0, 0, -1], [-1, 0, 0.]]); assert np.linalg.det(R) > 0
grava(P + "machete.glb", {"corpo": leva(M, (.063, .002, 0), .85, R)}); tex("machete", "machete", "machete", 1024)
