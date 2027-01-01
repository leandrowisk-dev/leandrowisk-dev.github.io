class_name Premios
extends RefCounted
## Que poder traz cada Lendária que cai, e as três que uma cidade oferece. As regras estão em dados/poderes.json, `queda` e `cidade`.


## Dá um poder a uma Lendária que ainda não o tem. Metade das vezes, um que lhe sirva já.
static func dar(item: Dictionary, sorte: RandomNumberGenerator, h: Heroi) -> Dictionary:
	if item["raridade"] != "lendario" or item.has("poder_lendario"):
		return item
	var q: Dictionary = _r()["queda"]
	var podem: Array = Poderes.itens().keys().filter(func(id: String) -> bool: return Poderes.cabe(id, item["encaixe"]) and (h.abre_o_poder(id) or not q["so_habilidade_aberta"]))
	var servem := podem.filter(h.serve_o_poder)
	if Itens._a_parte(sorte, "poder_serve") < float(q["de_um_que_usa"]) and not servem.is_empty():
		podem = servem
	return Poderes.por(item, podem[int(Itens._a_parte(sorte, "poder_qual") * podem.size())], Itens._a_parte(sorte, "poder_sorte"))


## O prêmio de uma cidade: Lendárias de encaixes diferentes, com poderes que ele ainda não tem, e parte deles para a barra de agora.
## A primeira cidade oferece sempre os mesmos três poderes.
static func da_cidade(sorte: RandomNumberGenerator, h: Heroi, poder: int, cidades: int, primeira: bool) -> Array[Dictionary]:
	var r: Dictionary = _r()["cidade"]
	var quais: Array = (r["primeira_oferta"][h.classe] as Array).duplicate() if primeira else _tres(sorte, h, r)
	var saida: Array[Dictionary] = []
	var livres := Itens.ENCAIXES.duplicate()
	var da_arma := _do_tenebrario(sorte, h, quais) if cidades + 1 >= int(_r()["tenebrario"]["garante_na_cidade"]) and not h.ja_viu_arma("tenebrario") else ""
	if da_arma != "":
		livres.erase("arma")
	for id: String in quais:
		if id == da_arma:
			saida.append(Poderes.por(Itens.de_raridade(sorte, "arma", poder, r["raridade"], _r()["tenebrario"]["familia"], cidades), id, sorte.randf()))
			continue
		var onde := livres.filter(func(e: String) -> bool: return Poderes.cabe(id, e))
		var encaixe: String = onde[sorte.randi() % onde.size()]
		livres.erase(encaixe)
		saida.append(Poderes.por(Itens.de_raridade(sorte, encaixe, poder, r["raridade"], "", cidades), id, sorte.randf()))
	return saida


## Três Lendárias de um lado do corpo só ("gume" ou "pano"), o que um chefe de masmorra dá. Encaixes diferentes; poderes que lhe faltam primeiro.
static func do_lado(sorte: RandomNumberGenerator, h: Heroi, poder: int, cidades: int, lado: String) -> Array[Dictionary]:
	var r: Dictionary = _r()["cidade"]
	var livres: Array = (_r()["vai_em"][lado] as Array).duplicate()
	var saida: Array[Dictionary] = []
	for id: String in _tres(sorte, h, r, lado):
		var encaixe: String = livres.pop_at(sorte.randi() % livres.size())
		saida.append(Poderes.por(Itens.de_raridade(sorte, encaixe, poder, r["raridade"], "", cidades), id, sorte.randf()))
	return saida


## Se até aqui nenhum apareceu, uma das três é um Tenebrário: diz que poder leva. Se nenhum dos três vai em arma, troca o último por um que vá.
static func _do_tenebrario(sorte: RandomNumberGenerator, h: Heroi, quais: Array) -> String:
	for id: String in quais:
		if Poderes.cabe(id, "arma"):
			return id
	var podem: Array = Poderes.itens().keys().filter(func(id: String) -> bool: return Poderes.cabe(id, "arma") and h.abre_o_poder(id) and id not in quais)
	quais[-1] = podem[sorte.randi() % podem.size()]
	return quais[-1]


static func _tres(sorte: RandomNumberGenerator, h: Heroi, r: Dictionary, lado := "") -> Array:
	var abertos: Array = Poderes.itens().keys().filter(func(id: String) -> bool: return h.abre_o_poder(id) and (lado == "" or Poderes.de(id)["vai_em"] == lado))
	var novos := abertos.filter(func(id: String) -> bool: return not h.ja_tem_o_poder(id))
	var saida: Array = []
	for par: Array in [[novos.filter(h.serve_o_poder), r["na_barra_no_minimo"]], [novos, r["escolhe_1_de"]], [abertos, r["escolhe_1_de"]]]:
		while saida.size() < int(par[1]):
			var podem := (par[0] as Array).filter(func(id: String) -> bool: return id not in saida and _ha_encaixe(saida + [id]))
			if podem.is_empty():
				break
			saida.append(podem[sorte.randi() % podem.size()])
	return saida


## Os três encaixes de cada lado chegam para todos.
static func _ha_encaixe(quais: Array) -> bool:
	for lado: String in _r()["vai_em"]:
		if quais.filter(func(id: String) -> bool: return Poderes.de(id)["vai_em"] == lado).size() > (_r()["vai_em"][lado] as Array).size():
			return false
	return true


static func _r() -> Dictionary:
	return Dados.tabela("poderes")
