class_name CristaisAVista
extends MultiMeshInstance3D
## Todas as pedras de gelo e lascas de osso num desenho só: o bloco de quem congela, as pontas do sopro, os cacos no ar. São sólidas,
## com faces, e não recortes: a que está atrás fica atrás. Enche-se de novo a cada quadro.

const CABEM := 360
const LADOS := 5
## Os ossos são outra malha com a mesma tinta: um tubo que o sombreador molda e curva (costela, osso comprido, dedo).
const OSSOS := 140
const COSTELA := 3.0
const COMPRIDO := 4.0
const DEDO := 5.0

static var _tinta: ShaderMaterial
static var _pedra: ArrayMesh
static var _tubo: ArrayMesh

var _n := 0
var _quantos_ossos := 0
var _ossos: MultiMeshInstance3D


func _ready() -> void:
	if _tinta == null:
		_tinta = ShaderMaterial.new()
		_tinta.shader = load("res://arte/cristal.gdshader")
		_pedra = _talhar()
		_tubo = _tornear()
	_preparar(self, _pedra, CABEM)
	_ossos = MultiMeshInstance3D.new()
	_preparar(_ossos, _tubo, OSSOS)
	_ossos.top_level = true  # esconder as pedras não esconde os ossos
	get_parent().add_child.call_deferred(_ossos)


static func _preparar(no: MultiMeshInstance3D, malha: Mesh, cabem: int) -> void:
	var m := MultiMesh.new()
	m.transform_format = MultiMesh.TRANSFORM_3D
	m.use_custom_data = true
	m.mesh = malha
	m.instance_count = cabem
	m.visible_instance_count = 0
	no.multimesh = m
	no.material_override = _tinta
	no.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	no.extra_cull_margin = 500.0


func limpar() -> void:
	_n = 0
	_quantos_ossos = 0


func mostrar() -> void:
	multimesh.visible_instance_count = _n
	visible = _n > 0
	_ossos.multimesh.visible_instance_count = _quantos_ossos
	_ossos.visible = _quantos_ossos > 0


func quantos() -> int:
	return _n + _quantos_ossos


## `como` leva a pedra ao mundo: ela tem 1 de alto, com o pé em zero, e 1 de largo. `racha` = quanto está branca de estalar.
func por(como: Transform3D, osso := 0.0, semente := 0.0, brilho := 1.0, racha := 0.0) -> void:
	if _n >= CABEM:
		return
	multimesh.set_instance_transform(_n, como)
	multimesh.set_instance_custom_data(_n, Color(osso, semente, brilho, racha))
	_n += 1


## Um osso com o pé em `onde`, que nasce para `rumo` e se curva `curva` radianos para `para`. `grosso` = raio, em metros.
func osso(tipo: float, onde: Vector3, rumo: Vector3, para: Vector3, comprido: float, grosso: float, curva := 0.0, brilho := 1.0) -> void:
	if _quantos_ossos >= OSSOS or comprido <= 0.04:
		return
	var y := rumo.normalized()
	var z := para.cross(y)
	if z.length_squared() < 0.001:
		z = y.cross(Vector3(0.3, 0.1, 0.9))
	z = z.normalized()
	_ossos.multimesh.set_instance_transform(_quantos_ossos, Transform3D(Basis(y.cross(z), y, z) * Basis.from_scale(Vector3.ONE * comprido), onde))
	_ossos.multimesh.set_instance_custom_data(_quantos_ossos, Color(tipo, curva, brilho, grosso / comprido))
	_quantos_ossos += 1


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


## Tubo direito: x e z dizem o lado, y vai de 0 a 1. A grossura e a curva são do sombreador.
static func _tornear() -> ArrayMesh:
	const ANEIS: Array[float] = [0.0, 0.015, 0.045, 0.08, 0.13, 0.2, 0.28, 0.35, 0.41, 0.47, 0.54, 0.62, 0.7, 0.75, 0.8, 0.86, 0.91, 0.95, 0.985, 1.0]
	const FACES := 8
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	for y in ANEIS:
		for i in FACES:
			var a := TAU * i / FACES
			s.set_normal(Vector3(cos(a), 0, sin(a)))
			s.add_vertex(Vector3(cos(a), y, sin(a)))
	for k in ANEIS.size() - 1:
		for i in FACES:
			var j := (i + 1) % FACES
			for q: int in [k * FACES + i, k * FACES + j, (k + 1) * FACES + i, k * FACES + j, (k + 1) * FACES + j, (k + 1) * FACES + i]:
				s.add_index(q)
	return s.commit()
