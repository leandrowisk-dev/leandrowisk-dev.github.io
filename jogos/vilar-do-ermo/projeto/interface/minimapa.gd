class_name Minimapa
extends BotaoToque
## O vale à volta dele, num aro de ferro. Em cima no mapa é em cima na tela. Tocar abre o mapa grande.
## Mostra só o que muda o caminho: ele, o destino, o evento de agora, elite e chefe à vista, e o lugar por fazer.

## Metros do centro ao aro, e pontos da foto por metro.
const ALCANCE := 34.0
const POR_METRO := 2.0
const LADO_MAXIMO := 1400.0
const CHAO := Color("15130f")
const RUA := Color("8d8268")
const CASA := Color("302c26")
const TRACO := Color("060504")
const AGUA := Color("1d4a4e")

var jornada: Jornada
var volta := 0.0
var _foto := SubViewport.new()
var _mesa := Node2D.new()
var _escala := 1.0
var _franja := 24.0
## O que a foto mostra: o vale, ou a masmorra em que ele está.
var _regiao: Regiao


func _init() -> void:
	super("")
	name = "Mapa"
	size = Vector2(128, 128)
	for e: String in ["normal", "hover", "pressed", "hover_pressed"]:
		add_theme_stylebox_override(e, StyleBoxEmpty.new())


func _ready() -> void:
	_foto.disable_3d = true
	_foto.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(_foto)
	_foto.add_child(_mesa)
	_mesa.draw.connect(_desenhar_o_vale)
	Eventos.terreno_mudou.connect(_fotografar)


## Outra jornada: a foto do vale tira-se uma vez, e daí em diante só se anda por cima dela.
func seguir(qual: Jornada) -> void:
	jornada = qual
	_fotografar(jornada.regiao)


func _fotografar(de: Regiao) -> void:
	_regiao = de
	var t := _regiao.tamanho + Vector2.ONE * _franja * 2.0
	_escala = minf(POR_METRO, LADO_MAXIMO / maxf(t.x, t.y))
	_foto.size = Vector2i(t * _escala)
	_mesa.queue_redraw()
	_foto.render_target_update_mode = SubViewport.UPDATE_ONCE


func _na_foto(c: Vector2) -> Vector2:
	return (c - _regiao.origem + Vector2(0, _regiao.tamanho.y) + Vector2.ONE * _franja) * _escala


## Tudo num desenho só: rua a rua e casa a casa, este quadro pedia mais de 250.
func _desenhar_o_vale() -> void:
	if not is_instance_valid(jornada):
		return
	var r := _regiao
	var v := {"pontos": PackedVector2Array(), "cores": PackedColorArray(), "ordem": PackedInt32Array()}
	var tudo := Vector2(_foto.size)
	_quadrado(v, tudo / 2.0, tudo / 2.0, 0.0, CHAO)
	_risco(v, r.rio, r.rio_largura * 1.3, AGUA)
	if r is Galeria:
		for caixa in (r as Galeria).aberturas:
			_quadrado(v, _na_foto(caixa.get_center()), caixa.size / 2.0 * _escala + Vector2.ONE * 0.5, 0.0, RUA)
	for e: Dictionary in r.estradas:
		_risco(v, e["pontos"], maxf(float(e["larg"]), 3.0), RUA)
	for l in r.lugares:
		for q in l.ruas:
			_risco(v, q["pontos"], maxf(float(q["larg"]), 3.0), RUA)
		var raio := Vector2.ONE * float(l.praca["r"]) * _escala
		for i in 6:  # seis quadrados rodados fazem a praça redonda
			_quadrado(v, _na_foto(l.praca["c"]), raio * 0.72, PI / 12.0 * i, RUA)
	for l in r.lugares:
		for casa in l.casas:
			var meia := (casa["meia"] as Vector2) * _escala
			_quadrado(v, _na_foto(casa["c"]), meia + Vector2.ONE * 0.8, -float(casa["giro"]), TRACO)
			_quadrado(v, _na_foto(casa["c"]), meia - Vector2.ONE * 0.7, -float(casa["giro"]), CASA)
	RenderingServer.canvas_item_add_triangle_array(_mesa.get_canvas_item(), v["ordem"], v["pontos"], v["cores"])


static func _quadrado(v: Dictionary, c: Vector2, meia: Vector2, giro: float, cor: Color) -> void:
	var n: int = v["pontos"].size()
	for canto: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
		v["pontos"].append(c + (canto * meia).rotated(giro))
		v["cores"].append(cor)
	v["ordem"].append_array(PackedInt32Array([n, n + 1, n + 2, n, n + 2, n + 3]))


func _risco(v: Dictionary, pontos: PackedVector2Array, metros: float, cor: Color) -> void:
	var meio := metros * _escala / 2.0
	for i in pontos.size() - 1:
		var a := _na_foto(pontos[i])
		var b := _na_foto(pontos[i + 1])
		_quadrado(v, (a + b) / 2.0, Vector2(a.distance_to(b) / 2.0 + meio * 0.5, meio), (b - a).angle(), cor)


func _process(_delta: float) -> void:
	if is_visible_in_tree():
		queue_redraw()


func _draw() -> void:
	var c := size / 2.0
	var r := size.x * 0.425
	if not is_instance_valid(jornada) or not is_instance_valid(jornada.frade):
		Folhas.no_meio(self, "luta", "mapa_aro", c, size.x * 1.26)
		return
	var camera := get_viewport().get_camera_3d()
	var giro := camera.global_rotation.y if camera else 0.0
	var ele := Vector2(jornada.frade.position.x, jornada.frade.position.z)
	var bordas := PackedVector2Array()
	var na_foto := PackedVector2Array()
	for i in 40:
		var d := Vector2.from_angle(TAU * i / 40.0)
		bordas.append(c + d * r)
		na_foto.append(_na_foto(ele + d.rotated(-giro) * ALCANCE) / Vector2(_foto.size))
	draw_colored_polygon(bordas, Color.WHITE, na_foto, _foto.get_texture())
	var por := func(onde: Vector3, peca: String, tamanho: float, cor: Color, na_beira: bool) -> void:
		var v := (Vector2(onde.x, onde.z) - ele).rotated(giro) * r / ALCANCE
		if v.length() > r - 9.0:
			if not na_beira:
				return
			v = v.limit_length(r - 7.0)
		Folhas.no_meio(self, "luta", peca, c + v, tamanho + 6.0, TRACO)
		Folhas.no_meio(self, "luta", peca, c + v, tamanho, cor)
	for a in jornada.atividades.todas if not _regiao is Galeria else []:
		if a.id not in jornada.usados:
			por.call(a.ponto("usar"), "conta", 15.0, Color("e4d6b0"), false)
	for camp: Campones in jornada.camponeses:
		if camp.vivo() and camp.de_elite():
			por.call(camp.position, "conta", 14.0, Color("ff6a2a"), false)
	for n in jornada.despojos.no_chao:  # a Lendária espera por ele, e vê-se de longe
		if n["item"]["raridade"] == "lendario":
			por.call(n["onde"], "s_losango", 17.0, Estilo.RARIDADES["lendario"], true)
	var ev := jornada.regente.agora if not _regiao is Galeria else null
	if ev:
		por.call(ev.centro(), "s_suprema", 20.0, Estilo.DESTAQUE, true)
	if _regiao is Galeria:
		var falta := jornada.proximo_destino()
		if falta != Vector3.INF:
			por.call(falta, "s_losango", 17.0, Estilo.OURO, true)
	var id := jornada.o_que_importa() if not _regiao is Galeria else ""
	if id != "":
		var onde := jornada.onde_fica(id)
		if onde != Vector3.INF:
			por.call(onde, "s_losango", 17.0, Estilo.OURO, true)
	var f := jornada.frade.global_basis.z
	var aponta := Vector2(f.x, f.z).rotated(giro)
	draw_set_transform(c, aponta.angle() + PI / 2.0)
	Folhas.no_meio(self, "luta", "s_voce", Vector2.ZERO, 32.0, TRACO)
	Folhas.no_meio(self, "luta", "s_voce", Vector2.ZERO, 24.0, Estilo.luz_clara())
	draw_set_transform(Vector2.ZERO)
	Folhas.no_meio(self, "luta", "mapa_aro", c, size.x * 1.26)
