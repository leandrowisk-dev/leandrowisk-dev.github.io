extends Node
## Quadro de avisos do jogo. Quem faz acontecer emite; quem se interessa escuta.
## Assim o HUD, o som e as fases não precisam conhecer uns aos outros.

@warning_ignore_start("unused_signal")
signal golpe_acertou(quem: Node3D, alvo: Node3D, dano: int)
signal personagem_morreu(quem: Node3D)
signal jogo_salvo

# pedidos do jogador (botões da tela)
signal botao_apertado(acao: String)

# partida
signal partida_comecou(calor: int, maximo: int)
signal venceu(resumo: Dictionary)
signal perdeu(quem: String)

# Venâncio
signal calor_mudou(calor: int, maximo: int)
signal venancio_ferido(quanto: int)
signal contas_mudaram(ocupadas: int)
## O que dá para fazer agora: a tela apaga os botões que não servem.
signal opcoes_mudaram(erguer: bool, colher: bool)
signal recusou(acao: String)
signal golpe_no_ar(quem: Node3D)
signal tocou_campainha(onde: Vector3)
signal lacaio_erguido(onde: Vector3)
signal chamado_falhou(onde: Vector3)
signal calor_colhido(de: Vector3, quanto: int)

# vila
signal grupo_percebeu(id: String)
signal lamina_presa(onde: Vector3)
signal golpe_na_lamina_presa(onde: Vector3)
signal tranqueira_abriu(id: String)
