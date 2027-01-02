class_name AroDeQuem
extends MeshInstance3D
## O aro aos pés de quem importa. No herói é um fio marfim ("você") com o brilho da classe por fora.
## Fica no chão: o corpo dele e os dos outros tapam-no. Nunca é um círculo cheio: isso é aviso de golpe.
## Laranja em elite e chefe, e em mais ninguém: ver laranja no chão quer dizer sempre isso.

const FIO := Color(0.96, 0.92, 0.82)
const DE_ELITE := Color(1.0, 0.42, 0.12, 0.85)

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
		_malhas[qual] = [_do_heroi() if heroi else AnelDoCorpo._malha(1.05 if chefe else 0.85, 0.075), _tinta(heroi)]
	a.mesh = _malhas[qual][0]
	a.material_override = _malhas[qual][1]
	return a


## De dentro para fora: o fio marfim, um vão escuro e a luz da classe, que se apaga.
static func _do_heroi() -> Mesh:
	var luz := Estilo.luz()
	var faixas: Array[Array] = [[0.60, Color(FIO, 0.0)], [0.625, Color(FIO, 0.95)], [0.655, Color(FIO, 0.95)], [0.675, Color(0, 0, 0, 0.35)], [0.70, Color(luz, 0.75)], [0.78, Color(luz, 0.62)], [0.92, Color(luz, 0.0)]]
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	const LADOS := 48
	for i in LADOS:
		for f in faixas.size() - 1:
			for par: Array in [[i, f], [i + 1, f], [i + 1, f + 1], [i, f], [i + 1, f + 1], [i, f + 1]]:
				var ang: float = TAU * par[0] / LADOS
				s.set_color(faixas[par[1]][1])
				s.add_vertex(Vector3(sin(ang), 0, cos(ang)) * float(faixas[par[1]][0]))
	return s.commit()


static func _tinta(heroi: bool) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.vertex_color_use_as_albedo = true
	m.albedo_color = Color.WHITE if heroi else DE_ELITE
	return m


func _ready() -> void:
	name = "Aro"
	position.y = 0.05
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func _process(_delta: float) -> void:
	if _dono:
		visible = _dono.vivo()
		position.y = 0.05 + _partida.agua_aos_pes(_dono)  # num tanque cheio o aro boia, senão a água tapava-o
