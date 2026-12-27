class_name Banca
extends RefCounted
## A banca da Aldara: seis peças, uma por encaixe, e o relógio que as troca. Vende, compra tudo e devolve as últimas vendidas.

## A peça de cada lugar. Vazio = já foi comprada.
var pecas: Array[Dictionary] = []
var falta_s := 0.0
## [{item, preco}], a mais nova primeiro. Some ao fechar a tela, e por isso não se salva.
var vendidas: Array[Dictionary] = []
var _r: Dictionary = Dados.tabela("ouro")


## O nível e a dificuldade mandam no Poder, como nas quedas. `cidades` = quantas já tomou: há armaduras que esperam pela primeira.
## `acaso` = um número que muda de vez para vez.
func renovar(acaso: int, cidades: int, nivel: int, dificuldade := "") -> void:
	var m: Dictionary = _r["mercadora"]
	var sorte := RandomNumberGenerator.new()
	sorte.seed = acaso
	falta_s = float(m["renova_a_cada_s"])
	var lugares := Itens.ENCAIXES.filter(func(e: String) -> bool: return e != "arma")
	var de_quem := {}
	for familia: String in m["sempre"]:
		de_quem[lugares.pop_at(sorte.randi() % lugares.size())] = familia
	var raras := Itens.ENCAIXES.duplicate()
	while raras.size() > int(m["raros"]):
		raras.remove_at(sorte.randi() % raras.size())
	pecas = []
	for e in Itens.ENCAIXES:
		pecas.append(Itens.de_raridade(sorte, e, Itens.poder_da_queda(sorte, nivel, dificuldade), "raro" if e in raras else "magico", de_quem.get(e, ""), cidades))


func comprar(heroi: Heroi, i: int) -> bool:
	if i < 0 or i >= pecas.size() or pecas[i].is_empty() or not heroi.cabe_na_bolsa() or not heroi.pagar(Precos.compra(pecas[i])):
		return false
	heroi.guardar(pecas[i])
	heroi.novas -= 1  # ele acabou de a escolher: não é novidade
	pecas[i] = {}
	return true


func vender(heroi: Heroi, item: Dictionary) -> int:
	var preco := Precos.venda(item)
	if not heroi.tirar(item):
		return 0
	heroi.ganhar_ouro(preco)
	vendidas.push_front({"item": item, "preco": preco})
	vendidas.resize(mini(vendidas.size(), int(_r["recompra"]["guarda_as_ultimas"])))
	return preco


## Todas as da bolsa até esta raridade, menos as trancadas.
func vender_ate(heroi: Heroi, raridade: String) -> int:
	var rende := 0
	for item in heroi.soltas_ate(raridade):
		rende += vender(heroi, item)
	return rende


func recomprar(heroi: Heroi, i: int) -> bool:
	if i < 0 or i >= vendidas.size() or not heroi.cabe_na_bolsa() or not heroi.pagar(int(vendidas[i]["preco"])):
		return false
	heroi.guardar(vendidas.pop_at(i)["item"])
	heroi.novas -= 1
	return true


## Preço da peça mais barata que ainda lá está (0 = não há nenhuma).
func mais_barata() -> int:
	var melhor := 0
	for p in pecas:
		if not p.is_empty() and (melhor == 0 or Precos.compra(p) < melhor):
			melhor = Precos.compra(p)
	return melhor


func to_dict() -> Dictionary:
	return {"pecas": pecas.duplicate(true), "falta_s": falta_s}


func from_dict(d: Dictionary) -> void:
	pecas = []
	for p: Variant in d.get("pecas", []) if d.get("pecas") is Array else []:
		pecas.append(p if Itens.serve(p) else {})
	falta_s = float(d["falta_s"]) if d.get("falta_s") is float or d.get("falta_s") is int else 0.0
	if pecas.size() != int(_r["mercadora"]["pecas"]):  # save de antes dela: monta-se ao abrir
		pecas = []
