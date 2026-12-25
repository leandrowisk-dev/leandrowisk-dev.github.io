class_name Frasco
extends MeshInstance3D
## O frasco na mão esquerda enquanto ele bebe. Por agora uma esfera vermelha: o modelo vem do Estúdio de Personagens.

const COR := Color(0.85, 0.06, 0.08)
var _quem: Frade
var _de_s := 0.0
var _ate_s := 0.0


func _init() -> void:
	var m := SphereMesh.new()
	m.radius = 0.055
	m.height = 0.11
	m.radial_segments = 10
	m.rings = 5
	mesh = m
	var tinta := StandardMaterial3D.new()
	tinta.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	tinta.albedo_color = COR
	material_override = tinta
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	hide()


func _ready() -> void:
	Eventos.bebeu.connect(_beber)


func _beber(quem: Node3D, _cura: int) -> void:
	_largar()
	if (quem as Frade).ator.por_cima_em() < 0.0:  # a meio de um golpe: só a luz
		return
	_quem = quem as Frade
	_quem.ator.tocador.mixer_applied.connect(_seguir)
	var quando: Array = _quem.comando.heroi.da_classe()["beber"]["frasco_s"]
	_de_s = quando[0]
	_ate_s = quando[1]


## Logo depois de o corpo se mexer, e não no `_process`: a mão anda até 25 cm num quadro, e o frasco ficava para trás.
func _seguir() -> void:
	var em := _quem.ator.por_cima_em() if is_instance_valid(_quem) else -1.0
	visible = em >= _de_s and em <= _ate_s
	if em < 0.0:
		_largar()
	else:
		global_position = _quem.ponto("frasco")


func _largar() -> void:
	hide()
	if is_instance_valid(_quem) and _quem.ator.tocador.mixer_applied.is_connected(_seguir):
		_quem.ator.tocador.mixer_applied.disconnect(_seguir)
	_quem = null
