# Chumbo Grosso

Jogo de tiro em terceira pessoa com câmera lenta, na pegada do Max Payne 1 e 2, passado numa Goiânia de madrugada e chuva. Projeto de diversão, feito em Godot 4.8.

Por enquanto existe uma fase de teste, o Bar do Tonho, com inimigos chegando em ondas.

## Rodar

1. Baixe o [Godot 4.8](https://godotengine.org/download) (versão normal, sem .NET).
2. Abra o `project.godot` e aperte F5.

## Controles

| Tecla | Ação |
| --- | --- |
| WASD e mouse | andar e mirar |
| Botão esquerdo | atirar |
| Botão direito | mergulhar (segure pra ficar no chão atirando) |
| Espaço | rolar |
| Shift | ligar e desligar a câmera lenta |
| R | recarregar |
| F | tomar um cafezinho (recupera vida) |
| V | trocar a câmera de ombro |
| Esc | pausa, volume, sensibilidade e qualidade gráfica |

## Onde mexer

- **Sensação do jogo** (velocidade, pulo do mergulho, cadência, dano): constantes no topo de `scripts/jogador.gd`.
- **Força da câmera lenta**: `LENTO` e `VANTAGEM` em `scripts/tempo.gd`.
- **Inimigos**: `scripts/capanga.gd`.
- **Cenário**: `scripts/boteco.gd`, montado por código com as peças de `scripts/obra.gd`.
- **Gráfico**: `scripts/grafico.gd` (níveis de qualidade), `scripts/espelho.gd` (reflexo no chão), `scripts/desfoque.gd`.

## Gerar o executável

`godot --headless --export-release Windows build/ChumboGrosso.exe`

No PC o jogo usa o renderizador Forward+. No navegador ele cai sozinho pro modo Compatibility, que tem os mesmos materiais e versões mais simples da névoa e do desfoque.

## Recriar os arquivos gerados

Os scripts em `ferramentas/` geram as texturas, os sons e os personagens. Cada um explica no topo o que precisa receber.
