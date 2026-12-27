class_name FolhaDoMapa
extends Control
## O mapa pintado (`vale.jpg`, feito da planta do jogo por `interface/fonte/mapa.py`), com a luz das vilas, a névoa e os marcos por cima.
## Só desenha e diz o que foi tocado. O cartão e os textos são do `Mapa`.

signal tocou(id: String)

const TINTA := Color(0.16, 0.12, 0.1)
## Metros que a pintura tem para lá do vale: à esquerda, em cima, à direita, embaixo. Os mesmos de `mapa.py`.
const SOBRA := [64.0, 58.0, 64.0, 54.0]
## Metros que têm de se ver em volta do vale, para os marcos da beira caberem.
const FOLGA := [6.0, 12.0, 6.0, 20.0]
const METROS_DA_NEVOA := 5.0
const MENOR_TOQUE := 84.0

var estado: EstadoDoMundo
var jogador := Vector3.ZERO
var frente := Vector3.BACK
var escolhido := ""
var destino := ""
## O evento de agora: {c, caixa (Rect2, já com o raio), nome, relogio, tinta (a cor que pinta a terra)}. Vazio = não há.
var evento: Dictionary = {}
## Lugares do campo que já deram o prêmio.
var feitos: Array = []
var _nevoa: ImageTexture
var _toques: Dictionary = {}


func _ready() -> void:
	clip_contents = true
	resized.connect(_arrumar)


## Chame ao abrir: refaz a névoa e os marcos.
func atualizar() -> void:
	var r := estado.regiao
	var w := ceili((r.tamanho.x + SOBRA[0] + SOBRA[2]) / METROS_DA_NEVOA)
	var h := ceili((r.tamanho.y + SOBRA[1] + SOBRA[3]) / METROS_DA_NEVOA)
	var foto := Image.create(w, h, false, Image.FORMAT_RGBA8)
	for y in h:
		for x in w:
			var fora := Vector2((x + 0.5) * METROS_DA_NEVOA - SOBRA[0], (y + 0.5) * METROS_DA_NEVOA - r.tamanho.y - SOBRA[1])
			var c := fora.clamp(Vector2(1.0, 1.0 - r.tamanho.y), Vector2(r.tamanho.x - 1.0, -1.0))
			var cor := Color(0.03, 0.035, 0.045, 0.0)
			var verde := maxf(estado.corrupcao.quanto(c), estado.corrupcao.do_rasto(c))
			var e := minf(estado.corrupcao.do_evento(c) * 6.0, 1.0) if not evento.is_empty() else 0.0
			if e > 0.0:
				cor = Color(evento["tinta"], e * 0.42)
			elif verde > 0.0:
				cor = Color(0.05, 0.42, 0.31, verde * 0.18)
			elif estado.na_nevoa(c):
				cor.a = 0.2
			foto.set_pixel(x, y, cor)
	if _nevoa == null:
		_nevoa = ImageTexture.create_from_image(foto)
	else:
		_nevoa.update(foto)
	_por_toques()


## Píxeis por metro, e onde fica na folha o canto (x 0, z 0) do vale.
func _escala() -> float:
	var t := estado.regiao.tamanho
	return minf(size.x / (t.x + FOLGA[0] + FOLGA[2]), size.y / (t.y + FOLGA[1] + FOLGA[3]))


func na_folha(c: Vector2) -> Vector2:
	var t := estado.regiao.tamanho
	var meio := Vector2(t.x / 2.0, -t.y / 2.0 + (FOLGA[3] - FOLGA[1]) / 2.0)
	return size / 2.0 + (c - meio) * _escala()


## Onde fica cada coisa que se pode escolher.
func onde_fica(id: String) -> Vector2:
	if id == "mosteiro":
		return estado.regiao.inicio
	if id == EventoDoMapa.ID:
		return evento.get("c", Vector2.INF)
	var l := estado.regiao.lugar(id)
	if l:
		return l.praca["c"]
	for q in estado.regiao.locais.lista:
		if q["id"] == id:
			return q["c"]
	return Vector2.INF


## Do menor ao maior, para o maior ficar por cima: [id, nome, lado].
func marcos() -> Array[Array]:
	var saida: Array[Array] = []
	for l in estado.regiao.locais.lista:
		if estado.visitas[l["id"]] != EstadoDoMundo.Visita.OCULTO:
			saida.append([l["id"], l["nome"], 48.0])
	if not evento.is_empty():
		saida.append([EventoDoMapa.ID, evento["nome"], 62.0])
	saida.append(["mosteiro", "Mosteiro", 84.0])
	for l in estado.regiao.lugares:
		saida.append([l.id, l.nome, 78.0 if estado.tomado(l.id) else 90.0])
	return saida


## Um botão invisível em cada marco. Perto de outro, o toque encolhe até à metade do caminho.
func _por_toques() -> void:
	var ficam := marcos()
	for id: String in _toques.keys():
		if not ficam.any(func(m: Array) -> bool: return m[0] == id):
			(_toques[id] as Node).queue_free()
			_toques.erase(id)
	for m in ficam:
		if not _toques.has(m[0]):
			var b := BotaoToque.new("")
			for e: String in ["normal", "hover", "pressed", "hover_pressed"]:
				b.add_theme_stylebox_override(e, StyleBoxEmpty.new())
			b.tocado.connect(func() -> void: tocou.emit(m[0]))
			add_child(b)
			_toques[m[0]] = b
		(_toques[m[0]] as BotaoToque).name = m[1]
	_arrumar()


func _arrumar() -> void:
	if estado == null or size.x < 10.0:
		return
	for id: String in _toques:
		var c := na_folha(onde_fica(id))
		var perto := MENOR_TOQUE
		for outro: String in _toques:
			if outro != id:
				var d := (na_folha(onde_fica(outro)) - c).abs()
				perto = minf(perto, maxf(d.x, d.y))
		var b: BotaoToque = _toques[id]
		b.size = Vector2.ONE * perto
		b.position = c - b.size / 2.0
	queue_redraw()


func _draw() -> void:
	if estado == null or _nevoa == null:
		return
	var r := estado.regiao
	var e := _escala()
	var canto := na_folha(Vector2(-SOBRA[0], -r.tamanho.y - SOBRA[1]))
	var tudo := Rect2(canto, (r.tamanho + Vector2(SOBRA[0] + SOBRA[2], SOBRA[1] + SOBRA[3])) * e)
	draw_texture_rect(Folhas.imagem("vale.jpg"), tudo, false)
	draw_texture_rect(_nevoa, tudo, false)
	_acender_as_vilas(e)
	for m in marcos():
		_marco(m[0], m[2])
	if destino != "" and onde_fica(destino) != Vector2.INF:
		var d := na_folha(onde_fica(destino)) - Vector2(0, 44)
		Folhas.no_meio(self, "luta", "s_marcador", d + Vector2(0, 2), 38.0, Color.BLACK)
		Folhas.no_meio(self, "luta", "s_marcador", d, 30.0, Estilo.OURO)
	var j := na_folha(Vector2(jogador.x, jogador.z))
	for m in marcos():  # em cima de um marco, a seta passa para a beira dele: um não tapa o outro
		var do_marco := na_folha(onde_fica(m[0]))
		var longe := float(m[2]) * 0.5 + 16.0
		if j.distance_to(do_marco) < longe:
			j = do_marco + (Vector2(1, -0.6) if m[0] == "mosteiro" or j == do_marco else j - do_marco).normalized() * longe
	Folhas.no_meio(self, "luta", "halo", j, 62.0, Color(0.3, 1.0, 0.76, 0.85))
	draw_set_transform(j, Vector2(frente.x, frente.z).angle() + PI / 2.0)
	Folhas.no_meio(self, "luta", "s_voce", Vector2.ZERO, 40.0, Color.BLACK)
	Folhas.no_meio(self, "luta", "s_voce", Vector2.ZERO, 32.0)
	draw_set_transform(Vector2.ZERO)


## Janelas acesas de quem resiste, verdes nos quarteirões vencidos. Um desenho só.
func _acender_as_vilas(e: float) -> void:
	var t := Folhas.imagem("luta")
	var h := Folhas.regiao("luta", "halo")
	var uv := Rect2(h.position / t.get_size(), h.size / t.get_size())
	var p := PackedVector2Array()
	var cores := PackedColorArray()
	var uvs := PackedVector2Array()
	var ordem := PackedInt32Array()
	var por := func(c: Vector2, raio: float, cor: Color) -> void:
		var n := p.size()
		for q: Vector2 in [Vector2.ZERO, Vector2.RIGHT, Vector2.ONE, Vector2.DOWN]:
			p.append(c + (q * 2.0 - Vector2.ONE) * raio)
			uvs.append(uv.position + q * uv.size)
			cores.append(cor)
		ordem.append_array(PackedInt32Array([n, n + 1, n + 2, n, n + 2, n + 3]))
	for l in estado.regiao.lugares:
		var vencida := estado.tomado(l.id)
		por.call(na_folha(l.praca["c"]), maxf(l.retangulo().size.x, 46.0) * 0.62 * e, Color(0.2, 1.0, 0.72, 0.34) if vencida else Color(1.0, 0.5, 0.18, 0.26))
		var i := 0
		for casa in l.casas:
			var dele: bool = (estado.quarteiroes[l.id] as Array[bool])[int(casa["q"])]
			i += 1
			if dele or i * 7 % 10 < 6:
				por.call(na_folha(casa["c"]), 5.2 * e, Color(0.3, 1.0, 0.75, 0.75) if dele else Color(1.0, 0.56, 0.2, 0.8))
	por.call(na_folha(estado.regiao.inicio), 30.0 * e, Color(0.2, 1.0, 0.72, 0.3))
	RenderingServer.canvas_item_add_triangle_array(get_canvas_item(), ordem, p, cores, uvs, PackedInt32Array(), PackedFloat32Array(), t.get_rid())


func _marco(id: String, lado: float) -> void:
	var c := na_folha(onde_fica(id))
	var l := estado.regiao.lugar(id)
	if id == escolhido:
		Folhas.no_meio(self, "luta", "halo", c, lado * 2.5, Color(1.0, 0.88, 0.6, 0.9))
	if id == EventoDoMapa.ID:
		Folhas.no_meio(self, "telas", "evento", c, lado * 1.5, Color("9fd0ff"))
		Folhas.no_meio(self, "luta", "s_mare", c, 32.0, Color("9fd0ff"))
		_nome(evento["nome"], c + Vector2(0, lado * 0.62), 25)
		_escrito(evento["relogio"], c + Vector2(0, lado * 0.62 + 26), 22, Color("9fd0ff"), Estilo.numero())
		return
	if l == null and id != "mosteiro":
		_do_campo(id, c, lado)
		return
	var vencida := l == null or estado.tomado(id)
	Folhas.no_meio(self, "luta", "redondo" if vencida else "suprema", c, lado * 1.07)
	Folhas.no_meio(self, "luta", "s_abadia" if l == null else "s_torre", c, lado * 0.42, Estilo.VERDE if vencida else Cartao.BRASA)
	if l and vencida:
		_certo(c + Vector2(lado * 0.36, lado * 0.32), 14.0)
	if vencida:
		Folhas.no_meio(self, "luta", "s_vela", c + Vector2(-lado * 0.5, lado * 0.2), 30.0, Color.BLACK)
		Folhas.no_meio(self, "luta", "s_vela", c + Vector2(-lado * 0.5, lado * 0.2), 26.0, Cartao.VELA)
	_nome("São Romão" if l == null else l.nome, c + Vector2(0, lado * 0.5 + 2.0), 25)


func _do_campo(id: String, c: Vector2, lado: float) -> void:
	var feito := id in feitos
	for q in estado.regiao.locais.lista:
		if q["id"] == id:
			Estilo.moldura("fechada" if feito else "normal").por(get_canvas_item(), Rect2(c - Vector2.ONE * lado / 2.0, Vector2.ONE * lado))
			sinal(self, q["tipo"], c, Estilo.VERDE if feito else Estilo.TEXTO)
			if feito:
				_certo(c + Vector2(lado, lado) * 0.4, 11.0)
			if id == escolhido:
				_nome(q["nome"], c + Vector2(0, lado * 0.5 + 2.0), 25)


func _certo(c: Vector2, r: float) -> void:
	Folhas.no_meio(self, "luta", "conta", c, r * 2.2, Estilo.VERDE)
	Folhas.no_meio(self, "luta", "s_certo", c, r * 1.2)


func _nome(texto: String, topo: Vector2, tam: int) -> void:
	_escrito(texto, topo, tam, Estilo.TEXTO, Estilo.titulo())


## Escrito por baixo de `topo`, sobre uma sombra macia.
func _escrito(texto: String, topo: Vector2, tam: int, cor: Color, fonte: Font) -> void:
	tam = mini(Estilo.corpo(tam), 30)
	var larg := fonte.get_string_size(texto, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x
	var o := Vector2(clampf(topo.x - larg / 2.0, 8.0, size.x - larg - 8.0), minf(topo.y + tam * 0.86, size.y - 12.0))
	Folhas.por(self, "luta", "halo", Rect2(o + Vector2(-larg * 0.25 - 16.0, -tam * 1.35), Vector2(larg * 1.5 + 32.0, tam * 2.1)), Color(0, 0, 0, 0.95))
	draw_string(fonte, o + Vector2(0, 2), texto, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, Color(0, 0, 0, 0.9))
	draw_string(fonte, o, texto, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, cor)


## Um risco para cada tipo de local, que se lê num dedo de tamanho.
static func sinal(em: CanvasItem, tipo: String, c: Vector2, tinta := TINTA) -> void:
	match tipo:
		"cemiterio", "ermida":
			em.draw_line(c + Vector2(0, -7), c + Vector2(0, 7), tinta, 3.0)
			em.draw_line(c + Vector2(-4.5, -2.5), c + Vector2(4.5, -2.5), tinta, 3.0)
			if tipo == "ermida":
				em.draw_arc(c + Vector2(0, 1), 7.0, PI, TAU, 12, tinta, 2.0)
		"moinho":
			for i in 3:
				var v := Vector2.from_angle(i * PI / 3.0) * 7.0
				em.draw_line(c - v, c + v, tinta, 2.5)
		"carvoaria":
			em.draw_colored_polygon(Estilo.chama(c + Vector2(0, 1), 7.5), Color(0.6, 0.22, 0.08))
		"pedreira":
			em.draw_colored_polygon(PackedVector2Array([c + Vector2(-8, 6), c + Vector2(-2, -6), c + Vector2(2, 1), c + Vector2(4, -3), c + Vector2(8, 6)]), tinta)
		"arraial":
			em.draw_colored_polygon(PackedVector2Array([c + Vector2(-7, 6), c + Vector2(0, -7), c + Vector2(7, 6)]), tinta)
		"anta":
			em.draw_line(c + Vector2(-7.5, -4), c + Vector2(7.5, -4), tinta, 4.0)
			em.draw_line(c + Vector2(-4, -4), c + Vector2(-4, 7), tinta, 3.0)
			em.draw_line(c + Vector2(4, -4), c + Vector2(4, 7), tinta, 3.0)
		_:
			em.draw_circle(c, 4.0, tinta)
