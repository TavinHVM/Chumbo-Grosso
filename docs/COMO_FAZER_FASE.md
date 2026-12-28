# Como fazer uma fase

Uma fase tem três partes: o cenário (Blender por código), o roteiro (GDScript) e o teste. Exemplo bom pra copiar o jeito: a Estação (`ferramentas/est_*.py`, `scripts/estacao.gd`, `cenas/estacao.tscn`).

## 1. Cenário
- Arquivos novos `ferramentas/<sigla>_*.py`, ligados em `PARTES`, `SOLTOS`, `CHAO`, `OLHOS` no fim de `ferramentas/gerar_fase.py`. Material novo sempre no FIM da tabela `MAT`.
- Leia antes: `gerar_fase.py`, `malha.py`, `comum_rua.py` (carro, poste, caixote, freezer, tambor, saco, jornal, árvore, prédios...), `est_pecas.py` e `est_luz.py`. Use o que já existe e só modele o que falta.
- Metros. X pra direita, Z pra frente, Y pra cima. Pé-direito 3 a 4 m, porta 1,2 m de vão, corredor 1,8 m ou mais (a câmera fica atrás do ombro).
- `muro()` já faz parede com vãos, os dois lados e colisão. `sol()`/`cil()` anotam colisão, `lamp()` anota luz: `viva=True` = calculada no jogo com sombra (no máximo 1 a 2 por cômodo, nas que dão o clima), senão vai assada; `gente` = quanto dessa luz assada acende nos bonecos (0,3 a 1,2).
- Face tem lado: a de trás é invisível. Rode `confere` e olhe tudo que ele listar em volta de onde se anda.
- Texto 3D em objeto repetido pesa: use figura em PNG (`fig`). Meta: glb da fase até 35 MB.
- Assar: `/home/claude/lab/gb.sh <fase> rapido` pra ver (1 a 4 min), `medio` só no final (5 a 17 min). Depois `godot --headless --path . --import`. O assador é nosso (`ferramentas/luz.cpp`, radiosidade com Embree): grava em `assets/cenario/luz/` o mapa de luz, a direção, o chão, a grade de sondas (luz de gente e coisa solta) e `_tapa.bin` (parede que esconde o que está atrás).
- Fresta: `python3.13 ferramentas/gerar_fase.py <fase> <fontes> rapido frestas` solta raios de onde se anda e diz por onde dá pra ver o vazio. `confere` faz o mesmo com face virada.
- Textura é foto CC0 (Poly Haven e ambientCG) tratada por `ferramentas/texturas_de_foto.py`; folha de árvore em `folhas_de_foto.py`. Textura nova: conferir no `.import` se saiu com `compress/mode=2` e mipmap, senão gasta memória e cintila de longe.
- Pano e papel de dois lados: use `dois_lados()`, nunca duas faces à mão, senão a frente afunda no verso e assa preta.
- Nada de caixa pelada. Quina com chanfro, rodapé, moldura, cano, fio, infiltração, papel no chão, objeto com história. Repetição se nota: varie giro, altura e estado.
- Clima: noite, chuva, cor de filme: luz quente dentro, azul fora, um vermelho ou amarelo forte por cena. Cada cômodo tem um ponto de luz que manda no olhar e aponta o caminho.
- Espaço: o dono reclamou que os mapas eram PEQUENOS. Faça grande, com cômodos que se ligam em volta (mais de um caminho), janela que mostra onde se vai chegar, pelo menos dois andares ou desníveis onde a história pede, e coisa pra ver além dos muros (o céu e a cidade ao longe já vêm prontos em `clima()`).

## 2. Roteiro (`extends Fase`)
Funções prontas em `scripts/fase.gd`:
- `clima(3.2, z_da_chuva, lua, giro_da_cidade)`, `carregar("<fase>")`, `piso()`, `porta(pos, giro, trancada, peca)`, `chuva()`, `sonda()` (reflexo, uma por cômodo grande), `solido()`.
- `gatilho(centro, tamanho, faz, numero)`: roda uma vez; com número vira ponto de volta (`marco`). Lista `VOLTA` + `nascimento()`.
- `por_capanga(pos, giro_rad, tipo 0..8, de_paz, arma, vida)`, `chegando([lugares], quantos, tipos)`, `armas_da_turma = ["pistola","pistola","revolver"]`, `onda_limpa()` é chamada quando cai o último vivo.
- `travado(pos, giro, tipo, jeito, corpo, importante)`: jeito EM_PE, SENTADO, CAIDO, NORMAL. `importante` = frase da tela de derrota se ele morrer.
- `conversa([[texto, segundos], ...], no_fim)`, `papo([capangas], falas)` (conversa ouvida de longe, para se perceberem), `tela.narrar(texto, segundos)`, `tela.onda("Objetivo")`.
- `usavel(pos, "Abrir a gaveta", faz, raio, repete)` (tecla E; devolve ficha com `["ligado"]`), `bilhete(pos, titulo, corpo, giro, depois)`, `segredo(pos, texto, "0715", acertou, errou)`, `arma_no_chao(tipo, pos, giro)`, `cafezinho(pos)`, `apagao(true/false, [luzes que ficam])`, `depois(seg, faz)`, `ir_para_fase("quadrinho:<nome>")`.
- `quem_joga()` "guto" ou "celine"; `bagagem()` as armas que já traz.
- Armas: pistola, revolver, doze, metralha, machete, thompson, aguia, spas, ak, awm, m4 (as novas entram na tabela `scripts/armas.gd`).
- Narração não atropela conversa: use `conversa` pra sequência. Fala de no máximo duas linhas.

- `por_capanga(...)` devolve o boneco: `c.gesto_fixo = "fala1"`, `c.ronda = [p1, p2]`, `c.vista`, `c.ouvido`, `c.caiu.connect(...)`. Tipos 9 a 12 tamanduás, 13 bruto, 14 e 15 guardas.
- `filmar([{"de", "ate", "pra", "lente", "torce", "rola", "dur", "fala", "folga", "faz"}], no_fim)`: cena em tempo real. `pra` aceita ponto ou Boneco; `lente` aceita número ou [de, até].
- Fase aberta: `celula = 0.2` e `raio_de_andar = 0.4` antes de carregar. Luz do json fica com `get_meta("nota")`.
- Som novo em `assets/sons/<nome>.wav` toca direto com `Som.em("<nome>", pos)`.

## 3. Teste
- `robo.sh <fase> <marco> "x,y,z;x,y,z,e"` anda com altura, aperta E e fala o que apareceu na tela.
- `CENA=res://cenas/x.tscn ROTA="x,z;x,z" MARCO=0 godot --headless --path . --fixed-fps 60 -s /home/claude/lab/percurso.gd`: robô anda pelos pontos, atira e diz onde ficou preso. Tem que ir do começo ao fim e sair da fase.
- `CENA=... POSES="nome:x,z:guinada_graus:inclinacao" M=gl_compatibility /home/claude/lab/jogo.sh 960 540` tira foto da câmera do jogo em `/home/claude/lab/j_<nome>.png` (guinada 0 olha pra -Z). Sem `M=` sai na qualidade máxima, mas leva 1 a 2 min por foto. `CENA=... FOTOS="nome:cam:alvo:lente;..." /home/claude/lab/fc.sh 960 540` = câmera livre, em `f_<nome>.png`.
- OLHE as fotos. Pergunta de cada uma: dá pra saber onde estou, pra onde vou e o que aconteceu aqui? Parece lugar ou caixa? Refaça o que estiver medíocre.
- Máquina com 2 núcleos dividida com outras pessoas: tudo que for pesado com `flock /tmp/pesado.lock` (os scripts `gb.sh` e `jogo.sh` já usam). Comando de mais de 10 min em segundo plano. Nunca mate processo dos outros.

## Texto
Português do Brasil, sem travessão, frase curta e concreta. Personagem, empresa e marca inventados; rua e praça podem ser reais. Nada tirado do Max Payne.
