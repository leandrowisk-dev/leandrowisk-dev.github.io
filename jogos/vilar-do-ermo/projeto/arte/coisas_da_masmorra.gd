class_name CoisasDaMasmorra
extends Node3D
## O que muda numa sala de masmorra e por isso não está assente nos blocos: os montes de armas, as velas, as pipas,
## a faixa por onde uma vem e o vinho entornado. Só mostra o que a sala diz em
## `coisas()`. Um molde de cada, repetido: as cópias partilham a malha.

var masmorra: Masmorra
var _nos: Dictionary = {}


func _init(da_masmorra: Masmorra = null) -> void:
	masmorra = da_masmorra


## Lanças encostadas a um cavalete, um caixote e um pendão.
static func monte() -> Node3D:
	var no := Node3D.new()
	var p := Pedreiro.new(51)
	var pau := Color(0.36, 0.27, 0.18)
	for x: float in [-0.75, 0.75]:
		p.tronco("madeira", Vector3(x, 0, -0.1), Vector3(x, 0.95, -0.1), 0.055, 0.045, pau, 5)
	p.tronco("madeira", Vector3(-0.9, 0.9, -0.1), Vector3(0.9, 0.9, -0.1), 0.045, 0.045, pau, 5)
	for i in 6:
		var x := (i - 2.5) * 0.27 + p.sorte.randf_range(-0.05, 0.05)
		var de := Vector3(x, 0, 0.42)
		var ate := Vector3(x + p.sorte.randf_range(-0.12, 0.12), 1.75, -0.36)
		p.tronco("madeira", de, ate, 0.028, 0.024, p.variar(pau, 0.2), 4)
		p.tronco("muro", ate, ate + (ate - de).normalized() * 0.3, 0.06, 0.006, Color(0.62, 0.64, 0.66), 4)
	p.caixa("madeira", Transform3D(Basis(Vector3.UP, 0.35), Vector3(0.55, 0.3, 0.62)), Vector3(0.7, 0.6, 0.6), Color(0.44, 0.33, 0.21))
	p.caixa("madeira", Transform3D(Basis(Vector3.UP, 0.35), Vector3(0.55, 0.62, 0.62)), Vector3(0.76, 0.05, 0.66), Color(0.3, 0.22, 0.14))
	p.caixa("madeira", Transform3D(Basis(Vector3.UP, -0.5), Vector3(-0.6, 0.22, 0.6)), Vector3(0.55, 0.44, 0.45), Color(0.4, 0.3, 0.19))
	p.tronco("madeira", Vector3(-0.95, 0, -0.25), Vector3(-0.9, 2.5, -0.25), 0.05, 0.04, pau, 5)
	p.caixa("palha", Transform3D(Basis(Vector3.BACK, 0.04), Vector3(-0.58, 1.85, -0.22)), Vector3(0.62, 1.1, 0.04), Color(0.5, 0.15, 0.12))
	p.entregar(no)
	return no


## Uma vela grossa, acesa, com a cera escorrida.
static func vela() -> Node3D:
	var no := Node3D.new()
	var p := Pedreiro.new(13)
	var cera := Color(0.86, 0.8, 0.64)
	p.tronco("muro", Vector3(0, 0, 0), Vector3(0, 0.1, 0), 0.24, 0.2, Color(0.42, 0.32, 0.18), 8)
	p.tronco("muro", Vector3(0, 0.08, 0), Vector3(0, 0.84, 0), 0.15, 0.13, cera, 8, cera * 1.05)
	for a: float in [0.4, 2.3, 4.4]:
		p.tronco("muro", Vector3(cos(a) * 0.14, 0.84, sin(a) * 0.14), Vector3(cos(a) * 0.17, 0.4 + 0.07 * a, sin(a) * 0.17), 0.045, 0.02, cera, 4)
	p.entregar(no)
	no.add_child(SinaisDosLugares.chamas([Vector3.ZERO]))
	return no


## Uma pipa deitada ao longo de x, com o meio na origem: aduelas abauladas, os dois fundos e quatro aros. Uma malha só. Serve ao `Pedreiro`
## e ao `PedreiroMundo`.
static func barrica(p: Pedreiro, t: Transform3D, comp: float, raio: float, cor: Color, lados := 12, mat := "madeira") -> void:
	var fundo := raio * 0.8
	var x := [-comp / 2.0, -comp * 0.2, comp * 0.2, comp / 2.0]
	var rs := [fundo, raio * 0.985, raio * 0.985, fundo]
	for i in 3:
		p.tronco(mat, t * Vector3(x[i], 0, 0), t * Vector3(x[i + 1], 0, 0), rs[i], rs[i + 1], cor * (1.0 if i == 1 else 0.9), lados)
	for s: float in [-1.0, 1.0]:  # o fundo fica metido para dentro da beira
		p.tronco(mat, t * Vector3(s * comp * 0.455, 0, 0), t * Vector3(s * comp * 0.46, 0, 0), fundo * 0.94, fundo * 0.94, cor * 0.7, lados, cor * 0.62)
	var ferro := Color(0.13, 0.125, 0.13)
	for a: Array in [[-0.44, 0.86], [-0.2, 1.0], [0.2, 1.0], [0.44, 0.86]]:
		p.tronco(mat, t * Vector3((float(a[0]) - 0.022) * comp, 0, 0), t * Vector3((float(a[0]) + 0.022) * comp, 0, 0), raio * float(a[1]) + 0.012, raio * float(a[1]) + 0.012, ferro, lados)


## A que se empurra e a que rola.
static func pipa() -> Node3D:
	var no := Node3D.new()
	var p := Pedreiro.new(71)
	var r: Dictionary = Dados.tabela("masmorras")["adegas"]["pipa"]
	barrica(p, Transform3D.IDENTITY, float(r["larg"]), float(r["meia_funda"]), Color(0.47, 0.33, 0.2))
	p.tronco("madeira", Vector3(0, float(r["meia_funda"]) * 0.95, 0), Vector3(0, float(r["meia_funda"]) + 0.07, 0), 0.07, 0.06, Color(0.3, 0.2, 0.12), 6, Color(0.6, 0.46, 0.3))  # o batoque: vê-se que roda
	p.entregar(no)
	return no


## Baixo bastante para não tapar quem está atrás dele.
const TONEL_ALTO := 1.25


## Um tonel de pé, aberto em cima: vê-se o vinho, que desce.
static func tonel(raio: float) -> Node3D:
	var no := Node3D.new()
	var p := Pedreiro.new(23)
	var cor := Color(0.4, 0.28, 0.18)
	var dentro := raio * 0.86
	var lados := 16
	p.tronco("madeira", Vector3(0, 0, 0), Vector3(0, TONEL_ALTO * 0.5, 0), raio * 0.9, raio, cor * 0.8, lados)
	p.tronco("madeira", Vector3(0, TONEL_ALTO * 0.5, 0), Vector3(0, TONEL_ALTO, 0), raio, raio * 0.94, cor, lados)
	for a: Array in [[0.12, 0.94], [0.44, 0.99], [0.76, 1.0], [1.1, 0.965]]:
		p.tronco("madeira", Vector3(0, a[0], 0), Vector3(0, float(a[0]) + 0.07, 0), raio * float(a[1]) + 0.015, raio * float(a[1]) + 0.015, Color(0.13, 0.125, 0.13), lados)
	for i in lados:  # a beira e a parede de dentro
		var u := Vector3.RIGHT.rotated(Vector3.UP, TAU * i / lados)
		var v := Vector3.RIGHT.rotated(Vector3.UP, TAU * (i + 1) / lados)
		var alto := Vector3(0, TONEL_ALTO, 0)
		p.face("madeira", u * raio * 0.94 + alto, v * raio * 0.94 + alto, v * dentro + alto, u * dentro + alto, Vector3.UP, cor * 1.25)
		p.face("madeira", u * dentro + Vector3(0, 0.1, 0), v * dentro + Vector3(0, 0.1, 0), v * dentro + alto, u * dentro + alto, -(u + v).normalized(), cor * 0.45)
	p.tronco("madeira", Vector3(0, 0.45, raio * 0.95), Vector3(0, 0.45, raio * 0.95 + 0.28), 0.06, 0.05, cor * 1.3, 6, cor * 0.5)  # a torneira
	p.entregar(no)
	var tampo := MeshInstance3D.new()
	tampo.name = "Vinho"
	var disco := CylinderMesh.new()
	disco.top_radius = dentro
	disco.bottom_radius = dentro
	disco.height = 0.02
	disco.radial_segments = lados
	disco.rings = 0
	tampo.mesh = disco
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.24, 0.015, 0.045)
	m.roughness = 0.18
	tampo.material_override = m
	tampo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	tampo.position.y = TONEL_ALTO - 0.15
	no.add_child(tampo)
	return no


## O feixe de luz por cima de quem leva a chave: anda com ela.
static func chave() -> Node3D:
	var no := MeshInstance3D.new()
	no.mesh = SinaisDosLugares.malha([{"c": Vector3.ZERO, "raio": 0.75, "cor": Atividade.CONVITE, "alto": 6.5}])
	no.material_override = Claridade.tinta()
	no.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return no


## Um carro de bois baixo, com a palha em monte e o braseiro aceso atrás. Anda para +z; as rodas são um nó à parte, que roda.
static func carro() -> Node3D:
	var no := Node3D.new()
	var p := Pedreiro.new(61)
	var pau := Color(0.42, 0.31, 0.2)
	var ferro := Color(0.17, 0.16, 0.17)
	p.caixa("madeira", Transform3D(Basis.IDENTITY, Vector3(0, 0.56, 0)), Vector3(1.25, 0.12, 2.2), pau * 0.8)
	for s: float in [-1.0, 1.0]:
		p.caixa("madeira", Transform3D(Basis(Vector3.BACK, -s * 0.16), Vector3(s * 0.66, 0.8, 0.15)), Vector3(0.07, 0.4, 1.9), p.variar(pau, 0.15))
		p.tronco("madeira", Vector3(s * 0.4, 0.58, 1.0), Vector3(s * 0.32, 0.42, 2.0), 0.055, 0.045, pau * 1.1, 6)
		for z: float in [-0.6, 0.15, 0.9]:
			p.tronco("madeira", Vector3(s * 0.6, 0.55, z), Vector3(s * 0.76, 1.12, z), 0.04, 0.03, pau * 1.15, 5)
	p.tronco("madeira", Vector3(-0.55, 0.43, 1.95), Vector3(0.55, 0.43, 1.95), 0.05, 0.05, pau * 1.1, 6)
	for i in 5:  # os molhos, em monte
		p.caixa("palha", Transform3D(Basis.from_euler(Vector3(p.sorte.randf_range(-0.1, 0.1), p.sorte.randf_range(-0.25, 0.25), p.sorte.randf_range(-0.12, 0.12))), Vector3([-0.3, 0.3, 0.0, -0.26, 0.28][i], 0.84 + 0.3 * (i / 2), [0.7, 0.62, 0.25, 0.12, 0.05][i])), Vector3(0.66, 0.36, 0.85), p.variar(FardosAVista.PALHA, 0.14))
	p.tronco("muro", Vector3(0, 0.62, -0.78), Vector3(0, 0.76, -0.78), 0.14, 0.24, ferro, 10)
	p.tronco("muro", Vector3(0, 0.76, -0.78), Vector3(0, 1.0, -0.78), 0.3, 0.38, ferro * 1.2, 10, Color(0.2, 0.07, 0.03))
	p.entregar(no)
	var rodas := Node3D.new()
	rodas.name = "Rodas"
	rodas.position = Vector3(0, RODA_M, -0.1)
	var q := Pedreiro.new(62)
	for s: float in [-1.0, 1.0]:
		for i in 12:
			var a := TAU * i / 12.0
			var b := TAU * (i + 1) / 12.0
			q.tronco("madeira", Vector3(s * 0.82, sin(a) * 0.46, cos(a) * 0.46), Vector3(s * 0.82, sin(b) * 0.46, cos(b) * 0.46), 0.065, 0.065, pau * 0.7, 5)
		for i in 4:
			var u := Vector3(0, sin(PI * i / 4.0), cos(PI * i / 4.0)) * 0.44
			q.tronco("madeira", Vector3(s * 0.82, 0, 0) - u, Vector3(s * 0.82, 0, 0) + u, 0.035, 0.035, pau, 4)
		q.tronco("madeira", Vector3(s * 0.7, 0, 0), Vector3(s * 0.92, 0, 0), 0.11, 0.09, ferro, 8)
	q.tronco("madeira", Vector3(-0.8, 0, 0), Vector3(0.8, 0, 0), 0.05, 0.05, pau * 0.6, 5)
	q.entregar(rodas)
	no.add_child(rodas)
	return no


const RODA_M := 0.52
## A boca do braseiro: a chama é de `FardosAVista`, que a vira para a câmera.
const BRASEIRO := Vector3(0, 1.0, -0.78)


## O caminho do carro riscado no chão, aos traços: brasa fraca, para não se confundir com aviso.
static func caminho(pontos: PackedVector2Array) -> Node3D:
	var luz := Claridade.new()
	for i in pontos.size() - 1:
		var de := Regiao.em3(pontos[i])
		var ate := Regiao.em3(pontos[i + 1])
		var quantos := roundi(de.distance_to(ate) / 1.1)
		for k in quantos:
			luz.veio(de.lerp(ate, (k + 0.2) / quantos) + Vector3(0, 0.05, 0), de.lerp(ate, (k + 0.75) / quantos) + Vector3(0, 0.05, 0), 0.22, Vector3.UP, Color(Atividade.CONVITE, 0.5), false)
	return luz.entregar()


## O que se entornou: uma poça de vinho que alastra e seca.
static func vinho(raio: float) -> Node3D:
	var no := MeshInstance3D.new()
	var m := PlaneMesh.new()
	m.size = Vector2.ONE * raio * 2.0
	no.mesh = m
	no.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	no.material_override = _tinta_do_vinho()
	return no


static var _sombreador: WeakRef


static func _tinta_do_vinho() -> ShaderMaterial:
	var s: Shader = _sombreador.get_ref() if _sombreador else null
	if s == null:
		s = Shader.new()
		s.code = """shader_type spatial;
render_mode depth_draw_never, shadows_disabled;
uniform float cheio = 1.0;
uniform float forca = 1.0;
uniform sampler2D misturas : filter_linear_mipmap, repeat_enable;
varying vec2 onde;
void vertex() {
	onde = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
	vec3 v = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	POSITION = PROJECTION_MATRIX * vec4(v * (1.0 - 0.1 / length(v)), 1.0);
}
void fragment() {
	vec3 n = texture(misturas, onde * 0.11).rgb;
	float r = length(UV - 0.5) * 2.0;
	float beira = cheio * (0.86 + (n.r - 0.5) * 0.42);
	float a = smoothstep(beira, beira - 0.07, r);
	ALBEDO = mix(vec3(0.20, 0.012, 0.035), vec3(0.07, 0.004, 0.014), smoothstep(beira, beira - 0.5, r));
	ROUGHNESS = 0.16;
	SPECULAR = 0.6;
	ALPHA = a * forca * 0.9;
}"""
		_sombreador = weakref(s)
	var m := ShaderMaterial.new()
	m.shader = s
	m.set_shader_parameter("misturas", load(Relevo.PASTA + "misturas.png"))
	m.render_priority = 1
	return m


## A faixa da pipa solta: a mesma brasa dos avisos de golpe, que enche de uma boca para a outra.
static func faixa(comp: float, meia: float) -> Node3D:
	var no := MeshInstance3D.new()
	no.mesh = AvisoNoChao._tira(0.0, comp, meia)
	no.material_override = AvisoNoChao.tinta()
	no.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return no


func _process(_delta: float) -> void:
	var quais: Array[Dictionary] = masmorra.coisas() if masmorra else ([] as Array[Dictionary])
	var quantos := {}
	for que: String in _nos:
		quantos[que] = 0
	for q in quais:
		var que: String = q["que"]
		var i := int(quantos.get(que, 0))
		var no := _no(q, i)
		quantos[que] = i + 1
		no.visible = q["ha"]
		no.position = q["c"]
		no.rotation = Vector3(float(q.get("roda", 0.0)), q["giro"], 0)
		if float(q.get("treme", 0.0)) > 0.0:
			no.rotation.z = 0.05 * sin(float(q["treme"]) * 90.0)
		if que == "faixa":
			var m := (no as MeshInstance3D).material_override as ShaderMaterial
			m.set_shader_parameter("cheio", q["cheio"])
			no.scale.z = q["resta"]
		elif que == "tonel":
			(no.get_node("Vinho") as Node3D).position.y = lerpf(0.12, TONEL_ALTO - 0.15, float(q["cheio"]))
		elif que == "carro":
			(no.get_node("Rodas") as Node3D).rotation.x = float(q["andou"]) / RODA_M
		elif que == "vinho":
			var m := (no as MeshInstance3D).material_override as ShaderMaterial
			m.set_shader_parameter("cheio", clampf(0.35 + float(q["ha_s"]) * 2.6, 0.0, 1.0))
			m.set_shader_parameter("forca", clampf(float(q["resta"]) / 0.8, 0.0, 1.0))
	for que: String in quantos:
		for i in range(quantos[que], (_nos.get(que, []) as Array).size()):
			(_nos[que][i] as Node3D).hide()


func _no(q: Dictionary, i: int) -> Node3D:
	var lista: Array = _nos.get_or_add(q["que"], [])
	if i >= lista.size():
		var no: Node3D
		match q["que"]:
			"vinho":  # cada poça enche e seca por si: tinta sua
				no = vinho(q["raio"])
			"faixa":
				no = faixa(q["comp"], q["meia"])
			"caminho":
				no = caminho(q["pontos"])
			_:
				no = (lista[0] as Node3D).duplicate() if i > 0 else {"monte": monte, "vela": vela, "pipa": pipa, "tonel": tonel.bind(1.0), "chave": chave, "carro": carro}[q["que"]].call()
		add_child(no)
		lista.append(no)
	return lista[i]
