"""Movimentos da Universal Animation Library (Quaternius, CC0) no esqueleto do jogo: agachar, golpes de facao, socos, corrida, levantar.
Uso: python3.13 gerar_movimento.py <vrm-avatar-maker> <Suit.glb> <pasta do Rocketbox> <pasta com UAL1_Standard.glb e UAL2_Standard.glb>   -> assets/gente/movimento.glb"""
import sys, os, numpy as np
PASTA_UAL = sys.argv[4]; sys.argv = sys.argv[:4]
import gerar_gestos as gg
from gerar_gestos import *
gg.QPS = QPS = 30
CLIPES = {"UAL1_Standard": dict(parado="Idle_Loop", parado_arma="Pistol_Idle_Loop", mira_reto="Pistol_Aim_Neutral", agacha="Crouch_Idle_Loop", agacha_anda="Crouch_Fwd_Loop", trote="Jog_Fwd_Loop", corre="Sprint_Loop", passo="Walk_Loop", soco_cruzado="Punch_Cross", soco_reto="Punch_Jab", pula="Jump_Start", no_ar="Jump_Loop", cai="Jump_Land", espadada="Sword_Attack", guarda_faca="Sword_Idle", leva_peito="Hit_Chest", leva_cabeca="Hit_Head", morre="Death01"),
    "UAL2_Standard": dict(corte_a="Sword_Regular_A", corte_a_volta="Sword_Regular_A_Rec", corte_b="Sword_Regular_B", corte_b_volta="Sword_Regular_B_Rec", corte_c="Sword_Regular_C", gancho="Melee_Hook", gancho_volta="Melee_Hook_Rec", levanta_costas="LayToIdle", empurrao="Hit_Knockback")}
NOME = {"pelvis": "Pelvis", "spine_01": "Spine", "spine_02": "Spine1", "spine_03": "Spine2", "neck_01": "Neck", "Head": "Head"}
for l, L in (("l", "L"), ("r", "R")):
    NOME |= {f"clavicle_{l}": f"{L} Clavicle", f"upperarm_{l}": f"{L} UpperArm", f"lowerarm_{l}": f"{L} Forearm", f"hand_{l}": f"{L} Hand", f"thigh_{l}": f"{L} Thigh", f"calf_{l}": f"{L} Calf", f"foot_{l}": f"{L} Foot"}
    for f, d in (("thumb", "0"), ("index", "1"), ("middle", "2"), ("ring", "3"), ("pinky", "4")):
        for k in range(3): NOME[f"{f}_0{k + 1}_{l}"] = f"{L} Finger{d}{'' if k == 0 else k}"
FILHO = {"spine_01": "spine_02", "spine_02": "spine_03", "spine_03": "neck_01", "neck_01": "Head"}
for l in "lr": FILHO |= {f"clavicle_{l}": f"upperarm_{l}", f"upperarm_{l}": f"lowerarm_{l}", f"lowerarm_{l}": f"hand_{l}", f"hand_{l}": f"middle_01_{l}", f"thigh_{l}": f"calf_{l}", f"calf_{l}": f"foot_{l}"}
def arco(a, b):
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b); v = np.cross(a, b); c = a @ b; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)
if __name__ == "__main__":
    ms, nova, J, R0 = descanso("Adults/Male_Adult_12"); o, r = juntas_reais(nova); an = []
    for arq, lista in CLIPES.items():
        bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f"{PASTA_UAL}/{arq}.glb"); arm = next(q for q in bpy.data.objects if q.type == "ARMATURE"); sc = bpy.context.scene; mw = np.array(arm.matrix_world); dono = {b.name: b for b in arm.data.bones}
        pos = {n: C @ (mw @ np.array(b.matrix_local))[:3, 3] for n, b in dono.items()}; Rs = {}
        for n, k in NOME.items():
            m = (mw @ np.array(dono[n].matrix_local))[:3, :3]; m = C @ (m / np.linalg.norm(m, axis=0)) @ C.T; f = FILHO.get(n); corr = np.eye(3)
            if f and k != "Pelvis":
                alvo = o[IDX[MP[NOME[f]]]] - o[IDX[MP[k]]]; corr = arco(pos[f] - pos[n], alvo)
            elif "_0" in n and n[-1] in "lr" and not n.startswith("spine"):
                h = f"hand_{n[-1]}"; corr = arco(pos[FILHO[h]] - pos[h], o[IDX[MP[NOME[FILHO[h]]]]] - o[IDX[MP[NOME[h]]]])
            Rs[k] = corr @ m
        esc = o[IDX["Hips"]][1] / pos["pelvis"][1]; J2 = {"Pelvis": pos["pelvis"] * esc}
        if arm.animation_data is None: arm.animation_data_create()
        for t in list(arm.animation_data.nla_tracks): arm.animation_data.nla_tracks.remove(t)
        for nome, cl in lista.items():
            ac = next(a for a in bpy.data.actions if a.name == cl or a.name.startswith(cl + "_Armature") or a.name.split("|")[-1] == cl); arm.animation_data.action = ac
            if hasattr(arm.animation_data, "action_slot") and ac.slots: arm.animation_data.action_slot = ac.slots[0]
            a, b = ac.frame_range; fps = sc.render.fps; dur = (b - a) / fps; n = max(2, round(dur * QPS) + 1); q = np.linspace(0, dur, n); rot, pel = [], []
            for t in q:
                f = a + t * fps; sc.frame_set(int(f), subframe=float(f - int(f))); F = {}
                for bn, k in NOME.items():
                    m = mw @ np.array(arm.pose.bones[bn].matrix); x = m[:3, :3]; F[k] = C @ (x / np.linalg.norm(x, axis=0)) @ C.T
                    if bn == "pelvis": pel.append(C @ m[:3, 3] * esc)
                rot.append(F)
            an.append((nome, q, *leva(o, r, J2, Rs, q, rot, np.array(pel), nome in ("agacha_anda", "trote", "corre", "passo")))); print(nome, round(dur, 2), "s", flush=True)
    loc = np.zeros_like(o)
    for i in ORD: p = PAI[i]; loc[i] = o[i] if p < 0 else r[p].T @ (o[i] - o[p])
    g.animar = lambda *_: (loc, an); m = ms["Cabeca"]; m = Malha(m.pos[m.tri[0]], np.array([[0, 1, 2]]), m.uv[:1], m.peso[m.tri[0]], 0); m.nor = np.tile([0, 0, 1.], (3, 1)); g.exporta("movimento", {"Nada": m}, o, r); print(os.path.getsize(f"{SAIDA}/movimento.glb") // 1024, "KB")
