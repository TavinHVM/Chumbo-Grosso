# Lançar o jogo pros amigos

## O que o amigo faz
1. Abre a página de releases do repositório e baixa só o `Instalar-Chumbo-Grosso.exe`. Os outros arquivos da lista são pedaços do jogo que o instalador busca sozinho.
2. Abre o arquivo. Como o instalador não tem assinatura paga, o Windows deve mostrar uma tela azul, "O Windows protegeu o computador". Clique em **Mais informações** e depois em **Executar assim mesmo**. O navegador também pode perguntar se quer manter o arquivo: mantenha.
3. Clica em Instalar. Se recebeu um código do Gustavo, clica antes em **Tenho um código** e cola. Dá pra pôr depois: no menu do jogo, Procurar atualização.
4. Joga pelo atalho. Toda vez que abre, o atalho olha por até 3 segundos se saiu versão nova. Se saiu, mostra o que mudou e baixa só a diferença. Sem internet, abre o jogo direto.

Não pede administrador. Fica em `%LOCALAPPDATA%\Programs\Chumbo Grosso` e sai por Aplicativos instalados, que pergunta se apaga as partidas salvas.

Precisa de Windows 10 ou 11 de 64 bits e uns 2 GB livres. Pra atualizar, o mesmo tanto livre: a versão nova é montada ao lado e só entra no lugar da antiga depois de conferida.

## Lançar uma versão
Uma vez só, no PC: Godot 4.8 com os modelos de exportação, `GODOT` apontando pra ele, `gh auth login` e `python -m pip install numpy cryptography`.

1. Suba o número em `config/version`, no `project.godot`. É o único lugar.
2. Escreva o que mudou em `NOVIDADES.md`, numa parte com o mesmo número. Cabem umas cinco linhas na janela.
3. Commit e push. Vale o que está no commit, não o que está solto na pasta.
4. `python ferramentas/lanca.py` prepara tudo em `build/lanca/vX.Y.Z` sem publicar.
5. `python ferramentas/lanca.py --publicar` prepara e publica. Fica em rascunho até todos os arquivos subirem, então ninguém pega versão pela metade. Se cair no meio, rode de novo.

Mexeu em `Nucleo.cs` ou `Instalador.cs`? Suba também o `VERSAO` no começo da classe `Programa`. É por ele que os instalados se trocam.

**Não apague releases antigos.** O novo aponta pros pedaços que não mudaram, lá nos antigos. Se precisar apagar, publique antes uma versão com `--completo`.

## Os rostos
O repositório e os releases são públicos, então o jogo vai com rostos genéricos. Os de verdade vão num pacote cifrado que só abre com o código.

- Na primeira vez: `python ferramentas/lanca.py --novo-codigo`. O código fica em `C:\Projetos\chumbo-claude\privado\codigo_dos_rostos.txt`. Mande pros amigos por mensagem, nunca por aqui.
- Quem tem o código abre o pacote. Se ele vazar, rode `--novo-codigo` de novo e publique outra versão. Isso protege daí pra frente: o pacote dos releases antigos continua abrindo com o código velho, a não ser que você apague esses releases (depois de um `--completo`).
- O `lanca.py` se recusa a publicar se achar no jogo aberto qualquer coisa que não seja idêntica ao que já está no git. Ele não olha só o nome: segue o hash do arquivo do git até o que o Godot pôs no pck.

## Por que o pck é cortado assim
O pck é um arquivo só, com uns 3.200 dentro. Medido entre duas versões de verdade do dia 29/12 (`7d2e9cd` pra `b0badcc` mais o instalador):

| Corte | Baixa pra atualizar | Pedaços |
| --- | ---: | ---: |
| a cada 1 MB, cego | 1.374 MB | 1.311 |
| um por arquivo de dentro | 17,7 MB | 539 |
| o que usamos | 19,1 MB | 25 |

Um arquivo que cresce empurra todos os outros, e o corte cego perde tudo dali pra frente. O nosso começa um pedaço em cada arquivo grande e, no resto, corta onde o próprio conteúdo manda (entre 256 KB e 4 MB). Fica quase tão justo quanto cortar arquivo por arquivo, com vinte vezes menos pedaço pra pedir.

## Testar
```
python ferramentas/teste/prova_lanca.py         a trava dos rostos (rode o lanca.py antes)
python ferramentas/teste/prova_instalador.py    baixar, retomar, conferir, trocar, código, desinstalar
```
Pra ver a janela sem publicar nada:
```
python ferramentas/teste/prova_instalador.py servir build/lanca
build\lanca\Instalar-Chumbo-Grosso.exe --base http://127.0.0.1:8994 --raiz C:\Projetos\teste-cg --escala 150
```
Outros comandos do instalador: `--procurar` abre já procurando, `--silencioso` instala ou atualiza sem janela, `--desinstalar` tira.
