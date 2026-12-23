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
## Quantos lacaios de pé o Venâncio pode ter agora.
var contas_maximas := 7
## Ordem de avançar: enquanto `resta` > 0, os lacaios vão para cima de `alvo` (ou para `ponto`).
var ordem := {"resta": 0.0, "ponto": Vector3.ZERO, "alvo": null, "raio": 0.0, "dano": 1.0, "velocidade": 1.0}
## Quem o Venâncio acertou por último: os lacaios preferem bater nele também.
var foco: Lutador
## Quantos da vila já caíram nesta partida.
var quedas := 0
var _tons: Dictionary = {}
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


## Sem nenhum lacaio de pé, a vila perde o medo. Antes das primeiras quedas ela ainda não sabe quem ele é.
func sem_exercito() -> bool:
	return lacaios.is_empty() and quedas >= int(regras["exercito"]["sem_lacaio_vale_apos_quedas"])


func avancando() -> bool:
	return float(ordem["resta"]) > 0.0


func ha_vaga() -> bool:
	return camponeses.size() < int(regras["limites"]["inimigos_vivos"])


func corpo_perto(de: Vector3, alcance: float) -> Corpo:
	var melhor: Corpo = null
	for c in corpos:
		var d := c.position.distance_to(de)
		if c.usavel() and d <= alcance and (melhor == null or d < melhor.position.distance_to(de)):
			melhor = c
	return melhor


## Roupa de outra cor na mesma malha. Um material por tipo, para não custar desenho a mais.
func tingir(malha: MeshInstance3D, chave: String, cor: Color) -> void:
	if not _tons.has(chave):
		var m := malha.get_active_material(0).duplicate() as BaseMaterial3D
		m.albedo_color *= cor
		_tons[chave] = m
	malha.set_surface_override_material(0, _tons[chave])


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


func mirar_em(_alvo: Lutador) -> void:
	pass


func mandar_avancar(_ponto: Vector3, _alvo: Lutador, _regra: Dictionary) -> void:
	pass


func estalar_lacaio(_regra: Dictionary, _dano: int) -> void:
	pass


func erguer_cortejo(_regra: Dictionary) -> void:
	pass


## Um chefe ferido chama gente.
func chamar_reforco(_quem: Lutador) -> void:
	pass
