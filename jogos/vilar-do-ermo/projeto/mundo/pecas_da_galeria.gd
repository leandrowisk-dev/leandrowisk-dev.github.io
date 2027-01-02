class_name PecasDaGaleria
extends RefCounted
## As peças que só a galeria tem (`TracoDaGaleria` diz onde): madeira que segura a rocha, lumes, ferramentas, carris.
## Tudo vai para a malha do bloco, com as imagens de relevo de sempre. Nas de parede, z sai da rocha e x corre ao longo dela.

const PAU := Color(0.3, 0.265, 0.228)
const FERRO := Color(0.17, 0.17, 0.18)
const FERRUGEM := Color(0.26, 0.17, 0.12)


static func fazer(a: CasarioNovo, p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	match String(q["que"]):
		"escora":
			_escora(a, p, q, t)
		"portico":
			_portico(a, p, q, t)
		"tocha":
			_tocha(a, p, t)
		"candeia":
			_candeia(p, t * Transform3D(Basis.IDENTITY, Vector3(0, 0.62, 0)))
		"lampiao":
			_lampiao(p, t)
		"entulho":
			_entulho(a, p, t)
		"ferramentas":
			_ferramentas(a, p, t)
		"carris":
			_carris(p, q["linha"])
		"armeiro":
			_armeiro(a, p, t)
		"pano_na_parede":
			a._pendao(p, a._em(t, 0, 1.95, 0.34), 0.72, 1.3)
		"tabuas":
			for i in 3:
				p.caixa("r_madeira", a._em(t, 0.1 * i, 0.03 + 0.01 * i, 0.26 * (i - 1), p.sorte.randf_range(-0.13, 0.13)), Vector3(p.sorte.randf_range(1.3, 1.9), 0.05, 0.2), p.variar(PAU, 0.2))
		"nicho":
			_nicho(a, p, t)
		"velas_no_chao":
			a._velas(p, t, CasarioNovo.VELAS_DE_COVA.map(func(v: Vector3) -> Vector3: return v * 1.6))
		"sarilho":
			_sarilho(a, p, t)
		"fornalha":
			_fornalha(a, p, t)
		"ferros":
			_ferros(a, p, t)


static func _prumo(p: PedreiroMundo, t: Transform3D, alto: float, grosso: float) -> void:
	var cor := p.variar(PAU, 0.14)
	p.paredes("r_madeira", t * Transform3D(Basis.from_euler(Vector3(p.sorte.randf_range(-0.02, 0.02), p.sorte.randf_range(-0.12, 0.12), p.sorte.randf_range(-0.03, 0.03))), Vector3(0, -0.05, 0)), Vector2(grosso, grosso) / 2.0, alto + 0.05, cor, 0.4)


static func _escora(a: CasarioNovo, p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	_prumo(p, a._em(t, 0, 0, 0.2), 2.3, 0.25)
	p.caixa("r_madeira", a._em(t, 0, 2.3, 0.2), Vector3(0.62, 0.16, 0.34), p.variar(PAU, 0.12))  # o calço
	var vao: float = q["vao"]
	if vao <= 0.0:
		return
	var desce := p.sorte.randf_range(-0.05, 0.05)
	p.caixa("r_madeira", t * Transform3D(Basis(Vector3.BACK, desce / vao), Vector3(vao / 2.0, 2.48, 0.2)), Vector3(vao + 0.5, 0.23, 0.26), p.variar(PAU, 0.14))
	p.tronco("r_madeira", t * Vector3(0.05, 1.72, 0.2), t * Vector3(0.62, 2.34, 0.2), 0.065, 0.06, p.variar(PAU, 0.14), 5)
	if q["tabuado"]:
		for i in 5:
			if p.sorte.randf() < 0.14:
				continue
			p.caixa("r_madeira", t * Transform3D(Basis(Vector3.BACK, p.sorte.randf_range(-0.03, 0.03)), Vector3(vao / 2.0, 0.28 + 0.43 * i, 0.15)), Vector3(vao - 0.16, 0.36, 0.06), p.variar(PAU * lerpf(0.5, 0.82, i / 4.0), 0.16))


static func _portico(a: CasarioNovo, p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var meia := float(q["larg"]) / 2.0
	for s: float in [-1.0, 1.0]:
		_prumo(p, a._em(t, s * (meia - 0.1), 0, 0.1), 2.45, 0.3)
		p.tronco("r_madeira", t * Vector3(s * (meia - 0.18), 1.75, 0.1), t * Vector3(s * (meia - 0.8), 2.42, 0.1), 0.08, 0.07, p.variar(PAU, 0.1), 5)
	p.caixa("r_madeira", t * Transform3D(Basis(Vector3.BACK, 0.015), Vector3(0, 2.58, 0.1)), Vector3(meia * 2.0 + 0.9, 0.28, 0.32), PAU * 1.08)


static func _tocha(a: CasarioNovo, p: PedreiroMundo, t: Transform3D) -> void:
	p.caixa("r_rocha", a._em(t, 0, 1.3, 0.345), Vector3(0.09, 0.42, 0.04), FERRO)
	p.caixa("r_rocha", t * Transform3D(Basis(Vector3.RIGHT, 0.0), Vector3(0, 1.36, 0.44)), Vector3(0.05, 0.05, 0.2), FERRO)
	p.tronco("r_madeira", t * Vector3(0, 1.08, 0.42), t * Vector3(0, 1.6, 0.6), 0.032, 0.045, PAU * 0.8, 6)
	p.tronco("r_rocha", t * Vector3(0, 1.48, 0.56), t * Vector3(0, 1.66, 0.62), 0.06, 0.1, FERRO * 1.1, 7, Color(1.0, 0.5, 0.15))


static func _candeia(p: PedreiroMundo, t: Transform3D) -> void:
	p.tronco("r_rocha", t * Vector3(0, -0.06, 0), t * Vector3(0, 0.1, 0), 0.15, 0.11, FERRO * 1.2, 7)
	p.tronco("r_rocha", t * Vector3(0, 0.1, 0), t * Vector3(0, 0.22, 0), 0.07, 0.13, FERRUGEM * 1.3, 7, Color(0.5, 0.26, 0.08))


static func _lampiao(p: PedreiroMundo, t: Transform3D) -> void:
	p.tronco("r_rocha", t * Vector3(0, 2.46, 0), t * Vector3(0, 2.06, 0), 0.012, 0.012, FERRO, 3)
	p.tronco("r_rocha", t * Vector3(0, 2.1, 0), t * Vector3(0, 2.0, 0), 0.03, 0.13, FERRO, 6)
	p.tronco("r_rocha", t * Vector3(0, 1.72, 0), t * Vector3(0, 1.78, 0), 0.13, 0.13, FERRO * 1.2, 6, Color(0.5, 0.26, 0.08))
	for i in 3:
		var v := Vector3(cos(i * TAU / 3.0), 0, sin(i * TAU / 3.0)) * 0.115
		p.tronco("r_rocha", t * (v + Vector3(0, 1.76, 0)), t * (v + Vector3(0, 2.02, 0)), 0.012, 0.012, FERRO, 3)


static func _entulho(a: CasarioNovo, p: PedreiroMundo, t: Transform3D) -> void:
	for i in 6:
		var tam := p.sorte.randf_range(0.1, 0.3) * (1.0 - 0.08 * i)
		a._calhau(p, a._em(t, p.sorte.randf_range(-0.75, 0.75), 0.0, p.sorte.randf_range(-0.12, 0.2), p.sorte.randf() * TAU), Vector3(tam * 1.3, tam * 0.9, tam), p.variar(CasarioNovo.PEDRA * 0.9, 0.16), 5)


## Picareta, pá e maço, encostados.
static func _ferramentas(a: CasarioNovo, p: PedreiroMundo, t: Transform3D) -> void:
	for i in 3:
		var x := (i - 1) * 0.42 + p.sorte.randf_range(-0.08, 0.08)
		var pe := Vector3(x + p.sorte.randf_range(-0.14, 0.14), 0.0, 0.55)
		var cima := Vector3(x, p.sorte.randf_range(1.15, 1.35), 0.3)
		p.tronco("r_madeira", t * pe, t * cima, 0.026, 0.022, p.variar(PAU * 1.35, 0.15), 5)
		match i:
			0:
				a._tubo(p, "r_rocha", [t * (cima + Vector3(-0.36, -0.13, 0.03)), t * (cima + Vector3(-0.16, -0.01, 0.01)), t * (cima + Vector3(0.0, 0.03, 0)), t * (cima + Vector3(0.16, -0.01, 0.01)), t * (cima + Vector3(0.34, -0.14, 0.03))], [0.008, 0.032, 0.046, 0.032, 0.012], 4, Color(0.34, 0.34, 0.36), false)
			1:
				p.caixa("r_rocha", t * Transform3D(Basis(Vector3.RIGHT, -0.19), cima + Vector3(0, 0.13, -0.02)), Vector3(0.24, 0.32, 0.025), Color(0.3, 0.3, 0.32))
			2:
				p.caixa("r_rocha", t * Transform3D(Basis(Vector3.UP, 0.3), cima), Vector3(0.3, 0.13, 0.13), Color(0.27, 0.27, 0.29))


static func _carris(p: PedreiroMundo, linha: PackedVector2Array) -> void:
	for i in linha.size() - 1:
		var a := linha[i]
		var b := linha[i + 1]
		var comp := a.distance_to(b)
		if comp < 0.05:
			continue
		var v := (b - a) / comp
		var giro := -v.angle()
		var meio := (a + b) / 2.0
		for s: float in [-0.36, 0.36]:
			var o := meio + v.orthogonal() * s
			p.caixa("r_rocha", Transform3D(Basis(Vector3.UP, giro), Vector3(o.x, 0.075, o.y)), Vector3(comp + 0.05, 0.06, 0.055), p.variar(Color(0.36, 0.29, 0.25), 0.1))
		var n := maxi(roundi(comp / 0.62), 1)
		for k in n:
			var o := a + v * comp * (k + 0.5) / n
			p.caixa("r_madeira", Transform3D(Basis(Vector3.UP, giro + p.sorte.randf_range(-0.08, 0.08)), Vector3(o.x, 0.02, o.y)), Vector3(0.17, 0.05, p.sorte.randf_range(1.0, 1.2)), p.variar(PAU * 0.72, 0.2))


## A zorra dos carris, carregada. Ocupa o que ocupava o bloco que ali estava.
static func zorra(a: CasarioNovo, p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var m: Vector2 = q["meia"]
	for x: float in [-0.5, 0.5]:
		for z: float in [-0.36, 0.36]:
			p.tronco("r_rocha", t * Vector3(x, 0.25, z - 0.03 * signf(z)), t * Vector3(x, 0.25, z + 0.05 * signf(z)), 0.16, 0.16, FERRUGEM, 10, FERRUGEM * 1.3)
	p.caixa("r_madeira", a._em(t, 0, 0.36, 0), Vector3(m.x * 2.0, 0.1, m.y * 1.9), PAU)
	for s: float in [-1.0, 1.0]:
		p.caixa("r_madeira", a._em(t, 0, 0.56, s * m.y * 0.92), Vector3(m.x * 2.0, 0.3, 0.05), p.variar(PAU * 1.15, 0.1))
		p.caixa("r_madeira", a._em(t, s * m.x * 0.97, 0.56, 0), Vector3(0.05, 0.3, m.y * 1.84), p.variar(PAU * 1.15, 0.1))
	for i in 7:
		var tam := p.sorte.randf_range(0.17, 0.27)
		a._calhau(p, a._em(t, -0.5 + 0.17 * i, 0.5 + 0.1 * (i % 2), p.sorte.randf_range(-0.2, 0.2), p.sorte.randf() * TAU), Vector3(tam * 1.2, tam, tam), p.variar(CasarioNovo.PEDRA * 1.1, 0.14), 6, "r_rocha", false)


static func _armeiro(a: CasarioNovo, p: PedreiroMundo, t: Transform3D) -> void:
	for y: float in [0.62, 1.5]:
		p.caixa("r_madeira", a._em(t, 0, y, 0.26), Vector3(1.7, 0.09, 0.1), PAU * 1.15)
	for i in 6:
		var x := (i - 2.5) * 0.27 + p.sorte.randf_range(-0.03, 0.03)
		var de := Vector3(x, 0.02, 0.42)
		var ate := Vector3(x + p.sorte.randf_range(-0.04, 0.04), p.sorte.randf_range(1.75, 1.98), 0.3)
		p.tronco("r_madeira", t * de, t * ate, 0.024, 0.02, p.variar(PAU * 1.4, 0.15), 4)
		a._tubo(p, "r_rocha", [t * ate, t * (ate + Vector3(0, 0.1, 0)), t * (ate + Vector3(0, 0.34, 0))], [0.018, 0.055, 0.004], 4, Color(0.42, 0.43, 0.46), false)


static func _nicho(a: CasarioNovo, p: PedreiroMundo, t: Transform3D) -> void:
	p.quadro("luz", [t * Vector3(-0.42, 0.92, 0.245), t * Vector3(0.42, 0.92, 0.245), t * Vector3(0.3, 1.62, 0.245), t * Vector3(-0.3, 1.62, 0.245)], [Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO], t.basis.z, [Color(0.3, 0.13, 0.045), Color(0.3, 0.13, 0.045), Color(0.03, 0.015, 0.01), Color(0.03, 0.015, 0.01)])
	p.caixa("r_cantaria", a._em(t, 0, 0.86, 0.26), Vector3(1.12, 0.12, 0.36), CasarioNovo.PEDRA * 1.15)
	for s: float in [-1.0, 1.0]:
		p.caixa("r_cantaria", t * Transform3D(Basis(Vector3.BACK, 0.14 * s), Vector3(s * 0.44, 1.28, 0.24)), Vector3(0.15, 0.78, 0.16), CasarioNovo.PEDRA)
	p.caixa("r_cantaria", a._em(t, 0, 1.7, 0.24), Vector3(0.9, 0.15, 0.18), CasarioNovo.PEDRA * 1.05)
	for v: Vector2 in [Vector2(-0.24, 0.1), Vector2(0.02, 0.19), Vector2(0.25, 0.08)]:
		p.tronco("r_rocha", t * Vector3(v.x, 0.9, 0.3), t * Vector3(v.x, 0.91 + v.y, 0.3), 0.045, 0.036, CasarioNovo.CERA, 6, CasarioNovo.CERA * 1.35)
		p.tronco("r_rocha", t * Vector3(v.x, 0.9, 0.44), t * Vector3(v.x + 0.02, 0.62 + v.y, 0.45), 0.03, 0.008, CasarioNovo.CERA * 0.9, 4)


## Por cima do poço: dois prumos altos nos muros de lado, o eixo acima das cabeças, e o balde pousado.
static func _sarilho(a: CasarioNovo, p: PedreiroMundo, t: Transform3D) -> void:
	for s: float in [-1.0, 1.0]:
		_prumo(p, a._em(t, s * 2.0, 0, 0), 2.75, 0.22)
		p.tronco("r_madeira", t * Vector3(s * 2.0, 1.9, 0.0), t * Vector3(s * 1.35, 2.62, 0.0), 0.06, 0.06, PAU * 0.9, 5)
	p.tronco("r_madeira", t * Vector3(-2.4, 2.72, 0), t * Vector3(2.4, 2.72, 0), 0.1, 0.1, PAU * 1.1, 7, PAU * 1.5)
	p.tronco("r_colmo", t * Vector3(-0.32, 2.72, 0), t * Vector3(0.3, 2.72, 0), 0.17, 0.17, Color(0.5, 0.42, 0.28), 8, Color(0.4, 0.33, 0.22))
	p.tronco("r_colmo", t * Vector3(0.3, 2.64, 0.02), t * Vector3(1.96, 0.95, 0.42), 0.018, 0.018, Color(0.5, 0.42, 0.28), 4)
	p.tronco("r_madeira", t * Vector3(1.98, 0.68, 0.45), t * Vector3(1.98, 1.02, 0.45), 0.14, 0.19, PAU * 1.2, 8, Color(0.05, 0.06, 0.07))


## A boca da fornalha: dois pés de cantaria, a verga, a chaminé, e a brasa lá dentro.
static func _fornalha(a: CasarioNovo, p: PedreiroMundo, t: Transform3D) -> void:
	var pedra := CasarioNovo.PEDRA * 0.95
	for s: float in [-1.0, 1.0]:
		for i in 4:
			p.caixa("r_cantaria", a._em(t, s * (1.5 + 0.03 * (i % 2)), 0.25 + 0.5 * i, 0.24, p.sorte.randf_range(-0.04, 0.04)), Vector3(0.62 - 0.05 * (i % 2), 0.48, 0.56), p.variar(pedra * lerpf(0.7, 1.0, i / 3.0), 0.12))
	for i in 5:
		var x := (i - 2) * 0.74
		p.caixa("r_cantaria", t * Transform3D(Basis(Vector3.BACK, -0.06 * (i - 2)), Vector3(x, 2.16 - 0.03 * absf(i - 2.0), 0.26)), Vector3(0.72, 0.46, 0.6), p.variar(pedra * 0.9, 0.12))
	p.caixa("r_cantaria", a._em(t, 0, 2.62, 0.16), Vector3(2.5, 0.5, 0.5), pedra * 0.7)
	p.quadro("luz", [t * Vector3(-1.25, 0.4, 0.235), t * Vector3(1.25, 0.4, 0.235), t * Vector3(1.25, 1.95, 0.235), t * Vector3(-1.25, 1.95, 0.235)], [Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO], t.basis.z, [Color(1.0, 0.36, 0.08), Color(1.0, 0.36, 0.08), Color(0.12, 0.025, 0.01), Color(0.12, 0.025, 0.01)])
	p.caixa("r_cantaria", a._em(t, 0, 0.22, 0.3), Vector3(2.5, 0.46, 0.62), pedra * 0.75)
	_brasas(a, p, a._em(t, 0, 0.44, 0.36), Vector2(1.15, 0.2), 16)


## Carvão aceso: pedras pretas com o lume por baixo.
static func _brasas(a: CasarioNovo, p: PedreiroMundo, t: Transform3D, meia: Vector2, quantas: int) -> void:
	p.quadro("luz", [t * Vector3(-meia.x, 0.03, meia.y), t * Vector3(meia.x, 0.03, meia.y), t * Vector3(meia.x, 0.03, -meia.y), t * Vector3(-meia.x, 0.03, -meia.y)], [Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO], Vector3.UP, [Color(1.0, 0.3, 0.05), Color(1.0, 0.3, 0.05), Color(1.0, 0.45, 0.1), Color(1.0, 0.45, 0.1)])
	for i in quantas:
		var tam := p.sorte.randf_range(0.06, 0.12)
		var c := Vector3(p.sorte.randf_range(-meia.x, meia.x), 0.03, p.sorte.randf_range(-meia.y, meia.y))
		a._calhau(p, t * Transform3D(Basis(Vector3.UP, p.sorte.randf() * TAU), c), Vector3(tam * 1.2, tam, tam), Color(0.075, 0.06, 0.055), 5, "r_rocha", false)


## A cama de pedra com o lume aceso. As labaredas são de `ArDoLugar`.
static func fogueira(a: CasarioNovo, p: PedreiroMundo, t: Transform3D) -> void:
	for i in 9:
		var ang := i * TAU / 9.0
		a._calhau(p, a._em(t, cos(ang) * 0.56, 0, sin(ang) * 0.56, ang), Vector3(0.15, 0.17, 0.2) * p.sorte.randf_range(0.85, 1.15), p.variar(CasarioNovo.PEDRA * 0.8, 0.15), 6)
	_brasas(a, p, a._em(t, 0, 0.05, 0), Vector2(0.36, 0.36), 12)
	for i in 5:
		var ang := i * TAU / 5.0 + 0.3
		p.tronco("r_casca", t * Vector3(cos(ang) * 0.46, 0.08, sin(ang) * 0.46), t * Vector3(-cos(ang) * 0.05, 0.5, -sin(ang) * 0.05), 0.065, 0.045, Color(0.14, 0.1, 0.085), 6)


## Tenazes, martelos e barras, pendurados.
static func _ferros(a: CasarioNovo, p: PedreiroMundo, t: Transform3D) -> void:
	p.caixa("r_madeira", a._em(t, 0, 1.72, 0.27), Vector3(1.5, 0.12, 0.08), PAU)
	for i in 6:
		var x := (i - 2.5) * 0.24
		var comp := p.sorte.randf_range(0.5, 0.95)
		p.tronco("r_rocha", t * Vector3(x, 1.7, 0.33), t * Vector3(x + p.sorte.randf_range(-0.03, 0.03), 1.7 - comp, 0.33), 0.02, 0.018, Color(0.3, 0.3, 0.32), 4)
		if i % 2 == 0:
			p.caixa("r_rocha", a._em(t, x, 1.7 - comp, 0.33), Vector3(0.22, 0.11, 0.1), Color(0.28, 0.28, 0.3))
		else:
			p.tronco("r_rocha", t * Vector3(x + 0.05, 1.7, 0.33), t * Vector3(x - 0.06, 1.7 - comp, 0.33), 0.018, 0.016, Color(0.3, 0.3, 0.32), 4)
