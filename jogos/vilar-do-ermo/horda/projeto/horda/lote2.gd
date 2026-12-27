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


## Setas ou pedras no ar, com um rasto claro atrás: a 14 m da câmera, é o rasto que se vê vir. Aponta para +z.
static func tiros(o_que: String, cabem: int) -> Lote2:
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	if o_que == "seta":
		_haste(s, 0.022, -0.42, 0.34, Color(0.42, 0.3, 0.18), Color(0.5, 0.36, 0.2))
		_haste(s, 0.05, 0.34, 0.5, Color(0.72, 0.74, 0.8), Color(0.85, 0.87, 0.92), 0.0)
		_haste(s, 0.07, -0.5, -0.36, Color(0.9, 0.88, 0.8), Color(0.8, 0.78, 0.7))
		_haste(s, 0.0, -1.7, -0.5, Color(0.9, 0.85, 0.7), Color(0.9, 0.85, 0.7), 0.035)
	else:
		_haste(s, 0.05, -0.11, 0.0, Color(0.5, 0.5, 0.52), Color(0.62, 0.62, 0.64), 0.11)
		_haste(s, 0.11, 0.0, 0.11, Color(0.62, 0.62, 0.64), Color(0.7, 0.7, 0.72), 0.05)
		_haste(s, 0.0, -1.0, -0.1, Color(0.75, 0.75, 0.78), Color(0.75, 0.75, 0.78), 0.05)
	var l := Lote2.new()
	l._montar(s.commit(), cabem, false)
	l.name = "Tiros_" + o_que
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.vertex_color_use_as_albedo = true
	m.vertex_color_is_srgb = true
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	l.material_override = m
	l.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return l


## Um tubo de quatro lados de `de` a `ate`, ao longo de z.
static func _haste(s: SurfaceTool, r: float, de: float, ate: float, cor_de: Color, cor_ate: Color, r_ate := -1.0) -> void:
	var r2 := r if r_ate < 0.0 else r_ate
	for k in 4:
		var a := Vector3(cos(k * PI / 2), sin(k * PI / 2), 0)
		var b := Vector3(cos((k + 1) * PI / 2), sin((k + 1) * PI / 2), 0)
		for v: Array in [[a * r, de, cor_de], [b * r, de, cor_de], [b * r2, ate, cor_ate], [a * r, de, cor_de], [b * r2, ate, cor_ate], [a * r2, ate, cor_ate]]:
			s.set_color(v[2])
			s.add_vertex((v[0] as Vector3) + Vector3(0, 0, v[1]))


## Um tiro neste lugar, virado para `rumo`.
func por_tiro(onde: Vector3, rumo: Vector3) -> void:
	if quantos >= multimesh.instance_count:
		return
	var b := Basis.looking_at(-rumo)
	var k := quantos * passo
	quantos += 1
	for l in 3:
		tabuleiro[k + l * 4] = b.x[l]
		tabuleiro[k + l * 4 + 1] = b.y[l]
		tabuleiro[k + l * 4 + 2] = b.z[l]
		tabuleiro[k + l * 4 + 3] = onde[l]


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
