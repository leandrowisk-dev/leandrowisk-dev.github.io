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
const OURO := Color(1.0, 0.82, 0.3)
const FERRO := Color(0.72, 0.79, 0.88)
const APAGADO := Color(0.66, 0.63, 0.6, 0.85)

## O tamanho mínimo da casa: nenhum texto de `rotulo`, botão ou peça fica abaixo disto (os nomes no mapa e nos botões
## da luta são desenho, e ainda não). Num celular de 740 pontos de largura são 9,5 pontos.
## O que não cabe arruma-se: `Rolo`, "Ver tudo", outra linha. Não se encolhe.
const MENOR := 20

## Letra maior (opção): tudo o que nasce de `rotulo`, `por_letra` e `corpo` cresce com isto.
static var letra := 1.0


static func corpo(tamanho: int) -> int:
	return letra_de(tamanho, letra)


static func letra_de(base: int, vezes: float) -> int:
	return maxi(roundi(base * vezes), MENOR)


## Dá a um rótulo ou botão a letra de base `tamanho`, e lembra-a para `crescer`.
static func por_letra(c: Control, tamanho: int, qual := "font_size") -> void:
	c.set_meta("letra_base", [qual, tamanho])
	c.add_theme_font_size_override(qual, corpo(tamanho))


## A letra de um texto desenhado à mão: a de agora, ou a maior que cabe em `largura`.
static func que_caiba(texto: String, tamanho: int, largura: float) -> int:
	var fonte := ThemeDB.fallback_font
	var saida := corpo(tamanho)
	while saida > MENOR and fonte.get_string_size(texto, HORIZONTAL_ALIGNMENT_LEFT, -1, saida).x > largura:
		saida -= 1
	return saida


## Refaz as letras de tudo o que está debaixo de `no`. `vezes` = quanto, quando a tela não aguenta a letra inteira.
## Meta `letra_teto` num nó: dali para baixo a letra não cresce mais do que isso.
static func crescer(no: Node, vezes := letra) -> void:
	vezes = minf(vezes, no.get_meta("letra_teto", vezes))
	if no.has_meta("letra_base"):
		var base: Array = no.get_meta("letra_base")
		(no as Control).add_theme_font_size_override(base[0], letra_de(int(base[1]), vezes))
		if no is Button and (no as Button).autowrap_mode == TextServer.AUTOWRAP_OFF:
			caber(no as Button, vezes)
	for filho in no.get_children():
		crescer(filho, vezes)


## Encolhe a letra de um botão de largura certa até o texto caber (nunca corta).
static func caber(b: Button, vezes := letra) -> void:
	if not b.has_meta("letra_base") or b.size.x < 20.0:
		return
	var margem := b.get_theme_stylebox("normal").get_minimum_size().x + 4.0
	var tamanho := letra_de(int(b.get_meta("letra_base")[1]), vezes)
	var fonte := b.get_theme_font("font")
	while tamanho > MENOR and fonte.get_multiline_string_size(b.text, HORIZONTAL_ALIGNMENT_LEFT, -1, tamanho).x > b.size.x - margem:
		tamanho -= 1
	if b.get_theme_font_size("font_size") != tamanho:
		b.add_theme_font_size_override("font_size", tamanho)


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
	por_letra(l, tamanho)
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
