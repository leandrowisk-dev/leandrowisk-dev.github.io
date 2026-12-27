class_name Minimapa
extends BotaoToque
## O vale à volta dele, num aro de osso. Em cima no mapa é em cima na tela. Tocar abre o mapa grande.
## Mostra só o que muda o caminho: ele, o destino, o evento de agora, elite e chefe à vista, e o lugar por fazer.

## Metros do centro ao aro, e pontos da foto por metro.
const ALCANCE := 34.0
const POR_METRO := 2.0
const LADO_MAXIMO := 1400.0
const CHAO := Color("141a1e")
const RUA := Color("56686a")
const CASA := Color("26323a")
const TRACO := Color("050708")
const AGUA := Color("1d4a4e")

var jornada: Jornada
var volta := 0.0
var _foto := SubViewport.new()
var _mesa := Node2D.new()
var _escala := 1.0
var _franja := 24.0


func _init() -> void:
	super("")
	name = "Mapa"
	size = Vector2(150, 150)
	for e: String in ["normal", "hover", "pressed", "hover_pressed"]:
		add_theme_stylebox_override(e, StyleBoxEmpty.new())


func _ready() -> void:
	_foto.disable_3d = true
	_foto.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(_foto)
	_foto.add_child(_mesa)
	_mesa.draw.connect(_desenhar_o_vale)


## Outra jornada: a foto do vale tira-se uma vez, e daí em diante só se anda por cima dela.
func seguir(qual: Jornada) -> void:
	jornada = qual
	var t := jornada.regiao.tamanho + Vector2.ONE * _franja * 2.0
	_escala = minf(POR_METRO, LADO_MAXIMO / maxf(t.x, t.y))
	_foto.size = Vector2i(t * _escala)
	_mesa.queue_redraw()
	_foto.render_target_update_mode = SubViewport.UPDATE_ONCE


func _na_foto(c: Vector2) -> Vector2:
	return (c + Vector2(0, jornada.regiao.tamanho.y) + Vector2.ONE * _franja) * _escala


func _desenhar_o_vale() -> void:
	if not is_instance_valid(jornada):
		return
	var r := jornada.regiao
	_mesa.draw_rect(Rect2(Vector2.ZERO, _foto.size), CHAO)
	for par: Array in [[r.rio, r.rio_largura * 1.3, AGUA]] + r.estradas.map(func(e: Dictionary) -> Array: return [e["pontos"], maxf(float(e["larg"]), 3.0), RUA]):
		_risco(par[0], par[1], par[2])
	for l in r.lugares:
		for q in l.ruas:
			_risco(q["pontos"], maxf(float(q["larg"]), 3.0), RUA)
		_mesa.draw_circle(_na_foto(l.praca["c"]), float(l.praca["r"]) * _escala, RUA)
		for casa in l.casas:
			_mesa.draw_set_transform(_na_foto(casa["c"]), -float(casa["giro"]))
			var meia := (casa["meia"] as Vector2) * _escala
			_mesa.draw_rect(Rect2(-meia, meia * 2.0), CASA)
			_mesa.draw_rect(Rect2(-meia, meia * 2.0), TRACO, false, 1.5)
		_mesa.draw_set_transform(Vector2.ZERO)


func _risco(pontos: PackedVector2Array, metros: float, cor: Color) -> void:
	var p := PackedVector2Array()
	for c in pontos:
		p.append(_na_foto(c))
	if p.size() > 1:
		_mesa.draw_polyline(p, cor, metros * _escala)


func _process(_delta: float) -> void:
	if is_visible_in_tree():
		queue_redraw()


func _draw() -> void:
	var c := size / 2.0
	var lado := size.x * Caras.SOBRA
	var r := lado * 0.36
	Folhas.no_meio(self, "luta", "redondo", c, lado)
	if not is_instance_valid(jornada) or not is_instance_valid(jornada.frade):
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
	for a in jornada.atividades.todas:
		if a.id not in jornada.usados:
			por.call(a.ponto("usar"), "conta", 15.0, Color("e4d6b0"), false)
	for camp: Campones in jornada.camponeses:
		if camp.vivo() and camp.de_elite():
			por.call(camp.position, "conta", 14.0, Color("ff6a2a"), false)
	var ev := jornada.regente.agora
	if ev:
		por.call(ev.centro(), "s_suprema", 20.0, Estilo.VERDE, true)
	var id := jornada.o_que_importa()
	if id != "":
		var onde := jornada.onde_fica(id)
		if onde != Vector3.INF:
			por.call(onde, "s_losango", 17.0, Estilo.OURO, true)
	var f := jornada.frade.global_basis.z
	var aponta := Vector2(f.x, f.z).rotated(giro)
	draw_set_transform(c, aponta.angle() + PI / 2.0)
	Folhas.no_meio(self, "luta", "s_voce", Vector2.ZERO, 32.0, TRACO)
	Folhas.no_meio(self, "luta", "s_voce", Vector2.ZERO, 24.0, Color("53f0c0"))
	draw_set_transform(Vector2.ZERO)
