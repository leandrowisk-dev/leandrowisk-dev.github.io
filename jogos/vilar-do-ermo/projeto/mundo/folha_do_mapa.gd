class_name FolhaDoMapa
extends Control
## O mapa do vale: um pergaminho em cima da mesa da cripta (`mapa.jpg`, de `interface/nova/motor/mapa.py`, tinta tirada da planta do jogo).
## Aqui põe-se o que muda: lacres nas vilas, pregos nos lugares, a Maré, a névoa, o fio do caminho e ele. Só desenha e diz o que foi
## tocado; o cartão e os textos são do `Mapa`.

signal tocou(id: String)

const TINTA := Color(0.16, 0.12, 0.1)
## A pintura tem 1280 x 960; a tela de desenho começa 184 abaixo do alto dela. Numa tela alta vê-se mais mesa.
const PINTURA := Rect2(0, -184, 1280, 960)
## A folha de pergaminho, e os metros que ela tem para lá do vale. Os mesmos de `mapa.py`.
const FOLHA := Rect2(34, 66, 826, 544)
const SOBRA := 15.0
const METROS_DA_NEVOA := 5.0
const MENOR_TOQUE := 84.0
const ESCRITO := Color("1d0f05")
## O que acontece agora ou está escolhido, escrito em tinta de ouro queimado; e o que é ganho.
const ESCRITO_ACESO := Color("5c3206")
const ESCRITO_MELHOR := Color("31430a")
## A cartela do nome: a altura dela por ponto de letra, e quanto das pontas rasgadas não estica.
const CARTELA := 1.75
const PONTA := 0.12
## Deitado, o que fica por baixo da folha para a legenda. Em pé, quanto a folha estica para usar a altura.
const PARA_A_LEGENDA := 46.0
const ESTICA := 1.45
const FIO := Color("7c1717")
## Onde se escreve cada nome, à volta da marca, e por que lado se prende: -1 acaba ali, 0 ao meio, 1 começa ali. Os outros vão por baixo.
const NOMES := {"vilar_do_ermo": [Vector2(0, 72), 0], "mosteiro": [Vector2(56, 12), 1], "pedralva": [Vector2(4, 70), 0], "casal_do_souto": [Vector2(0, 72), 0],
	"covas_dos_rocadores": [Vector2(30, 6), 1], "moinho_do_passadico": [Vector2(-20, 44), 0], "carvoaria_do_cepo": [Vector2(24, 4), 1], "pedreira_da_ponte": [Vector2(-34, 36), 0],
	"anta_da_moura": [Vector2(-22, 38), 0], "ermida_da_charneca": [Vector2(-20, 36), -1], "arraial_da_vigia": [Vector2(-8, 40), 0]}

var estado: EstadoDoMundo
var jogador := Vector3.ZERO
var frente := Vector3.BACK
var escolhido := ""
var destino := ""
## O evento de agora: {c, caixa (Rect2, já com o raio), nome, relogio, tinta (a cor que pinta a terra)}. Vazio = não há.
var evento: Dictionary = {}
## Lugares do campo que já deram o prêmio.
var feitos: Array = []
## {id, degrau}: o lugar das Ondas leva o anel com o lume em vez do prego. Vazio = ainda não se abriram.
var das_ondas: Dictionary = {}
## {id, nome}: o lugar da masmorra leva o anel com a porta. Vazio = ainda não se abriu.
var da_masmorra: Dictionary = {}
## O caminho até ao que está escolhido, no chão do vale.
var fio := PackedVector2Array()
## O que se vê do pergaminho, sem ficar por baixo das barras.
var livre := Rect2()
var _e := Vector2.ONE
var _canto := Vector2.ZERO
var _nevoa: ImageTexture
var _toques: Dictionary = {}


func _ready() -> void:
	clip_contents = true
	resized.connect(_arrumar)


## Chame ao abrir: refaz a névoa e os marcos.
func atualizar() -> void:
	var r := estado.regiao
	var w := ceili((r.tamanho.x + SOBRA * 2.0) / METROS_DA_NEVOA)
	var h := ceili((r.tamanho.y + SOBRA * 2.0) / METROS_DA_NEVOA)
	var foto := Image.create(w, h, false, Image.FORMAT_RGBA8)
	for y in h:
		for x in w:
			var fora := Vector2((x + 0.5) * METROS_DA_NEVOA - SOBRA, (y + 0.5) * METROS_DA_NEVOA - r.tamanho.y - SOBRA)
			var c := fora.clamp(Vector2(1.0, 1.0 - r.tamanho.y), Vector2(r.tamanho.x - 1.0, -1.0))
			var cor := Color(0.05, 0.03, 0.02, 0.0)
			var verde := maxf(estado.corrupcao.quanto(c), estado.corrupcao.do_rasto(c))
			var e := minf(estado.corrupcao.do_evento(c) * 6.0, 1.0) if not evento.is_empty() else 0.0
			if e > 0.0:
				cor = Color(evento["tinta"], e * 0.3)
			elif verde > 0.0:
				cor = Color(Estilo.luz().darkened(0.6), verde * 0.24)
			elif estado.na_nevoa(c):
				cor.a = 0.2
			cor.a *= clampf(minf(minf(x, w - 1 - x), minf(y, h - 1 - y)) / 3.0, 0.0, 1.0)  # a beira queimada da folha fica como está
			foto.set_pixel(x, y, cor)
	if _nevoa == null:
		_nevoa = ImageTexture.create_from_image(foto)
	else:
		_nevoa.update(foto)
	_por_toques()


func na_folha(c: Vector2) -> Vector2:
	var t := estado.regiao.tamanho
	return _canto + (FOLHA.position + (c + Vector2(SOBRA, SOBRA + t.y)) / (t + Vector2.ONE * SOBRA * 2.0) * FOLHA.size) * _e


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
		if l["id"] == das_ondas.get("id", ""):
			saida.append([l["id"], "Ondas", 84.0])
		elif l["id"] == da_masmorra.get("id", ""):
			saida.append([l["id"], da_masmorra["nome"], 84.0])
		elif estado.visitas[l["id"]] != EstadoDoMundo.Visita.OCULTO:
			saida.append([l["id"], l["nome"], 60.0])
	if not evento.is_empty():
		saida.append([EventoDoMapa.ID, evento["nome"], 110.0])
	saida.append(["mosteiro", "Mosteiro", 90.0])
	for l in estado.regiao.lugares:
		saida.append([l.id, l.nome, 90.0])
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


## Onde o pergaminho cai nesta tela, sempre inteiro: deitado, entre as abas e a legenda; em pé, a toda a largura.
func _arrumar() -> void:
	if estado == null or size.x < 10.0:
		return
	if size.y > size.x:
		_e = Vector2(1.0, clampf(size.y / size.x / 1.6, 1.0, ESTICA)) * size.x / (FOLHA.size.x + 24.0)
		_canto = Vector2((12.0 - FOLHA.position.x) * _e.x, Livro.alto(size) - 6.0 - FOLHA.position.y * _e.y)
	else:
		var alto := Livro.alto(size) - 8.0
		_e = Vector2.ONE * minf(maxf(size.x / PINTURA.size.x, size.y / PINTURA.size.y), (size.y - alto - PARA_A_LEGENDA) / FOLHA.size.y)
		_canto = Vector2(0, alto - FOLHA.position.y * _e.y)
	livre = Rect2(_canto + FOLHA.position * _e, FOLHA.size * _e)
	for id: String in _toques:
		var c := na_folha(onde_fica(id))
		var perto := MENOR_TOQUE
		for outro: String in _toques:
			if outro != id:
				var d := (na_folha(onde_fica(outro)) - c).abs()
				perto = minf(perto, maxf(d.x, d.y))
		var b: BotaoToque = _toques[id]
		b.size = Vector2.ONE * perto
		b.position = (c - b.size / 2.0).clamp(Vector2.ZERO, size - b.size)
	queue_redraw()


## Quanto as marcas crescem: numa folha pequena encolhem menos do que ela.
func _da_marca() -> float:
	return clampf(minf(_e.x, _e.y), 0.8, 1.3)


func _draw() -> void:
	if estado == null or _nevoa == null:
		return
	Mesa.pintar(self, "mapa.jpg", Rect2(_canto + PINTURA.position * _e, PINTURA.size * _e), size)
	draw_texture_rect(_nevoa, livre, false)
	if not evento.is_empty():
		_mare()
	if fio.size() > 1:
		_o_fio()
	var todos := marcos()
	for m in todos:  # primeiro o que é da mesma folha de peças, depois as letras: poucos lotes
		_marco(m[0])
	for m in todos:
		if m[0] == escolhido:
			var lado: float = m[2] * _da_marca() + 14.0
			Estilo.moldura("cantos").por(get_canvas_item(), Rect2(na_folha(onde_fica(m[0])) - Vector2.ONE * lado / 2.0, Vector2.ONE * lado))
	_ele(todos)
	for cartela: bool in [true, false]:
		for m in todos:
			_nome(m[0], m[1], cartela)


func _peca(nome: String, c: Vector2, lado: float, cor := Color.WHITE) -> void:
	Folhas.no_meio(self, "telas", nome, c, lado, cor)


func _marco(id: String) -> void:
	var c := na_folha(onde_fica(id))
	var m := _da_marca()
	if id == EventoDoMapa.ID:
		return
	var l := estado.regiao.lugar(id)
	if id in [das_ondas.get("id", ""), da_masmorra.get("id", "")]:
		Folhas.no_meio(self, "luta", "halo", c + Vector2(3, 7) * m, 104.0 * m, Color(0.05, 0.02, 0.01, 0.75))
		TelaDasOndas.icone(self, "s_fogo" if id == das_ondas.get("id", "") else "s_porta", c, 74.0 * m, Estilo.DESTAQUE if id == das_ondas.get("id", "") else Estilo.AVISO)
		return
	if l == null and id != "mosteiro":
		_peca("prego_feito" if id in feitos else "prego", c + Vector2(4, 0) * m, 76.0 * m)
		return
	# o recorte vai mais para a direita e para baixo, por causa da sombra
	if l == null:  # a casa dele: o emblema da classe
		Folhas.no_meio(self, "luta", "halo", c + Vector2(4, 8) * m, 112.0 * m, Color(0.05, 0.02, 0.01, 0.8))
		Folhas.no_meio(self, Folhas.da_classe(), "emblema", c, 82.0 * m)
	else:
		_peca("lacre_vencida" if estado.tomado(id) else "lacre_por_vencer", c + Vector2(18, 0) * m, 176.0 * m)
	if id == destino:
		var d := c - Vector2(0, 58) * m
		Folhas.no_meio(self, "luta", "s_marcador", d + Vector2(0, 2), 36.0, Color(0.1, 0.03, 0.02, 0.9))
		Folhas.no_meio(self, "luta", "s_marcador", d, 28.0, Estilo.OURO)


## O pergaminho arde à volta de onde a Maré corre.
func _mare() -> void:
	var c := na_folha(evento["c"])
	_peca("mare", c, 150.0 * _da_marca(), Estilo.DESTAQUE)


## O fio de lã vermelha, por cima do caminho que o jogo mostraria no chão.
func _o_fio() -> void:
	var p := PackedVector2Array()
	for q in fio:
		p.append(na_folha(q))
	var g := 5.5 * _da_marca()
	draw_set_transform(Vector2(4, 6) * _da_marca())
	draw_polyline(p, Color(0.05, 0.02, 0.01, 0.42), g + 1.0, true)
	draw_set_transform(Vector2.ZERO)
	draw_polyline(p, Color("2c0707"), g + 1.5, true)
	draw_polyline(p, FIO, g - 1.0, true)
	var luz := PackedVector2Array()
	for q in p:
		luz.append(q - Vector2(0.8, 1.2))
	draw_polyline(luz, Color(0.78, 0.25, 0.2, 0.55), 1.4, true)


## O alfinete dele, com a seta para onde olha. Em cima de um marco, passa para a beira: um não tapa o outro.
func _ele(todos: Array[Array]) -> void:
	var j := na_folha(Vector2(jogador.x, jogador.z))
	for m in todos:
		var do_marco := na_folha(onde_fica(m[0]))
		var longe := (float(m[2]) * 0.5 + 18.0) * _da_marca()
		if j.distance_to(do_marco) < longe:
			j = do_marco + (Vector2(-1, -0.35) if m[0] == "mosteiro" or j == do_marco else j - do_marco).normalized() * longe
	alfinete(self, j - Vector2(0, 6), Vector2(frente.x, frente.z).angle() + PI / 2.0)


## A legenda usa o mesmo, mais pequeno.
static func alfinete(em: CanvasItem, c: Vector2, vira := 0.0, vezes := 1.0) -> void:
	Folhas.no_meio(em, "luta", "halo", c + Vector2(3, 6) * vezes, 62.0 * vezes, Color(0, 0, 0, 0.7))
	Folhas.no_meio(em, "luta", "conta", c, 44.0 * vezes, Estilo.luz())
	Folhas.no_meio(em, "luta", "conta", c, 37.0 * vezes, Color(Estilo.luz().darkened(0.68), 1.0))
	em.draw_set_transform(c, vira)
	Folhas.no_meio(em, "luta", "s_voce", Vector2.ZERO, 27.0 * vezes, Estilo.luz_clara())
	em.draw_set_transform(Vector2.ZERO)


## Só as vilas e o que está escolhido têm nome: com o vale todo descoberto, doze cartelas tapavam-se umas às outras. Os outros dizem-no ao tocar.
func _nome(id: String, texto: String, cartela: bool) -> void:
	var c := na_folha(onde_fica(id))
	var m := _da_marca()
	var pequena := size.y > size.x
	if id == EventoDoMapa.ID:
		var baixo := c + Vector2(0, 78) * m
		for l: String in ["mosteiro"] + estado.regiao.lugares.map(func(x: Planta) -> String: return x.id):  # o nome de uma vila já está ali: vai por cima
			var dela: Array = NOMES.get(l, [Vector2(0, 72), 0])
			var d := (na_folha(onde_fica(l)) + (dela[0] as Vector2) * m + Vector2(60.0 * int(dela[1]), 0) - baixo).abs()
			if d.x < 230.0 and d.y < 44.0:
				baixo = c - Vector2(0, 58) * m
				break
		_escrever("%s, %s" % [evento["nome"], evento["relogio"]], baixo, 0, 26 if not pequena else 23, ESCRITO_ACESO, Estilo.titulo(), cartela)
		return
	var da_vila := id == "mosteiro" or estado.regiao.lugar(id) != null
	if id == das_ondas.get("id", ""):
		var por_baixo := c + Vector2(0, 58.0 * m if not pequena else 40.0 + 24.0 * m)
		_escrever("Ondas, degrau %d" % int(das_ondas["degrau"]), por_baixo, 0, 21, ESCRITO_ACESO, Estilo.numero(), cartela)
		return
	if id == da_masmorra.get("id", ""):
		_escrever(texto, _sem_tapar(c, c + Vector2(0, 58.0 * m if not pequena else 40.0 + 24.0 * m), 0, texto), 0, 21, ESCRITO_ACESO, Estilo.numero(), cartela)
		return
	if not da_vila and id != escolhido:
		return
	var onde: Array = NOMES.get(id, [Vector2(0, 48), 0])
	var lado: int = onde[1]
	var p: Vector2 = c + (onde[0] as Vector2) * m
	if pequena and lado != 0 and da_vila:
		lado = 0
		p = c + Vector2(0, 66) * m
	if not da_vila:
		_escrever(texto, _sem_tapar(c, p, lado, texto), 0, 21, ESCRITO, Estilo.numero(), cartela)
		return
	_escrever("São Romão" if id == "mosteiro" else texto, p, lado, (27 if not pequena else 25) if da_vila else 21, ESCRITO, Estilo.titulo() if da_vila else Estilo.numero(), cartela)


## O meio da linha para o nome de um lugar pequeno: o primeiro sítio à volta dele que não tapa o lacre nem o nome de uma vila.
func _sem_tapar(c: Vector2, p: Vector2, lado: int, texto: String) -> Vector2:
	var m := _da_marca()
	var larg := Estilo.numero().get_string_size(texto, HORIZONTAL_ALIGNMENT_LEFT, -1, Estilo.corpo(21)).x
	var ocupado: Array[Rect2] = []
	for l: String in ["mosteiro"] + estado.regiao.lugares.map(func(x: Planta) -> String: return x.id):
		var dela := na_folha(onde_fica(l))
		ocupado.append(Rect2(dela, Vector2.ZERO).grow(42.0 * m))
		var n: Array = NOMES.get(l, [Vector2(0, 72), 0])
		var meio := dela + (n[0] as Vector2) * m + Vector2(80.0 * int(n[1]), -8.0)
		ocupado.append(Rect2(meio, Vector2.ZERO).grow_individual(110, 20, 110, 20))
	var largo := larg / 2.0 + 24.0
	for onde: Vector2 in [p + Vector2(larg / 2.0 * lado, 0), c + Vector2(0, 48) * m, c - Vector2(0, 34) * m, c + Vector2(30.0 * m + largo, 8), c + Vector2(-30.0 * m - largo, 8),
			c + Vector2(0, 90) * m, c - Vector2(0, 80) * m]:
		var ali := Rect2(onde - Vector2(largo, 26), Vector2(largo * 2.0, 38))
		if livre.encloses(ali) and not ocupado.any(func(r: Rect2) -> bool: return r.intersects(ali)):
			return onde
	return p + Vector2(larg / 2.0 * lado, 0)


## Um nome na sua cartela. `onde` = a linha da letra. Primeiro todas as cartelas, depois todas as letras: poucos lotes.
func _escrever(texto: String, onde: Vector2, lado: int, tam: int, cor: Color, fonte: Font, cartela: bool) -> void:
	tam = mini(Estilo.corpo(tam), 30)
	var larg := fonte.get_string_size(texto, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x
	var x := onde.x - larg * (0.5 if lado == 0 else (1.0 if lado < 0 else 0.0))
	var o := Vector2(clampf(x, livre.position.x + 30.0, livre.end.x - larg - 30.0), onde.y).round()
	if not cartela:
		draw_string(fonte, o, texto, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, cor)
		return
	por_cartela(self, o, larg, tam)


## A tira de pergaminho claro por baixo de uma linha de texto: `o` = onde a letra começa.
static func por_cartela(em: CanvasItem, o: Vector2, larg: float, tam: int) -> void:
	var alto := roundf(tam * CARTELA)
	var ponta := roundf(alto * 0.62)
	var y := roundf(o.y - tam * 0.32 - alto * 0.47)
	var de := o.x - ponta * 0.72
	var ate := o.x + larg + ponta * 0.8
	Folhas.por(em, "telas", "cartela", Rect2(de, y, ponta, alto), Color.WHITE, Rect2(0, 0, PONTA, 1))
	Folhas.por(em, "telas", "cartela", Rect2(de + ponta, y, ate - de - ponta * 2.0, alto), Color.WHITE, Rect2(PONTA, 0, 1.0 - PONTA * 2.0, 1))
	Folhas.por(em, "telas", "cartela", Rect2(ate - ponta, y, ponta, alto), Color.WHITE, Rect2(1.0 - PONTA, 0, PONTA, 1))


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
			em.draw_colored_polygon(Estilo.chama(c + Vector2(0, 1), 7.5), Color(0.6, 0.22, 0.08) if tinta == TINTA else tinta)  # no pergaminho, brasa; num anel escuro, a cor dos outros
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
