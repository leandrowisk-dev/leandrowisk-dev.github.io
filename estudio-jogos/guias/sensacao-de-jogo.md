# Sensação de jogo

Pontos de partida, para ajustar jogando. Não são medidas deste estúdio.

## Golpe
1. **Aviso:** o inimigo se arma e o jogador vê. Menos de 0,3 s é injusto; use o tempo real da
   animação (`impactos` em `dados/elenco.json`).
2. **Impacto:** no mesmo quadro, som, reação do alvo e tremor curto da câmera (`CameraJogo`).
   Congelar os dois por 0,05 a 0,08 s dá peso.
3. **Recuperação:** a janela em que quem atacou fica exposto. É ela que cria a decisão.

## Resposta ao jogador
- O personagem reage no quadro seguinte ao toque, nem que seja só virando.
- Guarde por 0,15 s o botão apertado durante outra ação e execute no fim dela.
- Mira perdoa: vire o golpe para o alvo mais perto no cone da frente (`alvo_a_frente`).
- A vida do jogador perdoa mais que a do inimigo; o jogador nunca pode achar que perdeu por azar.

## Leitura
- Três coisas se separam de relance: eu, o perigo e o prêmio.
- Vários inimigos: um ou dois atacam por vez, os outros cercam.
- Morrer mostra o motivo, e recomeçar leva menos de 2 segundos.

## Dificuldade
- A dificuldade sobe com situação nova, não só com mais vida.
- Depois de cada pico, um respiro.
- Meça com o robô: quantos golpes, quantos segundos, quanta vida sobra.
