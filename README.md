<p align="center"><img src="assets/interface/titulo.png" alt="Chumbo Grosso" width="640"></p>

<p align="center">Tiro em terceira pessoa com câmera lenta. Goiânia, dezembro de 1994, madrugada de chuva.</p>

<p align="center"><a href="https://github.com/TavinHVM/Chumbo-Grosso/releases/latest"><b>Baixar pra Windows</b></a></p>

![O Bar do Tonho visto da rua](imagens/bar.jpg)

Guto Martins fechava baú de caminhão com lacre de chumbo. Seis anos atrás o irmão parou no posto e disse que tinha alguma coisa batendo lá atrás. Guto lacrou sem abrir, e depois enterrou um caixão fechado. Nesta madrugada o telefone toca.

## Jogar

1. Baixe o `Instalar-Chumbo-Grosso.exe` na [última versão](https://github.com/TavinHVM/Chumbo-Grosso/releases/latest) e abra.
2. O Windows pode mostrar um aviso azul, porque o programa não tem assinatura paga. Clique em **Mais informações** e em **Executar assim mesmo**.
3. Pronto. Quando sair versão nova, o próprio jogo avisa e baixa só o que mudou.

Precisa de Windows 10 ou 11 de 64 bits e uma placa de vídeo com Vulkan. São sete fases, perto de uma hora.

| | |
| --- | --- |
| ![Tiroteio em câmera lenta](imagens/lenta.jpg) | ![Estação Ferroviária](imagens/estacao.jpg) |
| ![Hotel Beira-Mar](imagens/hotel.jpg) | ![Frigorífico Boi Sereno](imagens/frigorifico.jpg) |

## Controles

Todas as teclas mudam nas opções.

| Tecla | O que faz |
| --- | --- |
| WASD e mouse | andar e mirar |
| Botão esquerdo | atirar |
| Botão direito | câmera lenta |
| Shift | mergulhar atirando (segure pra ficar no chão) |
| Espaço | pular parado, rolar andando |
| Ctrl | agachar |
| E | usar, ler, falar |
| F | bater |
| R | recarregar |
| G | tomar um café, que devolve vida |
| Q | roda de armas (escolha com o mouse ou com a rodinha) |
| 1 a 6, rodinha | trocar de arma |
| X | guardar ou puxar a arma |
| C | luneta do rifle |
| V | trocar a câmera de ombro |

## Abrir o projeto

Feito em [Godot 4.8](https://godotengine.org/download), versão normal, sem .NET. Abra o `project.godot` e aperte F5. A primeira abertura demora alguns minutos importando as texturas.

- `scripts/`: o jogo. Um arquivo por fase, mais o jogador, os inimigos, as armas e a tela.
- `shaders/`: o visual, da chuva no chão ao preto e branco da câmera lenta.
- `ferramentas/`: os programas em Python que modelam e iluminam cada fase, geram som, textura e gente, e testam tudo sozinhos. Pra criar uma fase, comece em [`docs/COMO_FAZER_FASE.md`](docs/COMO_FAZER_FASE.md).
- `distribuicao/`: o instalador.

Alguns personagens têm o rosto de gente de verdade, que emprestou a cara de propósito. Esses arquivos não ficam aqui: no lugar deles entram figurantes.

O que veio de fora, com autor e licença, está em [`LICENCAS.md`](LICENCAS.md).

Lugares reais, gente e empresas inventadas.
