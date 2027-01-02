class_name EfeitoDeSala
extends Node3D
## O que têm em comum os desenhos do que muda numa sala de masmorra (`FardosAVista`, `AguaAVista`): malhas repetidas num desenho cada, um
## só desenho para todas as chamas e fumos, a luz que eles deitam, e o ensaio antes de se jogar.

const QUEIMADO := 4.0

## De onde vem o que se mostra. Nulo fora do vale.
var masmorra: Masmorra
var ensaio := false
## As chamas, fumos e clarões: todos da mesma folha.
var _fogo: MultiMeshInstance3D
var _cabem := 0
var _n := 0
var _lumes: Array[Array] = []


func _init(chamas: int) -> void:
	_cabem = chamas


func _ready() -> void:
	process_priority = 11
	add_to_group(ElementosAVista.DEITAM_LUZ)
	hide()


func _acender_as_chamas() -> void:
	var folha := QuadMesh.new()
	folha.center_offset = Vector3(0, 0.5, 0)
	_fogo = _muitos(folha, ElementosAVista.tinta(), _cabem, false, true)


func _muitos(malha: Mesh, tinta: Material, cabem: int, com_cor: bool, com_dados: bool) -> MultiMeshInstance3D:
	var m := MultiMesh.new()
	m.transform_format = MultiMesh.TRANSFORM_3D
	m.use_colors = com_cor
	m.use_custom_data = com_dados
	m.mesh = malha
	m.instance_count = cabem
	m.visible_instance_count = 0
	var no := MultiMeshInstance3D.new()
	no.multimesh = m
	no.material_override = tinta
	no.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	no.extra_cull_margin = 500.0
	add_child(no)
	return no


func ensaiar(_onde: Vector3) -> void:
	ensaio = true
	_n = 0


func descansar() -> void:
	ensaio = false
	hide()


func _chama(pe: Vector3, tam: Vector2, fase: float, forca := 1.0) -> void:
	_por(pe, Vector2(maxf(tam.x * 1.7, tam.y * 0.62), tam.y * 1.45), ElementosAVista.FOGO, fase, forca, 1.0)


func _fumo(pe: Vector3, agora: float, fase: float, forca: float) -> void:
	var g := fposmod(agora * 0.55 + fase, 1.0)
	_por(pe + Vector3(0.2 * g, 1.1 * g, 0), Vector2.ONE * (0.8 + 0.9 * g), HabilidadesAVista.FUMO, fase, (1.0 - g) * minf(g * 5.0, 1.0) * forca, 1.0)


func _por(onde: Vector3, tam: Vector2, forma: float, fase: float, forca: float, mais: float) -> void:
	if _n >= _cabem or forca <= 0.0:
		return
	_fogo.multimesh.set_instance_transform(_n, Transform3D(Basis.from_scale(Vector3(tam.x, tam.y, tam.x * 0.62 if forma == QUEIMADO else 1.0)), onde))
	_fogo.multimesh.set_instance_custom_data(_n, Color(forma, fase, forca, mais))
	_n += 1


## A luz que isto deita no chão e na gente: quem a junta é `ElementosAVista`.
func luzes() -> Array[Array]:
	return _lumes if visible else ([] as Array[Array])
