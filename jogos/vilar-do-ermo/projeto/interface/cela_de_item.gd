class_name CelaDeItem
extends BotaoToque
## Um quadrado com o desenho da peça: borda na cor da raridade, o Poder embaixo e seta se for melhor ou pior que a vestida.

var item: Dictionary = {}
var encaixe := ""
var escolhida := false
## Quanto melhora ao vestir (0 = não mostra seta).
var ganho := 0.0


func _init(nome: String, lado := 99.0) -> void:
	super("")
	name = nome
	custom_minimum_size = Vector2(lado, lado)
	for e: String in ["normal", "hover", "pressed", "hover_pressed"]:
		add_theme_stylebox_override(e, StyleBoxEmpty.new())


func por(qual: Dictionary, melhora := 0.0, marcada := false) -> void:
	item = qual
	ganho = melhora
	escolhida = marcada
	queue_redraw()


func _draw() -> void:
	var r := Rect2(Vector2.ZERO, size).grow(-3)
	var cor := Itens.cor(item) if not item.is_empty() else Color(0.36, 0.33, 0.3)
	draw_rect(r, Color(cor, 0.2) if not item.is_empty() else Color(0.1, 0.095, 0.1, 0.9))
	draw_rect(r, Estilo.TEXTO if escolhida else cor, false, 6.0 if escolhida else 3.0)
	var qual: String = item.get("encaixe", encaixe)
	if qual == "":
		return
	if not item.is_empty() and Itens.tipo(item) == "pa":
		qual = "pa"
	desenhar(self, qual, size / 2.0, size.x / 100.0, cor.lightened(0.25) if not item.is_empty() else Color(0.42, 0.39, 0.36))
	if item.is_empty():
		return
	if item.has("elemento"):  # a cabeça do cajado na cor do elemento
		var e: Dictionary = Dados.tabela("elementos")["elementos"][item["elemento"]]
		var p := size / 2.0 + Vector2(16, -19) * size.x / 100.0
		if item["elemento"] == "fogo":
			draw_colored_polygon(Estilo.chama(p, size.x * 0.17), Color(String(e["borda"])))
			draw_colored_polygon(Estilo.chama(p + Vector2(0, size.x * 0.03), size.x * 0.09), Color(String(e["cor"])))
		else:
			for i in 3:
				var d := Vector2.UP.rotated(i * PI / 3.0) * size.x * 0.17
				draw_line(p - d, p + d, Color(String(e["borda"])), size.x * 0.05, true)
	var poder := str(int(item["poder"]))
	draw_string_outline(get_theme_default_font(), Vector2(12, size.y - 11), poder, HORIZONTAL_ALIGNMENT_LEFT, -1, 24, 6, Color.BLACK)
	draw_string(get_theme_default_font(), Vector2(12, size.y - 11), poder, HORIZONTAL_ALIGNMENT_LEFT, -1, 24, Estilo.TEXTO)
	if absf(ganho) > 0.01:
		var p := Vector2(size.x - 20, 20)
		var s := -1.0 if ganho > 0.0 else 1.0
		draw_colored_polygon([p + Vector2(0, 11 * s), p + Vector2(11, -7 * s), p + Vector2(-11, -7 * s)], Estilo.VERDE if ganho > 0.0 else Estilo.VIDA_BAIXA)


## Desenho de cada encaixe, em traço grosso. `u` = 1 num quadro de 100.
static func desenhar(em: CanvasItem, qual: String, c: Vector2, u: float, cor: Color) -> void:
	match qual:
		"arma":
			em.draw_line(c + Vector2(-20, 24) * u, c + Vector2(12, -14) * u, cor, 7.0 * u, true)
			em.draw_circle(c + Vector2(16, -19) * u, 9.0 * u, cor, true, -1.0, true)
		"pa":
			em.draw_line(c + Vector2(-20, 24) * u, c + Vector2(8, -10) * u, cor, 7.0 * u, true)
			em.draw_colored_polygon(_forma(c, u, [2, -12, 14, -2, 30, -20, 28, -30, 18, -30]), cor)
		"cabeca":
			em.draw_colored_polygon(_forma(c, u, [-19, 18, -19, -6, -10, -22, 10, -22, 19, -6, 19, 18, 8, 18, 8, 0, -8, 0, -8, 18]), cor)
		"peito":
			em.draw_colored_polygon(_forma(c, u, [-26, -14, -13, -24, -6, -17, 6, -17, 13, -24, 26, -14, 19, -2, 15, -4, 15, 24, -15, 24, -15, -4, -19, -2]), cor)
		"bracos":
			for x: float in [-13.0, 13.0]:
				em.draw_colored_polygon(_forma(c + Vector2(x, 0) * u, u, [-7, -20, 7, -20, 9, 8, 6, 22, -6, 22, -9, 8]), cor)
		"pernas":
			for x: float in [-10.0, 10.0]:
				em.draw_colored_polygon(_forma(c + Vector2(x, 0) * u, u, [-8, -24, 8, -24, 6, 24, -6, 24]), cor)
		"pes":
			for x: float in [-14.0, 12.0]:
				em.draw_colored_polygon(_forma(c + Vector2(x, 0) * u, u, [-7, -20, 5, -20, 5, 6, 14, 14, 14, 21, -7, 21]), cor)


static func _forma(c: Vector2, u: float, n: Array) -> PackedVector2Array:
	var p := PackedVector2Array()
	for i in n.size() / 2:
		p.append(c + Vector2(n[i * 2], n[i * 2 + 1]) * u)
	return p
