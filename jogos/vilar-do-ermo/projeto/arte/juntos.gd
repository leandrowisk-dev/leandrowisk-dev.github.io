class_name Juntos
extends MultiMeshInstance3D
## Muitas formas iguais num desenho só: as sombras simples e os anéis dos corpos. Cada dono é um nó sem malha, que se mexe como
## quiser; aqui copia-se onde ele está. Há um por palco e por nome, e nasce com o primeiro que o pede.

var _donos: Array[Node3D] = []
var _cor_de: Callable


## `palco` = onde a gente vive. `cor_de(dono) -> Color` só para quem pinta cada um; vazia = todos iguais.
static func por(palco: Node, nome: String, dono: Node3D, malha: Callable, tinta: Material, sombra: GeometryInstance3D.ShadowCastingSetting, cor_de := Callable()) -> void:
	var j := palco.get_node_or_null(nome) as Juntos
	if j == null:
		j = Juntos.new()
		j.name = nome
		j.top_level = true
		j.cast_shadow = sombra
		j.material_override = tinta
		j._cor_de = cor_de
		j.multimesh = MultiMesh.new()
		j.multimesh.transform_format = MultiMesh.TRANSFORM_3D
		j.multimesh.use_colors = cor_de.is_valid()
		j.multimesh.mesh = malha.call()
		j.process_priority = 14  # depois da pose de cada um
		palco.add_child(j)
	j._donos.append(dono)
	dono.tree_exiting.connect(j._donos.erase.bind(dono))
	j._copiar()


func _process(_delta: float) -> void:
	_copiar()


func _copiar() -> void:
	if multimesh.instance_count < _donos.size():
		multimesh.instance_count = _donos.size() + 8
	var n := 0
	for d in _donos:
		if not d.is_visible_in_tree():
			continue
		multimesh.set_instance_transform(n, d.get_global_transform_interpolated())
		if _cor_de.is_valid():
			multimesh.set_instance_color(n, _cor_de.call(d))
		n += 1
	multimesh.visible_instance_count = n
	visible = n > 0
