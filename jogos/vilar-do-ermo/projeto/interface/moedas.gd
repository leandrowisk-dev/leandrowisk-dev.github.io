class_name Moedas
extends Control
## O ouro e o Ferro dele, lado a lado, ou um por cima do outro num lugar estreito. Só se vê nas telas do pátio e na ficha.

const LADO := Vector2(146, 76)
const LETRA := 25

var heroi: Heroi


func _init() -> void:
	name = "Moedas"
	custom_minimum_size = LADO
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func por(quem: Heroi) -> void:
	heroi = quem
	queue_redraw()


func _draw() -> void:
	if heroi == null:
		return
	var deitada := size.x > 200.0
	var meio := size.y / 4.0
	moeda(self, Vector2(17, meio * 2.0 if deitada else meio), 14.0)
	barra(self, Vector2(149, meio * 2.0) if deitada else Vector2(17, meio * 3.0), 14.0)
	for par: Array in [[heroi.ouro, Vector2(36, meio * 2.0 if deitada else meio), 96.0], [heroi.ferro, Vector2(170, meio * 2.0) if deitada else Vector2(36, meio * 3.0), 60.0]]:
		var texto := milhar(par[0])
		var letra := Estilo.que_caiba(texto, LETRA, par[2] if deitada else size.x - 40.0, Estilo.numero())
		draw_string(Estilo.numero(), par[1] + Vector2(0, letra * 0.36), texto, HORIZONTAL_ALIGNMENT_LEFT, -1, letra, Estilo.TEXTO)


## 1240 -> "1.240"
static func milhar(n: int) -> String:
	return "%d.%03d" % [n / 1000, n % 1000] if n >= 1000 else str(n)


## Ouro é redondo e Ferro é uma barra: leem-se também sem cor.
static func moeda(em: CanvasItem, c: Vector2, r: float) -> void:
	Folhas.no_meio(em, "luta", "s_moeda", c, r * 2.0 + 4.0, Color("3a2208"))
	Folhas.no_meio(em, "luta", "s_moeda", c, r * 2.0, Color("e2ad38"))


static func barra(em: CanvasItem, c: Vector2, r: float) -> void:
	Folhas.no_meio(em, "luta", "s_ferro", c, r * 2.4 + 4.0, Color("1a1d20"))
	Folhas.no_meio(em, "luta", "s_ferro", c, r * 2.4, Estilo.FERRO)
