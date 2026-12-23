class_name CasoDeTeste
extends Node
## Base dos testes: herde, escreva métodos teste_* e use confere() / igual().

var erros: Array[String] = []
var conferencias := 0


func confere(certo: bool, explicacao: String) -> void:
	conferencias += 1
	if not certo:
		erros.append(explicacao)


func igual(valor: Variant, esperado: Variant, o_que: String) -> void:
	confere(valor == esperado, "%s é %s, esperado %s" % [o_que, valor, esperado])


## Espera segundos de jogo (o testar.py roda acelerado, com passo fixo).
func esperar(segundos: float) -> void:
	await get_tree().create_timer(segundos).timeout
