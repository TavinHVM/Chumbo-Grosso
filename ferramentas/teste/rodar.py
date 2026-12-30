"""Testes do Chumbo Grosso num comando so. Funciona no Windows, no Linux e no Mac. So usa a biblioteca padrao do Python.

  python ferramentas/teste/rodar.py importa                                  importa os arquivos (rodar depois de mexer em asset)
  python ferramentas/teste/rodar.py confere                                  le todos os scripts e mostra erro de codigo
  python ferramentas/teste/rodar.py desempenho boteco                       mede a abertura em 1080p nas tres qualidades
  python ferramentas/teste/rodar.py fases                                    abre as sete fases sem tela e mostra erro
  python ferramentas/teste/rodar.py foto boteco "rua:0,9:0:0;bar:0,0:180:-3"   foto da camera do jogo. nome:x,z[,y]:guinada:inclinacao[:arma]
  python ferramentas/teste/rodar.py camera boteco "a:2,1.7,6:0,1,0:50"       foto com camera solta. nome:x,y,z:olha x,y,z:lente
  python ferramentas/teste/rodar.py elenco boteco capanga1,capanga5 2,0,0 2,1.6,4 35      gente parada dentro da fase, com a luz do lugar: quem, onde, camera, lente [altura do olhar, distancia, nome, arma]
  python ferramentas/teste/rodar.py sai [fases]                                abre com janela, troca de fase e fecha; pega congelamento que os robos (sem janela) nao pegam
  python ferramentas/teste/rodar.py partida                                   o Continuar devolve fase, ponto de volta e armas
  python ferramentas/teste/rodar.py tombo                                     nove fotos do tamandua da praca murchando
  python ferramentas/teste/rodar.py ponto boteco "a:2,1.7,6:0,1,0:50"        a mesma foto com uma coisa desligada por vez (luz, nevoa, clarao...), pra achar de onde vem um ponto estourado
  python ferramentas/teste/rodar.py robo hotel "x,y,z;x,y,z,e" --marco 1     robo anda pela rota, atira e aperta E onde tem ,e
  python ferramentas/teste/rodar.py voltas                                    pausa e recomeca de cada ponto das sete fases
  python ferramentas/teste/rodar.py caminho                                   a malha de caminho liga a rota inteira de cada fase?
  python ferramentas/teste/rodar.py grava [fase ...] --tam 960x540             o robo joga com a imagem ligada, tira foto o tempo todo (build/teste/grava) e anota defeito: camera atravessando, gente deslizando, inimigo que ve e nao atira
  python ferramentas/teste/rodar.py campanha                                  testa cada fase ate o quadrinho
  python ferramentas/teste/rodar.py partida                                  mede a fase 1 jogada em 1080p
  python ferramentas/teste/rodar.py robo_bar                                 joga a fase 1 inteira sozinho
  python ferramentas/teste/rodar.py robo_frigorifico                         joga a fase 4 pela rota pronta
  python ferramentas/teste/rodar.py pernas                                   mede pe torto e perna cruzada e tira a tira de fotos
  python ferramentas/teste/rodar.py dublagem                                  legenda, boca e grito acompanham o audio das vozes?
  python ferramentas/teste/rodar.py som                                      mede musica e chuva no menu, na rua, dentro e na pausa
  python ferramentas/teste/rodar.py armas "pistola,spas" "lado,perto"        fotos de estudio das armas
  python ferramentas/teste/rodar.py pegada "pistola,ak" mira                como o boneco segura cada arma. jeito: mira, andando, dupla, baixo
  python ferramentas/teste/rodar.py acoes "rola_dir,giro"                    folha de quadros do jogador: passo de lado, rolar, pulo, mergulho, levantar, guardar e sacar, recargas, mira pra cima e pra baixo
  python ferramentas/teste/rodar.py exporta                                  gera build/ChumboGrosso.exe

O Godot vem da variavel GODOT ou do PATH. As fotos saem em build/teste (fora do git).
Opcoes: --leve (renderizador simples, pra maquina sem placa de video), --tam 1600x900, --marco N (ponto de volta da fase), --tempo segundos."""
import os, shutil, subprocess, sys, argparse, pathlib, re
RAIZ = pathlib.Path(__file__).resolve().parents[2]; AQUI = RAIZ / "ferramentas" / "teste"; SAIDA = RAIZ / "build" / "teste"
TAM = "1280x720"
FASES = ["boteco", "estacao", "hotel", "frigorifico", "praca", "secretaria", "galeria"]
ROTA_FRI = "0,24;0,14;-19,2.4;-19.1,-1.5;-19,-8.4;-24.8,-9.5,E;-14.2,-8.7;-13,-3;-10,-3;-9.9,-9;-9.9,-13;-16,-21.3;-8,-14.5;-4,-14.5;2,-17;2.9,-29.4;5.5,-30.9,E;-8.5,-30.3;-7.8,-38.2,E;-7.8,-34.0,E;-7.8,-34.0,W13;-7.8,-36.4,E;-12,-36,W48;6.2,-30.4;6.2,-35;15.0,-36.8,E;19.2,-44.9,E;22,-45;24.5,-42;24.5,-32.5,4;24.2,-27,4;20.2,-21.8,4,W24;20.4,-20.2,4,E;24.2,-12.5,4;24.2,-10,4;25,-3,1.1;17.6,-3.8,1.1;20,-6.4,1.1;20,-1,1.1"

PERCURSOS = {
    "boteco": "3.75,5;0,1;-2.5,0.5;3,-1;6.6,-3.4;5.9,-8.4;-0.6,-12.4;-6,-14;-12,-11.4;-12,-6;-9.75,5,3.4;0.6,12.2;-14,12.4;-27,11;-40,13.6",
    "estacao": (
        "-0.3,9;-0.3,6;-0.3,3.5;0,1.4;0,-4;-5,-8.6;"
        "-6.4,-8.6;-8.5,-8.7;-8.6,-10.3;-8.6,-10.4,E;-12.7,-9.7;-12.7,-12.6;-12.4,-17;"
        "-12.3,-19.8;-7,-19.8;2.5,-19.8;2.8,-17.2;11,-15.4;17,-15.4;"
        "23.35,-14.4;23.35,-9;23.6,-5;24.6,-3,W9;26.6,-6;22.6,-1;"
        "24.3,1.2"
    ),
    "hotel": (
        "3,7;0,2;0,-1.2;-5.55,-2.6,E;-5.7,-4,E;-7.84,-3.52,E;"
        "0,-6;3.6,-10.6;3.6,-12.52,E;3.6,-12.55,11.5,W2;4.6,-9.5,11.5;-4,-9.5,11.5;"
        "-10.9,-8.6,11.5;-10.9,-6.6,11.5;-10.9,-4.3,11.5,W17;-11.8,-1.78,11.5,E;-11.8,-1.78,11.5,W32;-10.9,-6.6,11.5;"
        "-10.9,-9.5,11.5;4.5,-9.5,11.5;16.2,-10.2,11.5;16.2,-17.15,9.75;18.1,-17.15,9.75;17.6,-10.2,8;"
        "16.45,-8.28,8;13.36,-8.33,8;13.36,-12.2,8;7.76,-12.2,8;7.76,-9.5,8;5,-10.2,8;-2.4,-9.5,8;-2.5,-16.6,6.25;-5.8,-16.6,6.25;-5.8,-10.8,4.5;"
        "-2.6,-10.8,4.5;-2.6,-16.6,2.25;-5.8,-16.6,2.25;-5.8,-10.2;-2.6,-10.2;-2.6,-16.6,-2.5;"
        "-5.8,-16.6,-2.5;-5.8,-10.6,-5;0,-5.6,-5;2.4,-16.2,-5;2.4,-22.2,-5;10,-22.2,-5;"
        "16.6,-18.2,-5;16.6,-7.2,-5;16.6,-22,-5;2.4,-22.2,-5,W5;-9.3,-22.2,-5;-13.4,-15.8,-5;"
        "-13.4,-7.8,-2.5;-12.25,-1.75,-0.45,E;-12.25,-1.75,-0.45,W3;-13.4,4;-13.4,11.9"
    ),
    "praca": (
        "16,75;13.4,74.8;8,64;4.6,45.6;18,25.6;22.6,17.4;"
        "24.67,19.1,E;24,19.66,E;32,14;43,4;47.3,4;55.4,7.8;"
        "55.4,13.4,1.7;58.5,13.4,1.7;58.5,8,3.4;55,5,3.4;55.4,13.4,5.1;58.5,13.4,5.1;"
        "58.5,8,6.8;55,5,6.8;55.4,13.4,8.5;58.5,13.4,8.5;58.4,7.6,10.2;57,-4,10.2,E;"
        "55.9,-4.2,10.2;45.67,-2,10.2,W2;46.1,-2.15,10.2,E;46.1,-2.15,10.2,W9;57,13.6,8.5;55.4,13.2,8.5;"
        "55,7,6.8;58.5,7,6.8;58.5,13.3,5.1;55.4,13.3,5.1;55,7,3.4;58.5,7,3.4;"
        "58.5,13.3,1.7;55.4,13.3,1.7;55,7;47,4;43,4;28,-7;"
        "2,-13;-18,-23;-19,-40.6;-12,-40.6,2.6;-12,-39,2.6;-19,-39,5.2;"
        "-19,-40.6,5.2;-12,-40.6,7.6;-7,-40.6,7.6;-3.72,-47.6,7.6,E"
    ),
    "secretaria": (
        "0,-3.8,E;7.8,-4.4;10.6,-4.4;18.8,-8;19.2,-14.65,E;17,-7;"
        "10.6,-4.4;0,-3.9,E;0,-3.9,W2;0,-9,2.4;0,-12.8,4.2;5,-18,4.2;"
        "14,-18,4.2;15.15,-17.3,4.2,E;16,-21,4.2;18,-26,4.2;18,-32.8,2.1;14,-32.8,2.1;"
        "14,-26.6;18,-26.6;18,-32.8,-2.1;14,-32.8,-2.1;14.2,-25.6,-4.2;11,-16,-4.2,E;"
        "9,-22,-4.2;-3.86,-21.23,-4.2,E;-3.86,-21.23,-4.2,W3;-3.86,-21.23,-4.2,E;-4.35,-21.23,-4.2,W4;-4.35,-12,-4.2;"
        "-4.35,-10,-4.2;-4.8,-9,-4.2,E;-2,-8.2,-4.2,E"
    ),
    "galeria": (
        "-0.8,-7;0,-18;0,-27;-1,-30;-2,-42;1.5,-51;"
        "6,-54;13.1,-49.65,E;6,-54;1.2,-56;0,-66.9;0,-69;"
        "3,-71,-0.9;7.67,-73,-0.9,E;7.67,-73,-0.9,W3;7.67,-73,-0.9,E;2,-75,-0.9;-5,-76,-0.9;"
        "-9.46,-76.8,-0.9,E;-9.46,-76.8,-0.9,W3;-9.46,-76.8,-0.9,E;-7,-82,-0.9;-6.8,-86,-0.9,E;-6.8,-86,-0.9,W6;"
        "0,-88,-0.9;0,-93;0,-98;0,-101;0,-107;0,-114;"
        "0,-121,W8;0,-129;0,-133;0,-143.5"
    ),
}
DESTINOS = {"boteco": "lacre", "estacao": "hotel", "hotel": "frigorifico", "frigorifico": "praca", "praca": "secretaria", "secretaria": "galeria", "galeria": "fim"}

def godot():
    g = os.environ.get("GODOT") or shutil.which("godot") or shutil.which("godot4")
    if not g: sys.exit("Nao achei o Godot. Baixe o 4.8 em godotengine.org e aponte: GODOT=<caminho do executavel>")
    return g

def roda(args, tela=False, tempo=600, **amb):
    env = {**os.environ, "SEM_TELA_CHEIA": "1", "TAMANHO_FOTO": TAM, "SAIDA": SAIDA.as_posix(), **{k: str(v) for k, v in amb.items()}}
    cmd = [godot(), "--path", str(RAIZ), *args]
    if not tela: cmd.insert(1, "--headless")
    elif "--windowed" in cmd and not os.environ.get("NA_TELA"): cmd[1:1] = ["--position", "-6000,0"]      # a janela abre fora do monitor, pra nao atrapalhar quem esta usando o PC. NA_TELA=1 mostra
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
    # o Windows guarda o icone da barra de tarefas pelo nome e versao do jogo. Se o teste usa os mesmos, a barra decora o icone do Godot e mostra ele no jogo pronto
    (RAIZ / "override.cfg").write_text('[application]\nconfig/version="teste"\n', encoding="utf-8")
    s = lambda n: ["--fixed-fps", "60", "-s", str(AQUI / f"{n}.gd")]
    modo = ["--rendering-method", "gl_compatibility" if a.leve else "forward_plus", "--audio-driver", "Dummy", "--windowed", "--resolution", a.tam]
    cena = lambda n: f"res://cenas/{n}.tscn"
    t = a.teste; r = a.resto
    if t == "importa": print(limpo(roda(["--import"], tempo=a.tempo)) or "importado")
    elif t == "confere": print("\n".join(l for l in limpo(roda(["-s", str(AQUI / "confere.gd")], tempo=300)).splitlines() if "ERROR" in l or "error" in l.lower()) or "nenhum erro nos scripts")
    elif t == "desempenho":
        for f in r or FASES:
            if f not in FASES: p.error("fase desconhecida")
            dados = roda([*modo, "--disable-vsync", "-s", str(AQUI / "desempenho.gd")], True, a.tempo, FASE_MEDIR=f)
            print(limpo(dados), flush=True)
            if dados.count("AMOSTRA ") != 3 or "FALHA" in dados or "SCRIPT ERROR" in dados: sys.exit(1)
    elif t == "engasgo":
        for f in r or ["frigorifico"]: print(f, limpo(roda([*modo, "--disable-vsync", "-s", str(AQUI / "engasgo.gd")], True, 120, FASE_MEDIR=f)), flush=True)
    elif t == "cpu": print(limpo(roda([*modo, "--disable-vsync", "-s", str(AQUI / "cpu.gd")], True, 200, FASE_MEDIR=r[0])))
    elif t == "disseca": print(limpo(roda([*modo, "--disable-vsync", "-s", str(AQUI / "disseca.gd")], True, a.tempo, FASE_MEDIR=r[0], ONDE=r[1] if len(r) > 1 else "")))
    elif t == "fases":
        for f in r or FASES: print(f"{f}: " + ("\n".join(l for l in limpo(roda(["--quit-after", "200", cena(f)], tempo=300)).splitlines() if "ERROR" in l or "PASSOU" in l) or "ok"))
    elif t == "foto": print(limpo(roda([*modo, *s("foto_jogador")], True, a.tempo, CENA=cena(r[0]), POSES=r[1], MARCO=a.marco)))
    elif t == "camera": print(limpo(roda([*modo, *s("foto_livre")], True, a.tempo, CENA=cena(r[0]), FOTOS=r[1], SEMHUD=1, MARCO=a.marco)))
    elif t == "partida": print("\n".join(l for l in limpo(roda(["-s", str(AQUI / "partida_guardada.gd")], tempo=200, PARTIDA=(SAIDA / "partida_teste.cfg").as_posix())).splitlines() if "PARTIDA" in l or "FALHA" in l or "SCRIPT ERROR" in l) or "FALHA sem resposta")
    elif t == "sai":
        for f in r or FASES:
            d = roda([*modo, "-s", str(AQUI / "sai.gd")], True, 120, CENA=cena(f), CENA2=cena(DESTINOS[f]) if DESTINOS[f] in FASES else "", NIVEL=os.environ.get("NIVEL", "")); l = [x for x in d.splitlines() if x.startswith("SAI ")]; print(f, "ok" if "PASSOU DO TEMPO" not in d and l and "fechando" in l[-1] else "CONGELOU depois de: " + (l[-1] if l else "nada"), flush=True)
    elif t == "elenco": print(limpo(roda([*modo, *s("elenco_na_fase")], True, a.tempo, CENA=cena(r[0]), GENTE=r[1], ONDE=r[2], DE=r[3], LENTE=r[4], ALTO=r[5] if len(r) > 5 else "1.25", PASSO=r[6] if len(r) > 6 else ".75", NOME=r[7] if len(r) > 7 else "elenco", ARMA=r[8] if len(r) > 8 else "")))
    elif t == "tombo": print(limpo(roda([*modo, *s("tombo")], True, a.tempo)))
    elif t == "ponto": print(limpo(roda([*modo, *s("ponto_ruim")], True, a.tempo, CENA=cena(r[0]), FOTOS=r[1])))
    elif t == "robo": print(limpo(roda(s("robo"), tempo=a.tempo, CENA=cena(r[0]), ROTA=r[1], MARCO=a.marco)))
    elif t == "voltas":
        dados = roda(s("voltas"), tempo=a.tempo)
        (SAIDA / "voltas.log").write_text(dados, encoding="utf-8")
        print("\n".join(l for l in limpo(dados).splitlines() if "REVER" in l or "SCRIPT ERROR" in l or "FALHA" in l))
        if not re.search(r"PONTOS [1-9]\d* REVER 0", dados) or "SCRIPT ERROR" in dados or "FALHA" in dados:
            sys.exit(1)
    elif t == "campanha":
        falhas = []
        for f in r or FASES:
            if f not in FASES: p.error("fase desconhecida")
            roteiro = "robo_bar" if f == "boteco" else "robo_frigorifico"
            dados = roda(s(roteiro), tempo=a.tempo, CENA=cena(f), MARCO=0, CAMPANHA=1,
                         ROTA=PERCURSOS.get(f, ROTA_FRI), CODIGO="0715" if f == "estacao" else "")
            (SAIDA / f"campanha-{f}.log").write_text(dados, encoding="utf-8")
            fim = re.search(r"SAIU DA FASE quadro (\d+) quadrinho (\w+)", dados)
            avistados = len(re.findall(r"NASCEU NA VISTA", dados))
            if not fim or fim[2] != DESTINOS[f] or "SCRIPT ERROR" in dados or "FALHA" in dados:
                falhas.append(f)
                print(f"FALHA {f}", limpo(dados)[-450:], flush=True)
            else:
                print(f"{f} chegou a {fim[2]} no quadro {fim[1]}, aparições à vista {avistados}", flush=True)
        if falhas: sys.exit(1)
    elif t == "grava":
        # o robo joga com a imagem ligada, tira foto o tempo todo e anota o que parece defeito
        sys.path.insert(0, str(AQUI)); from folha import folha
        for f in r or FASES:
            onde = SAIDA / "grava" / f; shutil.rmtree(onde, ignore_errors=True); onde.mkdir(parents=True)
            dados = roda([*modo, "--disable-vsync", *s("robo_bar" if f == "boteco" else "robo_frigorifico")], True, a.tempo, CENA=cena(f), MARCO=a.marco, CAMPANHA=1,
                         ROTA=os.environ.get("SO_ESTA_ROTA") or PERCURSOS.get(f, ROTA_FRI), CODIGO="0715" if f == "estacao" else "", GRAVA=onde.as_posix())
            (onde / "robo.log").write_text(dados, encoding="utf-8"); n = folha(str(onde), str(SAIDA / "grava" / f"{f}.jpg"), 72, 6)
            fim = re.search(r"SAIU DA FASE quadro (\d+) quadrinho (\w+)", dados); achou = (onde / "achados.txt").read_text(encoding="utf-8") if (onde / "achados.txt").exists() else ""
            print(f"== {f}: {n} fotos, " + (f"chegou a {fim[2]}" if fim else "NAO CHEGOU AO FIM " + limpo(dados)[-300:])); print(achou, flush=True)
    elif t == "partida":
        dados = roda([*modo, "--disable-vsync", *s("partida")], True, a.tempo, MARCO=a.marco)
        print(limpo(dados))
        if "SAIU DA FASE" not in dados or "PARTIDA " not in dados or "SCRIPT ERROR" in dados: sys.exit(1)
    elif t == "robo_bar": print(limpo(roda(s("robo_bar"), tempo=a.tempo, MARCO=a.marco)))
    elif t == "robo_hotel": print(limpo(roda(s("robo_hotel"), tempo=a.tempo, CENA=cena("hotel"), ROTA=r[0], MARCO=a.marco)))
    elif t == "robo_frigorifico": print(limpo(roda(s("robo_frigorifico"), tempo=a.tempo, ROTA=r[0] if r else ROTA_FRI, MARCO=a.marco)))
    elif t == "acoes": print("\n".join(l for l in limpo(roda(["--rendering-method", "forward_plus", "--audio-driver", "Dummy", "--windowed", "--resolution", "640x480", *s("acoes")], True, a.tempo, QUAIS=r[0] if r else "")).splitlines() if "fez" not in l))
    elif t == "pernas": print("\n".join(l for l in limpo(roda(["--rendering-method", "gl_compatibility", "--audio-driver", "Dummy", "--windowed", "--resolution", "190x190", *s("pernas")], True, a.tempo)).splitlines() if "torto" in l or "ERROR" in l))
    elif t == "dublagem": print(roda(s("dublagem"), tempo=300))
    elif t == "som": print("\n".join(l for l in roda(s("som"), tempo=300).splitlines() if re.match(r"menu|depois|dentro|pausa|SCRIPT", l)))
    elif t == "armas": print(limpo(roda(["--rendering-method", "gl_compatibility" if a.leve else "forward_plus", "--audio-driver", "Dummy", "--windowed", "--resolution", "640x480", *s("fotos_armas")], True, a.tempo, ARMAS=r[0] if r else "", VISTAS=r[1] if len(r) > 1 else "")))
    elif t == "caminho":
        for f in r or FASES: print("\n".join(l for l in roda(s("caminho"), tempo=120, CENA=cena(f), ROTA=PERCURSOS.get(f, ROTA_FRI)).splitlines() if "CORTADO" in l or "CAMINHO" in l), flush=True)
    elif t == "semeia":
        for f in (r[0].split(",") if r else FASES):
            alvo = RAIZ / "assets" / "cenario" / f"{f}_objetos.json"
            if alvo.exists(): alvo.unlink()
            print(f, limpo(roda(s("semeia"), tempo=a.tempo, CENA=cena(f), ROTA=PERCURSOS.get(f, ROTA_FRI if f == "frigorifico" else ""), QUER=r[1] if len(r) > 1 else "40", ALVO=str(alvo), SEMENTE=r[2] if len(r) > 2 else "11")))
    elif t == "cabe": print(limpo(roda(s("cabe"), tempo=a.tempo, CENA=cena(r[0]), LISTA=r[1])))
    elif t == "rostos": print(limpo(roda([*modo, *s("rostos")], True, a.tempo, GENTE=r[0], PERTO=r[1] if len(r) > 1 else "1")))
    elif t == "assenta":
        for f in (r or FASES): print(f, limpo(roda(s("quieto"), tempo=a.tempo, CENA=cena(f), GRAVA=str(RAIZ / "assets" / "cenario" / f"{f}_objetos.json"))).splitlines()[-1])
    elif t == "quieto": [print(f, limpo(roda(s("quieto"), tempo=a.tempo, CENA=cena(f)))) for f in (r or FASES)]
    elif t == "ferida": print(limpo(roda([*modo, *s("ferida")], True, a.tempo, CENA=cena(r[0]), QUEM=r[1] if len(r) > 1 else "0")))
    elif t == "pegada": print(limpo(roda([*modo, *s("pegada")], True, a.tempo, ARMAS=r[0] if r else "", JEITO=r[1] if len(r) > 1 else "")))
    elif t == "exporta":
        exe = RAIZ / "build" / "ChumboGrosso.exe"; exe.unlink(missing_ok=True); saiu = roda(["--export-release", "Windows", str(exe)], tempo=1800)
        print(f"pronto: {exe} ({exe.stat().st_size / 1e6:.0f} MB)" if exe.exists() else limpo(saiu))
    else: p.error("teste desconhecido")
    if t in ("foto", "camera", "pernas", "armas", "pegada"): print("fotos em", SAIDA)
main()
