"""Tira os quadros e as tiras do docs/HISTORIA.md e escreve assets/textos/quadrinhos.json, que o jogo le."""
import re, json, os
t = open("docs/HISTORIA.md").read(); t = t[t.index("# 4. Quadrinhos"):t.index("# 5. Falas")]; P = {}; pag = None; azul = False
for l in t.split("\n"):
    m = re.match(r"### Página ([A-Z]\d*)", l)
    if m: pag = m[1]; P[pag] = []; azul = False; continue
    m = re.match(r"\*\*([A-Z]\d+)\.\s*(.*)", l)
    if m and pag: azul = "Papel azul" in l or (azul and pag == "E" and False); P[pag].append(dict(q=m[1].lower(), azul="apel azul" in l, t=[])); continue
    m = re.match(r"- T\d: (.*)", l)
    if m and pag and P[pag]: P[pag][-1]["t"].append(m[1].strip().strip('"') if m[1].count('"') == 2 and m[1].startswith('"') else m[1].strip())
os.makedirs("assets/textos", exist_ok=True); json.dump(P, open("assets/textos/quadrinhos.json", "w"), ensure_ascii=False, indent=1); print({k: len(v) for k, v in P.items()}, sum(len(v) for v in P.values()))
