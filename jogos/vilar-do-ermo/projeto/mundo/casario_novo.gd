class_name CasarioNovo
extends CasarioDoCampo
## As peças do cenário novo: formas irregulares, relevo (`Relevo`) e o escuro do pé das coisas já na cor do vértice.
## Peça com função `_novo_<oque>` aqui: é esta que se faz. As outras são as de sempre, com as imagens novas.
## Dentro de um lugar do campo (`_perto`) sai a versão cheia; no resto do vale, onde há centenas, a leve.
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
	if not has_method(nova):
		super(p, q)
		return
	p.sorte.seed = int(q["semente"])
	p.quem = int(q.get("quem", 0))
	var c: Vector2 = q["c"]
	call(nova, p, q, Transform3D(Basis(Vector3.UP, float(q["giro"])), Vector3(c.x, 0, c.y)))
	p.quem = 0


## A peça está num lugar do campo ou no mosteiro?
func _perto(q: Dictionary) -> bool:
	if not q.has("c"):
		return true
	for l in regiao.locais.lista:
		if (q["c"] as Vector2).distance_to(l["c"]) < float(l["raio"]) + 3.0:
			return true
	return (q["c"] as Vector2).distance_to(regiao.inicio) < 19.0


## Pipas deitadas numa grade de madeira, lado a lado, com os fundos à vista. Baixa: não tapa ninguém.
func _novo_estante(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var m: Vector2 = q["meia"]
	var deitada := m.y > m.x  # o lado comprido é o z
	var comp := maxf(m.x, m.y) * 2.0
	var funda := minf(m.x, m.y) * 2.0
	var tt := t * Transform3D(Basis(Vector3.UP, PI / 2.0), Vector3.ZERO) if deitada else t
	for z: float in [-0.3, 0.3]:
		p.caixa("madeira", tt * Transform3D(Basis.IDENTITY, Vector3(0, 0.12, z * funda)), Vector3(comp, 0.14, 0.13), TABUA * 1.15)
	var n := maxi(roundi(comp / 0.92), 1)
	var passo_dela := comp / n
	for i in n:
		var raio := minf(passo_dela * 0.49, 0.45)
		var o := Vector3(-comp / 2.0 + (i + 0.5) * passo_dela, 0.17 + raio, p.sorte.randf_range(-0.04, 0.04))
		CoisasDaMasmorra.barrica(p, tt * Transform3D(Basis(Vector3.UP, PI / 2.0), o), funda * 0.96, raio, p.variar(Color(0.36, 0.27, 0.19), 0.14), 10)
		if i > 0:
			p.caixa("madeira", tt * Transform3D(Basis.IDENTITY, Vector3(o.x - passo_dela / 2.0, 0.27, funda * 0.36)), Vector3(0.12, 0.26, 0.1), TABUA)


func _novo_rocha_da_galeria(p: PedreiroMundo, q: Dictionary, _t: Transform3D) -> void:
	RochaDaGaleria.fazer(p, regiao as Galeria, q["bloco"])


func _novo_da_galeria(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	PecasDaGaleria.fazer(self, p, q, t)


func _novo_da_adega(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	PecasDaAdega.fazer(self, p, q, t)


func _novo_da_cisterna(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	PecasDaCisterna.fazer(self, p, q, t)


func _novo_zorra(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	PecasDaGaleria.zorra(self, p, q, t)


func _novo_fogueira(p: PedreiroMundo, _q: Dictionary, t: Transform3D) -> void:
	PecasDaGaleria.fogueira(self, p, t)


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
		"velas_de_cova": VELAS_DE_COVA, "vela": []}.get(q["oque"], [])
	var c: Vector2 = q["c"]
	var t := Transform3D(Basis(Vector3.UP, float(q["giro"])), Vector3(c.x, 0, c.y))
	for i in pontos.size():
		if i % 3 != 2:  # uma em cada três já se apagou
			saida.append(t * (pontos[i] as Vector3) + Vector3(0, _alto_da_vela(i), 0))
	return saida


## Onde esta peça alumia o chão, e até onde (w; 0 = não alumia).
static func clarao_de(q: Dictionary) -> Vector4:
	var c: Vector2 = q["c"]
	match String(q["oque"]):
		"fogueira":
			return Vector4(c.x, 0, c.y, 3.6)
		"forno":
			return Vector4(c.x + 0.6, 0, c.y + 0.6, float((q["meia"] as Vector2).x) + 1.6)
		"lanterna":
			return Vector4(c.x, 0, c.y, 1.7)
		"casa":
			if tem_lanterna(q):
				var o := lanterna_de(q) * Vector3.ZERO
				return Vector4(o.x, 0, o.z, 1.9)
	return Vector4.ZERO


## Em certas casas há uma lanterna no degrau da porta. Baixa, para não ficar no ar quando a casa baixa.
static func tem_lanterna(q: Dictionary) -> bool:
	return int(q["semente"]) % 5 < 2 and _a_vista(Basis(Vector3.UP, float(q["giro"])).z)


static func lanterna_de(q: Dictionary) -> Transform3D:
	var c: Vector2 = q["c"]
	return Transform3D(Basis(Vector3.UP, float(q["giro"])), Vector3(c.x, 0, c.y)) * Transform3D(Basis(Vector3.UP, 0.3), Vector3(float(q["porta"]) + 0.92, 0.0, float((q["meia"] as Vector2).y) + 0.34))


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

## Muro de pedra seca: numa ponta já caiu.
func _novo_muro_baixo(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var m: Vector2 = q["meia"]
	var tt := t
	if m.y > m.x:  # o comprido é sempre x
		m = Vector2(m.y, m.x)
		tt = t * Transform3D(Basis(Vector3.UP, PI / 2.0), Vector3.ZERO)
	var h: float = q["alto"] + 0.12
	var cheio := _perto(q)
	var n := clampi(roundi(m.x * 2.0 / (0.5 if cheio else 1.1)), 2, 7 if cheio else 9)
	var cai := (-1.0 if p.sorte.randf() < 0.5 else 1.0) * (1.0 if cheio or p.sorte.randf() < 0.4 else 0.0)
	var perfil := PackedFloat32Array()
	for i in n + 1:
		var f := (float(i) / n * 2.0 - 1.0) * cai  # 1 = a ponta caída
		perfil.append(h * (1.0 - 0.72 * smoothstep(0.25, 1.0, f)) * p.sorte.randf_range(0.9, 1.08))
	_muro_partido(p, tt, m, perfil, "r_alvenaria", p.variar(PEDRA * 0.98, 0.07), 1.0 if cheio else 0.55, 7 if cheio else 1)


## Pano de muro de topo irregular: o miolo inclina para dentro, e por cima há pedras postas uma a uma.
## `perfil` = altura em cada ponto, de uma ponta à outra; `capa` = quanto do topo leva pedra; `rolou` = quantas estão no chão.
func _muro_partido(p: PedreiroMundo, t: Transform3D, m: Vector2, perfil: PackedFloat32Array, mat: String, cor: Color, capa: float, rolou: int, abre := 0.1) -> void:
	var n := perfil.size() - 1
	var met: float = PedreiroMundo.METROS_MUNDO[mat]
	var o := Vector2(p.sorte.randf(), p.sorte.randf())
	var baixo := m.y + abre
	var cima := m.y - 0.02
	for i in n:
		var x0 := lerpf(-m.x, m.x, float(i) / n)
		var x1 := lerpf(-m.x, m.x, float(i + 1) / n)
		for s: float in [1.0, -1.0]:
			var ps: Array[Vector3] = [t * Vector3(x0, -0.05, baixo * s), t * Vector3(x1, -0.05, baixo * s), t * Vector3(x1, perfil[i + 1], cima * s), t * Vector3(x0, perfil[i], cima * s)]
			p.quadro(mat, ps, [o + Vector2(x0 * s, 0) / met, o + Vector2(x1 * s, 0) / met, o + Vector2(x1 * s, -perfil[i + 1]) / met, o + Vector2(x0 * s, -perfil[i]) / met],
				(t.basis * Vector3(0, 0.12, s)).normalized(), [cor * 0.42, cor * 0.42, _pe(cor, perfil[i + 1], 0.5), _pe(cor, perfil[i], 0.5)])
		p.quadro("r_rocha", [t * Vector3(x0, perfil[i] - 0.02, cima), t * Vector3(x1, perfil[i + 1] - 0.02, cima), t * Vector3(x1, perfil[i + 1] - 0.02, -cima), t * Vector3(x0, perfil[i] - 0.02, -cima)],
			[Vector2(x0, 0), Vector2(x1, 0), Vector2(x1, 0.4), Vector2(x0, 0.4)], Vector3.UP, [cor * (0.4 if capa > 0.9 else 0.8)])
	for s: float in [-1.0, 1.0]:  # as cabeças
		var y := perfil[0] if s < 0.0 else perfil[n]
		p.quadro(mat, [t * Vector3(m.x * s, -0.05, baixo), t * Vector3(m.x * s, -0.05, -baixo), t * Vector3(m.x * s, y, -cima), t * Vector3(m.x * s, y, cima)],
			[Vector2(0, 0), Vector2(baixo * 2.0, 0) / met, Vector2(baixo * 2.0, -y) / met, Vector2(0, -y) / met], t.basis.x * s, [cor * 0.42, cor * 0.42, cor * 0.8, cor * 0.8])
	var x := -m.x + 0.1
	while capa > 0.0 and x < m.x - 0.05:  # capeado
		var larg := p.sorte.randf_range(0.17, 0.3) * (1.0 if capa > 0.9 else 1.7) * maxf(m.y / 0.22, 1.0)
		var i := clampi(floori((x + larg + m.x) / (2.0 * m.x) * n), 0, n - 1)
		var y := lerpf(perfil[i], perfil[i + 1], 0.5)
		if p.sorte.randf() < capa * 0.9:
			var inclina := Basis.from_euler(Vector3(p.sorte.randf_range(-0.15, 0.15), p.sorte.randf_range(-0.25, 0.25), atan2(perfil[i + 1] - perfil[i], 2.0 * m.x / n) + p.sorte.randf_range(-0.12, 0.12)))
			_calhau(p, t * Transform3D(inclina, Vector3(x + larg * 0.8, y - 0.02, p.sorte.randf_range(-0.04, 0.04))), Vector3(larg, p.sorte.randf_range(0.1, 0.17), m.y + p.sorte.randf_range(0.02, 0.09)), p.variar(cor * 1.08, 0.13), 6 if capa > 0.9 else 4, "r_rocha", false)
		x += larg * 1.75
	for i in rolou:  # o que rolou
		var tam := p.sorte.randf_range(0.08, 0.2) * (1.0 if rolou > 1 else 1.4)
		var ao := (1.0 if perfil[n] < perfil[0] else -1.0) * m.x * p.sorte.randf_range(0.45, 1.12)
		_calhau(p, _em(t, ao, 0, (1.0 if p.sorte.randf() < 0.65 else -1.0) * p.sorte.randf_range(m.y + 0.12, m.y + 0.6), p.sorte.randf() * TAU), Vector3(tam * 1.3, tam * 0.85, tam), p.variar(cor * 0.95, 0.14), 6 if rolou > 1 else 4)


func _novo_pedra(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var m: Vector2 = q["meia"]
	var cor: Color = p.variar(q.get("cor", PEDRA * 0.86), 0.1)
	var perto := _perto(q)
	_calhau(p, t * Transform3D(Basis.IDENTITY, Vector3(0, -0.03, 0)), Vector3(m.x * 1.12, float(q["alto"]), m.y * 1.12), cor, 9 if perto or m.x > 1.1 else 6)
	for i in 2 if perto else (1 if m.x > 0.7 else 0):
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
	var cheia: bool = q["oque"] == "arvore_seca" and _perto(q)
	var pts := PackedVector3Array()
	for k in 7:
		var f := k / 6.0
		pts.append(o * Vector3(0.26 * sin(f * 4.2) + 0.12 * f, -0.12 + 2.9 * f, 0.2 * sin(f * 3.1 + 1.0) - 0.17))
	_tubo(p, "r_casca", pts, PackedFloat32Array([0.56, 0.41, 0.34, 0.31, 0.29, 0.27, 0.2]), 10 if cheia else 6, TRONCO, true, 0.1)
	for i in 7 if cheia else 4:  # raízes
		var a := TAU * i / 7.0 + p.sorte.randf_range(-0.25, 0.25)
		var longe := p.sorte.randf_range(1.0, 1.9)
		var r := PackedVector3Array()
		for k in 5:
			var f := k / 4.0
			var aa := a + 0.5 * f * f * (1.0 if i % 2 else -1.0)
			r.append(o * Vector3(cos(aa) * (0.18 + longe * f), 0.52 * pow(1.0 - f, 2.4) + 0.05 * sin(f * 9.0) * (1.0 - f) - 0.05 * f, sin(aa) * (0.18 + longe * f)))
		_tubo(p, "r_casca", r, PackedFloat32Array([0.2, 0.14, 0.1, 0.07, 0.025]), 6 if cheia else 3, TRONCO * 0.95)
	var topo := o.affine_inverse() * pts[6]
	for i in 6:
		var a := TAU * i / 6.0 + p.sorte.randf_range(-0.3, 0.3) + 0.4
		var de := (o.affine_inverse() * pts[5]).lerp(topo, 0.2 + 0.8 * (i % 3) / 2.0) - Vector3(0, 0.55 if i == 2 else 0.0, 0)
		_ramo(p, o, de, Vector3(cos(a), p.sorte.randf_range(0.35, 1.1), sin(a)).normalized(), p.sorte.randf_range(1.3, 1.9), 0.15, 0, 2 if cheia else 1)
	p.tronco("r_madeira", o * (topo - Vector3(0, 0.05, 0)), o * (topo + Vector3(0.05, 0.3, 0)), 0.18 * s, 0.03, TABUA, 5)


func _ramo(p: PedreiroMundo, o: Transform3D, de: Vector3, rumo: Vector3, comp: float, raio: float, nivel: int, ultimo := 2) -> void:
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
	if nivel == ultimo:
		return
	var volta := o.affine_inverse()
	for i in [4, 3][nivel]:
		var f: float = (i + 1.0) / [4.0, 3.0][nivel]
		var ponto := volta * pts[clampi(roundi(f * (n - 1)), 1, n - 1)]
		var sai := (v + Vector3(p.sorte.randf_range(-1, 1), p.sorte.randf_range(-0.25, 0.8), p.sorte.randf_range(-1, 1)) * 0.95).normalized()
		_ramo(p, o, ponto, sai, comp * p.sorte.randf_range(0.5, 0.75), raio * (0.45 if nivel == 0 else 0.4), nivel + 1, ultimo)


# --- casas ---

func _novo_casa(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	_casa(p, q, t)
	if tem_lanterna(q):
		p.quem = 0  # fica quando a casa baixa
		_lanterna(p, q, lanterna_de(q))
		p.quem = int(q.get("quem", 0))
	var meia: Vector2 = q["meia"]
	# pedras de canto, encostadas: quebram a aresta com o chão
	for s: Array in [[1, 1], [-1, 1], [1, -1]]:
		if p.sorte.randf() < 0.6:
			var tam := p.sorte.randf_range(0.16, 0.3)
			_calhau(p, _em(t, float(s[0]) * (meia.x + 0.1), 0, float(s[1]) * (meia.y + 0.1), p.sorte.randf() * TAU), Vector3(tam * 1.3, tam, tam), p.variar(PEDRA_VELHA, 0.12), 5)
	_da_terra(p, q, t)
	# hera a subir pelo lado da sombra
	if p.sorte.randf() < 0.45 and _a_vista(t.basis.x):
		var z := p.sorte.randf_range(-0.5, 0.2) * meia.y
		for k in 3:
			var o := t * Vector3(meia.x + 0.07, -0.05 + 0.5 * k, z + 0.42 * (k - 1))
			mato(p, o, atan2(-t.basis.z.z, -t.basis.z.x) + PI, 1.3, 1.5 - 0.2 * k, 3, p.variar(Color(0.62, 0.7, 0.55), 0.14))


## O que diz de que terra é a casa, encostado a ela: palha e lenha no Casal, roupa e redes no Vilar, pendões em Pedralva.
func _da_terra(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var meia: Vector2 = q["meia"]
	var lados := [_a_vista(t.basis.z), _a_vista(t.basis.x)]
	var livre := -signf(float(q["porta"]) + 0.01) * meia.x * 0.62  # do outro lado da porta
	match String(q.get("lugar", "")):
		"casal":
			if lados[0]:
				_novo_molho(p, q, _em(t, livre, 0, meia.y + 0.3, 0.2))
				if p.sorte.randf() < 0.6:
					_novo_molho(p, q, _em(t, livre * 0.55, 0, meia.y + 0.34, -0.5))
			if lados[1] and p.sorte.randf() < 0.7:
				for i in 5:
					var z := (i - 2) * 0.3 - meia.y * 0.2
					for y in 3 if i % 4 != 0 else 2:
						_tubo(p, "r_madeira", [_em(t, meia.x + 0.05, 0.13 + 0.24 * y, z) * Vector3.ZERO, _em(t, meia.x + 0.5, 0.13 + 0.24 * y, z + 0.05) * Vector3.ZERO], [0.13, 0.12], 5, p.variar(TABUA * 1.1, 0.15), false)
		"vila_de_ponte":
			if lados[1] and p.sorte.randf() < 0.65:
				_estendal(p, _em(t, meia.x + 0.55, 0, 0, PI / 2.0), meia.y * 0.85)
			if lados[0] and p.sorte.randf() < 0.55:
				_rede(p, _em(t, livre, 0, meia.y + 0.09), 0.85, 2.1)
		"vila_de_mercado":
			var alto: float = q["alto"]
			if lados[0] and alto > 3.6 and p.sorte.randf() < 0.6:
				_pendao(p, _em(t, float(q["porta"]) + 0.95 * signf(livre), alto - 0.25, meia.y + 0.44), 0.62, minf(alto - 2.0, 2.1))
			if lados[1] and p.sorte.randf() < 0.4:
				_novo_saco(p, q, _em(t, meia.x + 0.4, 0, meia.y * 0.3))
				_novo_saco(p, q, _em(t, meia.x + 0.45, 0, meia.y * 0.3 - 0.5, 1.0))


const TINTOS: Array[Color] = [Color(0.2, 0.24, 0.34), Color(0.34, 0.17, 0.15), Color(0.3, 0.27, 0.2)]


## Pano comprido de um varão, com barra e pontas gastas.
func _pendao(p: PedreiroMundo, t: Transform3D, larg: float, comp: float) -> void:
	var cor := p.variar(TINTOS[p.sorte.randi() % 3], 0.1)
	_tubo(p, "r_madeira", [t * Vector3(-larg * 0.65, 0, 0), t * Vector3(larg * 0.65, 0, 0)], [0.035, 0.035], 4, TABUA * 0.8, false)
	var antes := 0.0
	for i in 3:
		var y0 := -comp * i / 3.0
		var y1 := -comp * (i + 1) / 3.0
		var z := 0.05 * (1 if i % 2 == 0 else -1)
		var c := cor * (1.05 - 0.12 * i)
		p.quadro("pano", [t * Vector3(-larg / 2.0, y1, z), t * Vector3(larg / 2.0, y1, z), t * Vector3(larg / 2.0, y0, antes), t * Vector3(-larg / 2.0, y0, antes)],
			[Vector2(0, -y1), Vector2(larg, -y1), Vector2(larg, -y0), Vector2(0, -y0)], t.basis.z, [c])
		antes = z
	for k in 2:
		var x := (k - 0.5) * larg / 2.0
		p.quadro("pano", [t * Vector3(x, -comp - 0.3, antes), t * Vector3(x, -comp - 0.3, antes), t * Vector3(x + larg / 4.0, -comp, antes), t * Vector3(x - larg / 4.0, -comp, antes)],
			[Vector2(0.2, 0.3), Vector2(0.2, 0.3), Vector2(0.4, 0), Vector2(0, 0)], t.basis.z, [cor * 0.7])
	# faixa clara, que se lê de longe
	p.quadro("pano", [t * Vector3(-0.05, -comp * 0.8, 0.07), t * Vector3(0.05, -comp * 0.8, 0.07), t * Vector3(0.05, -comp * 0.12, 0.07), t * Vector3(-0.05, -comp * 0.12, 0.07)], [Vector2(0, 1), Vector2(0.1, 1), Vector2(0.1, 0), Vector2(0, 0)], t.basis.z, [Color(0.5, 0.45, 0.34)])


## Corda entre duas varas com roupa a secar.
func _estendal(p: PedreiroMundo, t: Transform3D, meio: float) -> void:
	for s: float in [-1.0, 1.0]:
		_tubo(p, "r_madeira", [t * Vector3(meio * s, 0, 0), t * Vector3(meio * s * 1.04, 1.95, 0.05)], [0.05, 0.035], 4, TABUA * 0.85)
	var x := -meio + 0.2
	while x < meio - 0.3:
		var l := p.sorte.randf_range(0.34, 0.62)
		var h := p.sorte.randf_range(0.5, 0.95)
		var cor := p.variar([Color(0.5, 0.48, 0.43), Color(0.42, 0.4, 0.36), Color(0.27, 0.32, 0.38), Color(0.4, 0.26, 0.2)][p.sorte.randi() % 4], 0.08)
		var y := 1.82 - 0.14 * (1.0 - pow(x / meio, 2.0))
		p.quadro("pano", [t * Vector3(x + 0.03, y - h, 0.1), t * Vector3(x + l, y - h + 0.05, 0.02), t * Vector3(x + l, y, 0), t * Vector3(x, y, 0)], [Vector2(0, h), Vector2(l, h), Vector2(l, 0), Vector2(0, 0)], (t.basis * Vector3(0, 0.1, 1)).normalized(), [cor * 0.8, cor * 0.8, cor, cor])
		x += l + p.sorte.randf_range(0.08, 0.3)


## Rede de pesca pendurada: malha larga de cordas, com pesos de cortiça.
func _rede(p: PedreiroMundo, t: Transform3D, meio: float, alto: float) -> void:
	var corda := Color(0.3, 0.26, 0.18)
	for i in 5:
		var x := (i - 2) * meio / 2.0
		p.caixa("terra", t * Transform3D(Basis(Vector3.BACK, 0.5), Vector3(x * 0.8, alto - 0.65, 0)), Vector3(0.025, 1.3, 0.02), corda)
		p.caixa("terra", t * Transform3D(Basis(Vector3.BACK, -0.5), Vector3(x * 0.8, alto - 0.65, 0.01)), Vector3(0.025, 1.3, 0.02), corda)
	p.caixa("madeira", _em(t, 0, alto, 0), Vector3(meio * 2.0 + 0.2, 0.07, 0.07), TABUA * 0.8)
	for i in 3:
		p.caixa("palha", _em(t, (i - 1) * meio * 0.6, alto - 1.3 - 0.06 * (i % 2), 0.04, 0.3 * i), Vector3(0.14, 0.12, 0.1), Color(0.5, 0.4, 0.27))


# --- miudezas ---

func _novo_toco(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var h: float = q["alto"]
	var r := p.sorte.randf_range(0.2, 0.3)
	_tubo(p, "casca", [t * Vector3(0, -0.05, 0), t * Vector3(0.02, h * 0.4, 0), t * Vector3(0.03, h, 0.02)], [r * 1.5, r * 1.02, r * 0.95], 7, TRONCO)
	_tubo(p, "r_madeira", [t * Vector3(0.03, h - 0.01, 0.02), t * Vector3(0.03, h + 0.025, 0.02)], [r * 0.95, 0.01], 7, Color(0.5, 0.38, 0.25), false)


func _novo_saco(p: PedreiroMundo, _q: Dictionary, t: Transform3D) -> void:
	var cor := p.variar(Color(0.47, 0.4, 0.29), 0.1)
	var pende := p.sorte.randf_range(-0.07, 0.07)
	_tubo(p, "pano", [t * Vector3(0, -0.02, 0), t * Vector3(0, 0.2, 0), t * Vector3(pende * 0.6, 0.42, 0), t * Vector3(pende, 0.52, 0), t * Vector3(pende * 1.3, 0.62, 0)], [0.21, 0.27, 0.2, 0.07, 0.11], 7, cor)


## Molho de colmo atado, em pé.
func _novo_molho(p: PedreiroMundo, _q: Dictionary, t: Transform3D) -> void:
	var cor := p.variar(Color(0.6, 0.48, 0.27), 0.1)
	var o := t * Transform3D(Basis.from_euler(Vector3(-0.14, 0, p.sorte.randf_range(-0.12, 0.12))), Vector3.ZERO)
	_tubo(p, "r_colmo", [o * Vector3(0, -0.02, 0), o * Vector3(0, 0.55, 0), o * Vector3(0, 0.95, 0), o * Vector3(0, 1.22, 0)], [0.27, 0.15, 0.25, 0.06], 7, cor)


func _novo_rede(p: PedreiroMundo, _q: Dictionary, t: Transform3D) -> void:
	for s: float in [-1.0, 1.0]:
		_tubo(p, "r_madeira", [_em(t, s, 0, 0) * Vector3.ZERO, _em(t, s * 0.96, 1.6, 0) * Vector3.ZERO], [0.055, 0.04], 4, TABUA * 0.85)
	_rede(p, t, 0.9, 1.5)


## Lascas de pedra ao pé do corte.
func _novo_lasca(p: PedreiroMundo, _q: Dictionary, t: Transform3D) -> void:
	for i in 5:
		var tam := p.sorte.randf_range(0.12, 0.34)
		var a := p.sorte.randf() * TAU
		_calhau(p, _em(t, cos(a) * i * 0.24, 0, sin(a) * i * 0.2, a), Vector3(tam * 1.4, tam * 0.7, tam), p.variar(PEDRA * 1.05, 0.14), 5)


func _novo_estandarte(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var h: float = q["alto"]
	_tubo(p, "r_madeira", [t * Vector3(0, -0.1, 0), t * Vector3(0.05, h, 0)], [0.055, 0.04], 5, TABUA * 0.85)
	_pendao(p, _em(t, 0.05, h - 0.12, 0.08), 0.62, 1.35)


## Cavalete com lanças encostadas.
func _novo_lancas(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var h: float = q["alto"]
	for s: float in [-0.6, 0.6]:
		_tubo(p, "r_madeira", [t * Vector3(s, 0, 0), t * Vector3(s, h * 0.56, 0)], [0.045, 0.04], 4, TABUA * 0.8)
	_tubo(p, "r_madeira", [t * Vector3(-0.72, h * 0.54, 0), t * Vector3(0.72, h * 0.54, 0)], [0.035, 0.035], 4, TABUA * 0.8, false)
	for i in 4:
		var x := (i - 1.5) * 0.3 + p.sorte.randf_range(-0.05, 0.05)
		var de := Vector3(x, 0, 0.4)
		var ate := Vector3(x + p.sorte.randf_range(-0.1, 0.1), h, -0.28)
		_tubo(p, "r_madeira", [t * de, t * ate], [0.022, 0.02], 4, TABUA * 1.1, false)
		_tubo(p, "r_rocha", [t * ate, t * (ate + (ate - de).normalized() * 0.1), t * (ate + (ate - de).normalized() * 0.3)], [0.02, 0.05, 0.004], 4, Color(0.4, 0.42, 0.45), false)


## Duas águas com a cumeeira cansada: afunda ao meio, a beira ondula, e o colmo faz barriga.
func _telhado(p: PedreiroMundo, t: Transform3D, meia: Vector2, alto: float, tipo: String, parede: Color, mat: String) -> void:
	const N := 4
	var colmo := tipo == "colmo"
	var sobe: float = {"colmo": 0.96, "telha": 0.56, "lousa": 0.8}[tipo] * meia.y
	var beira: float = {"colmo": 0.46, "telha": 0.4, "lousa": 0.26}[tipo]
	var textura: String = {"colmo": "palha", "telha": "telha", "lousa": "lousa"}[tipo]
	var cor := p.variar({"colmo": COLMO, "telha": TELHA * Color(0.92, 0.95, 1.0), "lousa": LOUSA}[tipo], 0.1)
	var grosso := 0.26 if colmo else 0.1
	var l := meia.x + (0.34 if colmo else 0.14)
	var cume := alto + sobe
	var met: float = PedreiroMundo.METROS_MUNDO[textura]
	var testa := "palha" if colmo else "madeira"
	var cansada := p.sorte.randf_range(0.05, 0.16) * minf(l / 3.0, 1.4)
	var topo := PackedVector3Array()
	var bordas: Array[PackedVector3Array] = [PackedVector3Array(), PackedVector3Array()]
	for i in N + 1:
		var f := float(i) / N
		var x := lerpf(-l, l, f)
		topo.append(Vector3(x, cume + grosso - cansada * sin(f * PI) + p.sorte.randf_range(-0.03, 0.03), p.sorte.randf_range(-0.04, 0.04)))
		for k in 2:
			var s := 1.0 if k == 0 else -1.0
			bordas[k].append(Vector3(x, alto - sobe / meia.y * beira + grosso + p.sorte.randf_range(-0.035, 0.035), (meia.y + beira + p.sorte.randf_range(-0.05, 0.05)) * s))
	var u0 := p.sorte.randf()
	for k in 2:
		var s := 1.0 if k == 0 else -1.0
		p.quadro(mat, [t * Vector3(s * meia.x, alto, meia.y), t * Vector3(s * meia.x, alto, -meia.y), t * Vector3(s * meia.x, cume, 0), t * Vector3(s * meia.x, cume, 0)],
			[Vector2(0, 1), Vector2(meia.y, 1), Vector2(meia.y / 2.0, 0), Vector2(meia.y / 2.0, 0)], (t.basis * Vector3(s, 0, 0)).normalized(), [parede])
		var na := (t.basis * Vector3(0, meia.y, sobe * s)).normalized()
		var h := Vector3(0, grosso + 0.02, 0)
		for i in N:
			var a := bordas[k][i]
			var b := bordas[k][i + 1]
			var c := topo[i + 1]
			var d := topo[i]
			var ua := u0 + a.x * s / met
			var ub := u0 + b.x * s / met
			var v := a.distance_to(d) / met
			if colmo:
				var mc := b.lerp(c, 0.55) + Vector3(0, 0.15, 0)
				var md := a.lerp(d, 0.55) + Vector3(0, 0.15, 0)
				p.quadro(textura, [t * a, t * b, t * mc, t * md], [Vector2(ua, v), Vector2(ub, v), Vector2(ub, v * 0.45), Vector2(ua, v * 0.45)], na, [cor * 0.8, cor * 0.8, cor, cor])
				p.quadro(textura, [t * md, t * mc, t * c, t * d], [Vector2(ua, v * 0.45), Vector2(ub, v * 0.45), Vector2(ub, 0), Vector2(ua, 0)], (na + Vector3.UP * 0.3).normalized(), [cor, cor, cor * 1.12, cor * 1.12])
			else:
				p.quadro(textura, [t * a, t * b, t * c, t * d], [Vector2(ua, v), Vector2(ub, v), Vector2(ub, 0), Vector2(ua, 0)], na, [cor * 0.86, cor * 0.86, cor * 1.06, cor * 1.06])
			p.quadro(testa, [t * (a - h), t * (b - h), t * b, t * a], [Vector2(ua, 0.2), Vector2(ub, 0.2), Vector2(ub, 0), Vector2(ua, 0)], (t.basis * Vector3(0, 0, s)).normalized(), [cor * 0.55 if colmo else MADEIRA * 0.8])
		for ponta: int in [0, N]:  # a grossura do telhado vista de lado
			var q1 := bordas[k][ponta]
			var q2 := topo[ponta]
			p.face(testa, t * (q1 - h), t * (q2 - h), t * q2, t * q1, (t.basis * Vector3(-1.0 if ponta == 0 else 1.0, 0, 0)).normalized(), cor * 0.62 if colmo else MADEIRA * 0.85)
	var eixo := PackedVector3Array()
	for v in topo:
		eixo.append(t * (v + Vector3(0, 0.02, 0)))
	var r := 0.2 if colmo else 0.13
	_tubo(p, "r_colmo" if colmo else "r_" + tipo, eixo, PackedFloat32Array([r, r * 0.9, r, r * 0.92, r]), 5, cor * (0.66 if colmo else 0.7), false)


# --- ruínas e pedra grande ---

func _novo_parede_ruina(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var m: Vector2 = q["meia"]
	var h: float = q["alto"]
	var n := maxi(roundi(m.x * 2.0 / 0.95), 3)
	var pende := p.sorte.randf() < 0.5
	var perfil := PackedFloat32Array()
	for i in n + 1:
		var f := float(i) / n
		perfil.append(h * clampf((lerpf(1.0, 0.4, f) if pende else lerpf(0.45, 1.0, f)) + p.sorte.randf_range(-0.16, 0.12), 0.16, 1.0))
	_muro_partido(p, t, m, perfil, "r_cantaria", p.variar(PEDRA * 1.05, 0.06), 0.62, 5, 0.06)
	if h > 4.0:  # fresta de igreja no pano alto
		var x := -m.x * 0.35 if pende else m.x * 0.35
		_placa(p, "cantaria", t, Vector2(x - 0.42, 1.45), Vector2(x + 0.42, 3.3), m.y + 0.05, GRANITO * 1.1)
		_placa(p, "luz", t, Vector2(x - 0.24, 1.6), Vector2(x + 0.24, 3.15), m.y + 0.07, Color(0.015, 0.017, 0.022))


func _novo_esteio(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var m: Vector2 = q["meia"]
	var h: float = q["alto"]
	var o := t * Transform3D(Basis.from_euler(Vector3(float(q.get("inclina", 0.13)), 0, p.sorte.randf_range(-0.05, 0.05))), Vector3(0, -0.15, 0))
	var c := PackedVector2Array([Vector2(-m.x, 0), Vector2(m.x * 1.02, 0), Vector2(m.x * 1.06, h * 0.45), Vector2(m.x * 0.82, h * 0.88), Vector2(m.x * 0.3, h * 1.02), Vector2(-m.x * 0.45, h * 0.97), Vector2(-m.x * 0.94, h * 0.74), Vector2(-m.x * 1.05, h * 0.3)])
	for i in range(2, 8):
		c[i] += Vector2(p.sorte.randf_range(-0.05, 0.05), p.sorte.randf_range(-0.06, 0.06))
	_chapa(p, "r_rocha", o, c, m.y, 0.08, p.variar(PEDRA * 0.92, 0.07))


func _novo_chapeu(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var m: Vector2 = q["meia"]
	var g: float = q.get("grosso", 0.45)
	var y: float = q.get("base", q["alto"])
	var tomba := Vector3.ZERO if y < 0.1 else Vector3(0.05, 0, -0.04)
	_chapa(p, "r_rocha", t * Transform3D(Basis.from_euler(tomba) * Basis(Vector3.RIGHT, -PI / 2.0), Vector3(0, y + g / 2.0, 0)), _disco(p, m, 11, 2.3), g / 2.0 + 0.02, minf(0.16, g * 0.4), p.variar(PEDRA * 0.92, 0.05), y < 0.1)


## Degrau de granito da serra: lajes largas, quebradas, umas por cima das outras.
func _novo_degrau(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var m: Vector2 = q["meia"]
	var h: float = q["alto"]
	var n := maxi(roundi(m.x * 2.0 / 1.9), 1)
	var deitada := Basis(Vector3.RIGHT, -PI / 2.0)
	for i in n:
		var x := (i + 0.5) * m.x * 2.0 / n - m.x
		var alto := h * p.sorte.randf_range(0.76, 1.1)
		var cor := p.variar(PEDRA * 0.86, 0.1)
		var o := _em(t, x, 0, p.sorte.randf_range(-0.2, 0.2) * m.y, p.sorte.randf_range(-0.16, 0.16))
		var meia := Vector2(m.x / n + 0.14, m.y)
		_chapa(p, "r_rocha", o * Transform3D(deitada, Vector3(0, alto * 0.3 - 0.05, 0)), _lasca_larga(p, meia * 1.08), alto * 0.3 + 0.05, 0.1, cor * 0.92)
		_chapa(p, "r_rocha", o * Transform3D(Basis(Vector3.UP, p.sorte.randf_range(-0.2, 0.2)) * deitada, Vector3(p.sorte.randf_range(-0.12, 0.12), alto * 0.8, -0.08)), _lasca_larga(p, meia * 0.98), alto * 0.22, 0.09, cor, false)


## Contorno de pedra partida: recortes desiguais, cantos vivos.
func _lasca_larga(p: PedreiroMundo, meia: Vector2) -> PackedVector2Array:
	var c := _disco(p, meia, 9, 3.2)
	for i in c.size():
		c[i] = c[i].rotated(p.sorte.randf_range(-0.11, 0.11)) * p.sorte.randf_range(0.82, 1.06)
	return c


func _novo_bloco(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var m: Vector2 = q["meia"]
	var h: float = q["alto"]
	_chapa(p, "r_rocha", t * Transform3D(Basis(Vector3.RIGHT, -PI / 2.0), Vector3(0, h / 2.0, 0)), _disco(p, m * 1.02, 8, 9.0), h / 2.0, 0.05, p.variar(PEDRA * 1.05, 0.06))


# --- pano ---

func _novo_tenda(p: PedreiroMundo, _q: Dictionary, t: Transform3D) -> void:
	var lona := p.variar(Color(0.47, 0.41, 0.31), 0.1)
	var topo := PackedVector3Array([Vector3(0, 1.98, 1.6), Vector3(0, 1.84, 0.5), Vector3(0, 1.82, -0.6), Vector3(0, 1.96, -1.6)])
	for s: float in [-1.0, 1.0]:
		for i in 3:
			var a := topo[i]
			var b := topo[i + 1]
			var pa := Vector3(s * (1.42 - 0.1 * (i % 2)), 0, a.z)
			var pb := Vector3(s * (1.42 - 0.1 * ((i + 1) % 2)), 0, b.z)
			p.quadro("pano", [t * pa, t * pb, t * b, t * a], [Vector2(a.z, 1.7), Vector2(b.z, 1.7), Vector2(b.z, 0), Vector2(a.z, 0)], (t.basis * Vector3(s * 0.82, 0.57, 0)).normalized(), [lona * 0.62, lona * 0.62, lona * 1.08, lona * 1.08])
		_tubo(p, "r_madeira", [t * Vector3(0, 0, s * 1.62), t * Vector3(0.02, 2.2, s * 1.66)], [0.05, 0.035], 5, TABUA)
	for z: float in [1.58, -1.58]:
		p.quadro("pano", [t * Vector3(-1.36, 0, z), t * Vector3(1.36, 0, z), t * Vector3(0, 1.92, z), t * Vector3(0, 1.92, z)], [Vector2(0, 1.5), Vector2(2, 1.5), Vector2(1, 0), Vector2(1, 0)], t.basis.z * signf(z), [lona * 0.5, lona * 0.5, lona * 0.8])
	p.quadro("luz", [t * Vector3(-0.42, 0, 1.6), t * Vector3(0.42, 0, 1.6), t * Vector3(0.05, 1.5, 1.6), t * Vector3(0.05, 1.5, 1.6)], [Vector2(0, 1), Vector2(1, 1), Vector2(0.5, 0), Vector2(0.5, 0)], t.basis.z, [Color(0.02, 0.016, 0.014)])
	p.quadro("pano", [t * Vector3(0.42, 0, 1.62), t * Vector3(0.8, 0.02, 1.95), t * Vector3(0.1, 1.45, 1.66), t * Vector3(0.05, 1.5, 1.62)], [Vector2(0, 1), Vector2(0.5, 1), Vector2(0.2, 0), Vector2(0, 0)], (t.basis * Vector3(-0.5, 0.2, 0.8)).normalized(), [lona * 0.8])


static var SEIS_CIMA := PackedVector3Array([Vector3.UP, Vector3.UP, Vector3.UP, Vector3.UP, Vector3.UP, Vector3.UP])
static var SEIS_NOVOS := PackedVector2Array([Vector2.RIGHT, Vector2.RIGHT, Vector2.RIGHT, Vector2.RIGHT, Vector2.RIGHT, Vector2.RIGHT])



# --- mato ---

## Recorte de `mato.png` em pé: 0 erva alta, 1 rala, 3 hera, 4 graveto, 5 funcho; 2 = folhas, deitado. A raiz é escura e as pontas claras.
static func mato(p: PedreiroMundo, o: Vector3, giro: float, larg: float, alto: float, qual: int, cor: Color, deitado := false) -> void:
	var u := Vector3(cos(giro), 0, sin(giro)) * larg / 2.0
	var v := Vector3(sin(giro), 0, -cos(giro)) * alto if deitado else Vector3(-u.z * 0.25, alto, u.x * 0.25)
	var de := Vector2(qual % 3 / 3.0, qual / 3 / 2.0) + Vector2(0.004, 0.006)
	var ate := de + Vector2(1 / 3.0 - 0.008, 0.5 - 0.012)
	var pe := Color(cor * (1.0 if deitado else 0.62), 0.0)
	var cima := Color(cor, 0.0 if deitado else 1.0)  # alfa = quanto o vento leva
	# seis pontos de uma vez: há centenas de recortes por bloco, e ponto a ponto pesava ao andar
	var f := p.folha
	f.pontos.append_array(PackedVector3Array([o - u, o + u + v, o + u, o - u, o - u + v, o + u + v]))
	f.normais.append_array(SEIS_CIMA)
	f.cores.append_array(PackedColorArray([pe, cima, pe, pe, cima, cima]))
	f.uv.append_array(PackedVector2Array([Vector2(de.x, ate.y), Vector2(ate.x, de.y), ate, Vector2(de.x, ate.y), de, Vector2(ate.x, de.y)]))
	f.uv2.append_array(SEIS_NOVOS)


static func tufo(p: PedreiroMundo, c: Vector2, tam: float, qual: int, cor: Color, planos := 2) -> void:
	var g := p.sorte.randf() * PI
	for k in planos:
		mato(p, Vector3(c.x, -0.02, c.y), g + PI * k / planos + p.sorte.randf_range(-0.2, 0.2), tam * p.sorte.randf_range(1.0, 1.35), tam * p.sorte.randf_range(0.8, 1.15), qual, cor)
