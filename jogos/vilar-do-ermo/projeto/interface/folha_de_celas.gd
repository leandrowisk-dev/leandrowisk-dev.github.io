class_name FolhaDeCelas
extends Control
## Desenha muitas celas em quatro camadas (fundos, figuras, pontos, letras). Cada camada é um desenho só para a placa,
## em vez de cinco por peça: com a bolsa e o baú cheios passava dos 150.

var celas: Array[CelaDeItem] = []
var _pontos := PackedVector2Array()
var _cores := PackedColorArray()
var _indices := PackedInt32Array()


## Uma folha para todas estas celas. Fica pendurada na última e segue as outras.
static func juntar(quais: Array[CelaDeItem]) -> void:
	var f := FolhaDeCelas.new()
	f.name = "Folha"
	f.mouse_filter = Control.MOUSE_FILTER_IGNORE
	f.celas = quais
	for c in quais:
		c.folha = f
		c.item_rect_changed.connect(f.queue_redraw)
	quais[-1].add_child(f)


func _draw() -> void:
	var fonte := get_theme_default_font()
	var daqui := get_global_transform().affine_inverse()
	_pontos.clear()
	_cores.clear()
	_indices.clear()
	var onde: Array[Vector2] = []
	for c in celas:
		onde.append(daqui * c.global_position)
	for i in celas.size():
		_fundo(celas[i], onde[i])
	for i in celas.size():
		_figura(celas[i], onde[i])
	if not _indices.is_empty():
		RenderingServer.canvas_item_add_triangle_array(get_canvas_item(), _indices, _pontos, _cores)
	for i in celas.size():
		if not celas[i].item.is_empty():
			_marcas(celas[i], onde[i])
	for contorno: bool in [true, false]:
		for i in celas.size():
			if not celas[i].item.is_empty():
				_letras(celas[i], onde[i], fonte, contorno)


static func _cor(c: CelaDeItem) -> Color:
	return Itens.cor(c.item) if not c.item.is_empty() and not c.apagada else Color(0.36, 0.33, 0.3)


func _fundo(c: CelaDeItem, o: Vector2) -> void:
	var r := Rect2(o, c.size).grow(-3)
	var cor := _cor(c)
	draw_rect(r, Color(cor, 0.2) if not c.item.is_empty() else Color(0.1, 0.095, 0.1, 0.9))
	_moldura(r, Estilo.TEXTO if c.escolhida else cor, 6.0 if c.escolhida else 3.0)


func _moldura(r: Rect2, cor: Color, g: float) -> void:
	var m := g / 2.0
	for q: Rect2 in [Rect2(r.position - Vector2(m, m), Vector2(r.size.x + g, g)), Rect2(r.position + Vector2(-m, r.size.y - m), Vector2(r.size.x + g, g)),
			Rect2(r.position + Vector2(-m, m), Vector2(g, r.size.y - g)), Rect2(r.position + Vector2(r.size.x - m, m), Vector2(g, r.size.y - g))]:
		draw_rect(q, cor)


## Pontos quadrados e cadeado: a raridade e a tranca leem-se sem cor.
func _marcas(c: CelaDeItem, o: Vector2) -> void:
	var cor := _cor(c)
	for i in Itens.pontos(c.item):
		var p := o + Vector2(8 + i * 19, 8)
		draw_rect(Rect2(p, Vector2(17, 17)), Color.BLACK)
		draw_rect(Rect2(p + Vector2(2.5, 2.5), Vector2(12, 12)), cor.lightened(0.45))
	if Itens.trancada(c.item):
		var p := o + Vector2(c.size.x - 29.0, 8.0)
		draw_rect(Rect2(p, Vector2(21, 24)), Color.BLACK)
		for q: Rect2 in [Rect2(4, 3, 3, 8), Rect2(14, 3, 3, 8), Rect2(4, 2, 13, 3), Rect2(2, 11, 17, 11)]:
			draw_rect(Rect2(p + q.position, q.size), Estilo.TEXTO)


func _letras(c: CelaDeItem, o: Vector2, fonte: Font, contorno: bool) -> void:
	var letra := clampi(roundi(c.size.x * 0.24), 20, 30)
	var poder := str(int(c.item["poder"]))
	while letra > Estilo.MENOR and c.nota != "" and fonte.get_string_size(poder + c.nota, HORIZONTAL_ALIGNMENT_LEFT, -1, letra).x > c.size.x - 25.0:
		letra -= 1
	if c.nota != "" and fonte.get_string_size(poder + c.nota, HORIZONTAL_ALIGNMENT_LEFT, -1, letra).x > c.size.x - 16.0:
		poder = ""  # os dois não cabem: fica o preço, e o Poder lê-se ao tocar na peça
	var baixo := o.y + c.size.y - 11.0
	for par: Array in [[poder, o.x + 9.0, Estilo.TEXTO if not c.apagada else Color(0.5, 0.48, 0.46)], [c.nota, o.x + c.size.x - 9.0 - fonte.get_string_size(c.nota, HORIZONTAL_ALIGNMENT_LEFT, -1, letra).x, c.cor_da_nota]]:
		if par[0] == "":
			continue
		if contorno:
			draw_string_outline(fonte, Vector2(par[1], baixo), par[0], HORIZONTAL_ALIGNMENT_LEFT, -1, letra, 6, Color.BLACK)
		else:
			draw_string(fonte, Vector2(par[1], baixo), par[0], HORIZONTAL_ALIGNMENT_LEFT, -1, letra, par[2])


# --- as figuras ---

func _figura(c: CelaDeItem, o: Vector2) -> void:
	var qual: String = c.item.get("encaixe", c.encaixe)
	if qual == "":
		return
	var cheia := not c.item.is_empty()
	var cor := _cor(c).lightened(0.25) if cheia else Color(0.42, 0.39, 0.36)
	var u := c.size.x / 100.0
	var m := o + c.size / 2.0
	match qual:
		"arma":
			_traco(m + Vector2(-20, 24) * u, m + Vector2(12, -14) * u, 7.0 * u, cor)
			if cheia and Itens.tipo(c.item) == "pa":
				_forma(m, u, [2, -12, 14, -2, 30, -20, 28, -30, 18, -30], cor)
			else:
				_disco(m + Vector2(16, -19) * u, 9.0 * u, cor)
		"cabeca":
			_forma(m, u, [-19, 18, -19, -6, -10, -22, 10, -22, 19, -6, 19, 18, 8, 18, 8, 0, -8, 0, -8, 18], cor)
		"peito":
			_forma(m, u, [-26, -14, -13, -24, -6, -17, 6, -17, 13, -24, 26, -14, 19, -2, 15, -4, 15, 24, -15, 24, -15, -4, -19, -2], cor)
		"bracos":
			for x: float in [-13.0, 13.0]:
				_forma(m + Vector2(x, 0) * u, u, [-7, -20, 7, -20, 9, 8, 6, 22, -6, 22, -9, 8], cor)
		"pernas":
			for x: float in [-10.0, 10.0]:
				_forma(m + Vector2(x, 0) * u, u, [-8, -24, 8, -24, 6, 24, -6, 24], cor)
		"pes":
			for x: float in [-14.0, 12.0]:
				_forma(m + Vector2(x, 0) * u, u, [-7, -20, 5, -20, 5, 6, 14, 14, 14, 21, -7, 21], cor)
	if c.item.has("elemento"):  # a cabeça do cajado na cor do elemento
		var e: Dictionary = Dados.tabela("elementos")["elementos"][c.item["elemento"]]
		var p := m + Vector2(16, -19) * u
		if c.item["elemento"] == "fogo":
			_poligono(Estilo.chama(p, c.size.x * 0.17), Color(String(e["borda"])))
			_poligono(Estilo.chama(p + Vector2(0, c.size.x * 0.03), c.size.x * 0.09), Color(String(e["cor"])))
		else:
			for i in 3:
				var d := Vector2.UP.rotated(i * PI / 3.0) * c.size.x * 0.17
				_traco(p - d, p + d, c.size.x * 0.05, Color(String(e["borda"])))


func _forma(c: Vector2, u: float, n: Array, cor: Color) -> void:
	var p := PackedVector2Array()
	for i in n.size() / 2:
		p.append(c + Vector2(n[i * 2], n[i * 2 + 1]) * u)
	_poligono(p, cor)


func _disco(c: Vector2, r: float, cor: Color) -> void:
	var p := PackedVector2Array()
	for i in 18:
		p.append(c + Vector2.UP.rotated(TAU * i / 18.0) * r)
	_poligono(p, cor)


func _traco(de: Vector2, ate: Vector2, largo: float, cor: Color) -> void:
	var lado := (ate - de).orthogonal().normalized() * largo / 2.0
	_poligono(PackedVector2Array([de - lado, ate - lado, ate + lado, de + lado]), cor)


func _poligono(p: PackedVector2Array, cor: Color) -> void:
	var primeiro := _pontos.size()
	for i in Geometry2D.triangulate_polygon(p):
		_indices.append(primeiro + i)
	_pontos.append_array(p)
	for i in p.size():
		_cores.append(cor)
