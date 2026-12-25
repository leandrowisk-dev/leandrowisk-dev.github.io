class_name Frasco
extends Node3D
## O frasco sem rolha na mão esquerda enquanto ele bebe; o do cinto some nesse tempo.

var _quem: Frade
var _de_s := 0.0
var _ate_s := 0.0
## A meio de um golpe não há gesto: o frasco conta o próprio tempo na mão.
var _no_golpe := false
var _em := 0.0


func _init(classe: Dictionary) -> void:
	var no := Dados.modelo(classe["beber"]["frasco"]).instantiate() as Node3D
	for m: MeshInstance3D in no.find_children("*", "MeshInstance3D", true, false):
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(no)
	hide()


func _ready() -> void:
	Eventos.bebeu.connect(_beber)


func _beber(quem: Node3D, _cura: int) -> void:
	_largar()
	_em = 0.0
	_no_golpe = (quem as Frade).ator.por_cima_em() < 0.0
	_quem = quem as Frade
	_quem.ator.tocador.mixer_applied.connect(_seguir)
	var quando: Array = _quem.comando.heroi.da_classe()["beber"]["frasco_s"]
	_de_s = quando[0]
	_ate_s = quando[1]


## Logo depois de o corpo se mexer, e não no `_process`: a mão anda até 25 cm num quadro, e o frasco ficava para trás.
func _seguir() -> void:
	var em := _quem.ator.por_cima_em() if is_instance_valid(_quem) else -1.0
	if _no_golpe and is_instance_valid(_quem):
		_em += get_process_delta_time()
		em = _em if _em <= _ate_s else -1.0
	visible = em >= _de_s and em <= _ate_s
	if em < 0.0:
		_largar()
	else:
		_no_cinto(not visible)
		global_transform = _quem.ator.encaixe_em(_quem.comando.heroi.da_classe()["pontos"]["frasco"])


func _largar() -> void:
	hide()
	if is_instance_valid(_quem) and _quem.ator.tocador.mixer_applied.is_connected(_seguir):
		_quem.ator.tocador.mixer_applied.disconnect(_seguir)
		_no_cinto(true)
	_quem = null


func _no_cinto(sim: bool) -> void:
	if is_instance_valid(_quem.frasco_no_cinto):
		_quem.frasco_no_cinto.visible = sim
