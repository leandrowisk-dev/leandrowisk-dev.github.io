class_name Moedas
extends Control
## O ouro e o Ferro dele, um por cima do outro. Só se vê nas telas do pátio e na ficha.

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
	var meio := size.y / 4.0
	moeda(self, Vector2(16, meio), 12.0)
	barra(self, Vector2(16, meio * 3.0), 12.0)
	for par: Array in [[heroi.ouro, Estilo.OURO, meio], [heroi.ferro, Estilo.FERRO, meio * 3.0]]:
		var texto := str(par[0])
		var letra := Estilo.que_caiba(texto, LETRA, size.x - 40.0)
		draw_string_outline(ThemeDB.fallback_font, Vector2(36, par[2] + letra * 0.36), texto, HORIZONTAL_ALIGNMENT_LEFT, -1, letra, 6, Color.BLACK)
		draw_string(ThemeDB.fallback_font, Vector2(36, par[2] + letra * 0.36), texto, HORIZONTAL_ALIGNMENT_LEFT, -1, letra, par[1])


## Ouro é redondo e Ferro é uma barra: leem-se também sem cor.
static func moeda(em: CanvasItem, c: Vector2, r: float) -> void:
	em.draw_circle(c, r, Estilo.OURO.darkened(0.45))
	em.draw_circle(c, r * 0.78, Estilo.OURO)
	em.draw_rect(Rect2(c - Vector2(r * 0.14, r * 0.42), Vector2(r * 0.28, r * 0.84)), Estilo.OURO.darkened(0.45))


static func barra(em: CanvasItem, c: Vector2, r: float) -> void:
	em.draw_colored_polygon(PackedVector2Array([c + Vector2(-0.62, -0.55) * r, c + Vector2(0.62, -0.55) * r, c + Vector2(1.05, 0.6) * r, c + Vector2(-1.05, 0.6) * r]), Estilo.FERRO.darkened(0.25))
	em.draw_colored_polygon(PackedVector2Array([c + Vector2(-0.62, -0.55) * r, c + Vector2(0.62, -0.55) * r, c + Vector2(0.75, 0.0) * r, c + Vector2(-0.75, 0.0) * r]), Estilo.FERRO)
