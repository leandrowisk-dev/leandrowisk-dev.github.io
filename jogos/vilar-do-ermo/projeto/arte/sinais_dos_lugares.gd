class_name SinaisDosLugares
extends Node3D
## O que se vê das atividades do campo: feixe de luz que convida, covas e lajes acesas, chamas das velas, a pedra da
## anta, a sombra da pedra que cai, o olhar da ronda e a marca da mó. Só mostra; quem decide é a `Atividade`.
## Os lugares ficam a 60 m um do outro: só um é desenhado por vez, com as mesmas malhas.

const LONGE := 30.0
const OURO := Color(1.0, 0.72, 0.32)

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
var _raio_da_sombra := 0.0
var _boca: Node3D
## A do Celeiro é um alpendre de tábua, e não pedra.
var _boca_de_tabua: Node3D
var _coisas: CoisasDaMasmorra
var _chamas := Node3D.new()
var _acesas: Array[int] = [-1]


func _init(as_atividades: Atividades) -> void:
	name = "SinaisDosLugares"
	atividades = as_atividades


func _ready() -> void:
	_marcas.material_override = Claridade.tinta()
	for no: MeshInstance3D in [_marcas, _sombra, _olhar]:
		no.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(no)
	for no: MeshInstance3D in [_sombra, _olhar]:
		no.material_override = AvisoNoChao.tinta()
	(_olhar.material_override as ShaderMaterial).set_shader_parameter("cor", Color(1.0, 0.72, 0.25))
	_pedra = pedra()
	_porta = porta()
	_marca_da_mo = marca_da_mo()
	_boca = boca()
	_boca_de_tabua = boca_de_tabua()
	_coisas = CoisasDaMasmorra.new(atividades.masmorra)
	for no: Node3D in [_pedra, _porta, _marca_da_mo, _boca, _boca_de_tabua, _chamas, _coisas]:
		add_child(no)
	_esconder(null)


## Um de cada, para a tela de carregamento.
static func amostra(onde: Vector3) -> Node3D:
	var pai := Node3D.new()
	pai.position = onde
	var luz := MeshInstance3D.new()
	luz.mesh = malha([{"c": Vector3.ZERO, "raio": 0.6, "cor": Color.WHITE, "alto": 1.0}])
	luz.material_override = Claridade.tinta()
	luz.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	pai.add_child(luz)
	var aviso := MeshInstance3D.new()
	aviso.mesh = AvisoNoChao._fatia(0.6, PI)
	aviso.material_override = AvisoNoChao.tinta()
	aviso.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	pai.add_child(aviso)
	for no: Node3D in [pedra(), porta(), marca_da_mo(), boca(), boca_de_tabua(), chamas([Vector3.ZERO]), CoisasDaMasmorra.monte(), CoisasDaMasmorra.vela(), CoisasDaMasmorra.pipa(), CoisasDaMasmorra.vinho(2.5), CoisasDaMasmorra.tonel(1.0), CoisasDaMasmorra.chave(), CoisasDaMasmorra.carro()]:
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
	p.entregar(no)
	# espiral gravada, com lume no sulco, para se notar que não é uma pedra qualquer
	var c := Claridade.new()
	var t := Transform3D(Basis(Vector3.RIGHT, 0.05), Vector3(0, 0.95, 0))
	var antes := Vector3.INF
	for i in 27:
		var a := i * 0.52
		var aqui := t * Vector3(cos(a) * (0.05 + 0.034 * a), sin(a) * (0.05 + 0.034 * a), 0.19)
		if antes != Vector3.INF:
			c.veio(antes, aqui, 0.06, t.basis.z, OURO, false)
		antes = aqui
	no.add_child(c.entregar())
	return no


## A boca de uma galeria na rocha: dois esteios, a verga, o escuro e a pedra que a aperta.
static func boca() -> Node3D:
	var no := Node3D.new()
	var p := Pedreiro.new(33)
	var pedra_dela := Color(0.3, 0.3, 0.31)
	for lado: float in [-1.0, 1.0]:  # os dois montes de pedra, do chão à verga
		for i in 5:
			var t := 1.15 - 0.13 * i
			p.caixa("muro", Transform3D(Basis.from_euler(Vector3(p.sorte.randf_range(-0.14, 0.14), p.sorte.randf_range(-0.6, 0.6), p.sorte.randf_range(-0.16, 0.16))), Vector3(lado * (1.95 - 0.1 * i), 0.3 + 0.5 * i, -0.3 - 0.06 * i)), Vector3(t, 0.62, t), p.variar(pedra_dela, 0.2))
		p.caixa("muro", Transform3D(Basis.from_euler(Vector3(0.1, 0.5 * lado, 0.12)), Vector3(lado * 2.5, 0.2, 0.55)), Vector3(0.7, 0.45, 0.6), p.variar(pedra_dela, 0.2))
	for i in 6:  # por cima
		p.caixa("muro", Transform3D(Basis.from_euler(Vector3(p.sorte.randf_range(-0.2, 0.2), p.sorte.randf_range(-0.7, 0.7), p.sorte.randf_range(-0.2, 0.2))), Vector3(-1.4 + 0.56 * i, 2.62 + 0.16 * (i % 2), -0.45 - 0.25 * (i % 3))), Vector3(0.95, 0.6, 1.0), p.variar(pedra_dela, 0.2))
	p.caixa("muro", Transform3D(Basis.IDENTITY, Vector3(0, 1.1, -0.3)), Vector3(2.3, 2.3, 0.1), Color(0.012, 0.011, 0.013))
	p.caixa("muro", Transform3D(Basis.IDENTITY, Vector3(0, 0.015, 0.35)), Vector3(1.9, 0.03, 1.2), Color(0.05, 0.045, 0.045))
	for x: float in [-1.02, 1.02]:
		p.caixa("madeira", Transform3D(Basis(Vector3.BACK, 0.04 * signf(x)), Vector3(x, 1.08, 0.38)), Vector3(0.24, 2.2, 0.26), Color(0.33, 0.25, 0.17))
	p.caixa("madeira", Transform3D(Basis(Vector3.BACK, 0.03), Vector3(0, 2.24, 0.4)), Vector3(2.7, 0.27, 0.32), Color(0.36, 0.27, 0.18))
	p.entregar(no)
	return no


## A porta de um celeiro de tábua: dois prumos, o telhado de colmo de duas águas, o escuro lá dentro e uma folha da porta aberta.
static func boca_de_tabua() -> Node3D:
	var no := Node3D.new()
	var p := Pedreiro.new(35)
	var pau := Color(0.36, 0.27, 0.18)
	var fundo := 1.5
	for lado: float in [-1.0, 1.0]:
		for i in 3:  # a parede da frente, de um lado e do outro da porta
			var x := lado * (1.2 + 0.3 * i)
			p.caixa("madeira", Transform3D(Basis(Vector3.BACK, p.sorte.randf_range(-0.02, 0.02)), Vector3(x, 1.0, 0.0)), Vector3(0.27, 2.0 + 0.25 * (2 - i), 0.08), p.variar(pau * 0.85, 0.2))
		for i in 5:  # as tábuas do lado
			p.caixa("madeira", Transform3D(Basis.IDENTITY, Vector3(lado * 1.92, 1.0, -0.15 - 0.3 * i)), Vector3(0.08, 2.0, 0.27), p.variar(pau * 0.75, 0.2))
		p.caixa("madeira", Transform3D(Basis.IDENTITY, Vector3(lado * 1.02, 1.1, 0.1)), Vector3(0.2, 2.25, 0.22), pau * 1.1)
		# as duas águas do telhado, com a beira mais escura
		var t := Transform3D(Basis(Vector3.BACK, -lado * 0.62), Vector3(lado * 1.16, 2.62, -fundo / 2.0 + 0.15))
		p.caixa("palha", t, Vector3(2.95, 0.24, fundo + 0.9), Color(0.47, 0.38, 0.24))
		p.caixa("palha", t * Transform3D(Basis.IDENTITY, Vector3(lado * 1.42, -0.09, 0)), Vector3(0.2, 0.22, fundo + 0.94), Color(0.33, 0.26, 0.16))
	p.caixa("palha", Transform3D(Basis.IDENTITY, Vector3(0, 3.42, -fundo / 2.0 + 0.15)), Vector3(0.5, 0.2, fundo + 0.96), Color(0.38, 0.3, 0.18))
	for i in 4:  # a empena
		p.caixa("madeira", Transform3D(Basis.IDENTITY, Vector3(0, 2.36 + 0.24 * i, 0.0)), Vector3(3.0 - 0.66 * i, 0.23, 0.07), p.variar(pau * 0.85, 0.18))
	p.caixa("madeira", Transform3D(Basis.IDENTITY, Vector3(0, 2.2, 0.12)), Vector3(2.5, 0.22, 0.24), pau * 1.15)
	p.caixa("muro", Transform3D(Basis.IDENTITY, Vector3(0, 1.08, -0.2)), Vector3(1.9, 2.1, 0.06), Color(0.012, 0.011, 0.013))
	p.caixa("muro", Transform3D(Basis.IDENTITY, Vector3(0, 0.015, 0.3)), Vector3(1.9, 0.03, 1.0), Color(0.05, 0.045, 0.045))
	var folha := Transform3D(Basis(Vector3.UP, 1.15), Vector3(-1.02, 0, 0.2)) * Transform3D(Basis.IDENTITY, Vector3(-0.46, 1.02, 0))
	for i in 3:
		p.caixa("madeira", folha * Transform3D(Basis.IDENTITY, Vector3(-0.3 + 0.3 * i, 0, 0)), Vector3(0.28, 1.95, 0.07), p.variar(pau, 0.2))
	for y: float in [-0.65, 0.65]:
		p.caixa("madeira", folha * Transform3D(Basis.IDENTITY, Vector3(0, y, 0.06)), Vector3(0.9, 0.16, 0.06), pau * 0.8)
	for i in 3:  # fardos encostados à porta: diz-se o que há lá dentro
		p.caixa("palha", Transform3D(Basis(Vector3.UP, 0.15 * (i - 1)), Vector3(1.85 if i < 2 else 1.75, 0.24 + 0.46 * (i / 2), 0.55 if i != 1 else 1.05)), Vector3(1.0, 0.45, 0.46), p.variar(FardosAVista.PALHA, 0.12))
	p.entregar(no)
	return no


## Risco aceso que roda com a mó, e o batente parado do lado de quem bate.
static func marca_da_mo() -> Node3D:
	var no := Node3D.new()
	var roda := Node3D.new()
	roda.name = "Roda"
	no.add_child(roda)
	var c := Claridade.new()
	c.veio(Vector3(0, 0.765, 0.12), Vector3(0, 0.765, 1.13), 0.17, Vector3.UP, OURO)
	c.veio(Vector3(0, 0.79, 1.125), Vector3(0, 0.44, 1.125), 0.15, Vector3.BACK, OURO)
	roda.add_child(c.entregar())
	# o batente: duas cunhas de pau, com o topo queimado
	var p := Pedreiro.new(5)
	c = Claridade.new()
	for x: float in [-0.36, 0.36]:
		p.caixa("madeira", Transform3D(Basis(Vector3.RIGHT, 0.16), Vector3(x, 0.62, 1.3)), Vector3(0.13, 0.2, 0.44), Color(0.3, 0.22, 0.15))
		var t := Transform3D(Basis(Vector3.RIGHT, 0.16), Vector3(x, 0.735, 1.3))
		c.veio(t * Vector3(0, 0, -0.22), t * Vector3(0, 0, 0.22), 0.1, Vector3.UP, Estilo.MELHOR)
	p.entregar(no)
	no.add_child(c.entregar())
	return no


static func chamas(onde: Array) -> Node3D:
	var no := Node3D.new()
	var luz := Claridade.new()
	for c: Vector3 in onde:
		luz.clarao(c + Vector3(0, 1.05, 0), 0.62, Color(OURO, 0.5))
		for v: Array in [[Vector3(0, 0.94, 0), 1.0], [Vector3(-0.11, 0.82, -0.06), 0.8], [Vector3(0.1, 0.86, -0.09), 0.9]]:
			luz.chama(c + v[0], 0.34 * float(v[1]), Color(1.0, 0.66, 0.26))
	no.add_child(luz.entregar())
	return no


## Cada marca: um círculo riscado no chão, com brasa no sulco, e, se tem `alto`, um feixe de luz em pó.
static func malha(marcas: Array) -> Mesh:
	var luz := Claridade.new()
	for m: Dictionary in marcas:
		var c: Vector3 = m["c"]
		c.y = m.get("y", 0.05)
		var r: float = m["raio"]
		luz.risco(c, r, m["cor"])
		if float(m["alto"]) > 0.0:
			luz.feixe(c, r * 0.66, m["alto"], m["cor"])
	return luz.malha()


# --- a cada quadro ---

func _process(delta: float) -> void:
	var a: Atividade = null
	if frade != null:
		for q in atividades.todas:
			if q.distancia() < LONGE:
				a = q
		if atividades.masmorra.andando():
			a = atividades.masmorra
	_esconder(a)
	if a == null:
		return
	var o := atividades.ondas
	var marcas: Array[Dictionary] = []
	if not o.andando():
		marcas = a.marcas()
		if a.id == o.local["id"]:
			marcas.append_array(o.marcas())
		if a.id == atividades.masmorra.local["id"]:
			marcas.append_array(atividades.masmorra.convite_da_boca())
	_por_marcas(marcas)
	if a is AtividadeAnta:
		var p: Dictionary = a.local["passagens"][0]
		_porta.position = Regiao.em3(p["c"]) + Vector3(0, move_toward(_porta.position.y, -1.72 if (a as AtividadeAnta).aberta else 0.0, delta * 1.9), 0)
		_porta.rotation.y = p["giro"]
	elif a is AtividadeErmida:
		_por_chamas(a as AtividadeErmida)
	elif a is AtividadePedreira:
		var p := a as AtividadePedreira
		_por_pedra({} if p.pedra.is_empty() else {"c": p.pedra["c"], "t": p.pedra["t"], "raio": p.regra()["raio_da_pedra"], "aviso": p.regra()["aviso_s"]})
	elif a is Masmorra:
		_por_pedra((a as Masmorra).pedra())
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
	var ha: bool = a != null and atividades.masmorra.local["id"] == a.id
	var de_tabua: bool = atividades.masmorra.dela()["boca"].get("de_tabua", false)
	_boca.visible = ha and not de_tabua
	_boca_de_tabua.visible = ha and de_tabua
	if ha:
		for no: Node3D in [_boca, _boca_de_tabua]:
			no.position = atividades.masmorra.boca()
			no.rotation.y = atividades.masmorra.giro_da_boca()
	if not a is AtividadePedreira and not a is Masmorra:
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
## `p` = {c, t, raio, aviso}.
func _por_pedra(p: Dictionary) -> void:
	_sombra.visible = not p.is_empty()
	if p.is_empty():
		_pedra.position.y = move_toward(_pedra.position.y, -1.4, get_process_delta_time() * (0.5 if _pedra.position.y > 0.2 else 1.5))
		_pedra.visible = _pedra.visible and _pedra.position.y > -1.3
		return
	var raio := float(p["raio"])
	if _sombra.mesh == null or _raio_da_sombra != raio:
		_raio_da_sombra = raio
		_sombra.mesh = AvisoNoChao._fatia(raio, PI)
	var parte := float(p["t"]) / float(p["aviso"])
	_sombra.position = (p["c"] as Vector3) + Vector3(0, 0.05 + atividades.masmorra.agua_em(p["c"]), 0)  # por cima da água do tanque, que tem 10 cm
	var m := _sombra.material_override as ShaderMaterial
	m.set_shader_parameter("cheio", parte)
	m.set_shader_parameter("forca", 1.0)
	_pedra.visible = parte > 0.55
	_pedra.position = (p["c"] as Vector3) + Vector3(0, lerpf(9.0, 0.35, clampf((parte - 0.55) / 0.45, 0.0, 1.0)), 0)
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
