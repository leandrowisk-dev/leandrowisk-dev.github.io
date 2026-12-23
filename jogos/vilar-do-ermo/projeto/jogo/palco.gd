class_name Palco
extends Node3D
## O que todos em cena enxergam da partida: quem está em pé, os corpos, as vezes e o terreno.
##
## Existe para as dependências irem num sentido só: Lutador <- Palco <- Frade, Lacaio, Campones
## <- Grupo <- Partida. Scripts que se citam em círculo ficam presos na memória ao sair, e o
## testar.py acusa. Frade, Lacaio e Campones conhecem o Palco, nunca a Partida nem um ao outro.

enum Estado { JOGANDO, VENCENDO, VENCIDA, PERDENDO, PERDIDA }

var regras: Dictionary = Dados.tabela("regras")
var estado := Estado.JOGANDO
var frade: Lutador
var lacaios: Array[Lutador] = []
var camponeses: Array[Lutador] = []
var corpos: Array[Corpo] = []
var terreno: Terreno
var vez := Vez.new()
## Sorteio só das regras, para a mesma semente dar a mesma partida.
var sorte := RandomNumberGenerator.new()


func acabou() -> bool:
	return estado != Estado.JOGANDO


func avanco() -> float:
	return -frade.position.z


func zona() -> String:
	return terreno.zona(avanco())


## Contas do terço ocupadas: cada lacaio de pé, ou nascendo de um chamado já pago, ocupa uma.
func contas() -> int:
	return lacaios.size()


func ha_vaga() -> bool:
	return camponeses.size() < int(regras["limites"]["inimigos_vivos"])


func corpo_perto(de: Vector3, alcance: float) -> Corpo:
	var melhor: Corpo = null
	for c in corpos:
		var d := c.position.distance_to(de)
		if c.usavel() and d <= alcance and (melhor == null or d < melhor.position.distance_to(de)):
			melhor = c
	return melhor


func receber_campones(c: Lutador) -> void:
	camponeses.append(c)
	add_child(c)


# --- o que a Partida faz quando alguém em cena avisa ---

func nascer_lacaio(_onde: Vector3, _olhando: Vector3) -> Lutador:
	return null


func confirmar_lacaio(_l: Lutador, _corpo: Corpo) -> void:
	pass


func perder_lacaio(_l: Lutador) -> void:
	pass


func erguer_todos() -> void:
	pass


func queda_na_vila(_c: Lutador) -> void:
	pass


func virar_corpo(_c: Lutador) -> void:
	pass
