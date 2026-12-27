class_name CasarioNovo
extends CasarioDoCampo
## As peças do cenário novo: formas irregulares, relevo (`Relevo`) e o escuro do pé das coisas já na cor do vértice.
## Peça dentro de um lugar com `imagem` (locais.json) e com função `_novo_<oque>` aqui: é esta que se faz. As outras são as de sempre.
## Pedra, madeira, osso e terra caem na mesma malha do bloco, e o mato na das folhas: nenhum desenho a mais.

const PEDRA := Color(0.36, 0.365, 0.37)
const PEDRA_VELHA := Color(0.31, 0.31, 0.3)
const TABUA := Color(0.285, 0.25, 0.215)
const TRONCO := Color(0.27, 0.25, 0.235)
const TERRA_FUNDA := Color(0.2, 0.15, 0.115)
const OSSO := Color(0.55, 0.51, 0.42)
const CERA := Color(0.62, 0.55, 0.42)

var regiao: Regiao


func _init(da_regiao: Regiao) -> void:
	super()
	regiao = da_regiao


func fazer(p: PedreiroMundo, q: Dictionary) -> void:
	var nova := "_novo_" + String(q["oque"])
	if not has_method(nova) or Relevo.lugar_de(regiao, q["c"]).is_empty():
		if q["oque"] in ["lapide_velha", "cerca_caida", "ossada", "velas_de_cova"]:
			return
		super(p, q)
		return
	p.sorte.seed = int(q["semente"])
	p.quem = int(q.get("quem", 0))
	var c: Vector2 = q["c"]
	call(nova, p, q, Transform3D(Basis(Vector3.UP, float(q["giro"])), Vector3(c.x, 0, c.y)))
	p.quem = 0


# --- formas ---

## Escuro do pé: tudo o que toca o chão escurece nos primeiros palmos.
static func _pe(cor: Color, y: float, ate := 0.55, fundo := 0.42) -> Color:
	var f := lerpf(fundo, 1.0, smoothstep(-0.05, ate, y))
	return Color(cor.r * f, cor.g * f, cor.b * lerpf(f, 1.0, 0.12))


## Chapa de beira qualquer (contorno no plano xy de `t`), com a aresta quebrada e mais clara, como pedra gasta.
func _chapa(p: PedreiroMundo, mat: String, t: Transform3D, contorno: PackedVector2Array, grosso: float, quina: float, cor: Color, chao := true) -> void:
	var n := contorno.size()
	var meio := Vector2.ZERO
	for v in contorno:
		meio += v / n
	var dentro := PackedVector2Array()
	for i in n:
		var a := contorno[(i + n - 1) % n]
		var b := contorno[(i + 1) % n]
		var fora := (b - a).normalized().orthogonal()
		if fora.dot(contorno[i] - meio) < 0.0:
			fora = -fora
		dentro.append(contorno[i] - fora * quina * p.sorte.randf_range(0.7, 1.5))
	var m: float = PedreiroMundo.METROS_MUNDO[mat]
	var o := Vector2(p.sorte.randf(), p.sorte.randf())
	var uv := func(v: Vector2) -> Vector2: return o + Vector2(v.x, -v.y) / m
	var tom := func(v: Vector2, f: float) -> Color: return _pe(cor * f, (t * Vector3(v.x, v.y, 0)).y) if chao else cor * f
	for s: float in [1.0, -1.0]:
		var normal := t.basis.z * s
		var z := grosso * s
		for i in n:
			var j := (i + 1) % n
			p.quadro(mat, [t * Vector3(dentro[i].x, dentro[i].y, z), t * Vector3(dentro[j].x, dentro[j].y, z), t * Vector3(meio.x, meio.y, z), t * Vector3(meio.x, meio.y, z)],
				[uv.call(dentro[i]), uv.call(dentro[j]), uv.call(meio), uv.call(meio)], normal, [tom.call(dentro[i], 0.96), tom.call(dentro[j], 0.96), tom.call(meio, 1.0), tom.call(meio, 1.0)])
			var f2 := ((contorno[i] + contorno[j]) / 2.0 - (dentro[i] + dentro[j]) / 2.0).normalized()
			var zz := (grosso - quina) * s
			p.quadro(mat, [t * Vector3(contorno[i].x, contorno[i].y, zz), t * Vector3(contorno[j].x, contorno[j].y, zz), t * Vector3(dentro[j].x, dentro[j].y, z), t * Vector3(dentro[i].x, dentro[i].y, z)],
				[uv.call(contorno[i]), uv.call(contorno[j]), uv.call(dentro[j]), uv.call(dentro[i])], (t.basis * Vector3(f2.x, f2.y, s)).normalized(), [tom.call(contorno[i], 1.3), tom.call(contorno[j], 1.3), tom.call(dentro[j], 1.12), tom.call(dentro[i], 1.12)])
	var corre := 0.0
	for i in n:
		var j := (i + 1) % n
		var lado := contorno[j] - contorno[i]
		var fora := lado.normalized().orthogonal()
		if fora.dot((contorno[i] + contorno[j]) / 2.0 - meio) < 0.0:
			fora = -fora
		var g := grosso - quina
		var u0 := corre / m
		corre += lado.length()
		p.quadro(mat, [t * Vector3(contorno[i].x, contorno[i].y, g), t * Vector3(contorno[j].x, contorno[j].y, g), t * Vector3(contorno[j].x, contorno[j].y, -g), t * Vector3(contorno[i].x, contorno[i].y, -g)],
			[Vector2(u0, 0), Vector2(corre / m, 0), Vector2(corre / m, g * 2.0 / m), Vector2(u0, g * 2.0 / m)], (t.basis * Vector3(fora.x, fora.y, 0)).normalized(), [tom.call(contorno[i], 1.0), tom.call(contorno[j], 1.0), tom.call(contorno[j], 0.86), tom.call(contorno[i], 0.86)])


## Pedra lascada: anéis de pontos cortados por planos. Serve do seixo ao penedo. `t` já traz o lugar; `tam` = meias medidas.
func _calhau(p: PedreiroMundo, t: Transform3D, tam: Vector3, cor: Color, lados := 7, mat := "r_rocha", chao := true) -> void:
	var cortes: Array[Vector3] = []
	for i in 7:
		cortes.append(Vector3(p.sorte.randf_range(-1, 1), p.sorte.randf_range(-0.3, 1.0), p.sorte.randf_range(-1, 1)).normalized() / p.sorte.randf_range(0.66, 0.92))
	var ponto := func(a: float, sobe: float) -> Vector3:
		var v := Vector3(cos(a) * cos(sobe), sin(sobe), sin(a) * cos(sobe))
		var r := 1.0
		for c in cortes:
			r = maxf(r, v.dot(c) )
		return v / r * tam
	var fases := PackedFloat32Array([-0.35, 0.3, 0.85, PI / 2.0])
	var m: float = PedreiroMundo.METROS_MUNDO[mat]
	var o := Vector2(p.sorte.randf(), p.sorte.randf())
	var torto := p.sorte.randf() * TAU
	for k in 3:
		for i in lados:
			var a0 := TAU * i / lados + torto
			var a1 := TAU * (i + 1) / lados + torto
			var v: Array[Vector3] = [ponto.call(a0, fases[k]), ponto.call(a1, fases[k]), ponto.call(a1, fases[k + 1]), ponto.call(a0, fases[k + 1])]
			if k == 2:
				v[3] = v[2]
			var n := (v[1] - v[0]).cross(v[2] - v[0]) * -1.0
			n = (n if n.dot(v[0] + v[2]) > 0.0 else -n).normalized()
			var ps: Array[Vector3] = []
			var uvs: Array[Vector2] = []
			var cs: Array[Color] = []
			var ns: Array[Vector3] = []
			for w in v:
				ps.append(t * w)
				uvs.append(o + (Vector2(w.x + w.y * 0.5, w.z - w.y * 0.5) if n.y > 0.55 else Vector2((atan2(w.z, w.x)) * maxf(tam.x, tam.z) if false else w.x * n.z - w.z * n.x, -w.y)) / m)
				cs.append(_pe(cor, ps[-1].y, minf(0.5, tam.y * 1.2)) if chao else cor)
				ns.append((t.basis * n.lerp((w / tam).normalized(), 0.35)).normalized())
			p.quadro(mat, ps, uvs, (t.basis * n).normalized(), cs, ns)


## Tubo que segue uma linha, com o raio de cada ponto: tronco, raiz, osso, ramo.
func _tubo(p: PedreiroMundo, mat: String, pontos: PackedVector3Array, raios: PackedFloat32Array, lados: int, cor: Color, chao := true, ovos := 0.0) -> void:
	var m: float = PedreiroMundo.METROS_MUNDO[mat]
	var u := Vector3.ZERO
	var antes: Array[Vector3] = []
	var antes_n: Array[Vector3] = []
	var v0 := 0.0
	var volta := maxf(roundf(TAU * raios[0] / m), 1.0)
	for k in pontos.size():
		var eixo := (pontos[mini(k + 1, pontos.size() - 1)] - pontos[maxi(k - 1, 0)]).normalized()
		if u == Vector3.ZERO:
			u = eixo.cross(Vector3.RIGHT if absf(eixo.x) < 0.8 else Vector3.UP).normalized()
		u = (u - eixo * u.dot(eixo)).normalized()
		var w := eixo.cross(u)
		var roda: Array[Vector3] = []
		var ns: Array[Vector3] = []
		for i in lados + 1:
			var a := TAU * (i % lados) / lados
			var n := u * cos(a) + w * sin(a)
			var r := raios[k] * (1.0 + ovos * sin(a * 3.0 + k * 0.7))
			roda.append(pontos[k] + n * r)
			ns.append(n)
		var v1 := v0 + (pontos[k].distance_to(pontos[k - 1]) / m if k > 0 else 0.0)
		if k > 0:
			for i in lados:
				var ps: Array[Vector3] = [antes[i], antes[i + 1], roda[i + 1], roda[i]]
				var cs: Array[Color] = [cor]
				if chao and pontos[k - 1].y < 0.8:
					cs = [_pe(cor, ps[0].y), _pe(cor, ps[1].y), _pe(cor, ps[2].y), _pe(cor, ps[3].y)]
				p.quadro(mat, ps, [Vector2(volta * i / lados, v0), Vector2(volta * (i + 1) / lados, v0), Vector2(volta * (i + 1) / lados, v1), Vector2(volta * i / lados, v1)],
					(antes_n[i] + ns[i + 1]).normalized(), cs, [antes_n[i], antes_n[i + 1], ns[i + 1], ns[i]])
		antes = roda
		antes_n = ns
		v0 = v1


## Monte de terra: cúpula baixa e torta. `cova` = quanto o meio afunda (e escurece), para a terra que alguém revolveu.
func _monte(p: PedreiroMundo, t: Transform3D, meia: Vector2, alto: float, cor: Color, cova := 0.0) -> void:
	const NX := 6
	const NZ := 9
	var pts: Array[Vector3] = []
	var cores: Array[Color] = []
	var fase := p.sorte.randf() * TAU
	for j in NZ + 1:
		for i in NX + 1:
			var x := lerpf(-1.0, 1.0, float(i) / NX)
			var z := lerpf(-1.0, 1.0, float(j) / NZ)
			var r := pow(pow(absf(x), 2.6) + pow(absf(z), 2.6), 1.0 / 2.6)
			var h := 1.0 - smoothstep(0.35, 1.0, r)
			var funda := cova * (1.0 - smoothstep(0.2, 0.62, r))
			h = h * (0.82 + 0.25 * sin(x * 3.1 + fase) * cos(z * 4.3 - fase)) * alto * (1.0 + 0.6 * cova) * (1.0 - funda) + p.sorte.randf_range(-0.012, 0.012) * (1.0 if r < 0.95 else 0.0)
			pts.append(Vector3(x * meia.x * (1.0 + 0.07 * sin(z * 5.0 + fase)), maxf(h, 0.0) + (0.012 if r < 0.97 else -0.03), z * meia.y * (1.0 + 0.05 * sin(x * 4.0 + fase))))
			cores.append(cor * lerpf(0.5, 1.12, clampf(h / alto, 0.0, 1.0)) * (1.0 - 0.88 * funda))
	var o := Vector2(p.sorte.randf(), p.sorte.randf())
	for j in NZ:
		for i in NX:
			var q: Array[int] = [j * (NX + 1) + i, j * (NX + 1) + i + 1, (j + 1) * (NX + 1) + i + 1, (j + 1) * (NX + 1) + i]
			var ps: Array[Vector3] = []
			var ns: Array[Vector3] = []
			var uvs: Array[Vector2] = []
			var cs: Array[Color] = []
			for k in q:
				var a := k % (NX + 1)
				var b := k / (NX + 1)
				var dx := pts[b * (NX + 1) + mini(a + 1, NX)] - pts[b * (NX + 1) + maxi(a - 1, 0)]
				var dz := pts[mini(b + 1, NZ) * (NX + 1) + a] - pts[maxi(b - 1, 0) * (NX + 1) + a]
				ps.append(t * pts[k])
				ns.append((t.basis * dz.cross(dx)).normalized())
				uvs.append(o + Vector2(pts[k].x, pts[k].z) / 1.5)
				cs.append(cores[k])
			p.quadro("r_terra", ps, uvs, Vector3.UP, cs, ns)


# --- covas ---

## A lápide de cada cova é outra, e a terra à frente dela está remexida. `var` escolhe; duas foram abertas de dentro.
func _novo_campa(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var h: float = q["alto"]
	var qual := int(q.get("var", q["semente"])) % 7
	var cor := p.variar(PEDRA, 0.1)
	var torta := t * Transform3D(Basis.from_euler(Vector3(p.sorte.randf_range(-0.17, 0.02), p.sorte.randf_range(-0.12, 0.12), p.sorte.randf_range(-0.11, 0.11))), Vector3(0, -0.06, 0))
	match qual:
		1:
			_cruz_de_pedra(p, torta, h + 0.45, cor)
		4:
			_cruz_de_pau(p, torta, h + 0.3)
		_:
			var l := 0.33 + 0.05 * (qual % 3)
			_chapa(p, "r_rocha", torta, _contorno(p, qual, l, h + 0.1), 0.1 + 0.015 * (qual % 2), 0.035, cor)
			_gravado(p, torta, h, 0.1 + 0.015 * (qual % 2), cor)
			# soco de pedra em que a lápide entra
			_chapa(p, "r_rocha", t * Transform3D(Basis(Vector3.RIGHT, -PI / 2.0), Vector3(0, 0.05, 0)), _disco(p, Vector2(l + 0.13, 0.22), 8, 3.4), 0.075, 0.03, cor * 0.88)
	var aberta := qual in [3, 6]
	var frente := t * Transform3D(Basis(Vector3.UP, p.sorte.randf_range(-0.06, 0.06)), Vector3(0, 0, 1.12))
	_monte(p, frente, Vector2(0.56, 0.98), 0.12, TERRA_FUNDA * p.sorte.randf_range(0.92, 1.12), 0.85 if aberta else 0.0)
	for i in 13:  # beira de seixos, com falhas
		if p.sorte.randf() < (0.5 if aberta else 0.22):
			continue
		var a := TAU * i / 13.0 + 0.2
		var tam := p.sorte.randf_range(0.08, 0.14)
		_calhau(p, frente * Transform3D(Basis(Vector3.UP, p.sorte.randf() * TAU), Vector3(cos(a) * 0.6, 0.0, sin(a) * 1.02)), Vector3(tam * 1.2, tam * 0.8, tam), p.variar(PEDRA_VELHA, 0.15), 5)
	if aberta:
		_novo_ossada(p, {"var": 1}, frente)


func _contorno(p: PedreiroMundo, qual: int, l: float, h: float) -> PackedVector2Array:
	var c := PackedVector2Array([Vector2(-l * 1.04, 0), Vector2(l * 1.02, 0)])
	match qual:
		2:  # em bico
			c.append_array([Vector2(l, h * 0.72), Vector2(l * 0.5, h * 0.88), Vector2(0.02, h * 1.06), Vector2(-l * 0.55, h * 0.86), Vector2(-l, h * 0.7)])
		3:  # partida em diagonal
			c.append_array([Vector2(l, h * 0.42), Vector2(l * 0.62, h * 0.5), Vector2(l * 0.3, h * 0.47), Vector2(-l * 0.1, h * 0.7), Vector2(-l * 0.5, h * 0.74), Vector2(-l, h * 0.9)])
		6:  # ombros
			c.append_array([Vector2(l, h * 0.66), Vector2(l * 0.66, h * 0.7), Vector2(l * 0.55, h * 0.88), Vector2(0, h), Vector2(-l * 0.55, h * 0.88), Vector2(-l * 0.66, h * 0.7), Vector2(-l, h * 0.66)])
		_:  # arco
			for i in 7:
				var a := PI * i / 6.0
				c.append(Vector2(cos(a) * l, h - l + sin(a) * l))
	for i in range(2, c.size()):
		c[i] += Vector2(p.sorte.randf_range(-0.018, 0.018), p.sorte.randf_range(-0.02, 0.02))
	return c


func _disco(p: PedreiroMundo, meia: Vector2, lados: int, quadrada := 2.0) -> PackedVector2Array:
	var c := PackedVector2Array()
	for i in lados:
		var a := TAU * (i + 0.5) / lados
		var v := Vector2(cos(a), sin(a))
		v /= pow(pow(absf(v.x), quadrada) + pow(absf(v.y), quadrada), 1.0 / quadrada)
		c.append(v * meia * p.sorte.randf_range(0.93, 1.05))
	return c


## Cruz aberta na face da lápide: o fundo escuro e a beira de baixo clara.
func _gravado(p: PedreiroMundo, t: Transform3D, h: float, z: float, cor: Color) -> void:
	for r: Rect2 in [Rect2(-0.022, h * 0.3, 0.044, h * 0.45), Rect2(-0.12, h * 0.55, 0.24, 0.044)]:
		for passo: Array in [[0.006, cor * 1.5, Vector2(0.008, -0.01)], [0.009, cor * 0.22, Vector2.ZERO]]:
			var a := r.position + (passo[2] as Vector2)
			var b := r.end + (passo[2] as Vector2)
			var zz: float = z + passo[0]
			p.face("r_rocha", t * Vector3(a.x, a.y, zz), t * Vector3(b.x, a.y, zz), t * Vector3(b.x, b.y, zz), t * Vector3(a.x, b.y, zz), t.basis.z, passo[1])


## Cruz de pedra de braços abertos nas pontas, numa peça só.
func _cruz_de_pedra(p: PedreiroMundo, t: Transform3D, h: float, cor: Color, grosso := 0.09) -> void:
	var b := h * 0.34
	var y := h * 0.67
	var a := 0.075
	var f := 0.125
	_chapa(p, "r_rocha", t, PackedVector2Array([Vector2(-f * 1.25, 0), Vector2(f * 1.25, 0), Vector2(a, y - a * 1.3), Vector2(a * 1.4, y - a)]), grosso, 0.02, cor)
	for g in 4:
		if g == 3:
			continue
		var comp := h - y if g == 1 else b
		var c := PackedVector2Array([Vector2(0, -a), Vector2(comp * 0.55, -a), Vector2(comp, -f), Vector2(comp * 1.03, 0), Vector2(comp, f), Vector2(comp * 0.55, a), Vector2(0, a)])
		_chapa(p, "r_rocha", t * Transform3D(Basis(Vector3.BACK, g * PI / 2.0), Vector3(0, y, 0.004 * g)), c, grosso * 0.97, 0.02, cor * 1.03, false)


func _cruz_de_pau(p: PedreiroMundo, t: Transform3D, h: float) -> void:
	var cor := p.variar(TABUA, 0.1)
	_tubo(p, "r_madeira", [t * Vector3(0, -0.1, 0), t * Vector3(0.01, h * 0.5, 0), t * Vector3(-0.015, h, 0)], [0.062, 0.055, 0.045], 5, cor)
	_tubo(p, "r_madeira", [t * Vector3(-0.36, h * 0.63, 0.05), t * Vector3(0, h * 0.68, 0.06), t * Vector3(0.38, h * 0.7, 0.05)], [0.04, 0.048, 0.036], 5, cor * 1.12, false)
	for i in 3:
		_tubo(p, "r_folhas", [t * Vector3(-0.07, h * 0.66 + 0.03 * i, 0.09), t * Vector3(0.0, h * 0.68 + 0.02 * i, 0.12), t * Vector3(0.07, h * 0.7 + 0.01 * i, 0.09)], [0.014, 0.016, 0.014], 3, COLMO, false)


## Lápide esquecida, meio enterrada: não passa do joelho.
func _novo_lapide_velha(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var h: float = q["alto"]
	var torta := t * Transform3D(Basis.from_euler(Vector3(p.sorte.randf_range(-0.55, 0.2), 0, p.sorte.randf_range(-0.35, 0.35))), Vector3(0, -0.1, 0))
	_chapa(p, "r_rocha", torta, _contorno(p, [0, 2, 3, 6][int(q["semente"]) % 4], 0.27, h + 0.12), 0.08, 0.03, p.variar(PEDRA_VELHA, 0.12))
	for i in 3:
		_calhau(p, _em(t, p.sorte.randf_range(-0.4, 0.4), 0, p.sorte.randf_range(-0.1, 0.35), p.sorte.randf() * TAU), Vector3(0.1, 0.07, 0.08) * p.sorte.randf_range(0.7, 1.5), PEDRA_VELHA, 5)


# --- cruzeiro ---

func _novo_marco(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var cor := PEDRA * 1.06
	var deitada := Basis(Vector3.RIGHT, -PI / 2.0)
	_chapa(p, "r_rocha", t * Transform3D(deitada, Vector3(0, 0.07, 0)), _disco(p, Vector2(0.98, 0.96), 16, 6.0), 0.13, 0.04, cor * 0.86)
	_chapa(p, "r_rocha", t * Transform3D(Basis(Vector3.UP, 0.05) * deitada, Vector3(0.02, 0.28, 0)), _disco(p, Vector2(0.66, 0.67), 14, 6.0), 0.1, 0.035, cor * 0.95, false)
	_chapa(p, "r_rocha", t * Transform3D(deitada, Vector3(0, 0.45, 0)), _disco(p, Vector2(0.38, 0.38), 12, 5.0), 0.1, 0.05, cor, false)
	var haste := t * Transform3D(Basis.from_euler(Vector3(0, 0, 0.025)), Vector3(0, 0.5, 0))
	_tubo(p, "r_rocha", [haste * Vector3.ZERO, haste * Vector3(0, 0.12, 0), haste * Vector3(0, 0.6, 0), haste * Vector3(0, 1.1, 0)], [0.2, 0.145, 0.13, 0.115], 8, cor * 1.05, false)
	_chapa(p, "r_rocha", haste * Transform3D(deitada, Vector3(0, 1.14, 0)), _disco(p, Vector2(0.21, 0.21), 8, 4.0), 0.07, 0.035, cor * 1.1, false)
	_cruz_de_pedra(p, haste * Transform3D(Basis.IDENTITY, Vector3(0, 1.17, 0)), float(q["alto"]) - 1.42, cor * 1.08, 0.075)
	_velas(p, t, [Vector3(0.52, 0.36, 0.5), Vector3(0.36, 0.36, 0.58), Vector3(0.6, 0.36, 0.28), Vector3(0.84, 0.18, 0.74), Vector3(-0.5, 0.36, 0.56), Vector3(0.72, 0.18, 0.86), Vector3(-0.8, 0.18, 0.8)])
	_caveira(p, _em(t, 0.2, 0.36, 0.55, 0.5), 0.85)
	for i in 5:
		var a := p.sorte.randf_range(-0.6, 2.2)
		_calhau(p, _em(t, cos(a) * 1.15, 0, sin(a) * 1.15, a), Vector3(0.13, 0.08, 0.1) * p.sorte.randf_range(0.6, 1.3), PEDRA_VELHA, 5)


# --- velas e ossos ---

## Tocos de vela em cima do que houver. A chama e o clarão são do `ArDoLugar`, que lê estes mesmos pontos em `velas_de`.
func _velas(p: PedreiroMundo, t: Transform3D, onde: Array) -> void:
	for i in onde.size():
		var o := t * (onde[i] as Vector3)
		var h := _alto_da_vela(i)
		p.tronco("r_rocha", o, o + Vector3(0, 0.02, 0), 0.075, 0.05, CERA * 0.7, 6, CERA * 0.75)
		p.tronco("r_rocha", o, o + Vector3(0, h, 0), 0.036, 0.031, CERA, 6, CERA * 1.35)


static func _alto_da_vela(i: int) -> float:
	return [0.2, 0.12, 0.16, 0.09, 0.15, 0.11, 0.13][i % 7]


## Onde há chama nesta peça, em metros do mundo.
static func velas_de(q: Dictionary) -> Array[Vector3]:
	var saida: Array[Vector3] = []
	var pontos: Array = {"marco": [Vector3(0.52, 0.36, 0.5), Vector3(0.36, 0.36, 0.58), Vector3(0.6, 0.36, 0.28), Vector3(0.84, 0.18, 0.74), Vector3(-0.5, 0.36, 0.56), Vector3(0.72, 0.18, 0.86), Vector3(-0.8, 0.18, 0.8)],
		"velas_de_cova": VELAS_DE_COVA}.get(q["oque"], [])
	var c: Vector2 = q["c"]
	var t := Transform3D(Basis(Vector3.UP, float(q["giro"])), Vector3(c.x, 0, c.y))
	for i in pontos.size():
		if i % 3 != 2:  # uma em cada três já se apagou
			saida.append(t * (pontos[i] as Vector3) + Vector3(0, _alto_da_vela(i), 0))
	return saida


const VELAS_DE_COVA: Array[Vector3] = [Vector3(0, 0.0, 0), Vector3(0.13, 0.0, 0.06), Vector3(-0.09, 0.0, 0.12), Vector3(0.05, 0.0, 0.18), Vector3(-0.17, 0.0, 0.0)]


func _novo_velas_de_cova(p: PedreiroMundo, _q: Dictionary, t: Transform3D) -> void:
	_velas(p, t, VELAS_DE_COVA)


func _caveira(p: PedreiroMundo, t: Transform3D, tam := 1.0) -> void:
	var o := t * Transform3D(Basis.from_scale(Vector3.ONE * tam), Vector3.ZERO)
	var cor := OSSO
	p.tudo = false
	for k in 3:
		const Y := [0.04, 0.1, 0.17, 0.215]
		const R := [0.075, 0.1, 0.085, 0.0]
		for i in 7:
			var a0 := TAU * i / 7.0
			var a1 := TAU * (i + 1) / 7.0
			var v: Array[Vector3] = []
			for par: Array in [[a0, k], [a1, k], [a1, k + 1], [a0, k + 1]]:
				v.append(Vector3(sin(par[0]) * R[par[1]], Y[par[1]], cos(par[0]) * R[par[1]] * 1.22 - 0.02))
			var n := (v[0] + v[1] + v[2] + v[3]) / 4.0 - Vector3(0, 0.1, -0.02)
			p.quadro("r_rocha", [o * v[0], o * v[1], o * v[2], o * v[3] if k < 2 else o * v[2]], [Vector2(i, k) * 0.1, Vector2(i + 1, k) * 0.1, Vector2(i + 1, k + 1) * 0.1, Vector2(i, k + 1) * 0.1], (o.basis * n).normalized(), [cor * (0.62 + 0.2 * k), cor * (0.62 + 0.2 * k), cor * (0.82 + 0.16 * k), cor * (0.82 + 0.16 * k)])
	p.caixa("r_rocha", o * Transform3D(Basis.IDENTITY, Vector3(0, 0.035, 0.075)), Vector3(0.09, 0.07, 0.07), cor * 0.72)
	for x: float in [-0.038, 0.038]:
		p.caixa("r_rocha", o * Transform3D(Basis(Vector3.BACK, x * 4.0), Vector3(x, 0.095, 0.098)), Vector3(0.044, 0.042, 0.02), Color(0.02, 0.018, 0.016))


func _osso(p: PedreiroMundo, t: Transform3D, comp: float) -> void:
	var a := t * Vector3(-comp / 2.0, 0.025, 0)
	var b := t * Vector3(comp / 2.0, 0.03, 0)
	_tubo(p, "r_rocha", [a, a.lerp(b, 0.12), a.lerp(b, 0.5), a.lerp(b, 0.88), b], [0.03, 0.017, 0.014, 0.017, 0.032], 5, OSSO, false)


## Ossos à flor da terra. `var` 1: costelas e um braço a sair da cova aberta.
func _novo_ossada(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	if int(q.get("var", 0)) == 1:
		for i in 4:
			for s: float in [-1.0, 1.0]:
				var pts := PackedVector3Array()
				var rs := PackedFloat32Array()
				var k := 1.0 - 0.13 * absf(i - 1.0)
				for j in 5:
					var a := PI * 0.62 * j / 4.0
					pts.append(t * Vector3(s * sin(a) * 0.19 * k, 0.02 + (1.0 - cos(a)) * 0.13 * k, -0.28 + 0.13 * i + 0.03 * j))
					rs.append(0.017 - 0.002 * j)
				_tubo(p, "r_rocha", pts, rs, 4, OSSO * 0.92, false)
		_caveira(p, _em(t, 0.05, 0.02, -0.55, 0.3), 0.95)
		_osso(p, _em(t, 0.38, 0.12, 0.3, 0.9), 0.34)
		return
	_caveira(p, _em(t, 0, 0, 0, p.sorte.randf_range(-0.6, 0.8)))
	for i in 4:
		_osso(p, _em(t, p.sorte.randf_range(-0.35, 0.35), 0, p.sorte.randf_range(-0.05, 0.4), p.sorte.randf() * PI), p.sorte.randf_range(0.22, 0.4))


# --- muro, pedra, cerca ---

## Muro de pedra seca: o miolo inclina para dentro, e por cima e nas quebras há pedras postas uma a uma. Numa ponta já caiu.
func _novo_muro_baixo(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var m: Vector2 = q["meia"]
	var h: float = q["alto"] + 0.12
	var cor := p.variar(PEDRA * 0.98, 0.07)
	const N := 7
	var cai := -1.0 if p.sorte.randf() < 0.5 else 1.0
	var perfil := PackedFloat32Array()
	for i in N + 1:
		var f := (float(i) / N * 2.0 - 1.0) * cai  # 1 = a ponta caída
		perfil.append(h * (1.0 - 0.72 * smoothstep(0.25, 1.0, f)) * p.sorte.randf_range(0.9, 1.08))
	var met: float = PedreiroMundo.METROS_MUNDO["r_alvenaria"]
	var o := Vector2(p.sorte.randf(), p.sorte.randf())
	var baixo := m.y + 0.1
	var cima := m.y - 0.02
	for i in N:
		var x0 := lerpf(-m.x, m.x, float(i) / N)
		var x1 := lerpf(-m.x, m.x, float(i + 1) / N)
		for s: float in [1.0, -1.0]:
			var ps: Array[Vector3] = [t * Vector3(x0, -0.05, baixo * s), t * Vector3(x1, -0.05, baixo * s), t * Vector3(x1, perfil[i + 1], cima * s), t * Vector3(x0, perfil[i], cima * s)]
			p.quadro("r_alvenaria", ps, [o + Vector2(x0 * s, 0) / met, o + Vector2(x1 * s, 0) / met, o + Vector2(x1 * s, -perfil[i + 1]) / met, o + Vector2(x0 * s, -perfil[i]) / met],
				(t.basis * Vector3(0, 0.12, s)).normalized(), [cor * 0.4, cor * 0.4, _pe(cor, perfil[i + 1], 0.5), _pe(cor, perfil[i], 0.5)])
		p.quadro("r_rocha", [t * Vector3(x0, perfil[i] - 0.03, cima), t * Vector3(x1, perfil[i + 1] - 0.03, cima), t * Vector3(x1, perfil[i + 1] - 0.03, -cima), t * Vector3(x0, perfil[i] - 0.03, -cima)],
			[Vector2(x0, 0), Vector2(x1, 0), Vector2(x1, 0.4), Vector2(x0, 0.4)], Vector3.UP, [cor * 0.35])
	for s: float in [-1.0, 1.0]:  # as cabeças
		var y := perfil[0] if s < 0.0 else perfil[N]
		p.quadro("r_alvenaria", [t * Vector3(m.x * s, -0.05, baixo), t * Vector3(m.x * s, -0.05, -baixo), t * Vector3(m.x * s, y, -cima), t * Vector3(m.x * s, y, cima)],
			[Vector2(0, 0), Vector2(baixo * 2.0, 0) / met, Vector2(baixo * 2.0, -y) / met, Vector2(0, -y) / met], t.basis.x * s, [cor * 0.4, cor * 0.4, cor * 0.8, cor * 0.8])
	var x := -m.x + 0.1
	while x < m.x - 0.05:  # capeado
		var larg := p.sorte.randf_range(0.17, 0.3)
		var i := clampi(floori((x + larg + m.x) / (2.0 * m.x) * N), 0, N - 1)
		var y := lerpf(perfil[i], perfil[i + 1], 0.5)
		if p.sorte.randf() < 0.9:
			var inclina := Basis.from_euler(Vector3(p.sorte.randf_range(-0.15, 0.15), p.sorte.randf_range(-0.25, 0.25), atan2(perfil[i + 1] - perfil[i], 2.0 * m.x / N) + p.sorte.randf_range(-0.12, 0.12)))
			_calhau(p, t * Transform3D(inclina, Vector3(x + larg * 0.8, y - 0.02, p.sorte.randf_range(-0.04, 0.04))), Vector3(larg, p.sorte.randf_range(0.1, 0.16), m.y + p.sorte.randf_range(0.02, 0.09)), p.variar(cor * 1.08, 0.13), 6, "r_rocha", false)
		x += larg * 1.75
	for i in 7:  # o que rolou
		var tam := p.sorte.randf_range(0.08, 0.2)
		var ao := cai * m.x * p.sorte.randf_range(0.45, 1.12)
		_calhau(p, _em(t, ao, 0, (1.0 if p.sorte.randf() < 0.65 else -1.0) * p.sorte.randf_range(m.y + 0.12, m.y + 0.6), p.sorte.randf() * TAU), Vector3(tam * 1.3, tam * 0.85, tam), p.variar(cor * 0.95, 0.14), 6)


func _novo_pedra(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var m: Vector2 = q["meia"]
	var cor := p.variar(PEDRA * 0.95, 0.1)
	_calhau(p, t * Transform3D(Basis.IDENTITY, Vector3(0, -0.03, 0)), Vector3(m.x * 1.12, float(q["alto"]), m.y * 1.12), cor, 9)
	for i in 2:
		var a := p.sorte.randf() * TAU
		var tam := p.sorte.randf_range(0.18, 0.34) * m.x
		_calhau(p, _em(t, cos(a) * m.x * 1.15, 0, sin(a) * m.y * 1.15, a), Vector3(tam * 1.3, tam * 0.8, tam), cor * 0.94, 5)


## Cerca de estacas que já ninguém levanta: varas partidas, tudo abaixo do peito.
func _novo_cerca_caida(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var m: float = (q["meia"] as Vector2).x
	var antes := Vector3.INF
	for i in 4:
		var x := lerpf(-m, m, i / 3.0)
		var tomba := Vector3(p.sorte.randf_range(-0.22, 0.22), 0, p.sorte.randf_range(-0.3, 0.3))
		var h := float(q["alto"]) * p.sorte.randf_range(0.62, 1.05)
		var topo := Vector3(x, h, 0) + tomba * h
		var cor := p.variar(TABUA, 0.14)
		_tubo(p, "r_madeira", [t * Vector3(x, -0.1, 0), t * Vector3(x, 0, 0).lerp(topo, 0.55), t * topo], [0.065, 0.058, 0.05], 5, cor)
		p.tronco("r_madeira", t * topo, t * (topo + Vector3(0.02, 0.1, 0.01)), 0.05, 0.008, TABUA * 1.5, 5)
		if antes != Vector3.INF:
			for k in 2:
				if p.sorte.randf() < 0.3:
					continue
				var solta := p.sorte.randf() < 0.45
				var a := antes * (0.45 + 0.38 * k) + Vector3(-m if false else 0.0, 0, 0.06)
				a.x = antes.x
				var b := topo * (0.42 + 0.4 * k) + Vector3(0, 0, 0.06)
				b.x = topo.x
				if solta:
					b = Vector3(x - 0.15, 0.03, p.sorte.randf_range(0.2, 0.55))
				_tubo(p, "r_madeira", [t * a, t * a.lerp(b, 0.5) + Vector3(0, -0.03, 0), t * b], [0.035, 0.04, 0.03], 4, p.variar(TABUA * 1.08, 0.12))
		antes = topo


# --- árvore ---

## Carvalho morto com presença: tronco torcido, raízes que agarram a terra e braços compridos. Faz-se só um por lugar.
func _novo_arvore_seca(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var s := float(q.get("tam", 1.0)) * float(q["alto"]) / 4.6
	var o := t.scaled_local(Vector3.ONE * s)
	var pts := PackedVector3Array()
	for k in 7:
		var f := k / 6.0
		pts.append(o * Vector3(0.26 * sin(f * 4.2) + 0.12 * f, -0.12 + 2.9 * f, 0.2 * sin(f * 3.1 + 1.0) - 0.17))
	_tubo(p, "r_casca", pts, PackedFloat32Array([0.56, 0.41, 0.34, 0.31, 0.29, 0.27, 0.2]), 10, TRONCO, true, 0.1)
	for i in 7:  # raízes
		var a := TAU * i / 7.0 + p.sorte.randf_range(-0.25, 0.25)
		var longe := p.sorte.randf_range(1.0, 1.9)
		var r := PackedVector3Array()
		for k in 5:
			var f := k / 4.0
			var aa := a + 0.5 * f * f * (1.0 if i % 2 else -1.0)
			r.append(o * Vector3(cos(aa) * (0.18 + longe * f), 0.52 * pow(1.0 - f, 2.4) + 0.05 * sin(f * 9.0) * (1.0 - f) - 0.05 * f, sin(aa) * (0.18 + longe * f)))
		_tubo(p, "r_casca", r, PackedFloat32Array([0.2, 0.14, 0.1, 0.07, 0.025]), 6, TRONCO * 0.95)
	var topo := o.affine_inverse() * pts[6]
	for i in 6:
		var a := TAU * i / 6.0 + p.sorte.randf_range(-0.3, 0.3) + 0.4
		var de := (o.affine_inverse() * pts[5]).lerp(topo, 0.2 + 0.8 * (i % 3) / 2.0) - Vector3(0, 0.55 if i == 2 else 0.0, 0)
		_ramo(p, o, de, Vector3(cos(a), p.sorte.randf_range(0.35, 1.1), sin(a)).normalized(), p.sorte.randf_range(1.3, 1.9), 0.15, 0)
	p.tronco("r_madeira", o * (topo - Vector3(0, 0.05, 0)), o * (topo + Vector3(0.05, 0.3, 0)), 0.18 * s, 0.03, TABUA, 5)


func _ramo(p: PedreiroMundo, o: Transform3D, de: Vector3, rumo: Vector3, comp: float, raio: float, nivel: int) -> void:
	var pts := PackedVector3Array()
	var rs := PackedFloat32Array()
	var n: int = [5, 4, 3][nivel]
	var x := de
	var v := rumo
	for k in n:
		pts.append(o * x)
		rs.append(lerpf(raio, raio * 0.38, float(k) / (n - 1)) * o.basis.x.length())
		v = (v + Vector3(p.sorte.randf_range(-0.42, 0.42), p.sorte.randf_range(-0.28, 0.32), p.sorte.randf_range(-0.42, 0.42))).normalized()
		x += v * comp / (n - 1)
	_tubo(p, "r_casca", pts, rs, [7, 4, 3][nivel], TRONCO * [1.0, 1.05, 1.15][nivel], false)
	if nivel == 2:
		return
	var volta := o.affine_inverse()
	for i in [4, 3][nivel]:
		var f: float = (i + 1.0) / [4.0, 3.0][nivel]
		var ponto := volta * pts[clampi(roundi(f * (n - 1)), 1, n - 1)]
		var sai := (v + Vector3(p.sorte.randf_range(-1, 1), p.sorte.randf_range(-0.25, 0.8), p.sorte.randf_range(-1, 1)) * 0.95).normalized()
		_ramo(p, o, ponto, sai, comp * p.sorte.randf_range(0.5, 0.75), raio * (0.45 if nivel == 0 else 0.4), nivel + 1)


# --- mato ---

## Recorte de `mato.png` em pé: 0 erva alta, 1 rala, 3 hera, 4 graveto, 5 funcho; 2 = folhas, deitado. A raiz é escura e as pontas claras.
static func mato(p: PedreiroMundo, o: Vector3, giro: float, larg: float, alto: float, qual: int, cor: Color, deitado := false) -> void:
	var u := Vector3(cos(giro), 0, sin(giro)) * larg / 2.0
	var v := Vector3(sin(giro), 0, -cos(giro)) * alto if deitado else Vector3(-u.z * 0.25, alto, u.x * 0.25)
	var de := Vector2(qual % 3 / 3.0, qual / 3 / 2.0) + Vector2(0.004, 0.006)
	var ate := de + Vector2(1 / 3.0 - 0.008, 0.5 - 0.012)
	var pe := Color(cor * (1.0 if deitado else 0.62), 0.0)
	var cima := Color(cor, 0.0 if deitado else 1.0)  # alfa = quanto o vento leva
	var pontos: Array[Vector3] = [o - u, o + u, o + u + v, o - u + v]
	var uvs: Array[Vector2] = [Vector2(de.x, ate.y), Vector2(ate.x, ate.y), ate * Vector2(1, 0) + Vector2(0, de.y), de]
	var cs: Array[Color] = [pe, pe, cima, cima]
	for i: int in [0, 2, 1, 0, 3, 2]:
		p.folha.pontos.append(pontos[i])
		p.folha.normais.append(Vector3.UP)
		p.folha.cores.append(cs[i])
		p.folha.uv.append(uvs[i])
		p.folha.uv2.append(Vector2(1, 0))


static func tufo(p: PedreiroMundo, c: Vector2, tam: float, qual: int, cor: Color, planos := 2) -> void:
	var g := p.sorte.randf() * PI
	for k in planos:
		mato(p, Vector3(c.x, -0.02, c.y), g + PI * k / planos + p.sorte.randf_range(-0.2, 0.2), tam * p.sorte.randf_range(1.0, 1.35), tam * p.sorte.randf_range(0.8, 1.15), qual, cor)
