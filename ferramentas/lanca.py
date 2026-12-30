"""Prepara e publica uma versao do Chumbo Grosso pros amigos.

  python ferramentas/lanca.py                       exporta, confere, corta e deixa tudo pronto em build/lanca/vX.Y.Z (nao publica)
  python ferramentas/lanca.py --publicar            faz o mesmo e cria o release no GitHub
  python ferramentas/lanca.py --so-instalador       so compila distribuicao/ e deixa em build/lanca
  python ferramentas/lanca.py --so-trava X.pck      so passa a trava dos rostos num pck que ja existe (exportado de build/lanca/base)
  --novo-codigo     inventa o codigo dos rostos e guarda no arquivo privado (so na primeira vez, ou pra trocar)
  --codigo-em ARQ   onde esta o codigo. Sem isso: a variavel CHUMBO_CODIGO_EM ou C:\\Projetos\\chumbo-claude\\privado\\codigo_dos_rostos.txt
  --sem-rostos      publica so com os rostos genericos
  --completo        manda tudo de novo, sem aproveitar pedaco de release antigo
  --anterior ARQ    manifesto da versao anterior (sem isso, busca o do ultimo release; "nenhum" ignora)

A versao vem de config/version no project.godot, e o texto do que mudou de distribuicao/NOVIDADES.md. Vale o que esta no commit, nao o que esta solto na pasta.
O jogo base sai de uma copia limpa do git, entao vai com os rostos genericos. Os de verdade saem da pasta de trabalho num rostos.pck cifrado.
Precisa de: Godot 4.8 na variavel GODOT, os modelos de exportacao, gh logado, e  pip install numpy cryptography"""
import argparse, base64, concurrent.futures, datetime, hashlib, hmac, json, os, pathlib, re, secrets, shutil, struct, subprocess, sys, urllib.request, zlib

RAIZ = pathlib.Path(__file__).resolve().parents[1]
OBRA = RAIZ / "build" / "lanca"
REPO = "TavinHVM/Chumbo-Grosso"
EXE, PCK, INSTALADOR = "ChumboGrosso.exe", "ChumboGrosso.pck", "Instalar-Chumbo-Grosso.exe"
BLOCO = 256 << 20                                    # o GitHub aceita ate 2 GB por arquivo; menor assim, upload que cai no meio perde pouco
MIN, MEDIA, MAX = 256 << 10, 20, 4 << 20             # corte: de 256 KB a 4 MB, media perto de 1 MB (2^20)
VOLTAS = 600_000
# segunda trava, igual a do gancho do git. A primeira e o proprio .gitignore
PRIVADO = re.compile(r"gente/r_|gente/tex/[a-z0-9]+_r_|gente/(heroi|celine|cido|quintela)\.glb|(cabeca|fio)_(heroi|celine|cido|quintela)|(^|/)quadrinhos/|(^|/)tex/fotos\.|foto_real|(^|/)fotos/|(^|/)privado/|rosto_", re.I)
PRIVADO_IMPORTADO = re.compile(r"^(r_|[a-z0-9]+_r_[a-z]|(heroi|celine|cido|quintela)\.glb|(cabeca|fio)_(heroi|celine|cido|quintela)|fotos\.jpg|foto_real)", re.I)
DO_MOTOR = {"project.binary", ".godot/uid_cache.bin", ".godot/global_script_class_cache.cfg", ".godot/extension_list.cfg"}

class Barrado(SystemExit): pass

def git(*a, pasta=RAIZ, entra=None, texto=True):
    r = subprocess.run(["git", "-c", "core.quotepath=off", *a], cwd=pasta, input=entra, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if r.returncode not in ((0, 1) if a[0] == "check-ignore" else (0,)): sys.exit(f"git {' '.join(a[:3])}: {r.stderr.decode('utf-8', 'replace').strip()}")
    return r.stdout.decode("utf-8") if texto else r.stdout

# ------------------------------------------------------------------ o pck do Godot
# Cabecalho: GDPC, formato, versao do motor (3), bandeiras, comeco dos arquivos (u64), comeco do indice (u64), 64 bytes de folga.
# Indice: quantos; e pra cada um: tamanho do nome (multiplo de 4), nome, posicao (u64), tamanho (u64), md5, bandeiras.

def ler_pck(arq):
    """[(caminho sem res://, posicao no arquivo, tamanho, md5)] na ordem em que estao guardados"""
    with open(arq, "rb") as f:
        magia, formato, *_, band, base, indice = struct.unpack("<6I2Q", f.read(40))
        if magia != 0x43504447: raise Barrado(f"{arq} nao e um pck do Godot")
        if formato not in (3, 4): raise Barrado(f"pck no formato {formato}: esta ferramenta conhece o 3 e o 4 (Godot 4.5 a 4.8)")
        if band & ~2: raise Barrado("pck cifrado ou partido: exporte sem isso")
        f.seek(indice); n, = struct.unpack("<I", f.read(4)); r = []
        for _ in range(n):
            t, = struct.unpack("<I", f.read(4)); nome = f.read(t).rstrip(b"\0").decode("utf-8"); pos, tam = struct.unpack("<2Q", f.read(16)); md5 = f.read(16).hex(); b, = struct.unpack("<I", f.read(4))
            if b: raise Barrado(f"{nome}: guardado de um jeito que esta ferramenta nao conhece ({b})")
            r.append((nome.removeprefix("res://"), base + pos, tam, md5))
    return sorted(r, key=lambda e: e[1])

def fatia(arq, e):
    with open(arq, "rb") as f: f.seek(e[1]); return f.read(e[2])

def escrever_pck(arq, itens, motor=(4, 8, 0)):
    """itens: [(caminho, bytes)]. Sempre na mesma ordem, pra dar o mesmo arquivo quando o conteudo e o mesmo"""
    folga = lambda f: f.write(b"\0" * (-f.tell() % 16))
    with open(arq, "wb") as f:
        f.write(struct.pack("<6I2Q", 0x43504447, 3, *motor, 2, 0, 0) + b"\0" * 64); folga(f); base = f.tell(); ind = []
        for nome, b in sorted(itens): folga(f); ind.append((nome, f.tell() - base, len(b), hashlib.md5(b).digest())); f.write(b)
        folga(f); onde = f.tell(); f.write(struct.pack("<I", len(ind)))
        for nome, pos, tam, md5 in ind:
            n = nome.encode(); n += b"\0" * (-len(n) % 4); f.write(struct.pack("<I", len(n)) + n + struct.pack("<2Q", pos, tam) + md5 + struct.pack("<I", 0))
        f.seek(24); f.write(struct.pack("<2Q", base, onde))

# ------------------------------------------------------------------ a trava

def privados(caminhos, raiz=RAIZ):
    """os que o .gitignore ou a lista fixa dizem que sao rosto de gente. --no-index: vale mesmo pro que ja esta no git"""
    c = [p for p in caminhos if not p.startswith(".godot/")]
    if not c: return set()
    saiu = git("check-ignore", "--no-index", "--stdin", "-z", pasta=raiz, entra="\0".join(c).encode())
    return {p for p in saiu.split("\0") if p} | {p for p in c if PRIVADO.search(p)}

def origens(arq, itens):
    """de que arquivo do projeto saiu cada coisa do pck: {caminho no pck: (fonte, jeito)}"""
    r = {}; nomes = {e[0] for e in itens}
    for e in itens:
        p = e[0]
        if p.endswith(".import"):
            fonte = p[:-7]; r[p] = (fonte, "import")
            for d in re.findall(r'^path(?:\.\w+)?="res://([^"]+)"', fatia(arq, e).decode("utf-8", "replace"), re.M):
                if d in nomes: r[d] = (fonte, "importado")
        elif p.endswith(".remap"):
            fonte = p[:-6]; r[p] = (fonte, "remap")
            for d in re.findall(r'^path="res://([^"]+)"', fatia(arq, e).decode("utf-8", "replace"), re.M):
                if d in nomes: r[d] = (fonte, "convertido")
    for p in nomes:
        if p not in r: r[p] = (p[:-1], "convertido") if p.endswith(".gdc") else (p, "motor") if p in DO_MOTOR else (p, "igual")
    return r

def md5_do_git(commit, caminhos, raiz=RAIZ):
    """md5 do conteudo guardado no git, direto do objeto (nao do que esta na pasta). Texto tambem com quebra de linha do Windows"""
    caminhos = sorted(caminhos)
    b = git("cat-file", "--batch", pasta=raiz, entra="".join(f"{commit}:{p}\n" for p in caminhos).encode(), texto=False); r = {}; i = 0
    for p in caminhos:
        fim = b.index(b"\n", i); cab = b[i:fim].split(); i = fim + 1
        if cab[-1] == b"missing": continue
        n = int(cab[2]); d = b[i:i + n]; i += n + 1; r[p] = {hashlib.md5(d).hexdigest()}
        if b"\0" not in d[:8000]: r[p].add(hashlib.md5(re.sub(rb"\r?\n", b"\r\n", d)).hexdigest())
    return r

def trava(arq, projeto, commit="HEAD", raiz=RAIZ, rostos=()):
    """So deixa passar pck feito inteiro do que ja e publico no git. Nao confia em nome: segue o hash do git ate o byte que vai no pck.
    rostos: md5 do conteudo privado, pra pegar um que tenha mudado de nome. Devolve o tanto de arquivo conferido ou levanta Barrado"""
    itens = ler_pck(arq); de = origens(arq, itens); erros = []; publicos = set(git("ls-tree", "-r", "-z", "--name-only", commit, pasta=raiz).split("\0"))
    fontes = {f for f, j in de.values() if j != "motor"}; priv = privados(fontes, raiz); no_git = md5_do_git(commit, {f for f, j in de.values() if j in ("import", "importado", "igual") and f in publicos}, raiz)
    rostos = set(rostos); destinos = {}
    for e in itens:
        if de[e[0]][1] == "importado": destinos.setdefault(de[e[0]][0], []).append(e)
    for p, pos, tam, md5 in itens:
        fonte, jeito = de[p]; marca = " (rosto de gente)" if fonte in priv or PRIVADO_IMPORTADO.search(p.rsplit("/", 1)[-1]) else ""
        if md5 in rostos: erros.append(f"{p}: o conteudo e igual a um arquivo privado"); continue
        if jeito == "motor": continue
        if fonte not in publicos: erros.append(f"{p}: {fonte} nao esta no git{marca}")
        elif jeito == "igual" and md5 not in no_git[fonte]: erros.append(f"{p}: diferente do que esta no git{marca}")
        elif hashlib.md5(b"").hexdigest() != md5 and tam and hashlib.md5(fatia(arq, (p, pos, tam))).hexdigest() != md5: erros.append(f"{p}: o indice do pck nao bate com o conteudo")
    for fonte, es in destinos.items():
        # o Godot anota do lado do importado o md5 da fonte e o do resultado: e o elo entre o git e o que vai no pck
        nota = pathlib.Path(projeto) / re.sub(r"(-[0-9a-f]{32})\..*$", r"\1.md5", es[0][0])
        marca = " (rosto de gente)" if fonte in priv else ""
        if fonte not in no_git: continue
        if not nota.exists(): erros.append(f"{fonte}: sem a nota de importacao ({nota.name}), nao da pra provar de onde veio{marca}"); continue
        n = dict(re.findall(r'(\w+)="(\w*)"', nota.read_text(encoding="utf-8")))
        if n.get("source_md5") not in no_git[fonte]: erros.append(f"{fonte}: foi importado de um arquivo diferente do que esta no git{marca}")
        elif len(es) == 1 and n.get("dest_md5") != es[0][3]: erros.append(f"{es[0][0]}: diferente do que o Godot importou{marca}")
        elif len(es) > 1 and n.get("dest_md5") != hashlib.md5(b"".join(fatia(arq, e) for e in sorted(es, key=lambda e: e[0]))).hexdigest(): erros.append(f"{fonte}: partes diferentes do que o Godot importou{marca}")
    if erros: raise Barrado("BARRADO, isto nao pode ir pro release publico:\n  " + "\n  ".join(sorted(erros)[:40]) + (f"\n  e mais {len(erros) - 40}" if len(erros) > 40 else ""))
    return len(itens)

def trava_exe(arq):
    b = pathlib.Path(arq).read_bytes()
    if b[-4:] == b"GDPC" or re.search(rb"GDPC[\x02-\x08]\0\0\0\x04\0\0\0", b): raise Barrado("BARRADO: este exe tem um pck embutido. O release quer exe e pck separados")

# ------------------------------------------------------------------ o corte

def cortes(b):
    """onde partir um trecho grande. O corte depende so dos 32 bytes de tras: mexeu no comeco, o resto continua cortando nos mesmos lugares"""
    import numpy as np
    n = len(b); fim = []; v = np.frombuffer(b, np.uint8); tab = np.random.RandomState(1994).randint(0, 2 ** 32, 256, np.uint64).astype(np.uint32); cand = []
    for i in range(0, n, 32 << 20):
        a = max(0, i - 31); h = tab[v[a:i + (32 << 20)]]
        for d in (1, 2, 4, 8, 16): h[d:] = h[d:] + (h[:-d] << np.uint32(d)) if len(h) > d else h[d:]
        c = np.flatnonzero((h >> np.uint32(32 - MEDIA)) == 0) + a; cand.append(c[c >= i])
    cand = np.concatenate(cand) + 1 if cand else []; ult = 0; k = 0
    while n - ult > MIN:
        k = int(np.searchsorted(cand, ult + MIN)); c = int(cand[k]) if k < len(cand) else n; c = min(c, ult + MAX, n)
        if n - c < MIN // 4: c = n
        fim.append(c); ult = c
        if c == n: break
    if ult < n: fim.append(n)
    return fim

def fatiar(arq, marcos=()):
    """[(posicao, tamanho)]. marcos: onde comeca cada arquivo grande de dentro do pck, que vira fronteira de pedaco"""
    tam = os.path.getsize(arq); m = sorted({0, tam, *marcos}); r = []
    with open(arq, "rb") as f:
        for a, z in zip(m, m[1:]):
            f.seek(a); b = f.read(z - a); ant = 0
            for c in cortes(b): r.append((a + ant, c - ant)); ant = c
    return r

def marcos_do_pck(arq):
    r = set()
    for _, pos, tam, _ in ler_pck(arq):
        if tam >= MIN: r |= {pos, pos + tam + (-(pos + tam) % 16)}
    return {x for x in r if x < os.path.getsize(arq)}

class Montagem:
    """junta pedacos em blocos e lembra os que ja estao em release publicado"""
    def __init__(self, pasta, tag):
        self.pasta, self.tag, self.blocos, self.onde, self.f, self.novos, self.reusados = pasta, tag, [], {}, None, 0, 0
    def herdar(self, velho):
        usa = {}
        for a in [*velho["arquivos"], *([velho["rostos"]] if velho.get("rostos") else [])]:
            for sha, tam, b, pos, tb in a["pedacos"]: usa.setdefault(b, []).append((sha, pos, tb))
        for i, ps in usa.items():
            b = velho["blocos"][i]
            if not existe(b): print(f"  {b['tag']}/{b['nome']} sumiu do GitHub, vou mandar de novo o que era de la"); continue
            for sha, pos, tb in ps: self.onde[sha] = [dict(b), pos, tb]
    def _abre(self):
        self.f = open(self.pasta / f"bloco-{sum(b['tag'] == self.tag for b in self.blocos) + 1:03d}.bin", "wb"); self.novo = {"tag": self.tag, "nome": pathlib.Path(self.f.name).name, "tamanho": 0}; self.blocos.append(self.novo)
    def por(self, dados):
        """dados: iteravel de bytes. Devolve a lista de pedacos pro manifesto"""
        r = []
        def prepara(b):
            sha = hashlib.sha256(b).hexdigest()
            if sha in self.onde: return sha, len(b), None
            z = zlib.compressobj(6, zlib.DEFLATED, -15); c = z.compress(b) + z.flush(); return sha, len(b), c if len(c) < len(b) * 0.95 else b
        with concurrent.futures.ThreadPoolExecutor(os.cpu_count()) as t:
            fila = []; dados = iter(dados)
            while True:
                while len(fila) < 16 and (b := next(dados, None)) is not None: fila.append(t.submit(prepara, b))
                if not fila: break
                sha, tam, c = fila.pop(0).result()
                if sha not in self.onde:
                    if self.f is None or self.f.tell() + len(c) > BLOCO: self.f and self.f.close(); self._abre()
                    self.onde[sha] = [self.novo, self.f.tell(), len(c)]; self.f.write(c); self.novo["tamanho"] = self.f.tell(); self.novos += len(c)
                bl, pos, tb = self.onde[sha]
                if bl not in self.blocos: self.blocos.append(bl)
                if bl["tag"] != self.tag: self.reusados += tb
                r.append([sha, tam, bl, pos, tb])
        return r
    def fecha(self):
        self.f and self.f.close(); return self.blocos

def existe(bloco):
    try:
        with urllib.request.urlopen(urllib.request.Request(f"{SITE}/{REPO}/releases/download/{bloco['tag']}/{bloco['nome']}", method="HEAD"), timeout=30) as r: return int(r.headers.get("Content-Length", -1)) == bloco["tamanho"]
    except OSError: return False
SITE = os.environ.get("CHUMBO_SITE", "https://github.com")

# ------------------------------------------------------------------ os rostos

def arruma(codigo): return "".join({"O": "0", "I": "1", "L": "1"}.get(c, c) for c in codigo.upper() if c.isascii() and c.isalnum())
def ramo(chave, pra): return hmac.digest(chave, pra.encode(), "sha256")
def chave_de(codigo, sal, voltas): return hashlib.pbkdf2_hmac("sha256", arruma(codigo).encode(), sal, voltas, 32)

def cifrar(claro, chave):
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
    iv = secrets.token_bytes(16); n = 16 - len(claro) % 16; c = Cipher(algorithms.AES(ramo(chave, "cifra")), modes.CBC(iv)).encryptor()
    b = b"CGROSTO1" + iv + c.update(claro + bytes([n]) * n) + c.finalize(); return b + hmac.digest(ramo(chave, "selo"), b, "sha256")

def ler_codigo(arq, novo):
    arq = pathlib.Path(arq or os.environ.get("CHUMBO_CODIGO_EM") or r"C:\Projetos\chumbo-claude\privado\codigo_dos_rostos.txt")
    if arq.resolve().is_relative_to(RAIZ) and not git("check-ignore", "--no-index", str(arq.resolve().relative_to(RAIZ).as_posix())).strip(): sys.exit(f"{arq} fica dentro do repositorio publico. Guarde o codigo fora dele.")
    if novo:
        if arq.exists(): arq.replace(arq.with_name(arq.stem + "_antigo.txt"))
        arq.parent.mkdir(parents=True, exist_ok=True); letras = "23456789ABCDEFGHJKMNPQRSTUVWXYZ"
        arq.write_text("-".join("".join(secrets.choice(letras) for _ in range(5)) for _ in range(4)) + "\n", encoding="utf-8"); print(f"codigo novo guardado em {arq}")
    if not arq.exists(): sys.exit(f"Nao achei o codigo dos rostos em {arq}. Rode com --novo-codigo pra criar, ou com --sem-rostos.")
    c = arq.read_text(encoding="utf-8-sig").strip()
    if len(arruma(c)) < 16: sys.exit("O codigo e curto demais. O pacote cifrado fica num lugar publico, entao precisa de 16 letras ou mais. Use --novo-codigo.")
    return c

def separar_rostos(completo, base, saida):
    """tira do pck completo o que e privado e diferente do que ja vai no base. Devolve os md5 do que saiu"""
    itens = ler_pck(completo); de = origens(completo, itens); priv = privados({f for f, _ in de.values()}); tem = {e[0]: e[3] for e in ler_pck(base)}
    leva = [e for e in itens if (de[e[0]][0] in priv or (e[0].startswith(".godot/imported/") and PRIVADO_IMPORTADO.search(e[0].rsplit("/", 1)[-1]))) and tem.get(e[0]) != e[3]]
    soltos = sorted({de[e[0]][0] for e in itens if e not in leva and e[0] not in tem and de[e[0]][1] != "motor"})
    if soltos: print(f"  aviso: {len(soltos)} arquivo(s) da pasta de trabalho nao estao no git nem na lista de privados, e ficam de fora: {', '.join(soltos[:6])}")
    if not leva: return []
    escrever_pck(saida, [(e[0], fatia(completo, e)) for e in leva]); return [e[3] for e in leva if e[2] and not e[0].endswith(".import")]

# ------------------------------------------------------------------ exportar

def godot(*a, pasta):
    g = os.environ.get("GODOT") or shutil.which("godot") or sys.exit("Aponte o Godot 4.8 na variavel GODOT")
    r = subprocess.run([g, "--headless", "--path", str(pasta), *map(str, a)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    return re.sub(r"\x1b\[[0-9;]*m", "", r.stdout)

def exportar_base(commit):
    """copia limpa do git, com importacao propria guardada entre uma versao e outra"""
    base = OBRA / "base"; git("worktree", "prune")
    if not (base / "project.godot").exists(): print("copiando o projeto do git (so na primeira vez)"); git("worktree", "add", "--force", "--detach", str(base), commit)
    git("checkout", "-q", "--force", "--detach", commit, pasta=base); git("clean", "-qfdx", "-e", "/.godot", pasta=base)
    cfg = base / "export_presets.cfg"; t = cfg.read_text(encoding="utf-8").replace("binary_format/embed_pck=true", "binary_format/embed_pck=false")
    # vazio, o Godot usa a versao do project.godot
    cfg.write_text(re.sub(r'(application/(?:file|product)_version)="[^"]*"', r'\1=""', t), encoding="utf-8")
    print("importando a copia limpa (demora na primeira vez)", flush=True); godot("--import", pasta=base)
    exe = OBRA / "saida" / EXE; shutil.rmtree(exe.parent, ignore_errors=True); exe.parent.mkdir(parents=True)
    print("exportando", flush=True); saiu = godot("--export-release", "Windows", exe, pasta=base)
    if not exe.exists() or not (exe.parent / PCK).exists(): sys.exit("A exportacao falhou:\n" + saiu[-1500:])
    return base, exe, exe.parent / PCK

def compilar_instalador(sai):
    d = RAIZ / "distribuicao"; csc = pathlib.Path(os.environ.get("WINDIR", r"C:\Windows")) / r"Microsoft.NET\Framework64\v4.0.30319\csc.exe"
    c = [str(csc), "/nologo", "/platform:x64", "/optimize+", f"/win32manifest:{d / 'Instalador.manifest'}"] if csc.exists() else ["mcs", "-langversion:5"]
    if not csc.exists() and not shutil.which("mcs"): sys.exit("Nao achei o compilador do .NET (csc.exe)")
    c += ["/target:winexe", f"/out:{sai}", f"/win32icon:{RAIZ / 'assets/interface/icone.ico'}"] + [f"/r:{x}.dll" for x in ("System", "System.Core", "System.Drawing", "System.Windows.Forms", "System.Web.Extensions", "System.Security")]
    c += [f"/resource:{a},{a.name}" for a in sorted((d / "arte").iterdir())] + [str(d / "Nucleo.cs"), str(d / "Instalador.cs")]
    r = subprocess.run(c, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if r.returncode: sys.exit("O instalador nao compilou:\n" + r.stdout.decode("utf-8", "replace"))
    return sai

def notas_de(versao):
    t = git("show", "HEAD:distribuicao/NOVIDADES.md"); m = re.search(rf"^## {re.escape(versao)}\b.*?\n(.*?)(?=^## |\Z)", t, re.M | re.S)
    if not m or not m[1].strip(): sys.exit(f"Escreva o que mudou em distribuicao/NOVIDADES.md, numa parte '## {versao}', e faca o commit.")
    return m[1].strip()

def manifesto_anterior(arq):
    if arq == "nenhum": return None
    if arq: return json.loads(pathlib.Path(arq).read_text(encoding="utf-8"))
    try:
        with urllib.request.urlopen(f"{SITE}/{REPO}/releases/latest/download/manifesto.json", timeout=60) as r: return json.loads(r.read())
    except urllib.error.HTTPError as e:
        if e.code == 404: return None
        raise

def sha_do(arq):
    with open(arq, "rb") as f: return hashlib.file_digest(f, "sha256").hexdigest()

def montar(pasta, versao, notas, exe, pck, rostos, codigo, velho, instalador):
    """rostos: caminho do rostos.pck aberto, ou None. Escreve blocos, instalador e manifesto na pasta"""
    pasta = pathlib.Path(pasta); shutil.rmtree(pasta, ignore_errors=True); pasta.mkdir(parents=True); tag = f"v{versao}"; m = Montagem(pasta, tag)
    if velho: m.herdar(velho)
    def le(arq, partes):
        with open(arq, "rb") as f:
            for a, n in partes: f.seek(a); yield f.read(n)
    arquivos = [{"nome": n, "tamanho": os.path.getsize(a), "sha256": sha_do(a), "pedacos": m.por(le(a, fatiar(a, marcos)))} for n, a, marcos in ((EXE, exe, ()), (PCK, pck, marcos_do_pck(pck)))]
    r = None
    if rostos:
        claro = pathlib.Path(rostos).read_bytes(); v = velho and velho.get("rostos"); chave = v and chave_de(codigo, base64.b64decode(v["sal"]), v["iteracoes"])
        conteudo = lambda k: ramo(ramo(k, "conteudo"), hashlib.sha256(claro).hexdigest()).hex()[:32]
        if v and ramo(chave, "prova").hex()[:32] == v["prova"] and v["conteudo"] == conteudo(chave) and all(p[0] in m.onde for p in v["pedacos"]):
            r = {**v, "pedacos": [[p[0], p[1], m.onde[p[0]][0], *m.onde[p[0]][1:]] for p in v["pedacos"]]}          # rosto igual e codigo igual: ninguem baixa de novo
            for p in r["pedacos"]:
                if p[2] not in m.blocos: m.blocos.append(p[2])
        else:
            sal = secrets.token_bytes(16); chave = chave_de(codigo, sal, VOLTAS); b = cifrar(claro, chave)
            r = {"nome": "rostos.cifrado", "tamanho": len(b), "sha256": hashlib.sha256(b).hexdigest(), "tamanho_aberto": len(claro), "sal": base64.b64encode(sal).decode(), "iteracoes": VOLTAS,
                 "prova": ramo(chave, "prova").hex()[:32], "conteudo": conteudo(chave), "pedacos": m.por(b[i:i + MAX] for i in range(0, len(b), MAX))}
    blocos = m.fecha()
    for a in arquivos + ([r] if r else []):
        for p in a["pedacos"]: p[2] = blocos.index(p[2])
    shutil.copyfile(instalador, pasta / INSTALADOR); iv = re.search(r'VERSAO = "([\d.]+)"', (RAIZ / "distribuicao/Instalador.cs").read_text(encoding="utf-8"))[1]
    j = {"formato": 1, "versao": versao, "tag": tag, "data": datetime.date.today().isoformat(), "notas": notas, "exe": EXE, "blocos": blocos, "arquivos": arquivos, "rostos": r,
         "instalador": {"versao": iv, "nome": INSTALADOR, "tamanho": os.path.getsize(instalador), "sha256": sha_do(instalador)}}
    texto = json.dumps(j, ensure_ascii=False, separators=(",", ":"))
    if codigo and (codigo in texto or arruma(codigo) in arruma(texto)): raise Barrado("BARRADO: o codigo dos rostos apareceu no manifesto ou nas notas")
    (pasta / "manifesto.json").write_text(texto, encoding="utf-8"); reler(pasta, j, velho)
    print(f"{tag}: {sum(a['tamanho'] for a in arquivos) / 1e6:.0f} MB de jogo em {sum(len(a['pedacos']) for a in arquivos)} pedacos. Novo pra subir: {m.novos / 1e6:.1f} MB. Aproveitado de release antigo: {m.reusados / 1e6:.0f} MB. Rostos: {'sim, %.1f MB' % (r['tamanho'] / 1e6) if r else 'nao'}")
    return j

def reler(pasta, j, velho):
    """le de volta o que vai subir, pra nunca publicar pedaco que nao abre. O que vem de release antigo tem que estar igual no manifesto de la"""
    aberto = {}; la = {(p[0], velho["blocos"][p[2]]["tag"], velho["blocos"][p[2]]["nome"], p[3], p[4]) for a in [*velho["arquivos"], *([velho["rostos"]] if velho.get("rostos") else [])] for p in a["pedacos"]} if velho else set()
    for a in j["arquivos"] + ([j["rostos"]] if j["rostos"] else []):
        for sha, tam, b, pos, tb in a["pedacos"]:
            bl = j["blocos"][b]
            if bl["tag"] != j["tag"]:
                if (sha, bl["tag"], bl["nome"], pos, tb) not in la: raise Barrado(f"referencia errada a {bl['tag']}/{bl['nome']}")
                continue
            f = aberto.get(b) or aberto.setdefault(b, open(pasta / bl["nome"], "rb")); f.seek(pos); d = f.read(tb)
            if hashlib.sha256(d if tb == tam else zlib.decompress(d, -15)).hexdigest() != sha: raise Barrado(f"pedaco estragado em {bl['nome']}")
    for f in aberto.values(): f.close()

def publicar(pasta, j, commit):
    gh = lambda *a, ok=False: subprocess.run(["gh", *map(str, a)], stdout=subprocess.PIPE, stderr=None if not ok else subprocess.DEVNULL, text=True, encoding="utf-8", check=not ok)
    if not git("branch", "-r", "--contains", commit).strip(): sys.exit("Este commit ainda nao esta no GitHub. Faca o push antes.")
    tag = j["tag"]; tem = lambda: json.loads(gh("release", "view", tag, "-R", REPO, "--json", "isDraft,assets", ok=True).stdout or "null"); r = tem()
    if r and not r["isDraft"]: sys.exit(f"{tag} ja foi publicada. Suba o numero em config/version, no project.godot.")
    nota = pasta / "notas.txt"; nota.write_text(j["notas"] + f"\n\nPra jogar: baixe só o {INSTALADOR} e abra. Os outros arquivos ele busca sozinho.\n", encoding="utf-8")
    # rascunho ate estar tudo la em cima: ninguem ve versao pela metade
    if not r: gh("release", "create", tag, "-R", REPO, "--draft", "--target", commit, "--title", f"Chumbo Grosso {j['versao']}", "--notes-file", nota)
    arqs = [pasta / b["nome"] for b in j["blocos"] if b["tag"] == tag] + [pasta / INSTALADOR, pasta / "manifesto.json"]
    if len(arqs) > 990: sys.exit("Passou de 990 arquivos no release")
    # bloco de tentativa anterior so fica se for identico; o GitHub guarda o sha256 de cada um
    la = {a["name"]: a for a in (r or {}).get("assets", [])}
    for a in arqs:
        igual = la.get(a.name, {}).get("digest") == "sha256:" + sha_do(a)
        print(f"  {a.name} ({a.stat().st_size / 1e6:.1f} MB)" + (" ja estava la" if igual else ""), flush=True)
        if not igual: gh("release", "upload", tag, a, "-R", REPO, "--clobber")
    la = {a["name"]: a["size"] for a in tem()["assets"]}; falta = [a.name for a in arqs if la.get(a.name) != a.stat().st_size]; sobra = set(la) - {a.name for a in arqs}
    if falta or sobra: sys.exit(f"O rascunho {tag} nao ficou certo (falta {falta}, sobra {sorted(sobra)}). Nada foi publicado; confira no GitHub e rode de novo.")
    gh("release", "edit", tag, "-R", REPO, "--draft=false", "--latest"); print(f"publicado: https://github.com/{REPO}/releases/tag/{tag}")

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for x in ("publicar", "so-instalador", "novo-codigo", "sem-rostos", "completo"): p.add_argument("--" + x, action="store_true")
    p.add_argument("--so-trava"); p.add_argument("--codigo-em"); p.add_argument("--anterior"); a = p.parse_args()
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(errors="replace")
    OBRA.mkdir(parents=True, exist_ok=True); (RAIZ / "build" / ".gdignore").touch()
    if a.so_trava: print(f"passou: {trava(a.so_trava, OBRA / 'base', git('rev-parse', 'HEAD', pasta=OBRA / 'base').strip())} arquivos conferidos contra o git"); return
    inst = compilar_instalador(OBRA / INSTALADOR); print(f"instalador: {inst}")
    if a.so_instalador: return
    try: import numpy, cryptography
    except ImportError: sys.exit("Falta biblioteca do Python. Rode: python -m pip install numpy cryptography")
    commit = git("rev-parse", "HEAD").strip(); versao = re.search(r'^config/version="([^"]+)"', git("show", "HEAD:project.godot"), re.M)[1]
    if not re.fullmatch(r"\d+\.\d+\.\d+", versao): sys.exit(f"config/version precisa ser no jeito 1.2.3 (esta {versao})")
    notas = notas_de(versao); solto = [l for l in git("status", "--porcelain", "--untracked-files=no").splitlines() if l]
    if solto: print(f"aviso: {len(solto)} arquivo(s) mudado(s) sem commit nao vao nesta versao:\n  " + "\n  ".join(solto[:8]))
    codigo = None if a.sem_rostos else ler_codigo(a.codigo_em, a.novo_codigo)
    projeto, exe, pck = exportar_base(commit); rostos, md5s = None, []
    if codigo:
        print("exportando os rostos", flush=True); completo = OBRA / "saida" / "completo.pck"; godot("--import", pasta=RAIZ); saiu = godot("--export-pack", "Windows", completo, pasta=RAIZ)
        if not completo.exists(): sys.exit("Nao saiu o pck com os rostos:\n" + saiu[-1500:])
        rostos = OBRA / "saida" / "rostos.pck"; md5s = separar_rostos(completo, pck, rostos)
        if not md5s: sys.exit("Nao achei rosto nenhum na pasta de trabalho. Rode o instalar.py da pasta privada, ou use --sem-rostos.")
        print("  no pacote: " + ", ".join(sorted({e[0].rsplit("/", 1)[-1][:-7] for e in ler_pck(rostos) if e[0].endswith(".import")})))
        completo.unlink()
    trava_exe(exe); print(f"trava dos rostos: {trava(pck, projeto, commit, rostos=md5s)} arquivos do pck conferidos contra o git, nenhum privado")
    velho = None if a.completo else manifesto_anterior(a.anterior)
    pasta = OBRA / f"v{versao}"; j = montar(pasta, versao, notas, exe, pck, rostos, codigo, velho, inst)
    if a.publicar: publicar(pasta, j, commit)
    else: print(f"pronto em {pasta}. Nada foi publicado; pra publicar, rode com --publicar")

if __name__ == "__main__": main()
