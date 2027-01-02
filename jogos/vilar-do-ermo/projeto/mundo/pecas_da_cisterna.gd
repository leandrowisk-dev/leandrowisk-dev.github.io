class_name PecasDaCisterna
extends RefCounted
## A pedra da Cisterna que não muda, assente nos blocos (`TracoDaGaleria` diz onde): as beiras dos tanques, a obra de cada comporta e os
## braseiros. A água, as tábuas e as rodas são da `AguaAVista`.

const CANTARIA := Color(0.43, 0.44, 0.46)
const LODO := Color(0.13, 0.145, 0.175)  # escuro e frio: o verde aqui é só o dele
const FERRO := Color(0.17, 0.165, 0.175)


static func fazer(a: CasarioNovo, p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	match String(q["que"]):
		"beira":
			_beira(a, p, t, float(q["comp"]))
		"comporta":
			_comporta(a, p, t)
		"braseiro":
			_braseiro(p, t)


## Uma fiada de pedras gastas, a meia altura da canela: cada uma com o seu jeito, e o lodo no pé.
static func _beira(a: CasarioNovo, p: PedreiroMundo, t: Transform3D, comp: float) -> void:
	var n := maxi(roundi(comp / 0.95), 1)
	var passo := comp / n
	for i in n:
		var x := -comp / 2.0 + passo * (i + 0.5)
		var alto := p.sorte.randf_range(0.11, 0.145)
		var cor := p.variar(CANTARIA, 0.12)
		p.caixa("r_cantaria", a._em(t, x, alto / 2.0, p.sorte.randf_range(-0.015, 0.015), p.sorte.randf_range(-0.03, 0.03)), Vector3(passo - 0.03, alto, 0.27 + p.sorte.randf_range(-0.02, 0.02)), cor)
		p.caixa("r_rocha", a._em(t, x, 0.02, 0.0), Vector3(passo, 0.05, 0.36), p.variar(LODO, 0.15))


## Um bloco de pedra, dois pilaretes e a trave de ferro: a roda gira no meio.
static func _comporta(a: CasarioNovo, p: PedreiroMundo, t: Transform3D) -> void:
	p.caixa("r_cantaria", a._em(t, 0, 0.11, 0), Vector3(1.42, 0.22, 0.72), p.variar(CANTARIA * 0.92, 0.06))
	p.caixa("r_cantaria", a._em(t, 0, 0.27, 0), Vector3(1.24, 0.1, 0.54), CANTARIA * 1.08)
	for x: float in [-0.56, 0.56]:
		p.caixa("r_cantaria", a._em(t, x, 0.74, -0.06), Vector3(0.22, 0.86, 0.26), p.variar(CANTARIA, 0.08))
		p.caixa("r_cantaria", a._em(t, x, 1.2, -0.06), Vector3(0.29, 0.08, 0.33), CANTARIA * 1.15)
	p.caixa("r_rocha", a._em(t, 0, 1.13, -0.06), Vector3(0.94, 0.07, 0.09), FERRO)
	p.caixa("r_madeira", a._em(t, 0, 0.72, -0.16), Vector3(0.9, 0.8, 0.05), Color(0.2, 0.165, 0.125))  # a tábua da comporta, atrás da roda


## Uma taça de ferro larga em cima da laje, baixa para a água a apanhar, com a brasa dentro.
static func _braseiro(p: PedreiroMundo, t: Transform3D) -> void:
	for i in 4:
		var d := Vector3(sin(TAU * (i + 0.5) / 4.0), 0, cos(TAU * (i + 0.5) / 4.0))
		p.tronco("r_rocha", t * (d * 0.47), t * (d * 0.36 + Vector3(0, 0.3, 0)), 0.05, 0.04, FERRO * 1.5, 5)
	p.tronco("r_rocha", t * Vector3(0, 0.02, 0), t * Vector3(0, 0.27, 0), 0.26, 0.45, FERRO * 1.6, 12, Color(0.05, 0.045, 0.045))
	p.tronco("r_rocha", t * Vector3(0, 0.25, 0), t * Vector3(0, 0.31, 0), 0.48, 0.48, FERRO * 2.4, 12, Color(0.035, 0.03, 0.03))
	for i in 7:
		var d := Vector3(sin(TAU * i / 7.0), 0, cos(TAU * i / 7.0)) * (0.28 if i % 2 == 0 else 0.14)
		p.caixa("r_rocha", t * Transform3D(Basis.from_euler(Vector3(i * 1.3, i * 0.9, 0.4)), d + Vector3(0, 0.33, 0)), Vector3(0.19, 0.11, 0.15), Color(0.07, 0.06, 0.06))
