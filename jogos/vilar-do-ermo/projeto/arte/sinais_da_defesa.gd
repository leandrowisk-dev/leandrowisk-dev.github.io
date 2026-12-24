class_name SinaisDaDefesa
extends Node3D
## O que se vê da defesa de cada lugar: janelas apagadas, fio de luz no pé das portas e carros de mão.
## Só mostra; quem decide é a `Defesa`. Sai de cena o que está longe.

const FIO := Color(1.0, 0.68, 0.32)
const LONGE := 34.0

var _blocos: Blocos
var _defesas: Array = []
var _carros: Dictionary = {}
## Trecho -> {fio, portas (acesas no aviso)}
var _trechos: Dictionary = {}
var _acesas := 0.0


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
	Eventos.trincos_bateram.connect(func(_o: Vector3) -> void: _acesas = float(Dados.tabela("defesas")["vila_de_mercado"]["aviso_s"]) + 1.2)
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
				_trechos[t["id"]] = {"defesa": d, "fio": luzes(t["portas"], false), "portas": luzes(t["portas"], true), "c": Regiao.em3(t["c"])}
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


## Um risco de luz no pé de cada porta; `inteira` = a porta toda acesa. Uma malha só.
static func luzes(portas: Array, inteira: bool) -> MeshInstance3D:
	var p := Pedreiro.new(3)
	for porta: Dictionary in portas:
		var t := Transform3D(Basis(Vector3.UP, float(porta["giro"])), Regiao.em3(porta["c"]))
		# a porta fica 0,65 m para trás do ponto de sair; a luz escorre pela soleira
		if inteira:
			p.caixa("luz", t * Transform3D(Basis.IDENTITY, Vector3(0, 1.0, -0.54)), Vector3(0.96, 1.96, 0.04), FIO)
		p.caixa("luz", t * Transform3D(Basis.IDENTITY, Vector3(0, 0.17, -0.27)), Vector3(1.05, 0.05, 0.6), FIO)
		p.caixa("luz", t * Transform3D(Basis.IDENTITY, Vector3(0, 0.03, 0.1)), Vector3(0.9 if not inteira else 1.4, 0.02, 0.34 if not inteira else 1.0), FIO * (0.55 if not inteira else 0.8))
	var pai := Node3D.new()
	var no: MeshInstance3D = p.entregar(pai)["luz"]
	pai.remove_child(no)
	pai.free()
	no.owner = null
	return no


func _process(delta: float) -> void:
	_acesas -= delta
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
		(t["portas"] as Node3D).visible = perto and _acesas > 0.0 and not armado
