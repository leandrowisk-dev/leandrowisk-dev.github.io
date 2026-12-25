class_name FolhaDoMapa
extends Control
## O desenho do mapa: terra, rio, estradas, casas, lugares, locais descobertos, quem joga e o destino.
## Só desenha e diz o que foi tocado. Os botões e os textos são do `Mapa`.

signal tocou(id: String)

const METROS_POR_PONTO := 4.0
const PAPEL := Color(0.62, 0.55, 0.42)
const TINTA := Color(0.16, 0.12, 0.1)
const AMBAR := Color(1.0, 0.74, 0.36)
const TINTAS := {"centeio": Color(0.66, 0.57, 0.38), "castanhal": Color(0.52, 0.37, 0.24), "varzea": Color(0.44, 0.47, 0.32), "charneca": Color(0.5, 0.43, 0.45), "serra_de_pedra": Color(0.55, 0.56, 0.58)}

var estado: EstadoDoMundo
var jogador := Vector3.ZERO
var frente := Vector3.BACK
var escolhido := ""
var destino := ""
## A retomada em marcha ou parada numa praça: {c, resta (o caminho que falta)}. Vazio = não há.
var coluna: Dictionary = {}
## O fogo dos que se juntam: {c (meio do círculo), raio_m, certo, texto, grande}. Vazio = não há.
var fogo: Dictionary = {}
## O evento de agora: {c, caixa (Rect2, já com o raio), texto, tinta (a cor que pinta a terra; sem ela, devolve a viva)}. Vazio = não há.
var evento: Dictionary = {}
## Cidade -> o que se lê debaixo do nome dela ("aguenta até 10").
var selos: Dictionary = {}
## Cidades que a vila tomou de volta.
var retomadas: Array = []
var alto := ""
## Lugares do campo que já deram o prêmio.
var feitos: Array = []
var _fundo: ImageTexture
var _base: PackedColorArray


func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	clip_contents = true


## Chame ao abrir: refaz a névoa e a mancha por cima da terra.
func atualizar() -> void:
	var r := estado.regiao
	var w := ceili(r.tamanho.x / METROS_POR_PONTO)
	var h := ceili(r.tamanho.y / METROS_POR_PONTO)
	var foto := Image.create(w, h, false, Image.FORMAT_RGB8)
	var primeira := _base.is_empty()
	var viva: bool = not evento.is_empty() and not evento.has("tinta")
	for y in h:
		for x in w:
			var c := Vector2((x + 0.5) * METROS_POR_PONTO, (y + 0.5) * METROS_POR_PONTO - r.tamanho.y)
			if primeira:
				_base.append((TINTAS[r.paisagem_em(c)] as Color).lerp(PAPEL, 0.35) * (0.94 + 0.06 * sin(x * 1.9 + y * 2.7)))
			var cor := _base[y * w + x]
			var e := minf(estado.corrupcao.do_evento(c) * 6.0, 1.0) if not evento.is_empty() else 0.0
			cor = cor.lerp(Color(0.16, 0.24, 0.24), maxf(estado.corrupcao.quanto(c), estado.corrupcao.do_rasto(c)) * 0.85 * (1.0 - e if viva else 1.0))
			if e > 0.0 and not viva:
				cor = cor.lerp(evento["tinta"], e * 0.6)
			if estado.na_nevoa(c):
				cor = cor.lerp(Color(0.13, 0.12, 0.13), 0.62)
			foto.set_pixel(x, y, cor)
	if _fundo == null:
		_fundo = ImageTexture.create_from_image(foto)
	else:
		_fundo.update(foto)
	queue_redraw()


func _escala() -> float:
	return size.x / estado.regiao.tamanho.x


func na_folha(c: Vector2) -> Vector2:
	return Vector2(c.x, c.y + estado.regiao.tamanho.y) * _escala()


## Onde fica cada coisa que se pode escolher.
func onde_fica(id: String) -> Vector2:
	if id == "mosteiro":
		return estado.regiao.inicio
	if id == Coluna.ID:
		return coluna.get("c", Vector2.INF)
	if id == FogoDeReuniao.ID:
		return fogo.get("c", Vector2.INF)
	if id == EventoDoMapa.ID:
		return evento.get("c", Vector2.INF)
	var l := estado.regiao.lugar(id)
	if l:
		return l.praca["c"]
	for q in estado.regiao.locais.lista:
		if q["id"] == id:
			return q["c"]
	return Vector2.INF


func _gui_input(evento: InputEvent) -> void:
	var toque := evento as InputEventScreenTouch
	if toque == null or not toque.pressed:
		return
	var melhor := ""
	var menor := 58.0
	var ids: Array = ["mosteiro"] + estado.regiao.lugares.map(func(l: Planta) -> String: return l.id)
	for l in estado.regiao.locais.lista:
		if estado.visitas[l["id"]] != EstadoDoMundo.Visita.OCULTO:
			ids.append(l["id"])
	if not coluna.is_empty():
		ids.append(Coluna.ID)
	if not fogo.is_empty():
		ids.append(FogoDeReuniao.ID)
	if not evento.is_empty():
		ids.append(EventoDoMapa.ID)
	for id: String in ids:
		var d := na_folha(onde_fica(id)).distance_to(toque.position)
		if d < menor:
			menor = d
			melhor = id
	if melhor != "":
		accept_event()
		tocou.emit(melhor)


func _draw() -> void:
	if estado == null or _fundo == null:
		return
	var r := estado.regiao
	var e := _escala()
	draw_texture_rect(_fundo, Rect2(Vector2.ZERO, size), false)
	var rio := PackedVector2Array()
	for c in r.rio:
		rio.append(na_folha(c))
	if rio.size() > 1:
		draw_polyline(rio, Color(0.17, 0.21, 0.24), r.rio_largura * e + 3.0)
		draw_polyline(rio, Color(0.3, 0.37, 0.41), r.rio_largura * e)
	for t in r.estradas:
		_linha(t["pontos"], Color(0.8, 0.7, 0.52), maxf(float(t["larg"]) * e, 2.5))
	for t: Dictionary in r.dados["travessias"]:
		var c := na_folha(Vector2(float(t["x"]), r.rio_em(float(t["x"]))))
		var v := Vector2(maxf(float(t["largura"]) * e, 7.0), r.rio_largura * e + 5.0)
		draw_rect(Rect2(c - v / 2.0, v), Color(0.72, 0.64, 0.5))
	for l in r.lugares:
		for q in l.ruas:
			_linha(q["pontos"], Color(0.72, 0.64, 0.5), maxf(float(q["larg"]) * e, 1.5))
		draw_circle(na_folha(l.praca["c"]), float(l.praca["r"]) * e, Color(0.72, 0.64, 0.5))
		for casa in l.casas:
			var dele: bool = (estado.quarteiroes[l.id] as Array[bool])[int(casa["q"])]
			draw_set_transform(na_folha(casa["c"]), -float(casa["giro"]), Vector2.ONE)
			var meia := (casa["meia"] as Vector2) * e
			draw_rect(Rect2(-meia, meia * 2.0), Color(0.1, 0.36, 0.31) if dele else Color(0.33, 0.17, 0.12))
		draw_set_transform(Vector2.ZERO)
		for q in l.quarteiroes:
			var dele: bool = (estado.quarteiroes[l.id] as Array[bool])[int(q["id"])]
			_losango(na_folha(q["c"]), 6.5, Estilo.VERDE if dele else Color(0.95, 0.78, 0.45))
	for l in r.locais.lista:
		var v: int = estado.visitas[l["id"]]
		if v == EstadoDoMundo.Visita.OCULTO:
			continue
		var c := na_folha(l["c"])
		var feito: bool = l["id"] in feitos
		draw_circle(c, 14.0, TINTA)
		draw_circle(c, 12.0, Estilo.VERDE.darkened(0.2) if feito else (Color(1.0, 0.82, 0.46) if v == EstadoDoMundo.Visita.VISITADO else Color(0.72, 0.62, 0.44)))
		sinal(self, l["tipo"], c)
		if feito:
			_visto(c + Vector2(13, -11))
		else:  # ponto de brasa: aqui ainda há o que fazer
			draw_circle(c + Vector2(12, -11), 6.0, Estilo.CALOR)
		_nome(l["nome"], c + Vector2(0, 27), 15, Color(0.95, 0.89, 0.76))
	var m := na_folha(r.inicio)
	draw_circle(m, 14.0, TINTA)
	draw_circle(m, 12.0, Estilo.VERDE.darkened(0.25))
	draw_line(m + Vector2(0, -8), m + Vector2(0, 8), TINTA, 3.0)
	draw_line(m + Vector2(-5, -3), m + Vector2(5, -3), TINTA, 3.0)
	_nome("São Romão do Ermo", m + Vector2(0, 32), 17, Estilo.TEXTO)
	for l in r.lugares:
		var topo := na_folha(Vector2(l.centro.x, l.retangulo().position.y)) - Vector2(0, 6)
		if l.id in retomadas:
			_muro(l.retangulo())
			topo.y -= 24.0
		topo = topo.max(Vector2(80, 26))
		_nome(l.nome, topo, 22, Estilo.VERDE if estado.tomado(l.id) else (AMBAR if l.id in retomadas else Estilo.TEXTO))
		if selos.has(l.id):
			_nome(selos[l.id], topo + Vector2(0, 21), 17, Estilo.VERDE if estado.tomado(l.id) else AMBAR)
	if not evento.is_empty():
		_desenhar_evento()
	if not fogo.is_empty():
		_desenhar_fogo()
	if alto != "":
		_nome(alto, Vector2(size.x / 2.0, 30), 26, Estilo.VERDE)
	if not coluna.is_empty():
		_desenhar_coluna()
	for par: Array in [[escolhido, Estilo.TEXTO], [destino, Estilo.CALOR]]:
		if par[0] != "":
			draw_arc(na_folha(onde_fica(par[0])), 23.0 if par[1] == Estilo.CALOR else 19.0, 0, TAU, 32, par[1], 3.5, true)
	var j := na_folha(Vector2(jogador.x, jogador.z))
	var f := Vector2(frente.x, frente.z).normalized()
	var seta := PackedVector2Array([j + f * 17.0, j - f * 10.0 + f.orthogonal() * 11.0, j - f * 4.0, j - f * 10.0 - f.orthogonal() * 11.0])
	draw_colored_polygon(seta, Color(0.98, 0.42, 0.14))
	seta.append(seta[0])
	draw_polyline(seta, TINTA, 2.5, true)


## Paliçada à volta da cidade que voltou a ser da vila. Um risco e uma fila de estacas: dois desenhos, não um por estaca.
func _muro(caixa: Rect2) -> void:
	var a := na_folha(caixa.position)
	var b := na_folha(caixa.end)
	var cantos := PackedVector2Array([a, Vector2(b.x, a.y), b, Vector2(a.x, b.y), a])
	var estacas := PackedVector2Array()
	for i in 4:
		var n := floori(cantos[i].distance_to(cantos[i + 1]) / 13.0)
		for k in n:
			var c := cantos[i].lerp(cantos[i + 1], (k + 0.5) / n)
			estacas.append_array([c + Vector2(0, -6), c + Vector2(0, 5)])
	draw_polyline(cantos, TINTA, 7.0)
	draw_polyline(cantos, AMBAR, 2.5)
	draw_multiline(estacas, AMBAR, 4.5)


## A zona, e o nome com o relógio.
func _desenhar_evento() -> void:
	var r: Rect2 = evento["caixa"]
	var a := na_folha(r.position)
	var caixa := Rect2(a, na_folha(r.end) - a)
	var raio := minf(caixa.size.x, caixa.size.y) * 0.32
	var p := PackedVector2Array()
	for k in 4:
		var canto := caixa.position + caixa.size * Vector2(1.0 if k in [1, 2] else 0.0, 1.0 if k in [2, 3] else 0.0)
		var meio := canto + Vector2(-raio if k in [1, 2] else raio, -raio if k in [2, 3] else raio)
		for i in 7:
			p.append(meio + Vector2.from_angle(PI + PI / 2.0 * (k + i / 6.0)) * raio)
	p.append(p[0])
	draw_polyline(p, TINTA, 7.0, true)
	draw_polyline(p, Estilo.VERDE if evento.has("tinta") else AMBAR, 3.5, true)
	_nome(evento["texto"], Vector2(caixa.get_center().x, minf(caixa.end.y + 22.0, size.y - 8.0)), 21, Estilo.VERDE if evento.has("tinta") else AMBAR)


## O círculo em que se juntam, e a fogueira; já achados, o lume no sítio certo.
func _desenhar_fogo() -> void:
	var c := na_folha(fogo["c"])
	if not fogo["certo"]:
		draw_circle(c, float(fogo["raio_m"]) * _escala(), Color(PontaDaColuna.VERMELHO, 0.16))
		draw_arc(c, float(fogo["raio_m"]) * _escala(), 0, TAU, 40, PontaDaColuna.VERMELHO, 3.0, true)
	var r := 13.0 if fogo["grande"] else 10.0
	draw_circle(c, r + 6.0, TINTA)
	draw_colored_polygon(Estilo.chama(c + Vector2(0, 2), r), Color(1.0, 0.5, 0.15))
	draw_colored_polygon(Estilo.chama(c + Vector2(0, 5), r * 0.5), Color(1.0, 0.85, 0.5))
	_nome(fogo["texto"], c + Vector2(0, r + 26.0), 19, Color(1.0, 0.75, 0.65))


## Risco vermelho pelo caminho que falta, e um disco com gente onde ela está.
func _desenhar_coluna() -> void:
	var p := PackedVector2Array()
	for c: Vector2 in coluna["resta"]:
		p.append(na_folha(c))
	if p.size() > 1:
		draw_polyline(p, TINTA, 8.0)
		draw_polyline(p, PontaDaColuna.VERMELHO, 4.5)
		var fim := p[-1]
		draw_circle(fim, 6.0, TINTA)
		draw_circle(fim, 4.0, PontaDaColuna.VERMELHO)
	var c := na_folha(coluna["c"])
	draw_circle(c, 18.0, TINTA)
	draw_circle(c, 15.0, PontaDaColuna.VERMELHO)
	for x: float in [-6.5, 0.0, 6.5]:
		var y := -1.0 if x == 0.0 else 1.0
		draw_circle(c + Vector2(x, y - 4.5), 2.9, TINTA)
		draw_rect(Rect2(c + Vector2(x - 2.7, y - 1.2), Vector2(5.4, 8.0)), TINTA)
	_nome("Gente armada", c + Vector2(0, 40), 22, Color(1.0, 0.75, 0.65))


func _linha(pontos: PackedVector2Array, cor: Color, larg: float) -> void:
	var p := PackedVector2Array()
	for c in pontos:
		p.append(na_folha(c))
	draw_polyline(p, cor, larg)


## Feito: um visto verde.
func _visto(c: Vector2) -> void:
	draw_circle(c, 9.0, TINTA)
	draw_polyline(PackedVector2Array([c + Vector2(-5, 0), c + Vector2(-1.5, 4), c + Vector2(5, -4.5)]), Estilo.VERDE, 3.0)


func _losango(c: Vector2, r: float, cor: Color) -> void:
	for k: Array in [[r + 2.5, TINTA], [r, cor]]:
		var t: float = k[0]
		draw_colored_polygon(PackedVector2Array([c + Vector2(0, -t), c + Vector2(t, 0), c + Vector2(0, t), c + Vector2(-t, 0)]), k[1])


func _nome(texto: String, onde: Vector2, tam: int, cor: Color) -> void:
	var fonte := get_theme_default_font()
	var larg := fonte.get_string_size(texto, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x
	var o := Vector2(clampf(onde.x - larg / 2.0, 6.0, size.x - larg - 6.0), clampf(onde.y, tam + 2.0, size.y - 6.0))
	draw_string_outline(fonte, o, texto, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, 7, Color(0.07, 0.06, 0.06, 0.92))
	draw_string(fonte, o, texto, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, cor)


## Um risco para cada tipo de local, que se lê num dedo de tamanho.
static func sinal(em: CanvasItem, tipo: String, c: Vector2) -> void:
	match tipo:
		"cemiterio", "ermida":
			em.draw_line(c + Vector2(0, -7), c + Vector2(0, 7), TINTA, 3.0)
			em.draw_line(c + Vector2(-4.5, -2.5), c + Vector2(4.5, -2.5), TINTA, 3.0)
			if tipo == "ermida":
				em.draw_arc(c + Vector2(0, 1), 7.0, PI, TAU, 12, TINTA, 2.0)
		"moinho":
			for i in 3:
				var v := Vector2.from_angle(i * PI / 3.0) * 7.0
				em.draw_line(c - v, c + v, TINTA, 2.5)
		"carvoaria":
			em.draw_colored_polygon(Estilo.chama(c + Vector2(0, 1), 7.5), Color(0.6, 0.22, 0.08))
		"pedreira":
			em.draw_colored_polygon(PackedVector2Array([c + Vector2(-8, 6), c + Vector2(-2, -6), c + Vector2(2, 1), c + Vector2(4, -3), c + Vector2(8, 6)]), TINTA)
		"arraial":
			em.draw_colored_polygon(PackedVector2Array([c + Vector2(-7, 6), c + Vector2(0, -7), c + Vector2(7, 6)]), TINTA)
		"anta":
			em.draw_line(c + Vector2(-7.5, -4), c + Vector2(7.5, -4), TINTA, 4.0)
			em.draw_line(c + Vector2(-4, -4), c + Vector2(-4, 7), TINTA, 3.0)
			em.draw_line(c + Vector2(4, -4), c + Vector2(4, 7), TINTA, 3.0)
		_:
			em.draw_circle(c, 4.0, TINTA)
