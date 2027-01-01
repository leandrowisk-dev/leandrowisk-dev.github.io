class_name Claridade
extends RefCounted
## Faz as malhas dos sinais de luz do mundo: tudo o que é pedra riscada, brasa, pó e lume. Uma malha e um desenho por entrega.
## O desenho de cada forma está em `claridade.gdshader`, um sombreador só: forma nova não custa programa novo à placa.

enum { RISCO, FEIXE, PORTA, SOALHO, OMBREIRA, FRESTA, RENTE, ONDA, CHAMA, CLARAO, VEIO, COVA }

const LADOS := 40
const SOMBREADOR := "res://arte/claridade.gdshader"

static var _a_de_todos: WeakRef

var _s := SurfaceTool.new()
var _vazia := true


func _init() -> void:
	_s.begin(Mesh.PRIMITIVE_TRIANGLES)


## Tinta própria, para quem muda `abre`, `tinta` ou `corpo`.
static func tinta_nova() -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load(SOMBREADOR)
	m.set_shader_parameter("misturas", load(Relevo.PASTA + "misturas.png"))
	return m


## A de quem não muda nada: uma para todos.
static func tinta() -> ShaderMaterial:
	var m: ShaderMaterial = _a_de_todos.get_ref() if _a_de_todos else null
	if m == null:
		m = tinta_nova()
		_a_de_todos = weakref(m)
	return m


## Quatro cantos em volta, com o canto de cada um na forma.
func quadro(forma: int, pontos: Array[Vector3], uv: Array[Vector2], cor: Color, mais := 0.0) -> void:
	_vazia = false
	for i: int in [0, 1, 2, 0, 2, 3]:
		_s.set_color(cor)
		_s.set_uv(uv[i])
		_s.set_uv2(Vector2(forma, mais))
		_s.add_vertex(pontos[i])


## Placa de frente para `u` x `v`, com a forma de -1 a 1.
func placa(forma: int, c: Vector3, u: Vector3, v: Vector3, cor: Color, mais := 0.0) -> void:
	quadro(forma, [c - u - v, c + u - v, c + u + v, c - u + v], [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)], cor, mais)


## Coroa no chão, de `de` a `ate`, em metros.
func coroa(forma: int, c: Vector3, de: float, ate: float, cor: Color, mais: float) -> void:
	for i in LADOS:
		var a := Vector2.from_angle(TAU * i / LADOS)
		var b := Vector2.from_angle(TAU * (i + 1) / LADOS)
		var uv: Array[Vector2] = [a * de, b * de, b * ate, a * ate]
		var pontos: Array[Vector3] = []
		for q in uv:
			pontos.append(c + Vector3(q.x, 0, q.y))
		quadro(forma, pontos, uv, cor, mais)


func risco(c: Vector3, raio: float, cor: Color) -> void:
	coroa(RISCO, c, 0.0, raio + 0.42, cor, raio)


## Feixe virado para a câmera, que nunca gira.
func feixe(c: Vector3, meia: float, alto: float, cor: Color) -> void:
	var u := lado_da_camera() * meia
	var h := Vector3(0, alto, 0)
	quadro(FEIXE, [c - u, c + u, c + u * 0.8 + h, c - u * 0.8 + h], [Vector2(-1, 0), Vector2(1, 0), Vector2(1, alto), Vector2(-1, alto)], cor, alto)


## Sulco aceso de `a` a `b`, com a face virada para `n`. `afia` = as pontas fecham.
func veio(a: Vector3, b: Vector3, meia: float, n: Vector3, cor: Color, afia := true) -> void:
	var u := (b - a).normalized().cross(n).normalized() * meia
	var y := Vector2(0, 1) if afia else Vector2(0.4, 0.6)
	quadro(VEIO, [a - u, a + u, b + u, b - u], [Vector2(-1, y.x), Vector2(1, y.x), Vector2(1, y.y), Vector2(-1, y.y)], cor)


## Chama de vela, com o clarão dela à volta.
func chama(pe: Vector3, alto: float, cor: Color) -> void:
	var u := lado_da_camera()
	placa(CHAMA, pe + Vector3(0, alto / 2.0, 0), u * alto * 0.27, Vector3(0, alto / 2.0, 0), cor)


func clarao(c: Vector3, raio: float, cor: Color) -> void:
	var u := lado_da_camera()
	placa(CLARAO, c, u * raio, PedreiroMundo.VISTA.cross(u).normalized() * raio, cor)


static func lado_da_camera() -> Vector3:
	return Vector3.RIGHT.rotated(Vector3.UP, deg_to_rad(float(Dados.tabela("regras")["camera"]["volta"])))


func malha() -> ArrayMesh:
	return null if _vazia else _s.commit()


func entregar(material: ShaderMaterial = null) -> MeshInstance3D:
	return no_de(malha(), material if material else tinta())


static func no_de(a_malha: Mesh, material: ShaderMaterial) -> MeshInstance3D:
	var no := MeshInstance3D.new()
	no.name = "Claridade"
	no.mesh = a_malha
	no.material_override = material
	no.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return no


## Roda de raio 1, para quem a estica pelo nó: `ONDA` a correr ou `RISCO` parado.
static func roda(forma: int, cor: Color, corpo: float) -> MeshInstance3D:
	var c := Claridade.new()
	c.coroa(forma, Vector3.ZERO, 0.55 if forma == ONDA else 0.0, 1.35, Color.WHITE, 0.0)
	var no := c.entregar(tinta_nova())
	tingir(no, cor)
	(no.material_override as ShaderMaterial).set_shader_parameter("corpo", corpo)
	return no


static func tingir(no: MeshInstance3D, cor: Color) -> void:
	(no.material_override as ShaderMaterial).set_shader_parameter("tinta", Vector4(cor.r, cor.g, cor.b, cor.a))
