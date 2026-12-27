class_name AroDeQuem
extends MeshInstance3D
## O aro aos pés de quem importa. Verde no herói, visto por cima de quem o tapa: no meio de vinte ele não se perde.
## Laranja em elite e chefe, e em mais ninguém: ver laranja no chão quer dizer sempre isso.

const DO_HEROI := Color(0.22, 1.0, 0.75, 0.6)
const DE_ELITE := Color(1.0, 0.42, 0.12, 0.85)

static var _malhas: Dictionary = {}
var _dono: Lutador


static func por(dono: Lutador) -> AroDeQuem:
	var a := criar(dono is Frade, dono is Campones and (dono as Campones).ficha.get("chefe", false))
	a._dono = dono
	dono.add_child(a)
	return a


static func criar(heroi: bool, chefe := false) -> AroDeQuem:
	var a := AroDeQuem.new()
	var qual := "heroi" if heroi else ("chefe" if chefe else "elite")
	if not _malhas.has(qual):
		_malhas[qual] = [AnelDoCorpo._malha(0.7 if heroi else (1.05 if chefe else 0.85), 0.05 if heroi else 0.075), _tinta(heroi)]
	a.mesh = _malhas[qual][0]
	a.material_override = _malhas[qual][1]
	return a


static func _tinta(heroi: bool) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.vertex_color_use_as_albedo = true
	m.albedo_color = DO_HEROI if heroi else DE_ELITE
	m.no_depth_test = heroi
	return m


func _ready() -> void:
	name = "Aro"
	position.y = 0.05
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func _process(_delta: float) -> void:
	if _dono:
		visible = _dono.vivo()
