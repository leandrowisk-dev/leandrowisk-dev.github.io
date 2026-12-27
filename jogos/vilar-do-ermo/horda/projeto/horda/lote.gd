class_name Lote
extends MultiMeshInstance3D
## Um tipo de gente, um desenho só, seja quantos forem.

## Por figura: 12 do lugar, 4 da tinta (a = clarão do golpe), 4 da animação (linha, entre linhas, linha de antes, quanto resta dela).
const POR_FIGURA := 20

static var _sombreador: Shader = preload("res://horda/multidao.gdshader")
static var _duas_faces: Shader = preload("res://horda/multidao_duas_faces.gdshader")

var tabuleiro := PackedFloat32Array()
var quantos := 0
var tinta := ShaderMaterial.new()


func _init(a: Assado, cabem: int) -> void:
	name = "Lote_" + a.slug
	tinta.shader = _duas_faces if a.duas_faces else _sombreador
	tinta.set_shader_parameter("ossos", a.ossos)
	tinta.set_shader_parameter("cor", a.cor)
	material_override = tinta
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.use_colors = true
	multimesh.use_custom_data = true
	multimesh.mesh = a.malha
	multimesh.instance_count = cabem
	multimesh.visible_instance_count = 0
	# a caixa é grande e fixa: sem isto a Godot refaz a conta a cada quadro. Quem está fora da tela não entra no tabuleiro.
	multimesh.custom_aabb = AABB(Vector3(-2000, -2, -2000), Vector3(4000, 6, 4000))
	tabuleiro.resize(cabem * POR_FIGURA)


func mandar() -> void:
	multimesh.visible_instance_count = quantos
	if quantos > 0:
		multimesh.buffer = tabuleiro
