class_name PecasDaAdega
extends RefCounted
## As peças que só uma adega tem (`TracoDaGaleria` diz onde): arcos de granito contra a parede, pipas deitadas de topo, candeias de
## azeite. Vão para a malha do bloco, com as imagens de relevo de sempre. Nas de parede, z sai da parede e x corre ao longo dela.

const GRANITO := Color(0.5, 0.455, 0.4)
const CARVALHO := Color(0.36, 0.25, 0.165)
const ARCO_ARRANCA := 1.55
const ARCO_SOBE := 0.85


static func fazer(a: CasarioNovo, p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	match String(q["que"]):
		"arco":
			_arco(a, p, t, float(q["vao"]), 0.34)
		"arco_de_passagem":
			var meia := float(q["larg"]) / 2.0 + 0.2
			_arco(a, p, t * Transform3D(Basis.IDENTITY, Vector3(-meia, 0.25, 0)), meia * 2.0, 0.5)
			_pilar(a, p, t * Transform3D(Basis.IDENTITY, Vector3(meia, 0.25, 0)), 0.5)
		"pipas_de_topo":
			_de_topo(a, p, t, int(q["quantas"]), float(q["raio"]))
		"candeia_na_parede":
			p.tronco("r_rocha", t * Vector3(0, 1.5, 0.3), t * Vector3(0, 1.5, 0.56), 0.02, 0.02, PecasDaGaleria.FERRO, 4)
			PecasDaGaleria._candeia(p, t * Transform3D(Basis.IDENTITY, Vector3(0, 1.56, 0.6)))


static func _pilar(a: CasarioNovo, p: PedreiroMundo, t: Transform3D, fundo: float) -> void:
	for i in 3:
		var alto := ARCO_ARRANCA / 3.0
		p.caixa("r_cantaria", a._em(t, 0, alto * (i + 0.5), fundo / 2.0 - 0.05, p.sorte.randf_range(-0.02, 0.02)), Vector3(0.5 - 0.03 * (i % 2), alto - 0.02, fundo), p.variar(GRANITO * lerpf(0.72, 1.0, i / 2.0), 0.08))
	p.caixa("r_cantaria", a._em(t, 0, ARCO_ARRANCA + 0.05, fundo / 2.0 - 0.03), Vector3(0.64, 0.13, fundo + 0.08), GRANITO * 1.08)


## Um pilar e, se houver `vao`, o arco abatido até ao seguinte.
static func _arco(a: CasarioNovo, p: PedreiroMundo, t: Transform3D, vao: float, fundo: float) -> void:
	_pilar(a, p, t, fundo)
	if vao <= 0.0:
		return
	var n := 9
	for i in n:
		var d := PI * (i + 0.5) / n
		var c := Vector3(vao / 2.0 - cos(d) * vao / 2.0, ARCO_ARRANCA + 0.16 + sin(d) * ARCO_SOBE, fundo / 2.0 - 0.04)
		var tg := Vector2(sin(d) * vao / 2.0, cos(d) * ARCO_SOBE)
		p.caixa("r_cantaria", t * Transform3D(Basis(Vector3.BACK, tg.angle()), c), Vector3(tg.length() * PI / n + 0.03, 0.34 if i != n / 2 else 0.46, fundo), p.variar(GRANITO * (1.0 if i != n / 2 else 1.15), 0.1))


## Pipas deitadas com a cabeça para a sala, lado a lado num estrado.
static func _de_topo(a: CasarioNovo, p: PedreiroMundo, t: Transform3D, quantas: int, raio: float) -> void:
	p.caixa("r_madeira", a._em(t, 0, 0.09, 0.3), Vector3(quantas * raio * 2.1, 0.18, 0.4), CARVALHO * 0.6)
	for i in quantas:
		var c := Vector3((i - (quantas - 1) / 2.0) * raio * 2.1, 0.16 + raio, 0.0)
		var cor := p.variar(CARVALHO, 0.12)
		p.tronco("r_madeira", t * c, t * (c + Vector3(0, 0, 0.5)), raio, raio * 0.94, cor, 14, cor * 0.72)
		p.tronco("r_rocha", t * (c + Vector3(0, 0, 0.36)), t * (c + Vector3(0, 0, 0.43)), raio * 1.0, raio * 0.985, PecasDaGaleria.FERRO * 1.2, 14)
		p.caixa("r_madeira", t * Transform3D(Basis.IDENTITY, c + Vector3(0, 0, 0.505)), Vector3(raio * 1.6, raio * 0.2, 0.04), cor * 0.95)
		p.tronco("r_madeira", t * (c + Vector3(0, -raio * 0.62, 0.48)), t * (c + Vector3(0, -raio * 0.62, 0.64)), 0.045, 0.035, CARVALHO * 1.5, 5)
