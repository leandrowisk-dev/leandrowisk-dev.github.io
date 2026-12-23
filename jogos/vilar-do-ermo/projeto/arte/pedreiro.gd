class_name Pedreiro
extends RefCounted
## Junta muitas peças simples numa malha só por material: o cenário inteiro custa poucos desenhos.
## A cor vai no vértice; a textura (quase cinza) só dá o grão.

const PASTA := "res://arte/texturas/"
## material -> quantos metros cabem numa repetição da textura
const METROS := {"terra": 3.2, "calcada": 2.6, "muro": 2.4, "madeira": 0.9, "palha": 1.6, "recorte": 1.0, "luz": 1.0}

static var _materiais: Dictionary = {}

var sorte := RandomNumberGenerator.new()
var _obras: Dictionary = {}


func _init(semente: int) -> void:
	sorte.seed = semente


static func material(nome: String) -> StandardMaterial3D:
	if _materiais.has(nome) and is_instance_valid(_materiais[nome].get_ref()):
		return _materiais[nome].get_ref()
	var m := StandardMaterial3D.new()
	m.vertex_color_use_as_albedo = true
	m.vertex_color_is_srgb = true
	m.roughness = 1.0
	m.metallic_specular = 0.15
	if nome == "luz":
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	else:
		m.albedo_texture = load(PASTA + nome + ".png")
		m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	if nome == "recorte":
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
		m.alpha_scissor_threshold = 0.45
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
	_materiais[nome] = weakref(m)
	return m


func obra(mat: String) -> SurfaceTool:
	if not _obras.has(mat):
		var s := SurfaceTool.new()
		s.begin(Mesh.PRIMITIVE_TRIANGLES)
		_obras[mat] = s
	return _obras[mat]


## Quatro cantos em volta (qualquer sentido); `n` diz para que lado a face olha.
func quadro(mat: String, p: Array[Vector3], uv: Array[Vector2], n: Vector3, cores: Array[Color], normais: Array[Vector3] = []) -> void:
	var s := obra(mat)
	var ordem := [0, 1, 2, 0, 2, 3]
	if (p[1] - p[0]).cross(p[2] - p[0]).dot(n) > 0.0:
		ordem = [0, 2, 1, 0, 3, 2]  # a Godot desenha a frente no sentido do relógio
	for i: int in ordem:
		s.set_normal(normais[i] if not normais.is_empty() else n)
		s.set_uv(uv[i])
		s.set_color(cores[i % cores.size()])
		s.add_vertex(p[i])


## Face plana com a textura em escala de metros.
func face(mat: String, a: Vector3, b: Vector3, c: Vector3, d: Vector3, n: Vector3, cor: Color) -> void:
	var m: float = METROS[mat]
	var larg := a.distance_to(b) / m
	var alto := b.distance_to(c) / m
	var o := Vector2(sorte.randf(), sorte.randf())
	quadro(mat, [a, b, c, d], [o + Vector2(0, alto), o + Vector2(larg, alto), o + Vector2(larg, 0), o], n, [cor])


## Caixa com o centro em `t.origin`. Sem a face de baixo, que ninguém vê.
func caixa(mat: String, t: Transform3D, tam: Vector3, cor: Color) -> void:
	var h := tam / 2.0
	var c := func(x: float, y: float, z: float) -> Vector3: return t * Vector3(x * h.x, y * h.y, z * h.z)
	var b := t.basis.orthonormalized()
	face(mat, c.call(-1, -1, 1), c.call(1, -1, 1), c.call(1, 1, 1), c.call(-1, 1, 1), b.z, cor)
	face(mat, c.call(1, -1, -1), c.call(-1, -1, -1), c.call(-1, 1, -1), c.call(1, 1, -1), -b.z, cor)
	face(mat, c.call(1, -1, 1), c.call(1, -1, -1), c.call(1, 1, -1), c.call(1, 1, 1), b.x, cor)
	face(mat, c.call(-1, -1, -1), c.call(-1, -1, 1), c.call(-1, 1, 1), c.call(-1, 1, -1), -b.x, cor)
	face(mat, c.call(-1, 1, 1), c.call(1, 1, 1), c.call(1, 1, -1), c.call(-1, 1, -1), b.y, cor)


## Tronco entre dois pontos, de raio r1 a r2. `ponta` fecha a ponta de cima com outra cor (lenha cortada).
func tronco(mat: String, de: Vector3, ate: Vector3, r1: float, r2: float, cor: Color, lados := 7, ponta := Color.TRANSPARENT) -> void:
	var eixo := (ate - de).normalized()
	var u := eixo.cross(Vector3.RIGHT if absf(eixo.x) < 0.8 else Vector3.UP).normalized()
	var v := eixo.cross(u)
	var comp := de.distance_to(ate) / float(METROS[mat])
	for i in lados:
		var n: Array[Vector3] = []
		for k in 2:
			var a := TAU * (i + k) / lados
			n.append(u * cos(a) + v * sin(a))
		var x0 := float(i) / lados
		var x1 := float(i + 1) / lados
		quadro(mat, [de + n[0] * r1, de + n[1] * r1, ate + n[1] * r2, ate + n[0] * r2],
			[Vector2(x0, comp), Vector2(x1, comp), Vector2(x1, 0), Vector2(x0, 0)], (n[0] + n[1]).normalized(), [cor], [n[0], n[1], n[1], n[0]])
		if ponta.a > 0.0:
			for lado: Array in [[de, r1, -eixo], [ate, r2, eixo]]:
				quadro(mat, [lado[0], lado[0] + n[0] * lado[1], lado[0] + n[1] * lado[1], lado[0]],
					[Vector2(0.1, 0.1), Vector2(0.14, 0.1), Vector2(0.14, 0.13), Vector2(0.1, 0.13)], lado[2], [ponta])


## Recorte de folhagem em pé ou deitado. `quadrante`: 0 ramo, 1 capim, 2 folhas caídas, 3 moita.
func recorte(centro: Vector3, u: Vector3, v: Vector3, quadrante: int, cor: Color, normal: Vector3) -> void:
	var o := Vector2(quadrante % 2, floorf(quadrante / 2.0)) * 0.5
	var e := 0.004
	quadro("recorte", [centro - u - v, centro + u - v, centro + u + v, centro - u + v],
		[o + Vector2(e, 0.5 - e), o + Vector2(0.5 - e, 0.5 - e), o + Vector2(0.5 - e, e), o + Vector2(e, e)], normal, [cor])


func variar(cor: Color, quanto: float) -> Color:
	var f := 1.0 + sorte.randf_range(-quanto, quanto)
	return Color(cor.r * f, cor.g * f * (1.0 + sorte.randf_range(-quanto, quanto) * 0.25), cor.b * f)


## Fecha as malhas e pendura em `pai`. Devolve os nós, um por material.
func entregar(pai: Node3D, sombra: Array[String] = []) -> Dictionary:
	var feitos := {}
	for mat: String in _obras:
		var no := MeshInstance3D.new()
		no.name = mat.capitalize()
		no.mesh = (_obras[mat] as SurfaceTool).commit()
		no.material_override = material(mat)
		no.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if mat in sombra else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		pai.add_child(no)
		feitos[mat] = no
	_obras.clear()
	return feitos
