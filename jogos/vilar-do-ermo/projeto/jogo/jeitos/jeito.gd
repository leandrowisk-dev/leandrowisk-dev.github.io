class_name Jeito
extends RefCounted
## O jeito próprio de lutar de um tipo de gente: um arquivo por jeito, nesta pasta.
##
## O `Campones` cuida do que é de todos (perceber, cercar, medo, tropeçar, cair) e pergunta ao jeito nos pontos abaixo.
## O tipo escolhe o seu na ficha: `"jeito": "arqueira"` abre `jogo/jeitos/jeito_arqueira.gd`. Sem o campo, luta como sempre.
##
## Esta base não cita o `Campones`: ele é quem a conhece, e scripts em círculo vazam ao sair. O arquivo de cada jeito
## pode citá-lo, porque só é aberto pelo caminho. Uma pessoa, um jeito: aqui pode haver estado dela.

const PASTA := "res://jogo/jeitos/jeito_%s.gd"


static func de(ficha: Dictionary) -> Jeito:
	return (load(PASTA % ficha["jeito"]) as GDScript).new() if ficha.has("jeito") else null


## A cada passo, solto na luta. Devolve se decidiu: aí ninguém mais manda neste passo.
func pensar(_quem: Lutador, _delta: float) -> bool:
	return false


## A cada passo, com lugar marcado numa linha e sem golpear: ficar nele é com o `Campones`. Devolve se começou um golpe.
func na_vaga(_quem: Lutador) -> bool:
	return false


## Começar o golpe. Falso = o golpe comum.
func golpear(_quem: Lutador, _alvo: Lutador) -> bool:
	return false


## A hora do acerto. Falso = o acerto comum (um alvo, ou todos com `varre`).
func acertar(_quem: Lutador) -> bool:
	return false


## Este alguém apanhou do golpe comum.
func pegou(_quem: Lutador, _alvo: Lutador) -> void:
	pass


## Uma ação dele chegou ao fim. Devolve se já tratou do que vem a seguir.
func terminou(_quem: Lutador, _acao: String) -> bool:
	return false


## Caiu agora.
func caiu(_quem: Lutador) -> void:
	pass


## Um dos `marcos` pedidos no golpe.
func marco(_quem: Lutador, _nome: String) -> void:
	pass
