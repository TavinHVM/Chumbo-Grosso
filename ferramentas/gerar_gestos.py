"""Animacoes captadas da Microsoft Rocketbox (MIT) no esqueleto do jogo: conversa, espera, cadeira, copo, bebado...
Uso: python3.13 gerar_gestos.py <vrm-avatar-maker> <Suit.glb> <pasta do Rocketbox>   -> assets/gente/gestos_h.glb e gestos_m.glb"""
import sys, glob, os, numpy as np
args = sys.argv[:4]; sys.argv = args
import gente_real as g
from gente_real import *
QPS = 15; C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)
HOMEM = dict(fala1="m_gestic_talk_neutral_01", fala2="m_gestic_talk_neutral_02", fala3="m_gestic_talk_relaxed_01", fala_brava="m_gestic_talk_angry_01", fala_nervosa="m_gestic_talk_nervous_01", fala_animada="m_gestic_talk_excited_01", concorda="m_gestic_listen_accept_01", ouve="m_gestic_listen_neutral_01", nega="m_gestic_listen_deny_01", ombros="m_gestic_shrug_01", ri="m_gestic_laugh_loud",
    olha="m_idle_look_around_01", olha2="m_idle_look_around_02", espera1="m_idle_neutral_01", espera2="m_idle_neutral_04", coca="m_idle_scratch_head_01", estica="m_idle_stretch_arms_01", espera3="m_idle_waiting_01", boceja="m_idle_yawn_01", bebado="m_idle_drunk_01", tosse="m_idle_cough_01", bebe="m_drink_drinking", copo="m_drink_idle", nervoso="m_idle_nervous_01",
    agachado="m_crouch_idle", agachado_fala="m_crouch_gestic", sentado="m_sit_chair_idle_neutral_01", sentado_olha="m_sit_chair_idle_look_around", sentado_pensa="m_sit_chair_gestic_thoughtful", mesa="m_sit_table_idle_neutral_01", mesa2="m_sit_table_breathe_01",
    anda="m_walk_neutral_01", anda_bebado="m_walk_drunk", manca="m_run_injured", telefone="m_cell_phone_talk_01", jornal="m_newspaper_hand_idle", anota="m_documents_note", bate_porta="m_knock_door", trabalha="m_work_table", palmas="m_claphands_01", danca="m_dancing_neutral")
MULHER = dict(fala1="f_gestic_talk_neutral_01", fala2="f_gestic_talk_relaxed_01", espera1="f_idle_neutral_01", olha="f_idle_look_around_01", ouve="f_gestic_listen_neutral_01", sentado="f_sit_chair_idle_neutral_01", danca="f_dancing_neutral", anda="f_walk_neutral_01", corre="f_run_neutral")
def mapa():
    M = {"Pelvis": "Hips", "Spine": "Abdomen", "Spine1": "Torso", "Spine2": "Chest", "Neck": "Neck", "Head": "Head"}
    for l in "LR":
        M |= {f"{l} Clavicle": f"Shoulder.{l}", f"{l} UpperArm": f"UpperArm.{l}", f"{l} Forearm": f"LowerArm.{l}", f"{l} Hand": f"Wrist.{l}", f"{l} Thigh": f"UpperLeg.{l}", f"{l} Calf": f"LowerLeg.{l}", f"{l} Foot": f"Foot.{l}"}
        for f, d in (("0", "Thumb"), ("1", "Index"), ("2", "Middle"), ("3", "Ring"), ("4", "Pinky")):
            for k in range(3): M[f"{l} Finger{f}{'' if k == 0 else k}"] = f"{d}{k + (1 if d == 'Thumb' else 2)}.{l}"
    return M
MP = mapa()
def descanso(dir_):
    ms, nova, cod, J = g.abre(dir_); arm = next(o for o in bpy.data.objects if o.type == "ARMATURE"); mw = np.array(arm.matrix_world); R = {}
    for b in arm.data.bones:
        n = b.name.replace("Bip01 ", "")
        if n in MP: m = mw @ np.array(b.matrix_local); q = m[:3, :3]; R[n] = C @ (q / np.linalg.norm(q, axis=0)) @ C.T
    return ms, nova, J, R
def filme(arq):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.wm.fbx_import(filepath=arq); arm = next(o for o in bpy.data.objects if o.type == "ARMATURE"); sc = bpy.context.scene; ac = arm.animation_data.action; a, b = ac.frame_range; fps = sc.render.fps / sc.render.fps_base; dur = (b - a) / fps; n = max(2, int(round(dur * QPS)) + 1); q = np.linspace(0, dur, n); rot, pel = [], []
    for t in q:
        f = a + t * fps; sc.frame_set(int(f), subframe=float(f - int(f))); bpy.context.view_layer.update(); mw = np.array(arm.matrix_world); F = {}
        for pb in arm.pose.bones:
            k = pb.name.replace("Bip01 ", "")
            if k in MP: m = mw @ np.array(pb.matrix); r = m[:3, :3]; F[k] = C @ (r / np.linalg.norm(r, axis=0)) @ C.T
            if k == "Pelvis": pel.append(C @ m[:3, 3])
        rot.append(F)
    return q, rot, np.array(pel)
def leva(o, r, J, R0, q, rot, pel, anda):
    F = len(q); n = len(JN); G = np.zeros((F, n, 3, 3)); L = np.zeros((F, n, 4)); body = np.zeros((F, 3)); pes = np.zeros((F, 2, 3)); inv = {v: k for k, v in MP.items()}; ib, ir = IDX["Body"], IDX["Root"]; p0 = J["Pelvis"]; loc = np.zeros_like(o)
    for i in ORD: p = PAI[i]; loc[i] = o[i] if p < 0 else r[p].T @ (o[i] - o[p])
    base = pel.copy(); base[:, [0, 2]] -= pel[0, [0, 2]] if not anda else pel[:, [0, 2]]; dp = np.stack([base[:, 0], pel[:, 1] - p0[1], base[:, 2]], 1)
    for f in range(F):
        P = np.zeros((n, 3))
        for i in ORD:
            nm = NOMES[i]; p = PAI[i]; k = inv.get(nm)
            if k and k in rot[f]: G[f, i] = rot[f][k] @ R0[k].T @ r[i]
            elif nm == "Body": G[f, i] = (rot[f]["Pelvis"] @ R0["Pelvis"].T) @ r[i]
            elif p >= 0: G[f, i] = G[f, p] @ r[p].T @ r[i]
            else: G[f, i] = r[i]
            m = G[f, i] if p < 0 else G[f, p].T @ G[f, i]; L[f, i] = matq(m)
            if p < 0: P[i] = loc[i]
            elif i == ib: P[i] = o[ib] + dp[f]; body[f] = G[f, p].T @ (P[i] - P[p])
            else: P[i] = P[p] + G[f, p] @ loc[i]
        for k, l in enumerate("LR"):
            c, e = IDX[f"LowerLeg.{l}"], IDX[f"Foot.{l}"]; fim = P[c] + G[f, c] @ (r[c].T @ (o[e] - o[c])); pes[f, k] = G[f, ir].T @ (fim - P[ir])
    # quaternio nao pode trocar de sinal no meio
    for f in range(1, F): s = (L[f] * L[f - 1]).sum(1) < 0; L[f, s] *= -1
    return L, body, pes
def acha(n): return next(p for p in glob.glob(g.RB + "../**/" + n + ".max.fbx", recursive=True))
if __name__ == "__main__":
    for saida, base, lista in (("gestos_h", "Adults/Male_Adult_12", HOMEM), ("gestos_m", "Adults/Female_Adult_08", MULHER)):
        ms, nova, J, R0 = descanso(base); o, r = juntas_reais(nova); an = []
        for nome, arq in lista.items():
            q, rot, pel = filme(acha(arq)); an.append((nome, q, *leva(o, r, J, R0, q, rot, pel, nome in ("anda", "anda_bebado", "manca", "corre")))); print(saida, nome, round(q[-1], 1), "s", flush=True)
        loc = np.zeros_like(o)
        for i in ORD: p = PAI[i]; loc[i] = o[i] if p < 0 else r[p].T @ (o[i] - o[p])
        g.animar = lambda *_: (loc, an); m = ms["Cabeca"]; m = Malha(m.pos[m.tri[0]], np.array([[0, 1, 2]]), m.uv[:1], m.peso[m.tri[0]], 0); m.nor = np.tile([0, 0, 1.], (3, 1)); g.exporta(saida, {"Nada": m}, o, r); print(saida, os.path.getsize(f"{SAIDA}/{saida}.glb") // 1024, "KB")
