class_name SinaisDosLugares
extends Node3D
## O que se vê das atividades do campo: feixe de luz que convida, covas e lajes acesas, chamas das velas, a pedra da
## anta, a sombra da pedra que cai, o olhar da ronda e a marca da mó. Só mostra; quem decide é a `Atividade`.
## Os lugares ficam a 60 m um do outro: só um é desenhado por vez, com as mesmas malhas.

const LONGE := 30.0
const LADOS := 28

static var _material: StandardMaterial3D

var atividades: Atividades
var frade: Node3D
## Todas as luzes de chão e os feixes numa malha só: um desenho.
var _marcas := MeshInstance3D.new()
var _ultimas := ""
var _sombra := MeshInstance3D.new()
var _olhar := MeshInstance3D.new()
var _pedra: Node3D
var _porta: Node3D
var _marca_da_mo: Node3D
var _chamas := Node3D.new()
var _acesas: Array[int] = [-1]
var _t := 0.0


func _init(as_atividades: Atividades) -> void:
	name = "SinaisDosLugares"
	atividades = as_atividades


func _ready() -> void:
	_marcas.material_override = tinta()
	for no: MeshInstance3D in [_marcas, _sombra, _olhar]:
		no.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(no)
	for no: MeshInstance3D in [_sombra, _olhar]:
		no.material_override = AvisoNoChao.tinta()
	(_olhar.material_override as ShaderMaterial).set_shader_parameter("cor", Color(1.0, 0.72, 0.25))
	_pedra = pedra()
	_porta = porta()
	_marca_da_mo = marca_da_mo()
	for no: Node3D in [_pedra, _porta, _marca_da_mo, _chamas]:
		add_child(no)
	_esconder(null)


## Luz lisa com a força na cor do ponto. Uma só para todos.
static func tinta() -> StandardMaterial3D:
	if _material == null or not is_instance_valid(_material):
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		m.vertex_color_use_as_albedo = true
		_material = m
	return _material


## Um de cada, para a tela de carregamento.
static func amostra(onde: Vector3) -> Node3D:
	var pai := Node3D.new()
	pai.position = onde
	var luz := MeshInstance3D.new()
	luz.mesh = malha([{"c": Vector3.ZERO, "raio": 0.6, "cor": Color.WHITE, "alto": 1.0}])
	luz.material_override = tinta()
	luz.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	pai.add_child(luz)
	var aviso := MeshInstance3D.new()
	aviso.mesh = AvisoNoChao._fatia(0.6, PI)
	aviso.material_override = AvisoNoChao.tinta()
	aviso.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	pai.add_child(aviso)
	for no: Node3D in [pedra(), porta(), marca_da_mo(), chamas([Vector3.ZERO])]:
		pai.add_child(no)
	return pai


# --- as peças ---

static func pedra() -> Node3D:
	var no := Node3D.new()
	var p := Pedreiro.new(9)
	for i in 3:
		p.caixa("muro", Transform3D(Basis.from_euler(Vector3(0.6 * i, 0.9 * i, 0.4)), Vector3(0.12 * i, 0, 0)), Vector3(1.0, 0.8, 0.9) * (1.0 - 0.14 * i), Color(0.3, 0.29, 0.28))
	p.entregar(no)
	return no


## A laje em pé que tapa o corredor da anta.
static func porta() -> Node3D:
	var no := Node3D.new()
	var p := Pedreiro.new(21)
	p.caixa("muro", Transform3D(Basis(Vector3.RIGHT, 0.05), Vector3(0, 0.85, 0)), Vector3(1.75, 1.7, 0.34), Color(0.34, 0.335, 0.31))
	p.caixa("muro", Transform3D(Basis(Vector3.BACK, 0.06), Vector3(0, 1.72, 0)), Vector3(1.4, 0.16, 0.3), Color(0.4, 0.39, 0.36))
	for i in 2:  # espiral gravada: um risco claro, para se notar que não é uma pedra qualquer
		p.caixa("luz", Transform3D(Basis(Vector3.BACK, PI / 4.0 * (1 + 2 * i)), Vector3(0, 1.0, 0.19)), Vector3(0.62, 0.07, 0.02), Color(0.98, 0.78, 0.42))
	p.entregar(no)
	return no


## Risco aceso que roda com a mó, e o batente parado do lado de quem bate.
static func marca_da_mo() -> Node3D:
	var no := Node3D.new()
	var roda := Node3D.new()
	roda.name = "Roda"
	no.add_child(roda)
	var p := Pedreiro.new(5)
	p.caixa("luz", Transform3D(Basis.IDENTITY, Vector3(0, 0.78, 0.6)), Vector3(0.2, 0.06, 0.96), Color(1.0, 0.8, 0.36))
	p.caixa("luz", Transform3D(Basis.IDENTITY, Vector3(0, 0.62, 1.1)), Vector3(0.24, 0.3, 0.06), Color(1.0, 0.8, 0.36))
	p.entregar(roda)
	p.caixa("luz", Transform3D(Basis.IDENTITY, Vector3(0.36, 0.72, 1.24)), Vector3(0.09, 0.09, 0.4), Color(0.3, 1.0, 0.72))
	p.caixa("luz", Transform3D(Basis.IDENTITY, Vector3(-0.36, 0.72, 1.24)), Vector3(0.09, 0.09, 0.4), Color(0.3, 1.0, 0.72))
	p.entregar(no)
	return no


static func chamas(onde: Array) -> Node3D:
	var no := Node3D.new()
	var p := Pedreiro.new(2)
	for c: Vector3 in onde:
		for v: Array in [[Vector3(0, 0.96, 0), 1.0], [Vector3(-0.11, 0.84, -0.06), 0.8], [Vector3(0.1, 0.88, -0.09), 0.9]]:
			var o: Vector3 = c + v[0]
			var u := Vector3(0.7, 0, -0.7) * 0.07 * float(v[1])
			var cima := o + Vector3(0, 0.3 * float(v[1]), 0)
			p.quadro("luz", [o - u, o + u, cima, cima], [Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO], Vector3(0.7, 0, 0.7), [Color(1.0, 0.8, 0.4)])
	p.entregar(no)
	return no


## Cada marca: disco fraco, borda forte e, se tem `alto`, um feixe virado para a câmera (que nunca gira).
static func malha(marcas: Array) -> Mesh:
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	var lado := Vector3(1, 0, 0).rotated(Vector3.UP, deg_to_rad(float(Dados.tabela("regras")["camera"]["volta"])))
	for m: Dictionary in marcas:
		var c: Vector3 = m["c"]
		c.y = m.get("y", 0.05)
		var r: float = m["raio"]
		var cor: Color = m["cor"]
		var faixas := [[0.0, 0.3], [0.8, 0.22], [0.88, 1.0], [0.96, 1.0], [1.08, 0.0]]
		for i in LADOS:
			for f in 4:
				for par: Array in [[i, f], [i + 1, f], [i + 1, f + 1], [i, f], [i + 1, f + 1], [i, f + 1]]:
					var a: float = TAU * par[0] / LADOS
					s.set_color(Color(cor, cor.a * float(faixas[par[1]][1])))
					s.add_vertex(c + Vector3(sin(a), 0, cos(a)) * r * float(faixas[par[1]][0]))
		var alto: float = m["alto"]
		if alto <= 0.0:
			continue
		for k in 2:
			var fora := lado * r * (0.62 if k == 0 else -0.62)
			for v: Array in [[Vector3.ZERO, 0.62], [fora, 0.0], [fora * 0.8 + Vector3(0, alto, 0), 0.0], [Vector3.ZERO, 0.62], [fora * 0.8 + Vector3(0, alto, 0), 0.0], [Vector3(0, alto, 0), 0.0]]:
				s.set_color(Color(cor, cor.a * float(v[1])))
				s.add_vertex(c + (v[0] as Vector3))
	return s.commit()


# --- a cada quadro ---

func _process(delta: float) -> void:
	_t += delta
	var a: Atividade = null
	if frade != null:
		for q in atividades.todas:
			if q.distancia() < LONGE:
				a = q
	_esconder(a)
	if a == null:
		return
	var o := atividades.ondas
	var marcas: Array[Dictionary] = []
	if not o.andando():
		marcas = a.marcas()
		if a.id == o.local["id"]:
			marcas.append_array(o.marcas())
	_por_marcas(marcas)
	tinta().albedo_color = Color(1, 1, 1, 0.82 + 0.18 * sin(_t * 3.4))
	if a is AtividadeAnta:
		var p: Dictionary = a.local["passagens"][0]
		_porta.position = Regiao.em3(p["c"]) + Vector3(0, move_toward(_porta.position.y, -1.72 if (a as AtividadeAnta).aberta else 0.0, delta * 1.9), 0)
		_porta.rotation.y = p["giro"]
	elif a is AtividadeErmida:
		_por_chamas(a as AtividadeErmida)
	elif a is AtividadePedreira:
		_por_pedra(a as AtividadePedreira)
	elif a is AtividadeArraial:
		_por_olhar(a as AtividadeArraial)
	elif a is AtividadeMoinho:
		var mo := a as AtividadeMoinho
		_marca_da_mo.position = Regiao.em3(Planta.para_fora(a.local, Vector2(3.0, 0.4)))
		_marca_da_mo.rotation.y = a.local["giro"]
		(_marca_da_mo.get_node("Roda") as Node3D).rotation.y = TAU * mo.volta if mo.girando() else 2.0


func _esconder(a: Atividade) -> void:
	_marcas.visible = a != null and _marcas.mesh != null
	_porta.visible = a is AtividadeAnta
	_chamas.visible = a is AtividadeErmida
	_marca_da_mo.visible = a is AtividadeMoinho
	if not a is AtividadePedreira:
		_sombra.hide()
		_pedra.hide()
	if not a is AtividadeArraial:
		_olhar.hide()


func _por_marcas(marcas: Array[Dictionary]) -> void:
	var agora := str(marcas)
	if agora == _ultimas:
		return
	_ultimas = agora
	_marcas.mesh = malha(marcas) if not marcas.is_empty() else null
	_marcas.visible = _marcas.mesh != null


func _por_chamas(a: AtividadeErmida) -> void:
	var agora := a.chamas()
	if agora == _acesas:
		return
	_acesas = agora
	for no in _chamas.get_children():
		_chamas.remove_child(no)
		no.queue_free()
	if not agora.is_empty():
		_chamas.add_child(chamas(agora.map(func(i: int) -> Vector3: return a.ponto("vela", i))))


## A sombra enche; no último instante a pedra desce, e fica um pouco no chão.
func _por_pedra(a: AtividadePedreira) -> void:
	_sombra.visible = not a.pedra.is_empty()
	if a.pedra.is_empty():
		_pedra.position.y = move_toward(_pedra.position.y, -1.4, get_process_delta_time() * (0.5 if _pedra.position.y > 0.2 else 1.5))
		_pedra.visible = _pedra.visible and _pedra.position.y > -1.3
		return
	var raio := float(a.regra()["raio_da_pedra"])
	if _sombra.mesh == null:
		_sombra.mesh = AvisoNoChao._fatia(raio, PI)
	var parte := float(a.pedra["t"]) / float(a.regra()["aviso_s"])
	_sombra.position = (a.pedra["c"] as Vector3) + Vector3(0, 0.05, 0)
	var m := _sombra.material_override as ShaderMaterial
	m.set_shader_parameter("cheio", parte)
	m.set_shader_parameter("forca", 1.0)
	_pedra.visible = parte > 0.55
	_pedra.position = (a.pedra["c"] as Vector3) + Vector3(0, lerpf(9.0, 0.35, clampf((parte - 0.55) / 0.45, 0.0, 1.0)), 0)
	_pedra.rotation = Vector3(parte * 3.0, parte * 2.0, 0)


func _por_olhar(a: AtividadeArraial) -> void:
	var q := a.olho()
	_olhar.visible = q != null and a.estado != Atividade.Estado.FEITA
	if not _olhar.visible:
		return
	var v: Dictionary = a.regra()["visao"]
	if _olhar.mesh == null:
		_olhar.mesh = AvisoNoChao._fatia(float(v["alcance"]), deg_to_rad(float(v["graus"]) / 2.0))
	_olhar.position = q.global_position + Vector3(0, 0.06, 0)
	_olhar.rotation.y = q.rotation.y
	var m := _olhar.material_override as ShaderMaterial
	m.set_shader_parameter("cheio", 1.0 if a.visto() else 0.0)
	m.set_shader_parameter("forca", 0.95)
	m.set_shader_parameter("cor", Color(1.0, 0.27, 0.12) if a.visto() else Color(1.0, 0.72, 0.25))
