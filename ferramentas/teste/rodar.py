"""Testes do Chumbo Grosso num comando so. Funciona no Windows, no Linux e no Mac. So usa a biblioteca padrao do Python.

  python ferramentas/teste/rodar.py importa                                  importa os arquivos (rodar depois de mexer em asset)
  python ferramentas/teste/rodar.py confere                                  le todos os scripts e mostra erro de codigo
  python ferramentas/teste/rodar.py fases                                    abre as sete fases sem tela e mostra erro
  python ferramentas/teste/rodar.py foto boteco "rua:0,9:0:0;bar:0,0:180:-3"   foto da camera do jogo. nome:x,z[,y]:guinada:inclinacao[:arma]
  python ferramentas/teste/rodar.py camera boteco "a:2,1.7,6:0,1,0:50"       foto com camera solta. nome:x,y,z:olha x,y,z:lente
  python ferramentas/teste/rodar.py robo hotel "x,y,z;x,y,z,e" --marco 1     robo anda pela rota, atira e aperta E onde tem ,e
  python ferramentas/teste/rodar.py robo_bar                                 joga a fase 1 inteira sozinho
  python ferramentas/teste/rodar.py robo_frigorifico                         joga a fase 4 pela rota pronta
  python ferramentas/teste/rodar.py pernas                                   mede pe torto e perna cruzada e tira a tira de fotos
  python ferramentas/teste/rodar.py som                                      mede musica e chuva no menu, na rua, dentro e na pausa
  python ferramentas/teste/rodar.py armas "pistola,spas" "lado,perto"        fotos de estudio das armas
  python ferramentas/teste/rodar.py exporta                                  gera build/ChumboGrosso.exe

O Godot vem da variavel GODOT ou do PATH. As fotos saem em build/teste (fora do git).
Opcoes: --leve (renderizador simples, pra maquina sem placa de video), --tam 1600x900, --marco N (ponto de volta da fase), --tempo segundos."""
import os, shutil, subprocess, sys, argparse, pathlib, re
RAIZ = pathlib.Path(__file__).resolve().parents[2]; AQUI = RAIZ / "ferramentas" / "teste"; SAIDA = RAIZ / "build" / "teste"
TAM = "1280x720"
FASES = ["boteco", "estacao", "hotel", "frigorifico", "praca", "secretaria", "galeria"]
ROTA_FRI = "0,24;0,14;-19,2.4;-19.1,-1.5;-19,-8.4;-24.8,-9.5,E;-14.2,-8.7;-13,-3;-10,-3;-9.9,-9;-9.9,-13;-16,-21.3;-8,-14.5;-4,-14.5;2,-17;2.9,-29.4;5.5,-30.9,E;-8.5,-30.3;-7.8,-38.2,E;-7.8,-34.0,E;-7.8,-34.0,W13;-7.8,-36.4,E;-12,-36,W48;6.2,-30.4;6.2,-35;15.0,-36.8,E;19.2,-44.9,E;22,-45;24.5,-42;24.5,-32.5,4;24.2,-27,4;20.2,-21.8,4,W14;20.4,-20.2,4,E;24.2,-12.5,4;24.2,-10,4;25,-3,1.1;17.6,-3.8,1.1;20,-6.4,1.1;20,-1,1.1"

def godot():
    g = os.environ.get("GODOT") or shutil.which("godot") or shutil.which("godot4")
    if not g: sys.exit("Nao achei o Godot. Baixe o 4.8 em godotengine.org e aponte: GODOT=<caminho do executavel>")
    return g

def roda(args, tela=False, tempo=600, **amb):
    env = {**os.environ, "SEM_TELA_CHEIA": "1", "SAIDA": SAIDA.as_posix(), **{k: str(v) for k, v in amb.items()}}
    cmd = [godot(), "--path", str(RAIZ), *args]
    if not tela: cmd.insert(1, "--headless")
    elif sys.platform.startswith("linux") and not os.environ.get("DISPLAY") and shutil.which("xvfb-run"):
        cmd = ["xvfb-run", "-a", "-s", f"-screen 0 {TAM}x24", *cmd]
    try: r = subprocess.run(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", timeout=tempo); return r.stdout
    except subprocess.TimeoutExpired as e:
        t = e.stdout or ""; t = t if isinstance(t, str) else t.decode("utf-8", "replace"); return t + f"\nPASSOU DO TEMPO ({tempo} s)"

def limpo(t):
    """tira o falatorio do motor; erro repetido aparece uma vez com a conta"""
    t = re.sub(r"\x1b\[[0-9;]*m", "", t); conta = {}; fora = re.compile(r"^\[ *(\d+%|DONE) *\]|^Godot Engine|^\s*$|leaked|resources still|^\s+at:|^\s+GDScript|^\s+\[|vsync|OpenGL API|Vulkan \d|precision")
    for l in t.splitlines():
        if not fora.search(l): conta[l] = conta.get(l, 0) + 1
    return "\n".join((f"{n}x " if n > 1 else "") + l for l, n in conta.items())

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("teste"); p.add_argument("resto", nargs="*"); p.add_argument("--leve", action="store_true"); p.add_argument("--tam", default="1280x720"); p.add_argument("--marco", default="0"); p.add_argument("--tempo", type=int, default=900)
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(errors="replace")   # janela do Windows sem acento nao derruba o teste
    a = p.parse_args(); global TAM; TAM = {"pernas": "190x190", "armas": "640x480"}.get(a.teste, a.tam); SAIDA.mkdir(parents=True, exist_ok=True); (RAIZ / "build" / ".gdignore").touch()
    s = lambda n: ["--fixed-fps", "60", "-s", str(AQUI / f"{n}.gd")]
    modo = ["--rendering-method", "gl_compatibility" if a.leve else "forward_plus", "--audio-driver", "Dummy", "--windowed", "--resolution", a.tam]
    cena = lambda n: f"res://cenas/{n}.tscn"
    t = a.teste; r = a.resto
    if t == "importa": print(limpo(roda(["--import"], tempo=a.tempo)) or "importado")
    elif t == "confere": print("\n".join(l for l in limpo(roda(["-s", str(AQUI / "confere.gd")], tempo=300)).splitlines() if "ERROR" in l or "error" in l.lower()) or "nenhum erro nos scripts")
    elif t == "fases":
        for f in r or FASES: print(f"{f}: " + ("\n".join(l for l in limpo(roda(["--quit-after", "200", cena(f)], tempo=300)).splitlines() if "ERROR" in l or "PASSOU" in l) or "ok"))
    elif t == "foto": print(limpo(roda([*modo, *s("foto_jogador")], True, a.tempo, CENA=cena(r[0]), POSES=r[1], MARCO=a.marco)))
    elif t == "camera": print(limpo(roda([*modo, *s("foto_livre")], True, a.tempo, CENA=cena(r[0]), FOTOS=r[1], SEMHUD=1, MARCO=a.marco)))
    elif t == "robo": print(limpo(roda(s("robo"), tempo=a.tempo, CENA=cena(r[0]), ROTA=r[1], MARCO=a.marco)))
    elif t == "robo_bar": print(limpo(roda(s("robo_bar"), tempo=a.tempo, MARCO=a.marco)))
    elif t == "robo_hotel": print(limpo(roda(s("robo_hotel"), tempo=a.tempo, CENA=cena("hotel"), ROTA=r[0], MARCO=a.marco)))
    elif t == "robo_frigorifico": print(limpo(roda(s("robo_frigorifico"), tempo=a.tempo, ROTA=r[0] if r else ROTA_FRI, MARCO=a.marco)))
    elif t == "pernas": print("\n".join(l for l in limpo(roda(["--rendering-method", "gl_compatibility", "--audio-driver", "Dummy", "--windowed", "--resolution", "190x190", *s("pernas")], True, a.tempo)).splitlines() if "torto" in l or "ERROR" in l))
    elif t == "som": print("\n".join(l for l in roda(s("som"), tempo=300).splitlines() if re.match(r"menu|depois|dentro|pausa|SCRIPT", l)))
    elif t == "armas": print(limpo(roda(["--rendering-method", "gl_compatibility" if a.leve else "forward_plus", "--audio-driver", "Dummy", "--windowed", "--resolution", "640x480", *s("fotos_armas")], True, a.tempo, ARMAS=r[0] if r else "", VISTAS=r[1] if len(r) > 1 else "")))
    elif t == "exporta":
        exe = RAIZ / "build" / "ChumboGrosso.exe"; exe.unlink(missing_ok=True); saiu = roda(["--export-release", "Windows", str(exe)], tempo=1800)
        print(f"pronto: {exe} ({exe.stat().st_size / 1e6:.0f} MB)" if exe.exists() else limpo(saiu))
    else: p.error("teste desconhecido")
    if t in ("foto", "camera", "pernas", "armas"): print("fotos em", SAIDA)
main()
