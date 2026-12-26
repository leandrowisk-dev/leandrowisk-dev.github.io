class_name GenteDoMosteiro
extends Node3D
## A Aldara e o Rui no pátio, só para ver: respiram parados e fazem o gesto deles a quem chega. Loja e bancada são de `Mosteiro`.

var jornada: Jornada
var atores: Dictionary = {}
var _r: Dictionary = Dados.tabela("gente")
## Quem já fez o gesto a ele nesta chegada.
var _falou: Dictionary = {}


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
