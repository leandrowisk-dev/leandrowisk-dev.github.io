class_name CristaisAVista
extends MultiMeshInstance3D
## Todas as pedras de gelo e lascas de osso num desenho só: o bloco de quem congela, as pontas do sopro, os cacos no ar. São sólidas,
## com faces, e não recortes: a que está atrás fica atrás. Enche-se de novo a cada quadro.

const CABEM := 360
const LADOS := 5

static var _tinta: ShaderMaterial
static var _pedra: ArrayMesh

var _n := 0


func _ready() -> void:
	if _tinta == null:
		_tinta = ShaderMaterial.new()
		_tinta.shader = load("res://arte/cristal.gdshader")
		_pedra = _talhar()
	var m := MultiMesh.new()
	m.transform_format = MultiMesh.TRANSFORM_3D
	m.use_custom_data = true
	m.mesh = _pedra
	m.instance_count = CABEM
	m.visible_instance_count = 0
	multimesh = m
	material_override = _tinta
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	extra_cull_margin = 500.0


func limpar() -> void:
	_n = 0


func mostrar() -> void:
	multimesh.visible_instance_count = _n
	visible = _n > 0


func quantos() -> int:
	return _n


## `como` leva a pedra ao mundo: ela tem 1 de alto, com o pé em zero, e 1 de largo. `racha` = quanto está branca de estalar.
func por(como: Transform3D, osso := 0.0, semente := 0.0, brilho := 1.0, racha := 0.0) -> void:
	if _n >= CABEM:
		return
	multimesh.set_instance_transform(_n, como)
	multimesh.set_instance_custom_data(_n, Color(osso, semente, brilho, racha))
	_n += 1


## De pé no chão, inclinada `deita` para o rumo `a`.
func espetar(onde: Vector3, a: float, deita: float, largo: float, alto: float, osso := 0.0, brilho := 1.0, racha := 0.0) -> void:
	if alto <= 0.02:
		return
	var b := Basis(Vector3.UP, a) * Basis(Vector3.RIGHT, deita) * Basis(Vector3.UP, a * 5.3) * Basis.from_scale(Vector3(largo, alto, largo))
	por(Transform3D(b, onde), osso, a * 3.1 + onde.x, brilho, racha)


## No ar, a rodar sobre si.
func atirar(onde: Vector3, giro: Vector3, largo: float, alto: float, osso := 0.0, brilho := 1.0) -> void:
	if alto <= 0.02:
		return
	por(Transform3D(Basis.from_euler(giro) * Basis.from_scale(Vector3(largo, alto, largo * 0.6)), onde), osso, giro.y, brilho)


## Prisma torto de cinco lados, com a ponta fora do meio e outra curta em baixo.
static func _talhar() -> ArrayMesh:
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	var ponta := Vector3(0.12, 1.0, -0.06)
	var fundo := Vector3(-0.05, -0.16, 0.04)
	var baixo: Array[Vector3] = []
	var cima: Array[Vector3] = []
	for i in LADOS:
		var a := TAU * i / LADOS
		var r := 0.42 + 0.1 * sin(i * 2.6)
		baixo.append(Vector3(cos(a) * r, 0.0, sin(a) * r))
		cima.append(Vector3(cos(a + 0.12) * r * 0.8 + 0.04, 0.58 + 0.17 * sin(i * 1.9 + 0.6), sin(a + 0.12) * r * 0.8))
	for i in LADOS:
		var j := (i + 1) % LADOS
		for t: Array in [[baixo[i], baixo[j], cima[i]], [baixo[j], cima[j], cima[i]], [cima[i], cima[j], ponta], [baixo[j], baixo[i], fundo]]:
			var n: Vector3 = ((t[1] as Vector3) - t[0]).cross((t[2] as Vector3) - t[0]).normalized()
			var fora: bool = n.dot(((t[0] as Vector3) + t[1] + t[2]) / 3.0 - Vector3(0, 0.4, 0)) > 0.0
			for v: Vector3 in ([t[0], t[2], t[1]] if fora else [t[0], t[1], t[2]]):  # a Godot conta as faces pelo relógio
				s.set_normal(n if fora else -n)
				s.add_vertex(v)
	return s.commit()
