"""Dubla o jogo com vozes de IA, tudo rodando neste PC.

  gera_vozes.py --lote inimigos            gritos em todas as vozes de inimigo
  gera_vozes.py --lote npcs                gente com nome que nao tem rosto de amigo
  gera_vozes.py --fala 1038 2007           so estas
  gera_vozes.py --pessoa guto --amostra guto.wav --confere     olha a amostra e escreve o que foi dito nela. Nao gera nada
  gera_vozes.py --pessoa guto --amostra guto.wav               gera, se a pessoa estiver em autorizacoes.json

So refaz o que mudou (texto, voz, direcao ou efeito). Cada fala sai em varias tomadas; um reconhecedor de fala escreve o que ouviu,
a tomada com palavra errada cai fora e fica a melhor. Precisa da pasta de trabalho com os modelos (CHUMBO_VOZES, ou C:\\Projetos\\chumbo-vozes).

Gente real: a amostra e as falas (assets/vozes/r_*.ogg) ficam so neste PC. O git barra."""
import argparse, hashlib, json, os, re, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
JOGO = os.path.normpath(os.path.join(AQUI, "..", "..")); TRAB = os.environ.get("CHUMBO_VOZES", r"C:\Projetos\chumbo-vozes")
MODELO, SEMENTE = "voxcpm2-2026-11", 100
p = argparse.ArgumentParser(); p.add_argument("--lote", choices=["inimigos", "npcs", "tudo"]); p.add_argument("--fala", nargs="*", type=int); p.add_argument("--pessoa"); p.add_argument("--amostra"); p.add_argument("--confere", action="store_true")
p.add_argument("--voz", nargs="*"); p.add_argument("--desenha", nargs="*", help="so inventa a voz destes, sem falar nada do jogo"); p.add_argument("--idioma", default="pt"); p.add_argument("--tomadas", type=int, default=3); p.add_argument("--refaz", action="store_true"); p.add_argument("--lista", action="store_true"); p.add_argument("--outra", type=int, default=0, help="1, 2, 3...: tenta com outra semente"); p.add_argument("--nada", action="store_true", help=argparse.SUPPRESS); p.add_argument("--so", nargs="*", help="so estes arquivos, ex. 8003_4"); a = p.parse_args()
def js(c, padrao=None): return json.load(open(c, encoding="utf-8")) if os.path.exists(c) else padrao
def salva(o, c): os.makedirs(os.path.dirname(c), exist_ok=True); json.dump(o, open(c + ".novo", "w", encoding="utf-8"), ensure_ascii=False, indent=1); os.replace(c + ".novo", c)
def sha(*x): return hashlib.sha1("|".join(map(str, x)).encode()).hexdigest()[:16]
elenco, direcao, pron = js(AQUI + "/elenco.json"), js(AQUI + "/direcao.json")["falas"], js(AQUI + "/pronuncia.json")
PASTA = os.path.join(JOGO, "assets", "vozes", *([] if a.idioma == "pt" else [a.idioma])); TMP = os.path.join(TRAB, "tmp"); LINGUA = {"pt": "Portuguese"}.get(a.idioma)

# ------------------------------------------------ o que tem pra falar
textos = {int(n): f for f, n in js(os.path.join(JOGO, "assets", "textos", "falas.json" if a.idioma == "pt" else f"falas_{a.idioma}.json")).items()}
NOME = r"(?:^|\n)[A-ZÁÉÍÓÚÂÊÔÃÕÇ0-9 ]{3,24}: "
def partes(n):
    """Uma legenda pode ter duas falas (GUARDA: ... / GUARDA: ...). Cada parte sai separada"""
    return [x.replace("\n", " ").strip() for x in re.split(NOME, textos[n]) if x.strip()]
def pra_dizer(n, t):
    if a.idioma == "pt" and str(n) in pron["fala"]: return pron["fala"][str(n)]
    for k, v in sorted(pron.get(a.idioma, {}).items(), key=lambda x: -len(x[0])): t = re.sub(rf"(?<![\w]){re.escape(k)}(?![\w])", v, t)
    return t
def trabalhos():
    T = []
    pessoa = (a.pessoa or "").upper()
    for n, d in sorted((int(k), v) for k, v in direcao.items()):
        if n not in textos: print("fala", n, "esta na direcao e nao no jogo"); continue
        gente = d["voz"] in elenco["pessoas"]
        if pessoa: entra = d["voz"] == pessoa
        elif gente: entra = False
        else: entra = a.lote == "tudo" or a.lote == ("inimigos" if d["voz"] == "inimigos" else "npcs") or bool(a.fala and n in a.fala)
        if not entra or a.fala and n not in a.fala: continue
        for i, v in enumerate(elenco["inimigos"] if d["voz"] == "inimigos" else [d["voz"]]):
            if a.voz and v not in a.voz: continue
            T.append({"n": n, "voz": v, "d": d, "arq": f"r_{n}.ogg" if gente else f"{n}_{i}.ogg" if d["voz"] == "inimigos" else f"{n}.ogg"})
    return [t for t in T if a.so is None or t['arq'][:-4] in a.so]

import numpy as np
from audio import *
_m = _w = None
def modelo():
    global _m
    if _m is None:
        import torch
        from voxcpm import VoxCPM
        torch.cuda.set_per_process_memory_fraction(.76)     # passou disso o Windows joga pra memoria comum e fica 50 vezes mais lento
        c = os.path.join(TRAB, "modelos", "voxcpm2"); f = js(c + "/config.json")
        if f.get("max_length", 0) > 1536: f["max_length"] = 1536; salva(f, c + "/config.json")     # fala de jogo e curta: nao precisa reservar pra dez minutos
        _m = VoxCPM.from_pretrained(c, load_denoiser=False, optimize=False)
    return _m
OCUPADA = os.environ.get("GPU_OCUPADA", r"C:\Projetos\chumbo-claude\build\gpu_ocupada")
def espera_a_placa():
    """Enquanto este arquivo existe o jogo esta em teste: solta a placa e confere a cada 30 s"""
    if not os.path.exists(OCUPADA): return
    solta(); print("placa ocupada pelo teste do jogo, esperando", flush=True)
    while os.path.exists(OCUPADA): time.sleep(30)
    print("placa livre, seguindo", flush=True)
def fala(destino, texto, semente, **k):
    """Fala e guarda em destino. Se ja existe (rodada que caiu no meio), aproveita. Placa cheia, porque o jogo esta aberto: espera e tenta de novo"""
    import torch, soundfile as sf
    if os.path.exists(destino): return
    for vez in range(12):
        espera_a_placa()
        try:
            m = modelo(); torch.manual_seed(semente); x = np.asarray(m.generate(text=texto, cfg_value=2.0, inference_timesteps=10, max_len=300, **k), dtype=np.float32).reshape(-1); sr = m.tts_model.sample_rate; x = corta(x, sr)
            if torch.cuda.mem_get_info()[0] < 700 * 2**20: torch.cuda.empty_cache()
            if len(x) > .15 * sr: os.makedirs(os.path.dirname(destino), exist_ok=True); sf.write(destino + ".meio", x, sr, format="WAV"); os.replace(destino + ".meio", destino)
            return
        except RuntimeError as e:
            if "out of memory" not in str(e) or vez == 11: raise
            m = None; solta(); print("placa cheia, espero 30 s", flush=True); time.sleep(30)
def ouve(x, sr, pedacos=False):
    global _w
    espera_a_placa()
    if _w is None:
        import torch     # traz as DLLs da CUDA que o reconhecedor usa
        from faster_whisper import WhisperModel
        _w = WhisperModel(os.path.join(TRAB, "modelos", "whisper-turbo"), device="cuda", compute_type="int8_float16")
    import librosa
    s = list(_w.transcribe(librosa.resample(np.asarray(x, dtype=np.float32), orig_sr=sr, target_sr=16000), language=a.idioma if not pedacos else None, beam_size=5, condition_on_previous_text=False)[0])
    return s if pedacos else " ".join(z.text.strip() for z in s)

# ------------------------------------------------ vozes
def caminho(v): e = elenco["criadas"][v]; return os.path.join(TRAB, "vozes", f"{v}_{sha(MODELO, e['descricao'], e['referencia'], e['semente'])}.wav")
def pronta(v): return os.path.exists(caminho(v))
def desenha(vs):
    """Inventa a voz pela descricao, uma vez so. Todas as falas do personagem saem copiando este audio"""
    import soundfile as sf
    os.makedirs(os.path.join(TRAB, "vozes"), exist_ok=True); R = []
    for v in vs:
        e = elenco["criadas"][v]
        for i in range(3): c = caminho(v)[:-4] + f"_teste{i}.wav"; fala(c, f"({e['descricao']}, natural conversational tone){e['referencia']}", e["semente"] + i); R.append((v, c))
    solta(); melhor = {}
    for v, c in R:
        if not os.path.exists(c): continue
        x, sr = le(c); r = erro([elenco["criadas"][v]["referencia"]], ouve(x, sr)); n = r * 10 + max(0, maior_pausa(x, sr) - .8)
        if v not in melhor or n < melhor[v][0]: melhor[v] = (n, x, sr, r)
    for v, (n, x, sr, r) in melhor.items(): sf.write(caminho(v), x, sr); [os.remove(c) for w, c in R if w == v and os.path.exists(c)]; print(f"voz nova: {v}, {altura(x, sr):.0f} Hz, erro {r:.2f}", flush=True)
def amostra_de_gente(nome, arq):
    """Confere, corta e limpa a amostra. Sem autorizacao marcada pra este arquivo, para aqui"""
    import soundfile as sf
    if not os.path.isfile(arq): sys.exit(f"nao achei a amostra {arq}")
    marca = hashlib.sha256(open(arq, "rb").read()).hexdigest(); wav = os.path.join(TMP, "_amostra.wav")
    aut = (js(os.path.join(TRAB, "autorizacoes.json"), {}) or {}).get(nome.lower(), {})
    liberado = aut.get("autorizado") is True and marca in aut.get("amostras", [])
    if not liberado and not a.confere: sys.exit(f"PAROU. {nome} nao esta autorizado para este arquivo.\nOuca ou leia o comeco com --confere e, se a pessoa autoriza, ponha em {TRAB}\\autorizacoes.json:\n" + json.dumps({nome.lower(): {"autorizado": True, "conferido_por": "", "data": "", "amostras": [marca]}}, indent=1))
    import subprocess
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", arq, "-ac", "1", "-ar", str(SR), wav], check=True); x, sr = le(wav); r, avisos = exame(x, sr); s = ouve(x, sr, True)
    print(f"{nome}: {r['duracao']:.0f} s de audio, {r['fala']:.0f} s de fala, fundo {r['ruido']:.0f} dB, eco {r['eco']:.2f} s, {r['clipe']} estouros, agudos ate {r['banda']:.0f} Hz")
    for g, t in avisos: print("  ", g, "-", t)
    if a.confere:
        print("o que foi dito:"); [print(f"  {z.start:5.1f}  {z.text.strip()}") for z in s]
        ini = " ".join(z.text for z in s)[:400].lower(); print("fala de autorizacao no comeco:", "PARECE QUE TEM, confira lendo" if "autoriz" in ini or "authoriz" in ini else "NAO ACHEI"); print("marca do arquivo:", marca); sys.exit(0)
    if any(g == "RUIM" for g, _ in avisos): sys.exit("PAROU. Amostra ruim: peca outra.")
    filtro = "highpass=f=70" + (",afftdn=nr=12:nf=-40" if r["ruido"] > -45 else ""); x = ffmpeg(x, sr, filtro, TMP); sr = SR
    # o melhor trecho: 12 a 25 s de frases inteiras, bem entendidas, sem a parte da autorizacao
    s = [z for z in s if "autoriz" not in z.text.lower() and "authoriz" not in z.text.lower() and z.end - z.start > 1.0]; melhor = None
    for i in range(len(s)):
        for j in range(i, len(s)):
            d = s[j].end - s[i].start
            if d > 25: break
            q = np.mean([z.avg_logprob for z in s[i:j + 1]]) - abs(d - 18) * .03
            if melhor is None or q > melhor[0]: melhor = (q, s[i].start, s[j].end)
    if melhor is None: sys.exit("PAROU. Nao achei trecho limpo de fala.")
    x = iguala(corta(x[int(max(0, melhor[1] - .05) * sr):int((melhor[2] + .1) * sr)], sr), sr); k = sha(MODELO, marca); c = os.path.join(TRAB, "vozes", "gente", f"{nome.lower()}_{k}.wav"); os.makedirs(os.path.dirname(c), exist_ok=True); sf.write(c, x, sr)
    print(f"   usei {melhor[2] - melhor[1]:.0f} s, a partir de {melhor[1]:.0f} s"); return c, k

# ------------------------------------------------ a dublagem
def solta():
    """O modelo de voz e o reconhecedor nao cabem juntos em 8 GB: um sai pra outro entrar"""
    global _m, _w
    import gc
    _m = _w = None; gc.collect()
    try: import torch; torch.cuda.empty_cache()
    except ImportError: pass
def nota_da_tomada(x, sr, ouvido, u):
    """Quanto menor, melhor. Palavra errada pesa mais que tudo; depois ritmo, buraco no meio, tempo da cena e altura da voz"""
    e = erro(u["certos"], ouvido); s = len(x) / sr / silabas(u["texto"]); q = maior_pausa(x, sr); f = altura(x, sr); grita = any(w in u["estilo"] for w in ("shout", "scream", "yell"))
    n = e * 6 + max(0, s - .34) * 4 + max(0, .09 - s) * 20 + max(0, q - .7) * 1.5 + (max(0, len(x) / sr - u["max"]) * 4 if u["max"] else 0)
    # voz do mesmo personagem nao pode virar outra pessoa: a altura fica perto da referencia; no grito ela sobe
    if u["hz"] and f: r = f / u["hz"]; n += max(0, .75 - r) * 3 + max(0, r - (2.6 if grita else 1.45)) * 3 - (min(.5, max(0, r - 1) * .5) if grita else 0)
    return n, e, e <= .1 and s < .45 and q < 1.1 and (not u["max"] or len(x) / sr < u["max"] * 1.15)

def main():
    import soundfile as sf
    T = trabalhos()
    if a.pessoa and a.pessoa.upper() not in elenco["pessoas"]: sys.exit("nao conheco " + a.pessoa)
    if a.pessoa and not a.amostra: sys.exit("falta --amostra")
    os.makedirs(TMP, exist_ok=True)
    if a.desenha: v = [x for x in a.desenha if not pronta(x)]; return desenha(v) if v else None
    gente = amostra_de_gente(a.pessoa, a.amostra) if a.pessoa else None; solta()
    reg = os.path.join(TRAB, "vozes", "gente", "feitas.json") if gente else AQUI + ("/feitas.json" if a.idioma == "pt" else f"/feitas_{a.idioma}.json"); feitas = js(reg, {}); falta = []
    for t in T:
        d = t["d"]; t["vs"] = d["voz"] if isinstance(d["voz"], list) else [t["voz"]]; t["ps"] = [pra_dizer(t["n"], x) for x in partes(t["n"])]
        ks = [gente[1] if gente else sha(MODELO, *(elenco["criadas"][v][c] for c in ("descricao", "referencia", "semente"))) for v in t["vs"]]
        t["chave"] = sha(*t["ps"], *ks, d["estilo"], d.get("efeito"), d.get("max"), d.get("pausa"), ALVO)
        if a.refaz or feitas.get(t["arq"], {}).get("chave") != t["chave"] or not os.path.exists(os.path.join(PASTA, t["arq"])): falta.append(t)
    print(f"{len(T)} no lote, {len(falta)} pra fazer", flush=True)
    if a.lista: [print(t["arq"], t["vs"], t["ps"]) for t in falta]; return
    t0 = time.time(); refs = {v: gente[0] if gente else None for t in falta for v in t["vs"]}
    novas = [v for v in refs if not gente and not pronta(v)]
    if novas: desenha(novas); solta()
    for v in refs: refs[v] = refs[v] or caminho(v)
    hz = {v: altura(*le(c)) for v, c in refs.items()}; U = []
    for t in falta:
        for i, x in enumerate(t["ps"]):
            v = t["vs"][i % len(t["vs"])]; U.append({"id": f"{t['arq'][:-4]}_{t['chave']}_{a.outra}_{i}", "texto": x, "certos": [x, partes(t["n"])[i]], "estilo": t["d"]["estilo"], "max": t["d"].get("max"), "voz": v, "hz": hz[v], "semente": SEMENTE + int(sha(t["arq"], i), 16) % 9973 + 50 * a.outra, "boas": 0, "melhor": None})
    tomadas = os.path.join(TMP, "tomadas"); os.makedirs(tomadas, exist_ok=True)
    for volta in range(3):
        rodar = [u for u in U if u["boas"] == 0] if volta else U
        if not rodar: break
        novas = []
        for q, u in enumerate(rodar):
            for k in range(volta * a.tomadas, (volta + 1) * a.tomadas):
                c = os.path.join(tomadas, f"{u['id']}_{k}.wav"); fala(c, f"({u['estilo']}){u['texto']}", u["semente"] + k, reference_wav_path=refs[u["voz"]])
                if os.path.exists(c): novas.append((u, c))
            if q % 20 == 0: print(f"volta {volta + 1}: {q + 1}/{len(rodar)} faladas, {(time.time() - t0) / 60:.0f} min", flush=True)
        solta()
        for u, c in novas:
            x, sr = le(c); o = ouve(x, sr); n, e, boa = nota_da_tomada(x, sr, o, u); u["boas"] += boa
            if u["melhor"] is None or (not boa, n) < u["melhor"][0]: u["melhor"] = ((not boa, n), c, e, o)
        solta(); print(f"volta {volta + 1}: {sum(u['boas'] == 0 for u in U)} ainda sem tomada boa", flush=True)
    por_id, ruins = {u["id"]: u for u in U}, []
    for t in falta:
        us = [por_id[f"{t['arq'][:-4]}_{t['chave']}_{a.outra}_{i}"] for i in range(len(t["ps"]))]
        if any(u["melhor"] is None for u in us): ruins.append((t["arq"], "nao saiu")); continue
        pecas = []
        for i, u in enumerate(us):
            x, sr = le(u["melhor"][1])
            if i: pecas.append(np.zeros(int(t["d"].get("pausa", .35) * sr), dtype=np.float32))
            pecas.append(iguala(x, sr))
        x = trata(np.concatenate(pecas), sr, t["d"].get("efeito"), TMP); grava(x, os.path.join(PASTA, t["arq"]), TMP); e = max(u["melhor"][2] for u in us); o = " / ".join(u["melhor"][3] for u in us)
        feitas[t["arq"]] = {"chave": t["chave"], "voz": "+".join(t["vs"]), "segundos": round(len(x) / SR, 2), "erro": round(e, 2), "ouvido": o}
        if any(u["boas"] == 0 for u in us): ruins.append((t["arq"], "+".join(t["vs"]), f"{' / '.join(t['ps'])}  ->  {o}"))
    salva(feitas, reg); import shutil; shutil.rmtree(tomadas, ignore_errors=True)
    mb = sum(os.path.getsize(os.path.join(PASTA, t["arq"])) for t in T if os.path.exists(os.path.join(PASTA, t["arq"]))) / 2**20
    print(f"pronto em {(time.time() - t0) / 60:.0f} min. Lote com {mb:.1f} MB. {len(ruins)} pra conferir de ouvido:"); [print("  ", *r) for r in ruins]
if __name__ == "__main__": main()
