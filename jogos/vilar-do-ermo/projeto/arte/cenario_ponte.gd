class_name CenarioPonte
extends Node3D
## Entrada da ponte: estrada de terra, rio, ponte de pedra e o largo com as primeiras casas.
## Só o que se vê. Onde se pisa é com Terreno (regras.json); aqui nada segura ninguém.
##
## A câmera olha do lado +x e +z: desse lado só entra coisa baixa ou longe, para nunca tapar a luta.

const TERRA := Color(0.47, 0.435, 0.385)
const LAMA := Color(0.36, 0.33, 0.295)
const RELVA := Color(0.335, 0.34, 0.245)
const PEDRA := Color(0.5, 0.49, 0.47)
const PEDRA_ESCURA := Color(0.36, 0.355, 0.36)
const MADEIRA := Color(0.27, 0.21, 0.165)
const PALHA := Color(0.37, 0.31, 0.215)
const CASTANHEIRO: Array[Color] = [Color(0.42, 0.27, 0.12), Color(0.36, 0.2, 0.105), Color(0.31, 0.27, 0.125), Color(0.45, 0.33, 0.15)]
const JANELA := Color(1.0, 0.62, 0.28)

var tranqueiras: Dictionary = {}


func _ready() -> void:
	_luz()
	_estrada()
	_ponte()
	_largo()
	for t: Dictionary in Dados.tabela("regras")["bairros"]["ponte"]["tranqueiras"]:
		var nova := Tranqueira.new()
		nova.position = Terreno.ponto(0.0, float(t["avanco"]))
		add_child(nova)
		tranqueiras[t["id"]] = nova
	Eventos.tranqueira_abriu.connect(_abrir)


func _abrir(id: String) -> void:
	(tranqueiras[id] as Tranqueira).abrir()


func _luz() -> void:
	var sol := DirectionalLight3D.new()
	sol.rotation_degrees = Vector3(-47, -38, 0)
	sol.light_color = Color(1.0, 0.84, 0.68)
	sol.light_energy = 1.08
	sol.shadow_enabled = true
	sol.shadow_opacity = 0.62
	sol.shadow_blur = 1.4
	sol.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sol.directional_shadow_max_distance = 34.0
	add_child(sol)
	var ceu := ProceduralSkyMaterial.new()
	ceu.sky_top_color = Color(0.2, 0.25, 0.38)
	ceu.sky_horizon_color = Color(0.62, 0.5, 0.44)
	ceu.ground_bottom_color = Color(0.07, 0.07, 0.09)
	ceu.ground_horizon_color = Color(0.3, 0.26, 0.26)
	var a := Environment.new()
	a.background_mode = Environment.BG_COLOR
	a.background_color = Color(0.13, 0.125, 0.15)
	a.sky = Sky.new()
	a.sky.sky_material = ceu
	a.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	a.ambient_light_color = Color(0.6, 0.63, 0.75)
	a.ambient_light_energy = 0.72
	a.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	a.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	a.fog_enabled = true
	a.fog_mode = Environment.FOG_MODE_DEPTH
	a.fog_light_color = Color(0.2, 0.19, 0.23)
	a.fog_depth_begin = 17.0
	a.fog_depth_end = 46.0
	a.fog_density = 0.85
	var mundo := WorldEnvironment.new()
	mundo.environment = a
	add_child(mundo)


## Chão em grade, com a cor misturada no vértice. `altura` e `cor` recebem (x, avanço).
func _chao(p: Pedreiro, de: float, ate: float, meia: float, passo: float, altura: Callable, cor: Callable, mat := "terra") -> void:
	var nx := roundi(meia * 2.0 / passo)
	var na := roundi((ate - de) / passo)
	var m: float = Pedreiro.METROS[mat]
	var v := func(i: int, j: int) -> Vector3:
		var x := -meia + i * passo
		var a := de + j * passo
		return Vector3(x, altura.call(x, a), -a)
	for i in nx:
		for j in na:
			var q: Array[Vector3] = [v.call(i, j), v.call(i + 1, j), v.call(i + 1, j + 1), v.call(i, j + 1)]
			var n := (q[1] - q[0]).cross(q[3] - q[0]).normalized()
			var uv: Array[Vector2] = []
			var cores: Array[Color] = []
			for k in q:
				uv.append(Vector2(k.x, k.z) / m)
				cores.append(cor.call(k.x, -k.z))
			p.quadro(mat, q, uv, n if n.y > 0.0 else -n, cores)


static func _onda(x: float, a: float) -> float:
	return sin(x * 1.7 + a * 0.6) * 0.5 + sin(a * 1.3 - x * 0.8) * 0.5


func _estrada() -> void:
	var p := Pedreiro.new(21)
	var altura := func(x: float, a: float) -> float:
		var fora := smoothstep(5.6, 10.0, absf(x))
		var margem := smoothstep(13.2, 15.4, a) * smoothstep(2.4, 3.2, absf(x)) + smoothstep(14.6, 16.0, a) * (1.0 - smoothstep(2.4, 3.2, absf(x)))
		return fora * (0.12 + 0.1 * _onda(x, a)) - 1.7 * margem
	var cor := func(x: float, a: float) -> Color:
		var borda := absf(x) + _onda(x * 0.7, a * 0.9) * 0.8
		var c := TERRA.lerp(RELVA, smoothstep(4.0, 6.0, borda))
		var trilho := maxf(0.0, 1.0 - absf(absf(x + 0.3 * sin(a * 0.4)) - 0.95) / 0.45)
		c = c.lerp(LAMA, trilho * 0.6 * (1.0 - smoothstep(4.0, 6.0, borda)))
		c = c.lerp(LAMA * 0.8, smoothstep(13.4, 15.0, a) * smoothstep(2.4, 3.4, absf(x)))
		return c * (1.0 + 0.1 * _onda(x * 2.3 + 1.0, a * 2.1))
	_chao(p, -14.0, 16.0, 24.0, 0.75, altura, cor)
	# castanheiros: do lado da câmera, só longe da estrada
	for t: Array in [[-8.2, 1.5, 1.0], [-7.6, 6.6, 1.15], [-8.8, 11.4, 1.05], [-12.6, 4.0, 1.2], [-13.4, 9.4, 1.0], [-15.5, 0.0, 1.1],
			[-6.8, -4.6, 1.1], [0.5, -9.5, 1.0], [10.6, 13.0, 0.85], [13.8, 8.0, 0.95], [15.0, 14.4, 1.0]]:
		_castanheiro(p, t[0], t[1], t[2])
	_capim(p, 170, -13.0, 13.0, 5.9, 16.0)
	_folhas(p, 150, -3.0, 13.6, 9.5)
	# cerca baixa dos dois lados, com falhas
	for lado: float in [-1.0, 1.0]:
		for i in 6:
			var a := -1.0 + i * 2.1
			if (lado > 0.0 and i == 5) or (lado < 0.0 and i == 3):
				continue
			_lance_de_cerca(p, Vector3(lado * (6.5 + 0.12 * _onda(i, a)), 0, -a), Vector3(lado * 6.5, 0, -a - 1.9))
	# marco de pedra na entrada da ponte
	for lado: float in [-1.0, 1.0]:
		p.caixa("muro", Transform3D(Basis(), Vector3(lado * 2.95, 0.55, -13.75)), Vector3(0.62, 1.5, 0.62), p.variar(PEDRA, 0.05))
		p.caixa("muro", Transform3D(Basis(), Vector3(lado * 2.95, 1.36, -13.75)), Vector3(0.78, 0.14, 0.78), PEDRA * 1.1)
	p.entregar(self, ["recorte", "madeira"])


func _ponte() -> void:
	var p := Pedreiro.new(33)
	# tabuleiro de lajes, com um leve desgaste no meio
	for i in 14:
		for j in 7:
			var a := 13.7 + i * 0.757
			var x := -2.6 + j * 0.744 + (0.18 if i % 2 else -0.05)
			var tom := p.variar(PEDRA, 0.13) * (0.98 - 0.13 * absf(j - 3) / 3.0)
			var c := Vector3(clampf(x + 0.37, -2.35, 2.35), 0.004, -a - 0.37)
			var h := Vector2(0.362, 0.367)
			p.quadro("terra", [c + Vector3(-h.x, 0, h.y), c + Vector3(h.x, 0, h.y), c + Vector3(h.x, 0, -h.y), c + Vector3(-h.x, 0, -h.y)],
				[Vector2(x, a) * 0.4, Vector2(x + 0.7, a) * 0.4, Vector2(x + 0.7, a + 0.7) * 0.4, Vector2(x, a + 0.7) * 0.4], Vector3.UP, [tom])
	p.caixa("terra", Transform3D(Basis(), Vector3(0, -0.21, -19.0)), Vector3(5.7, 0.4, 10.9), PEDRA_ESCURA * 0.62)
	# parapeito baixo: não pode esconder os pés de quem luta
	for lado: float in [-1.0, 1.0]:
		for i in 12:
			var a := 13.95 + i * 0.92
			var alto := 0.5 + p.sorte.randf_range(-0.03, 0.05)
			p.caixa("muro", Transform3D(Basis(Vector3.UP, p.sorte.randf_range(-0.03, 0.03)), Vector3(lado * 2.72, alto / 2.0, -a)),
				Vector3(0.36, alto, 0.9), p.variar(PEDRA, 0.1))
			p.caixa("muro", Transform3D(Basis(), Vector3(lado * 2.72, alto + 0.045, -a)), Vector3(0.46, 0.09, 0.92), p.variar(PEDRA * 1.12, 0.06))
	# pilares com talha-mar e arcos escuros entre eles
	for a: float in [14.6, 19.0, 23.4]:
		p.caixa("muro", Transform3D(Basis(), Vector3(0, -1.0, -a)), Vector3(5.9, 1.7, 1.5), PEDRA_ESCURA)
		for lado: float in [-1.0, 1.0]:
			p.caixa("muro", Transform3D(Basis(Vector3.UP, PI / 4.0), Vector3(lado * 2.95, -1.0, -a)), Vector3(1.06, 1.3, 1.06), PEDRA_ESCURA * 1.1)
	p.entregar(self)
	var agua := MeshInstance3D.new()
	var plano := PlaneMesh.new()
	plano.size = Vector2(56, 12)
	agua.mesh = plano
	agua.position = Vector3(0, -0.95, -19.0)
	agua.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var m := ShaderMaterial.new()
	m.shader = load("res://arte/agua.gdshader")
	m.set_shader_parameter("onda", load("res://arte/texturas/terra.png"))
	agua.material_override = m
	add_child(agua)


func _largo() -> void:
	var p := Pedreiro.new(47)
	var altura := func(x: float, a: float) -> float:
		var margem := (1.0 - smoothstep(22.8, 24.8, a)) * smoothstep(2.4, 3.2, absf(x)) + (1.0 - smoothstep(22.2, 23.4, a)) * (1.0 - smoothstep(2.4, 3.2, absf(x)))
		return -1.7 * margem - 0.02
	var cor := func(x: float, a: float) -> Color:
		var c := TERRA.lerp(RELVA, smoothstep(8.6, 11.5, absf(x) + _onda(x, a) * 0.7))
		c = c.lerp(LAMA * 0.8, (1.0 - smoothstep(23.0, 24.6, a)) * smoothstep(2.4, 3.4, absf(x)))
		return c * (0.95 + 0.1 * _onda(x * 2.1, a * 1.9))
	_chao(p, 22.0, 61.0, 24.0, 0.75, altura, cor)
	# calçada gasta no meio do largo, some na terra
	var calcada := func(x: float, a: float) -> Color:
		var longe := maxf(absf(x) / 7.6, absf(a - 33.6) / 8.6) + _onda(x, a) * 0.07
		return PEDRA.lerp(TERRA * 0.9, smoothstep(0.62, 1.0, longe)) * (0.88 + 0.08 * _onda(x * 1.9, a * 2.3))
	_chao(p, 24.6, 42.6, 7.5, 0.75, func(_x: float, _a: float) -> float: return 0.0, calcada, "calcada")
	# casas do lado de lá: a primeira porta de reforço fica no avanço 34
	_casa(p, Vector3(-11.6, 0, -28.6), 5.6, 5.0, 2.7, PI / 2.0, 0.0)
	_casa(p, Vector3(-12.0, 0, -35.2), 6.2, 5.6, 3.0, PI / 2.0, 1.2)
	_casa(p, Vector3(-12.4, 0, -42.4), 6.0, 5.2, 2.6, PI / 2.0 + 0.1, 0.0)
	_casa(p, Vector3(-4.4, 0, -46.8), 6.6, 5.2, 2.9, 0.06, 0.4)
	_casa(p, Vector3(4.8, 0, -48.0), 6.0, 5.2, 2.6, -0.05, -0.6)
	_casa(p, Vector3(12.6, 0, -46.4), 6.0, 5.0, 2.7, -0.2, 0.0)
	# lado da câmera: muro baixo com um portão no avanço 36; a casa dele fica longe
	for t: Array in [[25.6, 34.6], [37.4, 43.0]]:
		var a: float = t[0]
		while a < t[1]:
			var alto := 0.62 + p.sorte.randf_range(-0.05, 0.08)
			p.caixa("muro", Transform3D(Basis(), Vector3(8.75, alto / 2.0, -a - 0.45)), Vector3(0.42, alto, 0.92), p.variar(PEDRA, 0.1))
			a += 0.9
	for a: float in [34.75, 37.25]:
		p.caixa("muro", Transform3D(Basis(), Vector3(8.75, 0.55, -a)), Vector3(0.52, 1.1, 0.5), PEDRA * 1.08)
	_casa(p, Vector3(18.6, 0, -37.5), 6.0, 5.4, 2.6, -PI / 2.0, 0.0)
	_castanheiro(p, -9.6, 45.6, 1.1)
	_castanheiro(p, 14.6, 28.0, 0.8)
	_castanheiro(p, 9.6, 50.5, 1.1)
	_castanheiro(p, -14.5, 24.8, 0.9)
	_capim(p, 90, 24.6, 46.0, 8.9, 15.0)
	_folhas(p, 110, 25.0, 41.5, 8.5)
	# trastes encostados, fora do caminho
	for b: Array in [[-8.55, 30.9], [-8.6, 31.8], [-8.7, 37.8], [9.4, 33.7]]:
		_barril(p, Vector3(b[0], 0, -float(b[1])))
	_meda(p, Vector3(10.6, 0, -30.4), 0.95)
	_meda(p, Vector3(-9.4, 0, -39.4), 1.0)
	for i in 7:
		p.tronco("madeira", Vector3(-8.45, 0.13 + 0.2 * floorf(i / 3.0), -25.6 - (i % 3) * 0.24), Vector3(-9.8, 0.13 + 0.2 * floorf(i / 3.0), -25.6 - (i % 3) * 0.24),
			0.11, 0.11, p.variar(MADEIRA, 0.15), 6, Color(0.5, 0.4, 0.28))
	p.entregar(self, ["muro", "palha", "recorte"])


func _castanheiro(p: Pedreiro, x: float, a: float, tam: float) -> void:
	var pe := Vector3(x, -0.1, -a)
	var topo := pe + Vector3(p.sorte.randf_range(-0.3, 0.3), 2.3 * tam, p.sorte.randf_range(-0.3, 0.3))
	var casca := p.variar(Color(0.2, 0.165, 0.14), 0.1)
	p.tronco("madeira", pe, topo, 0.36 * tam, 0.23 * tam, casca, 8)
	var cor := CASTANHEIRO[p.sorte.randi() % CASTANHEIRO.size()]
	for g in 4:
		var ang := g * TAU / 4.0 + p.sorte.randf_range(-0.4, 0.4)
		var ponta := topo + Vector3(cos(ang) * 1.05, 1.0 + p.sorte.randf_range(-0.2, 0.5), sin(ang) * 1.05) * tam
		p.tronco("madeira", topo - Vector3(0, 0.15, 0), ponta, 0.15 * tam, 0.06 * tam, casca, 5)
		var raio := Vector3(1.25, 0.95, 1.25) * tam
		for i in 34:
			var d := Vector3(p.sorte.randfn(), p.sorte.randfn(), p.sorte.randfn()).normalized()
			var c := ponta + d * raio * p.sorte.randf_range(0.55, 1.0)
			var u := d.cross(Vector3.UP).normalized().rotated(d, p.sorte.randf_range(0, TAU))
			u = (u + d * p.sorte.randf_range(-0.6, 0.6)).normalized()
			var lado := p.sorte.randf_range(0.42, 0.62) * tam
			var tom := p.variar(cor, 0.2) * (0.62 + 0.45 * (d.y * 0.5 + 0.5))
			p.recorte(c, u * lado, d.cross(u).normalized() * lado, 0, tom, (d + Vector3(0, 0.35, 0)).normalized())


func _capim(p: Pedreiro, quantos: int, de: float, ate: float, dentro: float, fora: float) -> void:
	for i in quantos:
		var x := p.sorte.randf_range(dentro + 0.3, fora) * (1.0 if p.sorte.randf() < 0.5 else -1.0)
		var a := p.sorte.randf_range(de, ate)
		var alto := p.sorte.randf_range(0.16, 0.34)
		var u := Vector3.RIGHT.rotated(Vector3.UP, p.sorte.randf_range(0, TAU)) * alto * 1.15
		var cor := p.variar(RELVA * 1.45 if p.sorte.randf() < 0.65 else Color(0.36, 0.3, 0.17), 0.15)
		var tipo := 1 if p.sorte.randf() < 0.8 else 3
		for k in 2:
			p.recorte(Vector3(x, alto * 0.92, -a), u.rotated(Vector3.UP, k * PI / 2.0), Vector3(0, alto, 0), tipo, cor, Vector3.UP)


func _folhas(p: Pedreiro, quantas: int, de: float, ate: float, meia: float) -> void:
	for i in quantas:
		var u := Vector3.RIGHT.rotated(Vector3.UP, p.sorte.randf_range(0, TAU)) * p.sorte.randf_range(0.28, 0.5)
		# mais folhas para o lado das árvores
		var x := -meia + 2.0 * meia * p.sorte.randf() ** 1.6
		p.recorte(Vector3(x, 0.014 + 0.004 * (i % 4), -p.sorte.randf_range(de, ate)), u, u.rotated(Vector3.UP, PI / 2.0), 2,
			p.variar(CASTANHEIRO[i % 4] * 0.95, 0.2), Vector3.UP)


func _lance_de_cerca(p: Pedreiro, de: Vector3, ate: Vector3) -> void:
	for q in [de, ate]:
		p.tronco("madeira", q - Vector3(0, 0.2, 0), q + Vector3(p.sorte.randf_range(-0.05, 0.05), 0.72, 0), 0.06, 0.05, p.variar(MADEIRA, 0.12), 5)
	for h: float in [0.32, 0.58]:
		p.tronco("madeira", de + Vector3(0, h + p.sorte.randf_range(-0.05, 0.05), 0.12), ate + Vector3(0, h + p.sorte.randf_range(-0.05, 0.05), -0.12),
			0.04, 0.035, p.variar(MADEIRA * 1.1, 0.12), 5)


## Casa de pedra com telhado de palha. `giro` 0 = porta para a câmera (+z). `porta` = deslocamento dela.
func _casa(p: Pedreiro, onde: Vector3, larg: float, fundo: float, alto: float, giro: float, porta: float) -> void:
	var t := Transform3D(Basis(Vector3.UP, giro), onde)
	var em := func(x: float, y: float, z: float) -> Transform3D: return t * Transform3D(Basis(), Vector3(x, y, z))
	var parede := p.variar(Color(0.43, 0.395, 0.35), 0.08)
	p.caixa("muro", em.call(0, alto / 2.0, 0), Vector3(larg, alto, fundo), parede)
	p.caixa("muro", em.call(0, 0.18, 0), Vector3(larg + 0.16, 0.36, fundo + 0.16), PEDRA_ESCURA)
	# empenas e telhado
	var cume := alto + fundo * 0.46
	var beira := 0.42
	var f := fundo / 2.0
	var l := larg / 2.0
	for s: float in [-1.0, 1.0]:
		var n := (t.basis * Vector3(s, 0, 0)).normalized()
		var a: Vector3 = t * Vector3(s * l, alto, f)
		var b: Vector3 = t * Vector3(s * l, alto, -f)
		var c: Vector3 = t * Vector3(s * l, cume, 0)
		p.quadro("muro", [a, b, c, c], [Vector2(0, 1), Vector2(2, 1), Vector2(1, 0), Vector2(1, 0)], n, [parede])
		var caida := Vector3(0, -(cume - alto) / f * beira, beira * 1.0)
		var baixo := Vector3(0, alto, f) + caida
		var palha := p.variar(PALHA, 0.08)
		for k in 2:  # duas camadas, para a palha ter grossura
			var sobe := Vector3(0, 0.2 - k * 0.16, 0)
			var tom := palha if k == 0 else palha * 0.55
			var e := l + 0.35
			var q1: Vector3 = t * (Vector3(-e, baixo.y, baixo.z * s) + sobe)
			var q2: Vector3 = t * (Vector3(e, baixo.y, baixo.z * s) + sobe)
			var q3: Vector3 = t * (Vector3(e, cume, 0) + sobe)
			var q4: Vector3 = t * (Vector3(-e, cume, 0) + sobe)
			p.face("palha", q1, q2, q3, q4, (t.basis * Vector3(0, f, (cume - alto) * s)).normalized(), tom)
			if k == 0:
				p.face("palha", q1, q2, q2 - Vector3(0, 0.17, 0), q1 - Vector3(0, 0.17, 0), (t.basis * Vector3(0, 0, s)).normalized(), palha * 0.7)
	p.caixa("palha", em.call(0, cume + 0.2, 0), Vector3(larg + 0.8, 0.16, 0.4), PALHA * 0.75)
	# porta, com verga e batente
	p.caixa("madeira", em.call(porta, 1.0, f + 0.03), Vector3(1.0, 2.0, 0.1), MADEIRA * 0.85)
	p.caixa("madeira", em.call(porta, 2.08, f + 0.06), Vector3(1.4, 0.18, 0.2), MADEIRA * 1.25)
	for s: float in [-1.0, 1.0]:
		p.caixa("madeira", em.call(porta + s * 0.58, 1.0, f + 0.05), Vector3(0.14, 2.0, 0.16), MADEIRA * 1.25)
	p.caixa("terra", em.call(porta, 0.05, f + 0.4), Vector3(1.4, 0.1, 0.7), PEDRA)
	# janelas acesas
	for s: float in [-1.0, 1.0]:
		var x: float = porta + s * (1.75 if absf(porta + s * 1.75) < l - 0.5 else 1.15)
		if absf(x) > l - 0.4:
			continue
		p.caixa("madeira", em.call(x, 1.45, f + 0.02), Vector3(0.74, 0.74, 0.08), MADEIRA * 1.2)
		p.face("luz", em.call(x - 0.27, 1.18, f + 0.075).origin, em.call(x + 0.27, 1.18, f + 0.075).origin,
			em.call(x + 0.27, 1.72, f + 0.075).origin, em.call(x - 0.27, 1.72, f + 0.075).origin, t.basis.z, JANELA)
		p.caixa("madeira", em.call(x, 1.45, f + 0.08), Vector3(0.05, 0.56, 0.03), MADEIRA)
		p.caixa("madeira", em.call(x, 1.45, f + 0.08), Vector3(0.56, 0.05, 0.03), MADEIRA)


func _barril(p: Pedreiro, onde: Vector3) -> void:
	var cor := p.variar(MADEIRA * 1.15, 0.1)
	p.tronco("madeira", onde, onde + Vector3(0, 0.4, 0), 0.25, 0.31, cor, 10)
	p.tronco("madeira", onde + Vector3(0, 0.4, 0), onde + Vector3(0, 0.8, 0), 0.31, 0.25, cor, 10, cor * 0.7)


## Meda de palha.
func _meda(p: Pedreiro, onde: Vector3, tam: float) -> void:
	p.tronco("palha", onde, onde + Vector3(0, 0.75, 0) * tam, 0.85 * tam, 0.95 * tam, PALHA * 1.1, 12)
	p.tronco("palha", onde + Vector3(0, 0.75, 0) * tam, onde + Vector3(0, 1.45, 0) * tam, 0.95 * tam, 0.08, PALHA * 1.2, 12)
