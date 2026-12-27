class_name GenteDoMosteiro
extends Node3D
## A Aldara e o Rui no pátio ou na fortaleza vencida mais perto, só para ver: respiram parados e fazem o gesto deles a quem chega. Loja e bancada são de `Mosteiro`.

var jornada: Jornada
var atores: Dictionary = {}
var _r: Dictionary = Dados.tabela("gente")
## Quem já fez o gesto a ele nesta chegada.
var _falou: Dictionary = {}
var _casa := Jornada.MOSTEIRO
## O do mosteiro é do cenário; este é o das fortalezas.
var _bau := Node3D.new()


func _init(da_jornada: Jornada) -> void:
	name = "GenteDoMosteiro"
	jornada = da_jornada


func _ready() -> void:
	for quem: String in _r["quem"]:
		var a := novo(quem)
		add_child(a)
		a.position = jornada.mosteiro.onde(quem)
		a.rotation.y = deg_to_rad(float(Dados.tabela("ouro")["mosteiro"][quem]["giro"]))
		vestir(a, quem)
		a.marco.connect(func(_m: String) -> void: Eventos.no_patio_soou.emit(_r["quem"][quem]["som"], a.global_position))
		atores[quem] = a
	add_child(_bau)
	fazer_bau(_bau)
	_bau.hide()


static func fazer_bau(pai: Node3D) -> void:
	var p := Pedreiro.new(3)
	var pau := Color(0.42, 0.29, 0.18)
	p.caixa("madeira", Transform3D(Basis.IDENTITY, Vector3(0, 0.26, 0)), Vector3(0.95, 0.52, 0.58), pau)
	p.caixa("madeira", Transform3D(Basis(Vector3.RIGHT, 0.08), Vector3(0, 0.62, 0)), Vector3(1.0, 0.22, 0.64), pau * 1.15)
	for x: float in [-0.32, 0.32]:
		p.caixa("madeira", Transform3D(Basis.IDENTITY, Vector3(x, 0.38, 0)), Vector3(0.08, 0.78, 0.68), Color(0.2, 0.2, 0.21))
	p.caixa("madeira", Transform3D(Basis.IDENTITY, Vector3(0, 0.5, 0.33)), Vector3(0.14, 0.18, 0.05), Color(0.55, 0.45, 0.22))
	p.entregar(pai)


## Mudou de lugar seguro: vão com ele. Entre um e outro ficam longe demais para se ver.
func _mudar(casa: String) -> void:
	_casa = casa
	_falou.clear()
	for quem: String in atores:
		(atores[quem] as Ator).position = jornada.mosteiro.onde(quem, casa)
	_bau.position = jornada.mosteiro.onde(Mosteiro.BAU, casa)
	_bau.visible = casa != Jornada.MOSTEIRO


static func novo(quem: String) -> Ator:
	var a := Ator.new()
	a.name = quem.capitalize()
	return a


## Só depois de estar em cena: o modelo dele, com a sombra barata.
static func vestir(a: Ator, quem: String) -> void:
	a.carregar(Dados.tabela("gente")["quem"][quem]["slug"])
	SombraSimples.vestir_parado(a)


func _physics_process(_delta: float) -> void:
	if not is_instance_valid(jornada) or jornada.frade == null:
		return
	var casa := jornada.mosteiro.casa(jornada.frade.global_position)
	if casa != _casa:
		_mudar(casa)
	for quem: String in atores:
		var a: Ator = atores[quem]
		var longe := a.global_position.distance_to(jornada.frade.global_position)
		var perto := longe < float(_r["some_a_m"])
		if a.visible != perto:
			a.visible = perto
			a.process_mode = Node.PROCESS_MODE_INHERIT if perto else Node.PROCESS_MODE_DISABLED
		if longe > float(_r["so_volta_a_falar_a_m"]):
			_falou.erase(quem)
		elif longe < float(_r["fala_a_m"]) and not _falou.has(quem):
			_falou[quem] = true
			falar(quem)


func falar(quem: String) -> void:
	var r: Dictionary = _r["quem"][quem]
	(atores[quem] as Ator).agir(r["gesto"], 1.0, {"som": r["som_anim_s"]} if r.has("som") else {}, float(_r["mistura_s"]))
