"""Pagina pra ouvir o elenco: a voz de cada um e as falas que ja sairam. Uso: pagina_elenco.py  (escreve OUVIR_ELENCO.html na pasta de trabalho)"""
import base64, html, json, os, subprocess, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); JOGO = os.path.join(AQUI, "..", ".."); TRAB = os.environ.get("CHUMBO_VOZES", r"C:\Projetos\chumbo-vozes")
E = json.load(open(AQUI + "/elenco.json", encoding="utf-8")); F = json.load(open(AQUI + "/feitas.json", encoding="utf-8")); T = {str(n): f for f, n in json.load(open(JOGO + "/assets/textos/falas.json", encoding="utf-8")).items()}
def dado(c):
    s = os.path.join(TRAB, "tmp", "_p.mp3"); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", c, "-ac", "1", "-b:a", "72k", s], check=True); return base64.b64encode(open(s, "rb").read()).decode()
def linha(v):
    e = E["criadas"][v]; fs = [k for k, x in sorted(F.items()) if v in x["voz"].split("+") and os.path.exists(f"{JOGO}/assets/vozes/{k}")]
    import glob
    if not fs:
        r = [x for x in glob.glob(f"{TRAB}/vozes/{v}_*.wav") if "_teste" not in x]
        return f'<section><label><input type="checkbox" value="{html.escape(e["nome"])}"> trocar esta voz</label><h2>{html.escape(e["nome"])}</h2><small>{html.escape(e["jeito"])}. Ainda sem fala no jogo</small><p>{html.escape(e["referencia"])}</p><audio controls preload="none" src="data:audio/mpeg;base64,{dado(r[0])}"></audio></section>' if r else ""
    q = "".join(f'<p>{html.escape(T[k.split(".")[0].split("_")[0]].split(": ", 1)[-1])}</p><audio controls preload="none" src="data:audio/mpeg;base64,{dado(f"{JOGO}/assets/vozes/{k}")}"></audio>' for k in fs[:4])
    return f'<section><label><input type="checkbox" value="{html.escape(e["nome"])}"> trocar esta voz</label><h2>{html.escape(e["nome"])}</h2><small>{html.escape(e["jeito"])}</small>{q}</section>'
ini = E["inimigos"]; S = "<h1>Inimigos</h1>" + "".join(map(linha, ini[:E["sorteados"]])) + "<h1>Gente com nome</h1>" + "".join(linha(v) for v in E["criadas"] if v not in ini[:E["sorteados"]])
P = f'''<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Chumbo Grosso: ouvir o elenco</title><style>body{{margin:0;background:#15130f;color:#e6dcc4;font:17px/1.5 Georgia,serif}}main{{max-width:760px;margin:auto;padding:24px 20px 110px}}h1{{font-size:28px;margin:34px 0 10px}}h2{{font-size:20px;margin:0;color:#d8a24a}}section{{border-top:1px solid #3a342a;padding:18px 0}}small,label{{color:#a89c82;font-size:15px}}label{{float:right;cursor:pointer}}p{{margin:12px 0 4px}}audio{{width:100%;height:36px}}input{{width:18px;height:18px;accent-color:#d8a24a;vertical-align:-3px}}footer{{position:fixed;left:0;right:0;bottom:0;background:#231f18;border-top:1px solid #3a342a;padding:12px 20px;text-align:center}}button{{background:#d8a24a;color:#15130f;border:0;padding:10px 18px;font:inherit;cursor:pointer}}</style></head><body><main><p>Todas inventadas, ninguém de verdade. Marque só as que quiser trocar.</p>{S}</main><footer><button onclick="v()">Copiar a lista</button> <span id="r"></span></footer><script>
function v(){{let t='Trocar: '+([...document.querySelectorAll('input:checked')].map(x=>x.value).join(', ')||'nenhuma');document.getElementById('r').textContent=t;navigator.clipboard&&navigator.clipboard.writeText(t).catch(()=>{{}})}}
document.addEventListener('play',e=>document.querySelectorAll('audio').forEach(a=>a!==e.target&&a.pause()),true)</script></body></html>'''
open(os.path.join(TRAB, "OUVIR_ELENCO.html"), "w", encoding="utf-8").write(P); print(round(len(P) / 2**20, 1), "MB")
