class_name Planta
extends RefCounted
## O desenho de um lugar visto de cima: casas, ruas, praça, muros e os pontos que a luta usa.
## Só dados. Coordenadas do mundo em Vector2(x, z); `giro` como em Basis(UP, giro), porta para +z local.
##
## peça = {oque, c, meia, giro, alto, solido, q (quarteirão), semente, ...}. Quem desenha é o `Casario`.

var id := ""
var nome := ""
var tipo := ""
var semente := 0
var regra: Dictionary = {}
var centro := Vector2.ZERO
var tamanho := Vector2.ZERO
var pecas: Array[Dictionary] = []
var casas: Array[Dictionary] = []
## {pontos: PackedVector2Array, larg, piso ("terra" ou "calcada")}
var ruas: Array[Dictionary] = []
## {c, r, piso}
var praca: Dictionary = {}
## {id, c, giro, larg}
var entradas: Array[Dictionary] = []
## {id, c, giro, larg, vida}
var tranqueiras: Array[Dictionary] = []
## Passagens que nascem abertas e a defesa pode fechar: {id, c, giro, larg, vida}
var carros: Array[Dictionary] = []
## Os pontos da defesa própria deste lugar (quem marca é o `Preparo`).
var defesa: Dictionary = {}
## {id, nome, c (marco), sino (Vector2 ou INF), bau, grupos: [{id, posto, membros: [{c, capataz}], portas: [Vector2]}]}
var quarteiroes: Array[Dictionary] = []
## {c, guarda: [Vector2]}
var chefe: Dictionary = {}
## Quantos sorteios foram jogados fora até este servir.
var tentativas := 0
## Por que o último sorteio não serviu.
var falha := ""


func retangulo() -> Rect2:
	return Rect2(centro - tamanho / 2.0, tamanho)


## O quarteirão deste ponto: o do marco mais perto.
func quarteirao_em(p: Vector2) -> int:
	var melhor := 0
	for i in quarteiroes.size():
		if p.distance_squared_to(quarteiroes[i]["centro"]) < p.distance_squared_to(quarteiroes[melhor]["centro"]):
			melhor = i
	return melhor


func defensores() -> int:
	var n := 0
	for q in quarteiroes:
		for g: Dictionary in q["grupos"]:
			n += (g["membros"] as Array).size()
	return n


static func porta_de(casa: Dictionary) -> Vector2:
	return para_fora(casa, Vector2(float(casa["porta"]), (casa["meia"] as Vector2).y + 0.65))


## Ponto dado nos eixos da peça -> mundo.
static func para_fora(peca: Dictionary, p: Vector2) -> Vector2:
	var g: float = peca["giro"]
	return (peca["c"] as Vector2) + Vector2(p.x * cos(g) + p.y * sin(g), -p.x * sin(g) + p.y * cos(g))


## Espaço entre duas caixas giradas pelo melhor eixo de separação (negativo = uma dentro da outra).
static func vao(c1: Vector2, m1: Vector2, g1: float, c2: Vector2, m2: Vector2, g2: float) -> float:
	var d := c2 - c1
	var a := [Vector2(cos(g1), -sin(g1)), Vector2(sin(g1), cos(g1))]
	var b := [Vector2(cos(g2), -sin(g2)), Vector2(sin(g2), cos(g2))]
	var maior := -INF
	for e: Vector2 in [a[0], a[1], b[0], b[1]]:
		var r1 := m1.x * absf(e.dot(a[0])) + m1.y * absf(e.dot(a[1]))
		var r2 := m2.x * absf(e.dot(b[0])) + m2.y * absf(e.dot(b[1]))
		maior = maxf(maior, absf(d.dot(e)) - r1 - r2)
	return maior


## Distância de um ponto a uma linha quebrada.
static func ate_a_linha(p: Vector2, linha: PackedVector2Array) -> float:
	var menor := INF
	for i in linha.size() - 1:
		menor = minf(menor, p.distance_squared_to(Geometry2D.get_closest_point_to_segment(p, linha[i], linha[i + 1])))
	return sqrt(menor)


## Resumo que muda se qualquer coisa do lugar mudar (mesma semente = mesmo lugar).
func assinatura() -> int:
	var t := ""
	for p in pecas:
		t += "%s %.3f %.3f %.3f;" % [p["oque"], p["c"].x, p["c"].y, p["giro"]]
	for q in quarteiroes:
		for g: Dictionary in q["grupos"]:
			t += "%.3f %.3f;" % [g["posto"].x, g["posto"].y]
	return t.hash()
