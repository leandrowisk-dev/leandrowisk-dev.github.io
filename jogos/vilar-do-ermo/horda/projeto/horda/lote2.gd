class_name Lote2
extends MultiMeshInstance3D
## Coisas simples e iguais, muitas, num desenho só: as sombras de todos, ou as faíscas de todos os golpes.

var tabuleiro := PackedFloat32Array()
var quantos := 0
var passo := 12


static func sombras(cabem: int) -> Lote2:
	var c := CylinderMesh.new()
	c.top_radius = 0.16
	c.bottom_radius = 0.36
	c.height = 1.7
	c.radial_segments = 8
	c.rings = 1
	var l := Lote2.new()
	l._montar(c, cabem, false)
	l.name = "Sombras"
	l.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	return l


static func faiscas(cabem: int) -> Lote2:
	var q := QuadMesh.new()
	q.size = Vector2.ONE
	var l := Lote2.new()
	l._montar(q, cabem, true)
	l.name = "Faiscas"
	var m := ShaderMaterial.new()
	m.shader = preload("res://horda/faisca.gdshader")
	l.material_override = m
	l.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return l


func _montar(malha: Mesh, cabem: int, com_cor: bool) -> void:
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.use_colors = com_cor
	multimesh.use_custom_data = com_cor
	multimesh.mesh = malha
	multimesh.instance_count = cabem
	multimesh.visible_instance_count = 0
	multimesh.custom_aabb = AABB(Vector3(-2000, -2, -2000), Vector3(4000, 6, 4000))
	passo = 20 if com_cor else 12
	tabuleiro.resize(cabem * passo)


## A sombra de alguém: em pé ou deitado.
func por(p: Vector2, y: float, h: float, deitado: bool) -> void:
	if quantos >= multimesh.instance_count:
		return
	var k := quantos * passo
	quantos += 1
	var largo := h * (1.6 if deitado else 1.0)
	var alto := h * (0.22 if deitado else 1.0)
	tabuleiro[k] = largo
	tabuleiro[k + 3] = p.x
	tabuleiro[k + 5] = alto
	tabuleiro[k + 7] = 0.85 * alto + y
	tabuleiro[k + 10] = largo
	tabuleiro[k + 11] = p.y


func mandar() -> void:
	multimesh.visible_instance_count = quantos
	if quantos > 0:
		multimesh.buffer = tabuleiro
