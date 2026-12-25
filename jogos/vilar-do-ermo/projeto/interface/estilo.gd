class_name Estilo
extends RefCounted
## Cores e formas da tela, num lugar só.

const FUNDO := Color(0.075, 0.07, 0.085, 0.86)
const FUNDO_CLARO := Color(0.16, 0.145, 0.15, 0.92)
const BORDA := Color(0.62, 0.52, 0.38)
const TEXTO := Color(0.95, 0.91, 0.83)
const TEXTO_FRACO := Color(0.76, 0.71, 0.63)
const CALOR := Color(0.95, 0.5, 0.18)
const VIDA := Color(0.86, 0.16, 0.15)
const VIDA_BAIXA := Color(1.0, 0.3, 0.2)
const MANA := Color(0.2, 0.48, 0.95)
const ESCUDO := Color(0.88, 0.9, 0.96)
const VERDE := Color(0.33, 0.95, 0.72)
const APAGADO := Color(0.66, 0.63, 0.6, 0.85)


static func caixa(fundo: Color, borda: Color, raio: int, grossura := 2, folga := 0) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = fundo
	s.border_color = borda
	s.set_border_width_all(grossura)
	s.set_corner_radius_all(raio)
	s.set_content_margin_all(folga)
	return s


static func rotulo(texto: String, tamanho: int, cor := TEXTO) -> Label:
	var l := Label.new()
	l.text = texto
	l.add_theme_font_size_override("font_size", tamanho)
	l.add_theme_color_override("font_color", cor)
	l.add_theme_color_override("font_outline_color", Color(0.03, 0.03, 0.04, 0.9))
	l.add_theme_constant_override("outline_size", maxi(4, roundi(tamanho / 6.0)))
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l


## Um frasco de gargalo curto: o corpo redondo, visto de frente.
static func frasco(c: Vector2, r: float) -> PackedVector2Array:
	var p := PackedVector2Array()
	for i in 25:  # da beira direita do gargalo, por baixo, até a esquerda
		p.append(c + Vector2.UP.rotated(0.42 + (TAU - 0.84) * i / 24.0) * r * 0.78 + Vector2(0, r * 0.22))
	p.append(c + Vector2(-0.3, -1.0) * r)
	p.append(c + Vector2(0.3, -1.0) * r)
	return p


## Contorno de uma chama.
static func chama(c: Vector2, r: float) -> PackedVector2Array:
	var p := PackedVector2Array()
	for v: Vector2 in [Vector2(0.05, -1.15), Vector2(0.4, -0.55), Vector2(0.75, -0.05), Vector2(0.78, 0.4), Vector2(0.45, 0.8), Vector2(0, 0.92),
			Vector2(-0.45, 0.8), Vector2(-0.78, 0.4), Vector2(-0.7, -0.05), Vector2(-0.42, -0.3), Vector2(-0.22, -0.7)]:
		p.append(c + v * r)
	return p
