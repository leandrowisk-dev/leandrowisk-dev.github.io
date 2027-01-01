class_name SinaisDaDefesa
extends Node3D
## O que se vê da defesa de cada lugar: janelas apagadas, fio de luz no pé das portas e carros de mão.
## Só mostra; quem decide é a `Defesa`. Sai de cena o que está longe.

const FIO := Color(1.0, 0.66, 0.3)
## A porta abre num repente, e no fim encosta-se devagar.
const ABRE_S := 0.22
const FECHA_S := 1.6
const LONGE := 34.0

var _blocos: Blocos
var _defesas: Array = []
var _carros: Dictionary = {}
## Trecho -> {fio, portas (acesas no aviso)}
var _trechos: Dictionary = {}
var _acesas := 0.0
var _abertas_ha := 0.0
var _batendo := ""
## A tinta de todas as portas abertas: só um trecho bate de cada vez.
var _das_portas := Claridade.tinta_nova()
var _das_frestas := Claridade.tinta()


func _init(os_blocos: Blocos) -> void:
	name = "SinaisDaDefesa"
	_blocos = os_blocos


func _ready() -> void:
	Eventos.carro_caiu.connect(func(onde: Vector3) -> void:
		for id: String in _carros:
			if (_carros[id] as Node3D).position.distance_to(onde) < 0.5:
				(_carros[id] as CarroDeMao).cair(float(Dados.tabela("defesas")["vila_de_mercado"]["carro"]["cai_s"])))
	Eventos.tranqueira_abriu.connect(func(id: String) -> void:
		if _carros.has(id):
			(_carros[id] as CarroDeMao).quebrar())
	_das_portas.set_shader_parameter("baixas", _blocos.foto_das_baixas())
	_das_frestas.set_shader_parameter("baixas", _blocos.foto_das_baixas())
	Eventos.trincos_bateram.connect(func(onde: Vector3) -> void:
		_acesas = float(Dados.tabela("defesas")["vila_de_mercado"]["aviso_s"]) + 1.4 + FECHA_S
		_abertas_ha = 0.0
		for id: String in _trechos:
			if _batendo == "" or (_trechos[id]["c"] as Vector3).distance_to(onde) < (_trechos.get(_batendo, _trechos[id])["c"] as Vector3).distance_to(onde):
				_batendo = id
		_ver())
	Eventos.voltou.connect(func() -> void: refazer(_defesas))


func refazer(as_defesas: Array) -> void:
	_defesas = as_defesas
	for no in get_children():
		remove_child(no)
		no.queue_free()
	_carros.clear()
	_trechos.clear()
	var apagadas: Array[int] = []
	for d: Defesa in _defesas:
		if d is DefesaDoCasal:
			for id: String in d.carros:
				_por_carro(d.carro(id)).caido()
		elif d is DefesaDaFeira:
			for s in (d as DefesaDaFeira).sinais():
				var t: Dictionary = s["t"]
				apagadas.append_array(t["casas"])
				for ponta: Dictionary in t["pontas"]:
					var c := _por_carro(d.carro(ponta["id"]))
					if d.carros.has(ponta["id"]):
						c.caido()
					else:
						c.encostar()
				_trechos[t["id"]] = {"defesa": d, "fio": luzes(t["portas"], false), "portas": luzes(t["portas"], true, _das_portas), "c": Regiao.em3(t["c"])}
				add_child(_trechos[t["id"]]["fio"])
				add_child(_trechos[t["id"]]["portas"])
	_blocos.apagar_janelas(apagadas)
	_ver()


func _por_carro(c: Dictionary) -> CarroDeMao:
	var no := CarroDeMao.new(float(c["larg"]))
	no.position = Regiao.em3(c["c"])
	no.rotation.y = c["giro"]
	add_child(no)
	_carros[c["id"]] = no
	return no


## A luz que escapa por baixo de cada porta; `inteira` = a porta aberta, com a lareira lá dentro e o clarão na rua. Uma malha só.
static func luzes(portas: Array, inteira: bool, material: ShaderMaterial = null) -> MeshInstance3D:
	var c := Claridade.new()
	for porta: Dictionary in portas:
		var t := Transform3D(Basis(Vector3.UP, float(porta["giro"])), Regiao.em3(porta["c"]))
		var casa := float(porta.get("quem", 0))
		# a porta fica 0,65 m para trás do ponto de sair, entre as ombreiras; a soleira é um degrau de 0,13 m
		if Casario._a_vista(t.basis.z):
			if inteira:
				_em_pe(c, Claridade.PORTA, t, Vector2(-0.5, 0.12), Vector2(0.5, 2.0), -0.59, Rect2(-1, 0, 2, 1), casa)
				_em_pe(c, Claridade.OMBREIRA, t, Vector2(-1.05, 0.12), Vector2(1.05, 2.55), -0.485, Rect2(-1.05, 0.12, 2.1, 2.43), casa)
			else:
				_em_pe(c, Claridade.FRESTA, t, Vector2(-0.5, 0.125), Vector2(0.5, 2.0), -0.59, Rect2(-1, 0, 2, 1), casa)
		var qual := Claridade.SOALHO if inteira else Claridade.RENTE
		var ate := 2.7 if inteira else 0.75
		_deitada(c, qual, t, 0.7, 0.14, -0.6, -0.075, casa)
		_deitada(c, qual, t, 2.3 if inteira else 0.9, 0.03, -0.075, ate, casa)
	return c.entregar(material)


static func _em_pe(c: Claridade, forma: int, t: Transform3D, de: Vector2, ate: Vector2, z: float, uv: Rect2, casa: float) -> void:
	# duas alturas: a de baixo fica quando a câmera corta a casa a 0,6 m
	var meio := 0.6
	var v := lerpf(uv.position.y, uv.end.y, (meio - de.y) / (ate.y - de.y))
	for faixa: Array in [[de.y, meio, uv.position.y, v], [meio, ate.y, v, uv.end.y]]:
		c.quadro(forma, [t * Vector3(de.x, faixa[0], z), t * Vector3(ate.x, faixa[0], z), t * Vector3(ate.x, faixa[1], z), t * Vector3(de.x, faixa[1], z)],
			[Vector2(uv.position.x, faixa[2]), Vector2(uv.end.x, faixa[2]), Vector2(uv.end.x, faixa[3]), Vector2(uv.position.x, faixa[3])], FIO, casa)


## Luz no chão, de `z0` a `z1`; conta os metros a partir da porta.
static func _deitada(c: Claridade, forma: int, t: Transform3D, meia: float, y: float, z0: float, z1: float, casa: float) -> void:
	c.quadro(forma, [t * Vector3(-meia, y, z0), t * Vector3(meia, y, z0), t * Vector3(meia, y, z1), t * Vector3(-meia, y, z1)],
		[Vector2(-meia, z0 + 0.6), Vector2(meia, z0 + 0.6), Vector2(meia, z1 + 0.6), Vector2(-meia, z1 + 0.6)], FIO, casa)


func _process(delta: float) -> void:
	if _acesas > 0.0:
		_acesas -= delta
		_abertas_ha += delta
		# abre com um solavanco, fica, e morre devagar
		var abre := smoothstep(0.0, ABRE_S, _abertas_ha) * (1.0 + 0.12 * exp(-_abertas_ha * 5.0) * sin(_abertas_ha * 24.0))
		_das_portas.set_shader_parameter("abre", clampf(abre, 0.0, 1.1) * smoothstep(0.0, FECHA_S, _acesas))
	if Engine.get_process_frames() % 6 == 0:
		_ver()


func _ver() -> void:
	if _blocos.foco == null:
		return
	var onde := _blocos.foco.position
	for id: String in _carros:
		var c: CarroDeMao = _carros[id]
		var perto := Vector2(c.position.x - onde.x, c.position.z - onde.z).length() < LONGE  # sem a altura: guardado, ele está a 50 m de fundura
		if c.process_mode != Node.PROCESS_MODE_DISABLED and not perto:
			c.process_mode = Node.PROCESS_MODE_DISABLED
			c.position.y = -50.0  # fora do quadro sem mexer em quem quebrou
		elif c.process_mode == Node.PROCESS_MODE_DISABLED and perto:
			c.process_mode = Node.PROCESS_MODE_INHERIT
			c.position.y = 0.0
	for id: String in _trechos:
		var t: Dictionary = _trechos[id]
		var perto := (t["c"] as Vector3).distance_to(onde) < LONGE
		var armado := (t["defesa"] as DefesaDaFeira).sinais().any(func(s: Dictionary) -> bool: return s["armado"] and s["t"]["id"] == id)
		(t["fio"] as Node3D).visible = perto and armado
		(t["portas"] as Node3D).visible = perto and _acesas > 0.0 and id == _batendo and not armado
