"""Prova do instalador contra um GitHub de mentira neste computador, com um jogo de mentira. Nao usa a internet nem mexe no jogo instalado.
  python ferramentas/teste/prova_instalador.py          Windows (csc) ou Linux (mono). Precisa de numpy e cryptography
  python ferramentas/teste/prova_instalador.py servir PASTA [porta] [KB/s]     so o servidor: PASTA tem v1.2.3/ com o que o lanca.py gera. Pra ver a janela:
      Instalar-Chumbo-Grosso.exe --base http://127.0.0.1:8994 --raiz C:\\algum\\lugar"""
import http.server, json, os, pathlib, random, re, shutil, struct, subprocess, sys, tempfile, threading, time
AQUI = pathlib.Path(__file__).resolve(); RAIZ = AQUI.parents[2]; sys.path.insert(0, str(AQUI.parents[1])); import lanca as l

class GitHub(http.server.BaseHTTPRequestHandler):
    """defeitos: api403, api500, semarquivos, sumiu, semrange, corta (derruba a conexao de vez em quando), estraga (troca um byte N vezes)"""
    pasta = None; ultimo = None; defeitos = {}; pedidos = []; ritmo = 0; protocol_version = "HTTP/1.1"
    def log_message(self, *a): pass
    def manda(self, c, b=b"", tipo="application/json", **h):
        self.send_response(c); self.send_header("Content-Type", tipo); self.send_header("Content-Length", str(len(b))); [self.send_header(k.replace("_", "-"), v) for k, v in h.items()]; self.end_headers()
        if self.command != "HEAD": self.wfile.write(b)
    def do_HEAD(self): self.do_GET()
    def do_GET(self):
        G = GitHub; d = G.defeitos; p = self.path; G.pedidos.append((p, self.headers.get("Range")))
        if p.startswith("/api/"):
            if not self.headers.get("User-Agent"): return self.manda(403, b"{}")          # o GitHub de verdade recusa sem User-Agent
            if "api403" in d: return self.manda(403, b'{"message":"API rate limit exceeded"}')
            if "api500" in d: return self.manda(500)
            if not G.ultimo: return self.manda(404, b'{"message":"Not Found"}')
            m = json.loads((G.pasta / G.ultimo / "manifesto.json").read_text(encoding="utf-8")); arqs = [] if "semarquivos" in d else [{"name": a.name, "size": a.stat().st_size} for a in (G.pasta / G.ultimo).iterdir()]
            return self.manda(200, json.dumps({"tag_name": G.ultimo, "body": m["notas"] + "\n\nPra jogar: baixe s\u00f3 o instalador.", "assets": arqs}).encode())
        m = re.fullmatch(r"/site/[^/]+/[^/]+/releases/(?:download/([^/]+)|latest/download)/([^/]+)", p)
        if m: return self.manda(302, Location=f"/cdn/{m[1] or G.ultimo}/{m[2]}")
        a = G.pasta / p.removeprefix("/cdn/"); sumiu = "sumiu" in d and a.name.startswith("bloco")
        if not a.is_file() or sumiu: return self.manda(404)
        n = a.stat().st_size; r = re.fullmatch(r"bytes=(\d+)-(\d+)", self.headers.get("Range") or "") if "semrange" not in d else None
        with open(a, "rb") as f: r and f.seek(int(r[1])); b = b"" if self.command == "HEAD" else f.read(int(r[2]) + 1 - int(r[1]) if r else n)
        self.send_response(206 if r else 200); self.send_header("Content-Length", str(int(r[2]) + 1 - int(r[1]) if r else n)); r and self.send_header("Content-Range", f"bytes {r[1]}-{r[2]}/{n}"); self.end_headers()
        if self.command == "HEAD": return
        if d.get("estraga", 0) > 0 and a.name.startswith("bloco"): d["estraga"] -= 1; b = bytearray(b); b[len(b) // 2] ^= 1
        if d.get("corta", 0) > 0 and a.name.startswith("bloco") and len(b) > 9000: d["corta"] -= 1; b = b[:random.randrange(1000, len(b))]; self.close_connection = True
        try:
            for i in range(0, len(b), 1 << 16): self.wfile.write(b[i:i + (1 << 16)]); G.ritmo and time.sleep(65536 / 1000 / G.ritmo)
        except OSError: pass

def ligar(porta=0):
    s = http.server.ThreadingHTTPServer(("127.0.0.1", porta), GitHub); s.daemon_threads = True; s.handle_error = lambda *a: None; threading.Thread(target=s.serve_forever, daemon=True).start(); return f"http://127.0.0.1:{s.server_port}"

def main():
    win = os.name == "nt"; T = pathlib.Path(tempfile.mkdtemp(prefix="cg prova ç ")); G = GitHub; G.pasta = T / "github"; G.pasta.mkdir(); base = ligar(); l.SITE = base + "/site"; erros = 0
    exe = T / "Prova.exe"; csc = pathlib.Path(os.environ.get("WINDIR", "")) / r"Microsoft.NET\Framework64\v4.0.30319\csc.exe"; D = RAIZ / "distribuicao"
    subprocess.run([*([str(csc), "/nologo"] if csc.exists() else ["mcs", "-langversion:5"]), f"/out:{exe}", "/r:System.Web.Extensions.dll", str(D / "Nucleo.cs"), str(D / "teste/Prova.cs")], check=True)
    inst = l.compilar_instalador(T / l.INSTALADOR); g = random.Random(7); cod, outro = "ABCDE-23456-FGHJK-789MN", "ZZZZZ-23456-FGHJK-789MN"
    def fora(*a): r = subprocess.run([*([] if win else ["mono"]), *map(str, a)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=300); return r.returncode, r.stdout.decode("utf-8" if not win else "oem", "replace").strip()
    def roda(cmd, raiz, codigo="-", corta=0): G.pedidos.clear(); return fora(exe, cmd, base, raiz, codigo, corta)[1]
    def ve(nome, certo, extra=""):
        nonlocal erros; erros += not certo; print(("ok     " if certo else "FALHOU ") + nome + (f"   {extra}" if extra else ""), flush=True)
    # jogo de mentira: um exe, um pck com arquivo grande, pequeno, repetido e um que comprime
    bruto = {f"a/{i:03d}.bin": g.randbytes(g.choice([900, 40_000, 700_000, 3_000_000])) for i in range(40)}; bruto["a/texto.json"] = b"chumbo grosso " * 300_000; bruto["a/igual.bin"] = bruto["a/003.bin"]; motor = bytearray(g.randbytes(9_000_000))
    def versao(v, mudas, rosto, codigo, velho=None):
        for k in mudas: bruto[k] = mudas[k]
        motor[5_000_000:5_000_008] = v.encode().ljust(8)
        e, p, r = T / "e", T / "p", T / "r"; e.write_bytes(motor); l.escrever_pck(p, list(bruto.items())); rosto and r.write_bytes(rosto)
        l.VOLTAS = 5000; j = l.montar(G.pasta / f"v{v}", v, f"Novidade da {v}", e, p, r if rosto else None, codigo, velho, inst); G.ultimo = f"v{v}"; return j, e.read_bytes(), p.read_bytes()
    def inteiro(raiz, e, p, rosto=None):
        j = raiz / "jogo"
        if not (j / l.EXE).exists() or not (j / l.PCK).exists(): return False
        ok = (j / l.EXE).read_bytes() == e and (j / l.PCK).read_bytes() == p and ((j / "rostos.pck").read_bytes() == rosto if rosto else not (j / "rostos.pck").exists())
        return ok and {x.name for x in raiz.iterdir()} <= {"jogo", "Chumbo Grosso.exe"} and {x.name for x in j.iterdir()} <= {l.EXE, l.PCK, "manifesto.json", "rostos.pck", "rostos.txt"}
    A = T / "ami go ã"; R1 = g.randbytes(6_000_001); R2 = g.randbytes(5_000_000)
    ve("sem release nenhum", "FALHA Ainda" in roda("procurar", A))
    j1, e1, p1 = versao("0.9.0", {}, R1, cod)
    G.defeitos = {"api403": 1}; s = roda("procurar", A); ve("limite de pedidos do GitHub: usa o caminho direto", s.startswith("OK v0.9.0"), s); G.defeitos = {"api500": 1}; ve("GitHub com erro 500: idem", roda("procurar", A).startswith("OK"))
    G.defeitos = {"semarquivos": 1}; s = roda("procurar", A); ve("release ainda sem os arquivos", "FALHA" in s, s); G.defeitos = {}
    s = fora(exe, "procurar", "http://127.0.0.1:9")[1]; ve("sem internet", "FALHA" in s, s); s = fora(exe, "procurar", "http://example.com")[1]; ve("nao aceita servidor de fora", "OK" not in s)
    s = roda("montar", A, "-", 9_000_000); ve("cancelar no meio", s.endswith("CANCELADO") and not (A / "jogo").exists(), s.replace("\n", " ")); tudo = sum(b["tamanho"] for b in j1["blocos"])
    s = roda("montar", A); n = int(re.search(r"baixou (\d+)", s)[1]); ve("retomar de onde parou", inteiro(A, e1, p1) and n < tudo - 6_000_000 - 8_000_000, f"baixou {n / 1e6:.1f} de {tudo / 1e6:.1f} MB")
    s = roda("rostos", A, outro); ve("codigo errado nao abre", "FALHA" in s and inteiro(A, e1, p1), s); s = roda("rostos", A, " abcde 23456 fghjk 789mn "); ve("codigo depois de instalado, digitado torto", inteiro(A, e1, p1, R1), s[:60])
    B = T / "bia"; G.defeitos = {"corta": 12, "estraga": 3}; s = roda("montar", B, cod); ve("internet caindo 12 vezes e 3 pedacos estragados", inteiro(B, e1, p1, R1), s[-160:]); G.defeitos = {"semrange": 1}; C = T / "caio"; s = roda("montar", C); ve("servidor que ignora pedaco", inteiro(C, e1, p1), s[-60:]); G.defeitos = {}
    b2 = bytearray(bruto["a/005.bin"]); b2[10:10] = b"mudou"; j2, e2, p2 = versao("0.9.1", {"a/005.bin": bytes(b2), "a/novo.bin": g.randbytes(500_000)}, R1, cod, j1); sobe = sum(b["tamanho"] for b in j2["blocos"] if b["tag"] == "v0.9.1")
    ve("versao nova sobe so o que mudou", sobe < 5_500_000 and j2["rostos"]["sha256"] == j1["rostos"]["sha256"], f"{sobe / 1e6:.1f} MB de {tudo / 1e6:.1f}")
    s = roda("montar", A, cod); n = int(re.search(r"baixou (\d+)", s)[1]); ve("atualizar baixa so o que mudou e guarda os rostos", inteiro(A, e2, p2, R1) and n <= sobe and not any("rosto" in p for p, _ in G.pedidos), f"{n / 1e6:.1f} MB; {s[-190:]}")
    E = T / "eva"; ve("instalar do zero uma versao que usa blocos de dois releases", roda("montar", E).count("OK") and inteiro(E, e2, p2))
    x = B / "jogo" / l.PCK; b = bytearray(x.read_bytes()); b[len(b) // 2] ^= 255; x.write_bytes(b); s = roda("montar", B, cod); ve("arquivo instalado estragado: baixa o pedaco que falta", inteiro(B, e2, p2, R1))
    j3, e3, p3 = versao("0.9.2", {"a/006.bin": g.randbytes(300_000)}, R2, outro, j2); s = roda("montar", B, cod); ve("codigo trocado: instala sem rosto e avisa", inteiro(B, e3, p3) and "aviso []" not in s, s[:900]); ve("codigo novo", roda("rostos", B, outro).startswith("OK") and inteiro(B, e3, p3, R2))
    G.defeitos = {"sumiu": 1}; s = roda("montar", A, cod); ve("bloco sumiu do release: versao antiga continua", "FALHA" in s and (A / "jogo" / l.PCK).read_bytes() == p2, s[-80:]); G.defeitos = {}
    shutil.copytree(E / "jogo", E / "jogo.velho"); shutil.rmtree(E / "jogo"); (E / "jogo").mkdir(); s = roda("recuperar", E); ve("desligou no meio da troca: volta a antiga", inteiro(E, e2, p2), s)
    m = json.loads((G.pasta / "v0.9.2/manifesto.json").read_text(encoding="utf-8"))
    for nome, faz in (("caminho pra fora da pasta", lambda k: k["arquivos"][1].update(nome="../../mau.exe")), ("pedaco fora do bloco", lambda k: k["arquivos"][1]["pedacos"][0].__setitem__(3, 10 ** 12)), ("conta que nao fecha", lambda k: k["arquivos"][1].update(tamanho=5))):
        k = json.loads(json.dumps(m)); faz(k); (G.pasta / "v0.9.2/manifesto.json").write_text(json.dumps(k), encoding="utf-8"); s = roda("montar", E); ve(f"manifesto mal feito: {nome}", "FALHA" in s and inteiro(E, e2, p2), s[-90:])
    (G.pasta / "v0.9.2/manifesto.json").write_text(json.dumps(m), encoding="utf-8")
    if win:
        with open(E / "jogo" / l.PCK, "rb"): s = roda("montar", E); ve("jogo aberto na hora da troca", "FALHA" in s and (E / "jogo" / l.PCK).read_bytes() == p2, s[-80:])
        s = roda("montar", E); ve("fechou e tentou de novo: nao baixa nada", inteiro(E, e3, p3) and "baixou 0 " in s)
    # o programa de verdade, sem janela
    F = T / "fabi"; c, s = fora(inst, "--silencioso", "--base", base, "--raiz", F); ve("instalador silencioso", c == 0 and inteiro(F, e3, p3) and (F / "Chumbo Grosso.exe").read_bytes() == inst.read_bytes(), s)
    novo = T / "novo.exe"; novo.write_bytes(inst.read_bytes() + b"\0" * 64); shutil.copy(novo, G.pasta / "v0.9.2" / l.INSTALADOR); m["instalador"].update(versao="9.0.0", sha256=l.sha_do(novo), tamanho=novo.stat().st_size); (G.pasta / "v0.9.2/manifesto.json").write_text(json.dumps(m), encoding="utf-8")
    c, s = fora(F / "Chumbo Grosso.exe", "--silencioso", "--base", base, "--raiz", F); ve("instalador se troca sozinho", c == 0 and (F / "Chumbo Grosso.exe").read_bytes() == novo.read_bytes(), s)
    (F / "minha foto.txt").write_text("x"); c, s = fora(F / "Chumbo Grosso.exe", "--desinstalar", "--silencioso", "--base", base, "--raiz", F); ve("desinstalar apaga so o que e do jogo", c == 0 and not (F / "jogo").exists() and (F / "minha foto.txt").exists(), s)
    print("TUDO CERTO" if not erros else f"{erros} FALHAS"); shutil.rmtree(T, ignore_errors=True); sys.exit(bool(erros))

if __name__ == "__main__":
    if sys.argv[1:2] == ["servir"]:
        GitHub.pasta = pathlib.Path(sys.argv[2]); GitHub.ultimo = max((p.name for p in GitHub.pasta.glob("v*.*.*")), key=lambda v: [int(x) for x in v[1:].split(".")]); GitHub.ritmo = float(sys.argv[4]) if len(sys.argv) > 4 else 0
        print(ligar(int(sys.argv[3]) if len(sys.argv) > 3 else 8994), GitHub.ultimo, flush=True); threading.Event().wait()
    main()
