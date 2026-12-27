class_name Lote
extends MultiMeshInstance3D
## Toda a gente comum de um tipo num desenho só, seja quanta for. Há um por palco e por personagem, e nasce com o primeiro que o pede.
## Cada um é um `AtorDeLote`; aqui copia-se onde está e em que ponto da ação vai.

## Por figura: 12 do lugar, 4 da tinta (a = clarão do golpe), 4 da ação (ver `multidao.gdshaderinc`).
const POR_FIGURA := 20
## Até onde o corpo passa do ponto onde está: fora da tela com esta folga, não se desenha.
const FOLGA := 1.6

var _gente: Array[AtorDeLote] = []
var _tabuleiro := PackedFloat32Array()


static func por(palco: Node, a: AtorDeLote) -> void:
	var nome := "Lote_" + a.slug
	var l := palco.get_node_or_null(nome) as Lote
	if l == null:
		l = Lote.new()
		l.name = nome
		l.top_level = true
		l.process_priority = 14  # depois da pose de cada um
		l.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF  # quem faz sombra é a `SombraSimples`
		l.material_override = a.assado.tinta
		var m := MultiMesh.new()
		m.transform_format = MultiMesh.TRANSFORM_3D
		m.use_colors = true
		m.use_custom_data = true
		m.mesh = a.assado.malha
		# caixa grande e fixa: sem isto a Godot refaz a conta a cada quadro. Quem está fora da tela já não entra aqui.
		m.custom_aabb = AABB(Vector3(-2000, -4, -2000), Vector3(4000, 10, 4000))
		l.multimesh = m
		palco.add_child(l)
	l._gente.append(a)
	a.tree_exiting.connect(l._gente.erase.bind(a))
	l._copiar(0.0)


## Quantos estão desenhados agora.
func quantos() -> int:
	return multimesh.visible_instance_count


func _process(delta: float) -> void:
	_copiar(delta)


func _copiar(delta: float) -> void:
	if multimesh.instance_count < _gente.size():
		multimesh.instance_count = _gente.size() + 8
		_tabuleiro.resize(multimesh.instance_count * POR_FIGURA)
	var camera := get_viewport().get_camera_3d()
	var planos: Array[Plane] = []
	if camera and can_process():  # no ensaio do aquecimento desenham-se todos
		planos.assign(camera.get_frustum())
	var n := 0
	for a in _gente:
		if a.is_visible_in_tree() and _na_tela(planos, a.global_position + Vector3.UP):
			a.escrever(_tabuleiro, n * POR_FIGURA, delta)
			n += 1
	multimesh.visible_instance_count = n
	visible = n > 0
	if n > 0:
		multimesh.buffer = _tabuleiro


static func _na_tela(planos: Array[Plane], onde: Vector3) -> bool:
	for p in planos:
		if p.distance_to(onde) > FOLGA:
			return false
	return true
