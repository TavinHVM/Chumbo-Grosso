"""Prova da trava do lanca.py: estraga um pck bom de todo jeito e ve se ele barra. Tudo de mentira, nenhum rosto de verdade.
  python ferramentas/teste/prova_lanca.py        precisa ter rodado o lanca.py uma vez (usa build/lanca/base e build/lanca/saida)"""
import hashlib, pathlib, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import lanca as l
base, bom = l.OBRA / "base", l.OBRA / "saida" / l.PCK; commit = l.git("rev-parse", "HEAD", pasta=base).strip(); T = pathlib.Path(tempfile.mkdtemp(dir=l.OBRA)); ruim = 0
itens = l.ler_pck(bom); de = l.origens(bom, itens)
# um pedaco pequeno do pck de verdade, pra cada prova ser rapida
quer = {"assets/gente/heroi.glb", "assets/gente/tex/cabeca_heroi.jpg", "assets/textos/quadrinhos.json", "assets/interface/icone.png", "scripts/versao.gd", "cenas/entrada.tscn"}
curto = [(e[0], l.fatia(bom, e)) for e in itens if de[e[0]][0] in quer or de[e[0]][1] == "motor"]
HEROI = next(p for p, _ in curto if p.startswith(".godot/imported/heroi.glb-")); CABECA = next(p for p, _ in curto if p.startswith(".godot/imported/cabeca_heroi.jpg-")); H = "0" * 32
imp = lambda f, d: (f + ".import", f'[remap]\n\nimporter="scene"\npath="res://{d}"\n'.encode())
def troca(p, b): return [(q, b if q == p else c) for q, c in curto]
def prova(nome, itens, passa=False, **k):
    global ruim; a = T / "p.pck"; l.escrever_pck(a, itens)
    try: l.trava(a, base, commit, **k); r, m = True, "passou"
    except l.Barrado as e: r, m = False, str(e).splitlines()[1].strip() if "\n" in str(e) else str(e)
    ok = r == passa; ruim += not ok; print(("ok    " if ok else "FALHOU"), nome, "->", m[:150])
prova("pedaco do jogo como esta no git", curto, True)
prova("heroi trocado por outro modelo", troca(HEROI, b"rosto de verdade"))
prova("cabeca do heroi trocada", troca(CABECA, b"rosto de verdade"))
for f in ("assets/gente/celine.glb", "assets/gente/cido.glb", "assets/gente/quintela.glb", "assets/gente/r_boleto.glb", "assets/gente/tex/cabeca_celine.jpg", "assets/gente/tex/cabeca_r_boleto.jpg", "assets/quadrinhos/a1.jpg", "assets/cenario/tex/fotos.jpg", "assets/gente/nome_inocente.glb"):
    d = f".godot/imported/{f.rsplit('/', 1)[1]}-{H}.scn"; prova(f"{f} importado", curto + [imp(f, d), (d, b"x")])
prova("importado solto, sem o .import", curto + [(f".godot/imported/celine.glb-{H}.scn", b"x")])
prova("glb cru dentro do pck", curto + [("assets/gente/celine.glb", b"x")])
prova("quadrinhos.json diferente do git", troca("assets/textos/quadrinhos.json", b"{}"))
prova("rosto com nome de outra coisa que esta no git", troca(next(p for p, _ in curto if p.startswith(".godot/imported/icone.png-")), b"rosto"))
prova("conteudo igual a um arquivo privado", curto, rostos=[hashlib.md5(dict(curto)[HEROI]).hexdigest()])
# importado de um heroi que nao e o do git: a nota do Godot denuncia pela fonte
nota = base / HEROI.replace(".scn", ".md5"); t = nota.read_text(encoding="utf-8")
try: nota.write_text(l.re.sub(r'source_md5="\w+"', f'source_md5="{H}"', t), encoding="utf-8"); prova("heroi importado de outra fonte", curto)
finally: nota.write_text(t, encoding="utf-8")
x = T / "e.exe"; x.write_bytes(b"MZ" * 99 + bom.read_bytes()[:4096])
try: l.trava_exe(x); print("FALHOU exe com pck dentro"); ruim += 1
except l.Barrado: print("ok     exe com pck dentro -> barrado")
for a in T.iterdir(): a.unlink()
T.rmdir(); print("TUDO CERTO" if not ruim else f"{ruim} FALHAS"); sys.exit(bool(ruim))
