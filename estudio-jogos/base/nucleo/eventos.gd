extends Node
## Quadro de avisos do jogo. Quem faz acontecer emite; quem se interessa escuta.
## Assim o HUD, o som e as fases não precisam conhecer uns aos outros.

@warning_ignore_start("unused_signal")
signal golpe_acertou(quem: Node3D, alvo: Node3D)
signal personagem_morreu(quem: Node3D)
signal jogo_salvo
