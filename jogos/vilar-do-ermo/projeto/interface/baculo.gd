class_name Baculo
extends Control
## O ferro que junta a luta numa peça só, igual para todas as classes: a haste sai da ponta (onde encaixa o remate da classe), passa pelos globos e chega a Atacar; dela sobe a volta que liga
## as habilidades. Desenha-se por baixo de tudo, a partir do lugar onde o HUD pôs cada coisa: muda de lado e de tamanho com elas.

## Grossura da haste e do elo, no desenho.
const HASTE := 23.0
const ELO := 13.0

## Os centros, na ordem da peça. O HUD enche-os.
var vida := Vector2.ZERO
var mana := Vector2.ZERO
## Da haste para Atacar: poção, esquiva, Atacar.
var haste: Array[Vector2] = []
## A volta, da esquiva para cima, só com o que está à mostra.
var volta: Array[Vector2] = []
## 1 = os botões à direita.
var lado := 1.0


func _init() -> void:
	name = "Baculo"
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _draw() -> void:
	var de := mana if lado > 0.0 else vida
	var longe := vida if lado > 0.0 else mana
	var ligada := not haste.is_empty() and absf(haste[0].y - de.y) < 60.0
	_ponta(longe - Vector2(78.0 * lado, 0), -lado)
	if ligada:
		_barra("haste", de + Vector2(40.0 * lado, 0), haste[0], HASTE)
	else:  # em pé os globos ficam acima dos botões: a haste acaba dos dois lados
		_ponta(de + Vector2(78.0 * lado, 0), lado)
	for i in haste.size() - 1:
		_barra("haste", haste[i], haste[i + 1], HASTE)
	for i in volta.size() - 1:
		_barra("elo", volta[i], volta[i + 1], ELO)
	_remate(longe - Vector2(78.0 * lado, 0), -lado)
	draw_set_transform(Vector2.ZERO)


## O botão liso onde a haste acaba.
func _ponta(onde: Vector2, para: float) -> void:
	draw_set_transform(onde, 0.0, Vector2(-para, 1))
	Folhas.no_meio(self, "luta", "ponta_haste", Vector2(10, 0), 64.0)
	draw_set_transform(Vector2.ZERO)


## O que a classe põe na ponta. Um só, do lado de fora dos globos.
func _remate(onde: Vector2, para: float) -> void:
	draw_set_transform(onde, 0.0, Vector2(-para, 1))
	Folhas.no_meio(self, Folhas.da_classe(), "ponta", Vector2(-34, 0), 100.0)


func _barra(qual: String, a: Vector2, b: Vector2, grosso: float) -> void:
	draw_set_transform(a, (b - a).angle())
	var alto := grosso * (1.36 if qual == "haste" else 1.5)  # a imagem traz a sombra
	Folhas.por(self, "luta", qual, Rect2(0, -alto / 2.0, a.distance_to(b), alto), Color.WHITE, Rect2(0.06, 0, 0.88, 1))
