class_name Comando
extends RefCounted
## O que é de um herói só: a ficha dele, as contas, a ordem que deu e quem ele acertou por último.
## Lacaio, alvo e recurso apontam para um Comando; ninguém procura "o" herói. O deste aparelho é `Palco.meu`.

## O corpo dele em cena.
var quem: Lutador
var heroi := Heroi.new()
## Quantos lacaios de pé ele pode ter agora.
var contas_maximas := 7
## Ordem de avançar: enquanto `resta` > 0, os lacaios dele vão para cima de `alvo` (ou para `ponto`).
var ordem := {"resta": 0.0, "ponto": Vector3.ZERO, "alvo": null, "raio": 0.0, "dano_pct": 0.0, "velocidade": 1.0, "habilidade": ""}
## Quem ele acertou por último: os lacaios dele preferem bater nele também.
var foco: Lutador
var foco_s := 0.0


func avancando() -> bool:
	return float(ordem["resta"]) > 0.0


## A ordem entra na conta de cada golpe de lacaio.
func por_a_ordem(em: Array[Dictionary]) -> void:
	if avancando():
		em.append(Conta.fonte("ordem", float(ordem["dano_pct"])))


func passo(delta: float) -> void:
	ordem["resta"] = maxf(float(ordem["resta"]) - delta, 0.0)
	heroi.registro.passo(delta)
	if ordem["habilidade"] != "":
		heroi.registro.durante(ordem["habilidade"], avancando())
	foco_s -= delta
	if foco_s <= 0.0 or not is_instance_valid(foco) or not foco.vivo():
		foco = null
