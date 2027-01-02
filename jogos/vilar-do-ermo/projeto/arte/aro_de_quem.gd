class_name AroDeQuem
extends MeshInstance3D
## O aro aos pés de quem importa: uma peça de metal embutida no chão (`aro_de_quem.gdshader`). A forma diz quem é antes da cor.
## Herói, de qualquer classe: fio fino de metal claro, aberto à frente, com uma seta para onde ele olha; a luz rente ao chão é a da ficha
## da classe (`cara.luz`). Elite: ferro em brasa com quatro espinhos. Chefe: dois fios e uma coroa de pontas.
## Fica no chão: o corpo dele e os dos outros tapam-no. Nunca é um círculo cheio: isso é aviso de golpe.
## Laranja em elite e chefe, e em mais ninguém: ver laranja no chão quer dizer sempre isso.

const METAL := Color(0.90, 0.88, 0.82)
const SOMBRA := Color(0.20, 0.20, 0.23)
const FERRO := Color(1.0, 0.50, 0.18)
const FERRO_FRIO := Color(0.30, 0.07, 0.025)
const BRASA := Color(1.0, 0.36, 0.08)
## Meio lado da chapa onde cada um se desenha, pela ordem das formas do sombreador.
const QUAIS := {"heroi": 1.0, "elite": 1.3, "chefe": 1.55}

static var _malhas: Dictionary = {}
var _dono: Lutador
var _partida: Palco


static func por(dono: Lutador) -> AroDeQuem:
	var a := criar(dono is Frade, dono is Campones and (dono as Campones).ficha.get("chefe", false))
	a._dono = dono
	a._partida = dono.get("partida")
	dono.add_child(a)
	return a


static func criar(heroi: bool, chefe := false) -> AroDeQuem:
	var a := AroDeQuem.new()
	var qual := "heroi" if heroi else ("chefe" if chefe else "elite")
	if not _malhas.has(qual):
		var chapa := PlaneMesh.new()
		chapa.size = Vector2.ONE * 2.0 * float(QUAIS[qual])
		_malhas[qual] = [chapa, _tinta(heroi, QUAIS.keys().find(qual))]
	if heroi:
		(_malhas[qual][1] as ShaderMaterial).set_shader_parameter("luz", Estilo.luz())
	a.mesh = _malhas[qual][0]
	a.material_override = _malhas[qual][1]
	return a


static func _tinta(heroi: bool, forma: int) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://arte/aro_de_quem.gdshader")
	m.set_shader_parameter("forma", float(forma))
	m.set_shader_parameter("metal", METAL if heroi else FERRO)
	m.set_shader_parameter("fundo", SOMBRA if heroi else FERRO_FRIO)
	m.set_shader_parameter("luz", BRASA)
	m.set_shader_parameter("brilho", 0.30 if heroi else 0.42)
	m.set_shader_parameter("misturas", load(Relevo.PASTA + "misturas.png"))
	return m


func _ready() -> void:
	name = "Aro"
	position.y = 0.05
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func _process(_delta: float) -> void:
	if _dono:
		visible = _dono.vivo()
		position.y = 0.05 + _partida.agua_aos_pes(_dono)  # num tanque cheio o aro boia, senão a água tapava-o
