class_name MundoCoberto
extends RefCounted
## Uma tela que tapa tudo: o mundo por baixo não se desenha, e as memórias em que se desenhava são soltas (na tela de um computador,
## perto de 20 MB). Quem as solta é a mudança de nitidez; com o 3D desligado, a Godot só as volta a criar no primeiro quadro do mundo.

## A menor nitidez que a Godot aceita: só serve para soltar, nunca se vê.
const SOLTO := 0.1


static func cobrir(janela: Viewport) -> void:
	janela.disable_3d = true
	janela.scaling_3d_scale = SOLTO


## `escala` = a nitidez com que o mundo volta.
static func descobrir(janela: Viewport, escala := 1.0) -> void:
	janela.scaling_3d_scale = escala
	janela.disable_3d = false
