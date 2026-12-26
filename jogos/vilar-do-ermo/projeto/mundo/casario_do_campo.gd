class_name CasarioDoCampo
extends Casario
## As peças de fora das cidades: ruína, penedo, travessia, árvore, moita e as construções dos locais.

const FOLHAS: Array[Color] = [Color(0.42, 0.27, 0.12), Color(0.36, 0.2, 0.105), Color(0.31, 0.27, 0.125), Color(0.45, 0.33, 0.15)]
const PENEDO := Color(0.44, 0.44, 0.43)
const CARVAO := Color(0.13, 0.12, 0.115)
const BRASA := Color(1.0, 0.42, 0.12)
const ESCURO := Color(0.05, 0.05, 0.06)

## Moldes de árvore e moita: feitos uma vez, copiados com giro e tamanho.
var _moldes: Dictionary = {}


# --- ruínas ---

func _parede_ruina(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var m: Vector2 = q["meia"]
	var h: float = q["alto"]
	var n := maxi(roundi(m.x * 2.0 / 0.95), 2)
	var pende := p.sorte.randf() < 0.5
	for i in n:
		var f := float(i) / (n - 1)
		var alto := h * clampf((lerpf(1.0, 0.45, f) if pende else lerpf(0.5, 1.0, f)) + p.sorte.randf_range(-0.16, 0.12), 0.18, 1.0)
		var x := (i + 0.5) * m.x * 2.0 / n - m.x
		p.paredes("cantaria", _em(t, x, 0, 0), Vector2(m.x / n + 0.01, m.y), alto, p.variar(GRANITO * 0.88, 0.06))
		p.caixa("muro", _em(t, x, alto, 0), Vector3(m.x * 2.0 / n, 0.16, m.y * 1.9), Color(0.33, 0.35, 0.27))
	if h > 4.0:  # fresta de igreja no pano alto
		var x := -m.x * 0.35 if pende else m.x * 0.35
		_placa(p, "cantaria", t, Vector2(x - 0.3, 1.6), Vector2(x + 0.3, 3.2), m.y + 0.02, ESCURO)


func _arco_ruina(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var h: float = q["alto"]
	for s: float in [-1.0, 1.0]:
		p.caixa("cantaria", _em(t, s * 1.9, h * 0.33, 0), Vector3(0.66, h * 0.66, 0.66), GRANITO)
	for i in 7:
		var a := PI * (i + 0.5) / 7.0
		p.caixa("cantaria", t * Transform3D(Basis(Vector3.BACK, a - PI / 2.0), Vector3(cos(a) * 1.75, h * 0.66 + sin(a) * 1.35, 0)), Vector3(0.86, 0.5, 0.6), p.variar(GRANITO * 1.03, 0.07))


func _coluna(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var h: float = q["alto"]
	p.caixa("cantaria", _em(t, 0, 0.14, 0), Vector3(0.8, 0.28, 0.8), GRANITO * 0.95)
	p.tronco("cantaria", t * Vector3(0, 0.28, 0), t * Vector3(p.sorte.randf_range(-0.04, 0.04), h, 0), 0.29, 0.26, GRANITO * 1.05, 8, GRANITO * 0.8)
	if h > 2.4:
		p.caixa("cantaria", _em(t, 0, h + 0.1, 0), Vector3(0.74, 0.24, 0.74), GRANITO * 1.1)


func _altar(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var m: Vector2 = q["meia"]
	p.paredes("cantaria", t, m * 0.86, 0.85, GRANITO)
	p.caixa("cantaria", _em(t, 0, 0.92, 0), Vector3(m.x * 2.0, 0.16, m.y * 2.0), GRANITO * 1.12)


## Cepo de carvalho com a bigorna em cima: corpo cintado, mesa comprida e bico.
func _bigorna(p: PedreiroMundo, _q: Dictionary, t: Transform3D) -> void:
	const FERRO := Color(0.27, 0.28, 0.3)
	p.tronco("madeira", t.origin, t * Vector3(0, 0.46, 0), 0.33, 0.3, MADEIRA * 1.25, 9, Color(0.46, 0.36, 0.25))
	p.caixa("madeira", _em(t, 0, 0.51, 0), Vector3(0.4, 0.1, 0.26), FERRO)
	p.caixa("madeira", _em(t, 0, 0.61, 0), Vector3(0.22, 0.12, 0.16), FERRO * 0.85)
	p.caixa("madeira", _em(t, 0.02, 0.73, 0), Vector3(0.5, 0.13, 0.2), FERRO * 1.35)
	p.tronco("madeira", t * Vector3(-0.22, 0.74, 0), t * Vector3(-0.5, 0.77, 0), 0.085, 0.015, FERRO * 1.2, 7)


func _lajeado(_p: PedreiroMundo, _q: Dictionary, _t: Transform3D) -> void:
	pass  # quem pinta é o `Chao`


func _campa(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var h: float = q["alto"]
	var torta := t * Transform3D(Basis(Vector3.RIGHT, p.sorte.randf_range(-0.16, 0.1)), Vector3.ZERO)
	if p.sorte.randf() < 0.4:
		_cruz(p, torta, h + 0.3)
	else:
		p.caixa("cantaria", _em(torta, 0, h / 2.0, 0), Vector3(0.6, h, 0.16), p.variar(GRANITO, 0.1))
		p.tronco("cantaria", torta * Vector3(0, h, -0.08), torta * Vector3(0, h, 0.08), 0.3, 0.3, GRANITO, 8, GRANITO * 1.04)
	p.caixa("terra", _em(t, 0, 0.05, 0.85), Vector3(0.8, 0.14, 1.5), Color(0.3, 0.27, 0.23))


## Cruz tosca de quem ninguém anotou: dois paus atados e umas pedras.
func _nome(p: PedreiroMundo, _q: Dictionary, t: Transform3D) -> void:
	p.tronco("madeira", t * Vector3(0, -0.1, 0), t * Vector3(0.05, 1.05, 0), 0.055, 0.045, MADEIRA * 1.35, 5)
	p.tronco("madeira", t * Vector3(-0.32, 0.72, 0.03), t * Vector3(0.36, 0.78, 0.03), 0.045, 0.04, MADEIRA * 1.35, 5)
	for i in 6:
		var a := i * TAU / 6.0
		p.caixa("terra", _em(t, cos(a) * 0.36, 0.08, 0.5 + sin(a) * 0.7, a), Vector3(0.26, 0.2, 0.22), p.variar(PENEDO, 0.12))


## Casinha de ossos: de onde os lacaios voltam.
func _ossario(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var m: Vector2 = q["meia"]
	var h: float = q["alto"]
	p.paredes("cantaria", t, m, h, GRANITO * 0.95)
	_telhado(p, t, m, h, "lousa", GRANITO * 0.95, "cantaria")
	_cruz(p, _em(t, 0, h + m.y * 0.8, 0), 0.7)
	_placa(p, "cantaria", t, Vector2(-0.85, 0), Vector2(0.85, 1.9), m.y + 0.03, ESCURO)
	for i in 15:  # caveiras empilhadas na boca
		var o := t * Vector3(-0.62 + 0.31 * (i % 5), 0.15 + 0.27 * floorf(i / 5.0), m.y + 0.1)
		p.tronco("cal", o - t.basis.z * 0.06, o + t.basis.z * 0.1, 0.13, 0.1, Color(0.62, 0.58, 0.48), 6, Color(0.66, 0.62, 0.52))


# --- pedra ---

## Penedo redondo de granito: três anéis tortos e uma tampa, com musgo por cima.
func _pedra(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var m: Vector2 = q["meia"]
	var h: float = q["alto"]
	var cor := p.variar(q.get("cor", PENEDO), 0.08)
	const LADOS := 8
	var aneis: Array = []
	for k in 3:
		var anel: Array[Vector3] = []
		for i in LADOS:
			var a := i * TAU / LADOS
			var f: float = [0.94, 1.04, 0.74][k] * p.sorte.randf_range(0.88, 1.1)
			anel.append(t * Vector3(cos(a) * m.x * f, ([-0.1, 0.42, 0.8][k] + p.sorte.randf_range(-0.05, 0.05)) * h, sin(a) * m.y * f))
		aneis.append(anel)
	var topo := t * Vector3(0, h, 0)
	var meio := t * Vector3(0, h * 0.4, 0)
	for k in 3:
		for i in LADOS:
			var j := (i + 1) % LADOS
			var cantos: Array[Vector3] = [aneis[k][i], aneis[k][j], topo, topo]
			if k < 2:
				cantos = [aneis[k][i], aneis[k][j], aneis[k + 1][j], aneis[k + 1][i]]
			var ns: Array[Vector3] = []
			for c in cantos:
				ns.append((c - meio).normalized())
			var baixo := cor * (0.66 + 0.17 * k)
			var cima := cor.lerp(Color(0.31, 0.33, 0.24), 0.5 if k == 2 else 0.1) * (0.83 + 0.12 * k)
			p.quadro("terra", cantos, [Vector2(i, k) * 0.3, Vector2(i + 1, k) * 0.3, Vector2(i + 1, k + 1) * 0.3, Vector2(i, k + 1) * 0.3],
				((cantos[0] + cantos[1] + cantos[2]) / 3.0 - meio).normalized(), [baixo, baixo, cima, cima], ns)


## Degrau de granito da serra: laje larga, quebrada, com outra por cima.
func _degrau(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var m: Vector2 = q["meia"]
	var h: float = q["alto"]
	var n := maxi(roundi(m.x * 2.0 / 1.7), 1)
	for i in n:
		var x := (i + 0.5) * m.x * 2.0 / n - m.x
		var alto := h * p.sorte.randf_range(0.72, 1.12)
		var cor := p.variar(Color(0.42, 0.43, 0.445), 0.1)
		var o := _em(t, x, 0, p.sorte.randf_range(-0.2, 0.2) * m.y, p.sorte.randf_range(-0.16, 0.16))
		p.paredes("terra", o, Vector2(m.x / n + 0.12, m.y), alto, cor, 0.6)
		p.caixa("terra", _em(o, 0, alto - 0.04, 0), Vector3(m.x * 2.0 / n + 0.2, 0.12, m.y * 2.0 - 0.05), cor * 1.12)
		if p.sorte.randf() < 0.5:
			p.caixa("terra", _em(o, p.sorte.randf_range(-0.3, 0.3), alto + 0.22, -m.y * 0.3, p.sorte.randf_range(-0.3, 0.3)), Vector3(m.x * 1.4 / n, 0.5, m.y * 1.1), cor * 0.96)


func _esteio(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var m: Vector2 = q["meia"]
	var h: float = q["alto"]
	var o := t * Transform3D(Basis(Vector3.RIGHT, float(q.get("inclina", 0.13))), Vector3(0, h / 2.0 - 0.1, 0))
	p.caixa("terra", o, Vector3(m.x * 2.0, h, m.y * 2.0), p.variar(Color(0.45, 0.45, 0.44), 0.07))
	p.caixa("terra", _em(o, 0, h / 2.0, 0), Vector3(m.x * 1.4, 0.2, m.y * 1.6), Color(0.42, 0.42, 0.4))


## Laje grossa de beira irregular: a tampa da anta, lá em cima, ou as três do chão.
func _chapeu(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var m: Vector2 = q["meia"]
	var y: float = q.get("base", q["alto"])
	var g: float = q.get("grosso", 0.45)
	const LADOS := 9
	var baixo: Array[Vector3] = []
	var cima: Array[Vector3] = []
	for i in LADOS:
		var a := i * TAU / LADOS
		var f := p.sorte.randf_range(0.88, 1.08)
		baixo.append(t * Vector3(cos(a) * m.x * f, y - 0.05, sin(a) * m.y * f))
		cima.append(t * Vector3(cos(a) * m.x * f * 0.86, y + g + 0.12 * g * sin(a), sin(a) * m.y * f * 0.86))
	var topo := t * Vector3(0, y + g * 1.2, 0)
	var cor := p.variar(Color(0.46, 0.46, 0.44), 0.05)
	for i in LADOS:
		var j := (i + 1) % LADOS
		var fora := ((baixo[i] + baixo[j]) / 2.0 - t * Vector3(0, y, 0)).normalized()
		p.quadro("terra", [baixo[i], baixo[j], cima[j], cima[i]], [Vector2(i, 0) * 0.4, Vector2(i + 1, 0) * 0.4, Vector2(i + 1, 1) * 0.4, Vector2(i, 1) * 0.4], (fora + Vector3.UP * 0.3).normalized(), [cor * 0.7, cor * 0.7, cor, cor])
		p.quadro("terra", [cima[i], cima[j], topo, topo], [Vector2(0, 0), Vector2(0.5, 0), Vector2(0.25, 0.4), Vector2(0.25, 0.4)], Vector3.UP, [cor, cor, Color(0.38, 0.4, 0.33)])


## Bloco já talhado, à espera do carro.
func _bloco(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var m: Vector2 = q["meia"]
	p.caixa("terra", _em(t, 0, float(q["alto"]) / 2.0, 0), Vector3(m.x * 2.0, q["alto"], m.y * 2.0), p.variar(Color(0.52, 0.51, 0.49), 0.06))


## Veio de ferro escuro no granito: o que a pedra que cai vai quebrar.
func _veio(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	_pedra(p, q, t)
	for i in 4:
		var a := i * 1.6 + 0.4
		p.caixa("terra", t * Transform3D(Basis(Vector3.UP, a) * Basis(Vector3.BACK, 0.35), Vector3(cos(a) * 0.45, float(q["alto"]) * 0.75, sin(a) * 0.4)), Vector3(0.2, float(q["alto"]) * 0.75, 0.24), [Color(0.32, 0.15, 0.09), Color(0.24, 0.2, 0.2)][i % 2])


## Cábrea de madeira com corda, para levantar pedra.
func _cabrea(p: PedreiroMundo, _q: Dictionary, t: Transform3D) -> void:
	var topo := t * Vector3(0, 4.4, 0.6)
	for o: Vector3 in [Vector3(-1.2, 0, -0.8), Vector3(1.2, 0, -0.8), Vector3(0, 0, 1.5)]:
		p.tronco("madeira", t * o, topo, 0.12, 0.08, MADEIRA * 1.2, 5)
	p.tronco("madeira", topo, t * Vector3(0, 1.3, 0.6), 0.025, 0.025, COLMO, 3)
	p.caixa("terra", _em(t, 0, 0.95, 0.6, 0.3), Vector3(0.9, 0.6, 0.7), Color(0.52, 0.51, 0.49))


# --- moinho ---

func _roda(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var r := (q["meia"] as Vector2).y * 0.95
	var o := Vector3(0, 0.95, 0)
	for i in 10:
		var a := i * TAU / 10.0
		var pa := o + Vector3(0, sin(a), cos(a)) * r
		var pb := o + Vector3(0, sin(a + TAU / 10.0), cos(a + TAU / 10.0)) * r
		for x: float in [-0.3, 0.3]:
			p.tronco("madeira", t * (pa + Vector3(x, 0, 0)), t * (pb + Vector3(x, 0, 0)), 0.07, 0.07, MADEIRA * 1.1, 4)
		p.caixa("madeira", t * Transform3D(Basis(Vector3.RIGHT, -a), pa), Vector3(0.6, 0.06, 0.42), MADEIRA * 1.25)
		if i % 2 == 0:
			p.tronco("madeira", t * o, t * pa, 0.05, 0.05, MADEIRA, 4)
	p.tronco("madeira", t * (o + Vector3(-0.7, 0, 0)), t * (o + Vector3(0.5, 0, 0)), 0.14, 0.14, MADEIRA * 0.8, 7, MADEIRA)


## Comporta: dois esteios e a tábua que segura a água.
func _comporta(p: PedreiroMundo, _q: Dictionary, t: Transform3D) -> void:
	for s: float in [-1.0, 1.0]:
		p.caixa("madeira", _em(t, s * 0.75, 0.6, 0), Vector3(0.16, 2.6, 0.16), MADEIRA * 1.1)
	p.caixa("madeira", _em(t, 0, 0.35, 0), Vector3(1.4, 1.3, 0.1), MADEIRA * 1.4)
	p.caixa("madeira", _em(t, 0, 1.85, 0), Vector3(1.9, 0.16, 0.2), MADEIRA)
	p.tronco("madeira", t * Vector3(0, 1.0, 0.08), t * Vector3(0, 1.8, 0.08), 0.05, 0.05, MADEIRA * 0.8, 5)


func _mo(p: PedreiroMundo, _q: Dictionary, t: Transform3D) -> void:
	var o := t * Transform3D(Basis(Vector3.RIGHT, p.sorte.randf_range(0.02, 0.14)), Vector3.ZERO)
	p.tronco("cantaria", o.origin, o * Vector3(0, 0.26, 0), 0.72, 0.72, GRANITO * 0.95, 12, GRANITO * 1.1)
	p.tronco("cantaria", o * Vector3(0, 0.25, 0), o * Vector3(0, 0.275, 0), 0.14, 0.14, GRANITO, 6, ESCURO)


## A mó que marca o compasso: deitada num pé de pedra. O risco que roda é de `SinaisDosLugares`.
func _mo_do_compasso(p: PedreiroMundo, _q: Dictionary, t: Transform3D) -> void:
	p.tronco("muro", t.origin, t * Vector3(0, 0.5, 0), 1.0, 0.95, GRANITO * 0.85, 12)
	p.tronco("cantaria", t * Vector3(0, 0.48, 0), t * Vector3(0, 0.74, 0), 1.1, 1.1, GRANITO, 14, GRANITO * 1.12)
	p.tronco("madeira", t * Vector3(0, 0.7, 0), t * Vector3(0, 1.15, 0), 0.12, 0.1, MADEIRA, 6, MADEIRA)


# --- carvoaria ---

## Meda de carvão: monte de terra e torrões, com brasa nas frinchas.
func _forno(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var r: float = (q["meia"] as Vector2).x
	var h: float = q["alto"]
	_pedra(p, {"meia": Vector2(r, r), "alto": h, "cor": Color(0.25, 0.225, 0.2)}, t)
	for i in 11:
		var a := i * TAU / 11.0 + 0.2
		var y := h * (0.2 + 0.18 * (i % 3))
		var fora := t.basis * Vector3(cos(a), 0, sin(a))
		if not _a_vista(fora):
			continue
		var o := t * Vector3(cos(a) * r * 1.03, y, sin(a) * r * 1.03)
		var lado := Vector3.UP.cross(fora) * 0.2
		p.face("luz", o - lado, o + lado * 0.6, o + lado * 0.8 + Vector3(0, 0.13, 0), o - lado * 0.7 + Vector3(0, 0.09, 0), fora, BRASA * p.sorte.randf_range(0.5, 0.9))
	p.tronco("madeira", t * Vector3(0, h * 0.9, 0), t * Vector3(0, h * 1.12, 0), 0.24, 0.17, CARVAO, 7, ESCURO)
	for i in 6:  # torrões na base
		var a := i * 1.05
		p.caixa("terra", _em(t, cos(a) * r * 1.08, 0.1, sin(a) * r * 1.08, a), Vector3(0.5, 0.26, 0.3), Color(0.27, 0.25, 0.19))


func _pilha_de_toros(p: PedreiroMundo, _q: Dictionary, t: Transform3D) -> void:
	for fila in 4:
		for i in 6 - fila:
			var z := (i - (5 - fila) / 2.0) * 0.3
			p.tronco("madeira", t * Vector3(-1.5 + p.sorte.randf_range(-0.12, 0.12), 0.15 + fila * 0.26, z), t * Vector3(1.5 + p.sorte.randf_range(-0.12, 0.12), 0.15 + fila * 0.26, z), 0.15, 0.14, p.variar(Color(0.32, 0.245, 0.18), 0.16), 6, Color(0.58, 0.45, 0.3))


## Choça de ramos, para quem vigia o forno de noite.
func _choca(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var r: float = (q["meia"] as Vector2).x
	p.tronco("palha", t.origin, t * Vector3(0, 2.3, 0), r * 1.05, 0.12, COLMO * 0.85, 10)
	_placa(p, "palha", t * Transform3D(Basis(Vector3.RIGHT, -0.42), Vector3.ZERO), Vector2(-0.42, 0), Vector2(0.42, 1.25), r * 1.0, ESCURO)
	for i in 5:
		var a := i * TAU / 5.0 + 0.3
		p.tronco("madeira", t * Vector3(cos(a) * r * 1.07, 0, sin(a) * r * 1.07), t * Vector3(-cos(a) * 0.15, 2.65, -sin(a) * 0.15), 0.045, 0.03, MADEIRA, 4)


# --- arraial ---

func _tenda(p: PedreiroMundo, _q: Dictionary, t: Transform3D) -> void:
	var lona := p.variar(Color(0.47, 0.41, 0.31), 0.1)
	for s: float in [-1.0, 1.0]:
		p.face("cal", t * Vector3(s * 1.35, 0, 1.6), t * Vector3(s * 1.35, 0, -1.6), t * Vector3(0, 1.9, -1.6), t * Vector3(0, 1.9, 1.6), (t.basis * Vector3(s * 0.82, 0.57, 0)).normalized(), lona * (1.0 if s > 0.0 else 0.92))
		p.tronco("madeira", t * Vector3(0, 0, s * 1.62), t * Vector3(0, 2.1, s * 1.62), 0.05, 0.04, MADEIRA, 5)
	for z: float in [1.58, -1.58]:
		p.quadro("cal", [t * Vector3(-1.3, 0, z), t * Vector3(1.3, 0, z), t * Vector3(0, 1.85, z), t * Vector3(0, 1.85, z)], [Vector2(0, 1), Vector2(1, 1), Vector2(0.5, 0), Vector2(0.5, 0)], t.basis.z * signf(z), [lona * 0.72])
	p.quadro("cal", [t * Vector3(-0.42, 0, 1.6), t * Vector3(0.42, 0, 1.6), t * Vector3(0, 1.5, 1.6), t * Vector3(0, 1.5, 1.6)], [Vector2(0, 1), Vector2(1, 1), Vector2(0.5, 0), Vector2(0.5, 0)], t.basis.z, [ESCURO])


func _fogueira(p: PedreiroMundo, _q: Dictionary, t: Transform3D) -> void:
	for i in 8:
		var a := i * TAU / 8.0
		p.caixa("terra", _em(t, cos(a) * 0.62, 0.1, sin(a) * 0.62, a), Vector3(0.3, 0.24, 0.3), p.variar(PENEDO * 0.8, 0.15))
	for i in 5:
		var a := i * TAU / 5.0
		p.tronco("madeira", t * Vector3(cos(a) * 0.5, 0.05, sin(a) * 0.5), t * Vector3(-cos(a) * 0.06, 0.55, -sin(a) * 0.06), 0.07, 0.05, CARVAO * 1.6, 5)
	for k in 4:  # labareda em planos cruzados
		var b := t.basis * Basis(Vector3.UP, k * PI / 4.0 + 0.2)
		var h := 0.95 - 0.16 * (k % 2)
		var o := t.origin
		p.quadro("luz", [o + b * Vector3(-0.26, 0.12, 0), o + b * Vector3(0.26, 0.12, 0), o + b * Vector3(0.05, h, 0), o + b * Vector3(0.05, h, 0)], [Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO], (b.z if _a_vista(b.z) else -b.z), [BRASA * 0.95, BRASA * 0.95, Color(1.0, 0.7, 0.25)])


func _palicada(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var m: Vector2 = q["meia"]
	var n := roundi(m.x * 2.0 / 0.32)
	for i in n:
		var h := float(q["alto"]) * p.sorte.randf_range(0.86, 1.08)
		var x := (i + 0.5) * m.x * 2.0 / n - m.x
		p.tronco("madeira", t * Vector3(x, -0.1, 0), t * Vector3(x + p.sorte.randf_range(-0.05, 0.05), h - 0.25, 0), 0.15, 0.14, p.variar(MADEIRA * 1.3, 0.16), 5)
		p.tronco("madeira", t * Vector3(x, h - 0.27, 0), t * Vector3(x, h, 0), 0.14, 0.01, Color(0.5, 0.4, 0.28), 5)
	p.caixa("madeira", _em(t, 0, float(q["alto"]) * 0.6, 0.17), Vector3(m.x * 2.0, 0.12, 0.08), MADEIRA)


func _bau(p: PedreiroMundo, _q: Dictionary, t: Transform3D) -> void:
	p.caixa("madeira", _em(t, 0, 0.26, 0), Vector3(0.95, 0.52, 0.58), MADEIRA * 1.35)
	p.tronco("madeira", t * Vector3(-0.475, 0.5, 0), t * Vector3(0.475, 0.5, 0), 0.29, 0.29, MADEIRA * 1.5, 8, MADEIRA * 1.2)
	for x: float in [-0.32, 0.32]:
		p.caixa("madeira", _em(t, x, 0.42, 0), Vector3(0.08, 0.76, 0.62), Color(0.2, 0.2, 0.21))
	p.caixa("madeira", _em(t, 0, 0.48, 0.3), Vector3(0.14, 0.18, 0.05), Color(0.55, 0.45, 0.22))


## Vigia de paus: quatro pernas, um estrado e um telheiro.
func _vigia(p: PedreiroMundo, _q: Dictionary, t: Transform3D) -> void:
	for s: Array in [[-1, -1], [1, -1], [-1, 1], [1, 1]]:
		p.tronco("madeira", t * Vector3(float(s[0]) * 1.0, 0, float(s[1]) * 1.0), t * Vector3(float(s[0]) * 0.75, 4.3, float(s[1]) * 0.75), 0.1, 0.08, MADEIRA * 1.15, 5)
	p.caixa("madeira", _em(t, 0, 2.6, 0), Vector3(2.0, 0.14, 2.0), MADEIRA * 1.35)
	for g in 4:
		var f := _em(t, 0, 0, 0, g * PI / 2.0)
		p.caixa("madeira", _em(f, 0, 3.3, 0.86), Vector3(1.75, 0.1, 0.08), MADEIRA)
		p.quadro("palha", [f * Vector3(-1.15, 4.2, 1.15), f * Vector3(1.15, 4.2, 1.15), f * Vector3(0, 5.1, 0), f * Vector3(0, 5.1, 0)], [Vector2(0, 1), Vector2(1.4, 1), Vector2(0.7, 0), Vector2(0.7, 0)], (f.basis * Vector3(0, 0.78, 0.62)).normalized(), [COLMO])
	for i in 7:
		p.caixa("madeira", _em(t, 0, 0.35 + i * 0.36, 1.16 - i * 0.03), Vector3(0.5, 0.06, 0.06), MADEIRA * 1.3)


# --- ermida ---

## Velas grossas num pé de pedra. A chama, que apaga, é de `SinaisDosLugares`.
func _vela(p: PedreiroMundo, _q: Dictionary, t: Transform3D) -> void:
	p.caixa("cantaria", _em(t, 0, 0.3, 0), Vector3(0.42, 0.6, 0.42), GRANITO * 0.95)
	for k in 3:
		var o := t * Vector3([0.0, -0.11, 0.1][k], 0.6, [0.05, -0.06, -0.09][k])
		var h: float = [0.34, 0.22, 0.27][k]
		p.tronco("cal", o, o + Vector3(0, h, 0), 0.055, 0.05, Color(0.72, 0.66, 0.5), 6, Color(0.8, 0.72, 0.52))


# --- travessias ---

## Ponte antiga da fatia 1, com as mesmas medidas: 10 m de vão, 5 de largura, parapeito baixo, pilares.
func _ponte(p: PedreiroMundo, _q: Dictionary, t: Transform3D) -> void:
	for i in 14:
		for j in 7:
			var z := 5.3 - i * 0.757
			var x := clampf(-2.6 + j * 0.744 + (0.18 if i % 2 else -0.05) + 0.37, -2.35, 2.35)
			var tom := p.variar(Color(0.5, 0.49, 0.47), 0.13) * (0.98 - 0.13 * absf(j - 3) / 3.0)
			p.face("terra", t * Vector3(x - 0.362, 0.012, z), t * Vector3(x + 0.362, 0.012, z), t * Vector3(x + 0.362, 0.012, z - 0.734), t * Vector3(x - 0.362, 0.012, z - 0.734), Vector3.UP, tom)
	p.caixa("terra", _em(t, 0, -0.21, 0), Vector3(5.7, 0.4, 10.9), GRANITO_ESCURO * 0.62)
	for lado: float in [-1.0, 1.0]:
		for i in 12:
			var z := 5.05 - i * 0.92
			var alto := 0.5 + p.sorte.randf_range(-0.03, 0.05)
			p.caixa("muro", _em(t, lado * 2.72, alto / 2.0, z, p.sorte.randf_range(-0.03, 0.03)), Vector3(0.36, alto, 0.9), p.variar(GRANITO, 0.1))
			p.caixa("muro", _em(t, lado * 2.72, alto + 0.045, z), Vector3(0.46, 0.09, 0.92), p.variar(GRANITO * 1.12, 0.06))
		p.caixa("muro", _em(t, lado * 2.95, 0.55, 5.25), Vector3(0.62, 1.5, 0.62), p.variar(GRANITO, 0.05))
		p.caixa("muro", _em(t, lado * 2.95, 1.36, 5.25), Vector3(0.78, 0.14, 0.78), GRANITO * 1.1)
	for z: float in [4.4, 0.0, -4.4]:
		p.caixa("muro", _em(t, 0, -1.0, z), Vector3(5.9, 1.7, 1.5), GRANITO_ESCURO)
		for lado: float in [-1.0, 1.0]:
			p.caixa("muro", _em(t, lado * 2.95, -1.0, z, PI / 4.0), Vector3(1.06, 1.3, 1.06), GRANITO_ESCURO * 1.1)


## Vau: cascalho à flor da água, com pedras grandes dos dois lados e estacas que marcam a passagem.
func _vau(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var m: Vector2 = q["meia"]
	for i in 22:
		var lado := 1.0 if i % 2 else -1.0
		_pedra(p, {"meia": Vector2(0.55, 0.45) * p.sorte.randf_range(0.7, 1.4), "alto": p.sorte.randf_range(0.5, 0.9)},
			_em(t, lado * (m.x + p.sorte.randf_range(0.4, 1.8)), -0.3, p.sorte.randf_range(-m.y, m.y), p.sorte.randf_range(0, 3)))
	for lado: float in [-1.0, 1.0]:
		for z: float in [-m.y - 0.4, m.y + 0.4]:
			p.tronco("madeira", t * Vector3(lado * (m.x + 0.2), -0.3, z), t * Vector3(lado * (m.x + 0.2), 1.25, z), 0.08, 0.06, MADEIRA * 1.1, 5)


## Passadiço: tábuas sobre pés de pedra, sem guarda, só estacas.
func _passadico(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var m: Vector2 = q["meia"]
	var n := 34
	for i in n:
		var z := lerpf(m.y + 1.2, -m.y - 1.2, (i + 0.5) / n)
		p.caixa("madeira", _em(t, p.sorte.randf_range(-0.06, 0.06), -0.045, z, PI / 2.0 + p.sorte.randf_range(-0.03, 0.03)), Vector3((m.y + 1.2) * 2.0 / n - 0.05, 0.1, m.x * 2.0 + 0.1), p.variar(MADEIRA * 1.55, 0.16))
	for z: float in [-m.y + 0.6, -1.4, 1.4, m.y - 0.6]:
		p.caixa("muro", _em(t, 0, -0.75, z), Vector3(m.x * 2.0 + 0.4, 1.3, 0.7), GRANITO_ESCURO)
		for lado: float in [-1.0, 1.0]:
			p.tronco("madeira", t * Vector3(lado * (m.x + 0.12), -0.6, z), t * Vector3(lado * (m.x + 0.12), 0.75, z), 0.08, 0.06, MADEIRA, 5)


# --- árvores e moitas ---

func _plantar(nome: String, variantes: int, q: Dictionary, p: PedreiroMundo, t: Transform3D, tam: float) -> void:
	var v := int(q["semente"]) % variantes
	var chave := "%s%d" % [nome, v]
	if not _moldes.has(chave):
		var m := PedreiroMundo.new(chave.hash())
		m.tudo = true  # vai girar: precisa de todas as faces
		call("_molde_" + nome, m, v)
		_moldes[chave] = [m.pedra, m.folha]
	var feito: Array = _moldes[chave]
	var tt := t.scaled_local(Vector3.ONE * tam)
	p.pedra.juntar(feito[0], tt, 0)  # tronco não tapa ninguém: só a copa fica rala
	p.folha.juntar(feito[1], tt, p.quem)


func _castanheiro(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	_plantar("castanheiro", 6, q, p, t, float(q.get("tam", 1.0)))


func _amieiro(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	_plantar("amieiro", 4, q, p, t, float(q.get("tam", 1.0)))


func _salgueiro(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	_plantar("salgueiro", 3, q, p, t, float(q.get("tam", 1.0)))


func _carvalho_torto(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	_plantar("carvalho_torto", 3, q, p, t, float(q.get("tam", 1.0)))


func _arvore_seca(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	_plantar("arvore_seca", 4, q, p, t, float(q.get("tam", 1.0)))


func _feto(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	_plantar("feto", 4, q, p, t, float(q["alto"]))


func _junco(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	_plantar("junco", 4, q, p, t, float(q["alto"]))


func _silva(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	_plantar("silva", 3, q, p, t, float(q["alto"]))


func _urze(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	_plantar("urze", 6, q, p, t, float(q["alto"]))


func _giesta(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	_plantar("giesta", 3, q, p, t, float(q["alto"]))


func _centeio(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	_plantar("centeio", 4, q, p, t, float(q["alto"]))


func _tronco_caido(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	_plantar("tronco_caido", 2, q, p, t, 1.0)


func _mata(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	_plantar("mata", 4, q, p, t, float(q.get("tam", 1.0)))


## Bola de recortes de folha.
func _copa(p: PedreiroMundo, c: Vector3, raio: Vector3, quantos: int, lado: float, cor: Color, dentro := 0.55) -> void:
	for i in quantos:
		var d := Vector3(p.sorte.randfn(), p.sorte.randfn(), p.sorte.randfn()).normalized()
		var o := c + d * raio * p.sorte.randf_range(dentro, 1.0)
		var u := d.cross(Vector3.UP).normalized().rotated(d, p.sorte.randf_range(0, TAU))
		u = (u + d * p.sorte.randf_range(-0.6, 0.6)).normalized()
		var tom := p.variar(cor, 0.2) * (0.6 + 0.47 * (d.y * 0.5 + 0.5))
		p.recorte(o, u * lado, d.cross(u).normalized() * lado, 0, tom, (d + Vector3(0, 0.35, 0)).normalized())


## Tufo em pé: planos cruzados saindo do chão.
func _tufo(p: PedreiroMundo, quantos: int, espalha: float, alto: float, larg: float, quadrante: int, cor: Color) -> void:
	for i in quantos:
		var o := Vector3(p.sorte.randf_range(-espalha, espalha), alto * 0.9, p.sorte.randf_range(-espalha, espalha))
		var u := Vector3.RIGHT.rotated(Vector3.UP, i * 1.9 + p.sorte.randf_range(-0.4, 0.4))
		p.recorte(o, u * larg, Vector3(0, alto, 0) + u.cross(Vector3.UP) * p.sorte.randf_range(-0.3, 0.3) * alto, quadrante, p.variar(cor, 0.18), (Vector3.UP + u.cross(Vector3.UP) * 0.4).normalized())


func _molde_castanheiro(p: PedreiroMundo, v: int) -> void:
	var topo := Vector3(p.sorte.randf_range(-0.3, 0.3), 2.3, p.sorte.randf_range(-0.3, 0.3))
	var casca := p.variar(Color(0.32, 0.27, 0.235), 0.1)
	p.tronco("madeira", Vector3(0, -0.1, 0), topo, 0.38, 0.24, casca, 7)
	for g in 4:
		var a := g * TAU / 4.0 + p.sorte.randf_range(-0.4, 0.4)
		var ponta := topo + Vector3(cos(a) * 1.15, 1.0 + p.sorte.randf_range(-0.2, 0.5), sin(a) * 1.15)
		p.tronco("madeira", topo - Vector3(0, 0.15, 0), ponta, 0.15, 0.06, casca, 4)
		_copa(p, ponta, Vector3(1.35, 0.95, 1.35), 24, 0.64, FOLHAS[v % 4])


func _molde_amieiro(p: PedreiroMundo, v: int) -> void:
	for k in 1 + v % 2:
		var pe := Vector3(k * 0.6, -0.1, k * 0.35)
		var topo := pe + Vector3(p.sorte.randf_range(-0.4, 0.4), 4.6, p.sorte.randf_range(-0.4, 0.4))
		p.tronco("madeira", pe, topo, 0.17, 0.07, Color(0.27, 0.255, 0.23), 6)
		_copa(p, topo - Vector3(0, 0.9, 0), Vector3(0.95, 2.0, 0.95), 42 if v % 2 == 0 else 28, 0.5, [Color(0.35, 0.34, 0.16), Color(0.3, 0.33, 0.18), Color(0.41, 0.36, 0.16), Color(0.28, 0.31, 0.19)][v])


## Salgueiro de margem: tronco grosso decotado e ramos que caem.
func _molde_salgueiro(p: PedreiroMundo, _v: int) -> void:
	var casca := Color(0.29, 0.27, 0.235)
	p.tronco("madeira", Vector3(0, -0.1, 0), Vector3(0.15, 1.9, 0), 0.36, 0.42, casca, 7)
	for i in 12:
		var a := i * TAU / 12.0 + p.sorte.randf_range(-0.2, 0.2)
		var fora := Vector3(cos(a), 0, sin(a))
		var alto := Vector3(0.15, 1.9, 0) + fora * p.sorte.randf_range(0.7, 1.2) + Vector3(0, p.sorte.randf_range(0.9, 1.7), 0)
		p.tronco("madeira", Vector3(0.15, 1.8, 0), alto, 0.07, 0.03, casca, 3)
		for k in 4:
			var o := alto + fora * 0.22 * k - Vector3(0, 0.42 * k - 0.2, 0)
			p.recorte(o, fora.cross(Vector3.UP) * 0.42, (Vector3.DOWN + fora * 0.35).normalized() * 0.52, 0, p.variar(Color(0.4, 0.41, 0.22), 0.16) * (1.0 - 0.09 * k), (fora + Vector3.UP * 0.6).normalized())


func _molde_carvalho_torto(p: PedreiroMundo, _v: int) -> void:
	var casca := Color(0.26, 0.235, 0.215)
	var meio := Vector3(0.7, 1.0, 0.1)
	var topo := Vector3(0.45, 1.9, -0.5)
	p.tronco("madeira", Vector3(0, -0.1, 0), meio, 0.32, 0.22, casca, 6)
	p.tronco("madeira", meio, topo, 0.22, 0.13, casca, 6)
	for g in 3:
		var ponta := topo + Vector3(0.6 + 0.5 * g, 0.25 + 0.2 * (g % 2), p.sorte.randf_range(-0.9, 0.9))
		p.tronco("madeira", topo, ponta, 0.1, 0.04, casca, 4)
		_copa(p, ponta, Vector3(0.8, 0.45, 0.8), 13, 0.42, Color(0.36, 0.27, 0.15))


func _molde_arvore_seca(p: PedreiroMundo, _v: int) -> void:
	var casca := Color(0.37, 0.35, 0.335)
	var topo := Vector3(p.sorte.randf_range(-0.5, 0.5), 2.4, p.sorte.randf_range(-0.4, 0.4))
	p.tronco("madeira", Vector3(0, -0.1, 0), topo, 0.3, 0.17, casca, 6)
	for g in 5:
		var a := g * TAU / 5.0 + p.sorte.randf_range(-0.4, 0.4)
		var de := topo - Vector3(0, p.sorte.randf_range(0.0, 0.8), 0)
		var meio := de + Vector3(cos(a) * 0.8, p.sorte.randf_range(0.4, 0.9), sin(a) * 0.8)
		p.tronco("madeira", de, meio, 0.11, 0.07, casca, 4)
		for k: float in [-0.5, 0.5]:
			p.tronco("madeira", meio, meio + Vector3(cos(a + k) * 0.8, p.sorte.randf_range(0.2, 0.9), sin(a + k) * 0.8), 0.06, 0.015, casca, 3)


func _molde_feto(p: PedreiroMundo, v: int) -> void:
	for i in 7:
		var u := Vector3.RIGHT.rotated(Vector3.UP, i * TAU / 7.0 + p.sorte.randf_range(-0.3, 0.3))
		p.recorte(u * 0.42 + Vector3(0, 0.34, 0), u.cross(Vector3.UP) * 0.3, (u + Vector3(0, 0.55, 0)).normalized() * 0.46, 0, p.variar([Color(0.44, 0.27, 0.12), Color(0.38, 0.29, 0.14), Color(0.31, 0.32, 0.16), Color(0.46, 0.31, 0.15)][v], 0.15), Vector3.UP)


func _molde_junco(p: PedreiroMundo, v: int) -> void:
	_tufo(p, 5, 0.4, 0.62, 0.42, 1, [Color(0.36, 0.38, 0.22), Color(0.42, 0.39, 0.23), Color(0.31, 0.36, 0.22), Color(0.45, 0.4, 0.26)][v])


func _molde_silva(p: PedreiroMundo, _v: int) -> void:
	_copa(p, Vector3(0, 0.42, 0), Vector3(0.75, 0.42, 0.75), 16, 0.36, Color(0.32, 0.33, 0.21), 0.05)


func _molde_urze(p: PedreiroMundo, v: int) -> void:
	_tufo(p, 5, 0.4, 0.36, 0.44, 3, [Color(0.4, 0.3, 0.35), Color(0.35, 0.28, 0.3), Color(0.44, 0.32, 0.37), Color(0.33, 0.31, 0.25), Color(0.47, 0.42, 0.26), Color(0.34, 0.33, 0.24)][v])


func _molde_giesta(p: PedreiroMundo, _v: int) -> void:
	_tufo(p, 6, 0.35, 0.75, 0.5, 1, Color(0.34, 0.36, 0.23))
	_tufo(p, 3, 0.3, 0.8, 0.5, 3, Color(0.42, 0.4, 0.24))


func _molde_centeio(p: PedreiroMundo, v: int) -> void:
	_tufo(p, 6, 0.55, 0.55, 0.5, 1, [Color(0.53, 0.43, 0.24), Color(0.49, 0.41, 0.24), Color(0.56, 0.46, 0.27), Color(0.46, 0.4, 0.24)][v])


func _molde_tronco_caido(p: PedreiroMundo, _v: int) -> void:
	p.tronco("madeira", Vector3(-1.7, 0.24, 0), Vector3(1.5, 0.2, 0.2), 0.3, 0.22, Color(0.24, 0.2, 0.17), 8, Color(0.42, 0.34, 0.24))
	p.tronco("madeira", Vector3(0.4, 0.3, 0.1), Vector3(0.9, 0.75, 0.7), 0.1, 0.05, Color(0.24, 0.2, 0.17), 5)
	p.caixa("terra", Transform3D(Basis(), Vector3(-0.4, 0.5, 0.02)), Vector3(1.3, 0.05, 0.3), Color(0.29, 0.33, 0.18))


func _molde_mata(p: PedreiroMundo, v: int) -> void:
	_copa(p, Vector3(0, 0.95, 0), Vector3(1.5, 0.95, 1.5), 26, 0.62, [Color(0.25, 0.26, 0.15), Color(0.32, 0.25, 0.13), Color(0.22, 0.25, 0.15), Color(0.29, 0.22, 0.12)][v])
