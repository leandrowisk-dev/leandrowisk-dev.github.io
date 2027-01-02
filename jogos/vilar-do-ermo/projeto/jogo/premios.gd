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


# --- o baú Lendário das Ondas ---

## Quantas vezes se sorteia a peça refeita: fica a melhor.
const TENTA := 4


## As três do baú Lendário: o sorteio de sempre, e ao menos uma `melhora_mesmo` a que ele veste. Se nenhuma serve, refaz uma, no lugar
## onde ele veste a peça de menos Poder e ainda há o que melhorar. O Poder é o mesmo das outras. Com todos os lugares no máximo deste
## Poder, fica o sorteio.
static func do_bau(sorte: RandomNumberGenerator, h: Heroi, poder: int, cidades: int) -> Array[Dictionary]:
	var tres := da_cidade(sorte, h, poder, cidades, false)
	if tres.any(func(i: Dictionary) -> bool: return melhora_mesmo(h, i)):
		return tres
	var onde := por_melhorar(h, poder, cidades)
	if onde == "":
		return tres
	# a que já é desse lugar; senão, uma cujo poder lá caiba; senão, a última
	var i := tres.find_custom(func(p: Dictionary) -> bool: return p["encaixe"] == onde)
	if i < 0:
		i = tres.find_custom(func(p: Dictionary) -> bool: return Poderes.cabe(Poderes.da_peca(p), onde))
	var ids := tres.map(Poderes.da_peca)
	tres[i] = Poderes.por(_que_melhora(sorte, h, onde, poder, cidades), _poder_para(sorte, h, onde, ids, ids[i]), sorte.randf())
	return tres


## Melhora a que ele veste (`Ficha.melhora`, a das telas) sem lhe tirar o que a conta não vê: um poder que trabalha, e a arma e o
## elemento com que ele luta.
static func melhora_mesmo(h: Heroi, item: Dictionary) -> bool:
	var dele: Dictionary = h.equipado.get(item["encaixe"], {})
	if item["encaixe"] == "arma" and not dele.is_empty() and (Itens.tipo(item) != Itens.tipo(dele) or dele.has("elemento") and item.get("elemento") != dele["elemento"]):
		return false
	return Ficha.melhora(h, item) and not (_faz_falta(h, Poderes.da_peca(dele), item["encaixe"]) and not _faz_falta(h, Poderes.da_peca(item), item["encaixe"]))


## O poder trabalha com a barra de agora e nenhuma outra peça vestida o traz.
static func _faz_falta(h: Heroi, id: String, encaixe: String) -> bool:
	return id != "" and h.serve_o_poder(id) and not Itens.ENCAIXES.any(func(e: String) -> bool: return e != encaixe and Poderes.da_peca(h.equipado.get(e, {})) == id)


## O poder da peça refeita: o que ela já trazia, se serve ali; senão outro, novo de preferência; em último caso, o da que ele veste.
static func _poder_para(sorte: RandomNumberGenerator, h: Heroi, onde: String, ids: Array, dela: String) -> String:
	var do_corpo := Poderes.da_peca(h.equipado.get(onde, {}))
	var perde := _faz_falta(h, do_corpo, onde)
	var da := func(id: String) -> bool: return Poderes.cabe(id, onde) and (not perde or _faz_falta(h, id, onde))
	if da.call(dela):
		return dela
	var podem: Array = Poderes.itens().keys().filter(func(id: String) -> bool: return id not in ids and h.abre_o_poder(id) and da.call(id))
	var novos := podem.filter(func(id: String) -> bool: return not h.ja_tem_o_poder(id))
	podem = novos if not novos.is_empty() else podem
	return podem[sorte.randi() % podem.size()] if not podem.is_empty() else do_corpo


## O lugar com a peça de menos Poder onde uma Lendária deste Poder ainda melhora a dele. "" = está tudo no máximo.
static func por_melhorar(h: Heroi, poder: int, cidades: int) -> String:
	var lugares := Itens.ENCAIXES.duplicate()
	lugares.sort_custom(func(a: String, b: String) -> bool: return h.poder_vestido(a) < h.poder_vestido(b))
	for e: String in lugares:
		if Ficha.melhora(h, _a_mais_forte(h, e, poder, cidades)):
			return e
	return ""


static func _que_melhora(sorte: RandomNumberGenerator, h: Heroi, onde: String, poder: int, cidades: int) -> Dictionary:
	var familias := _como_a_dele(h, onde, cidades)
	var melhor := {}
	for n in TENTA:
		var item := _com_o_elemento_dele(h, Itens.de_raridade(sorte, onde, poder, _r()["cidade"]["raridade"], familias[sorte.randi() % familias.size()], cidades))
		if melhor.is_empty() or Ficha.saldo(h, item) > Ficha.saldo(h, melhor):
			melhor = item
	return melhor if Ficha.melhora(h, melhor) else _a_mais_forte(h, onde, poder, cidades)


## O máximo que o sorteio dá neste lugar: a melhor família, a linha fixa no alto e as linhas que mais lhe servem, no alto também.
static func _a_mais_forte(h: Heroi, onde: String, poder: int, cidades: int) -> Dictionary:
	var rara: String = _r()["cidade"]["raridade"]
	var alto := float(Dados.tabela("pecas")["sorte_da_linha_fixa"][1])
	var feita := func(familia: String, extras: Dictionary) -> Dictionary: return _com_o_elemento_dele(h, Itens.feita(onde, poder, familia, rara, extras, alto))
	var antes := Ficha.do_alto(h)
	var melhor := {}
	var vale := -INF
	for f: String in _como_a_dele(h, onde, cidades):
		var s := Ficha.saldo(h, feita.call(f, {}), antes)
		if s > vale:
			vale = s
			melhor = {"familia": f}
	var linhas: Array = Itens.linhas_de(onde).map(func(campo: String) -> Array:
		var v := Itens.arredondar(campo, Itens.faixa(campo, poder).y)
		return [Ficha.saldo(h, feita.call(melhor["familia"], {campo: v}), antes), campo, v])
	linhas.sort_custom(func(a: Array, b: Array) -> bool: return a[0] > b[0])
	var extras := {}
	for l: Array in linhas.slice(0, int(Dados.tabela("pecas")["raridades"][rara]["linhas"])):
		extras[l[1]] = l[2]
	return feita.call(melhor["familia"], extras)


## A arma refeita bate como a dele: assim serve a qualquer classe, e às habilidades que pedem aquela arma.
static func _como_a_dele(h: Heroi, onde: String, cidades: int) -> Array:
	var caem := Itens.que_caem(onde, cidades)
	if onde != "arma" or not h.equipado.has("arma"):
		return caem
	var iguais := caem.filter(func(f: String) -> bool: return Itens.familias(onde)[f]["tipo"] == Itens.tipo(h.equipado["arma"]))
	return iguais if not iguais.is_empty() else [h.equipado["arma"]["familia"]]


static func _com_o_elemento_dele(h: Heroi, item: Dictionary) -> Dictionary:
	if item["encaixe"] == "arma" and h.equipado.has("arma"):
		item.erase("elemento")
		if h.equipado["arma"].has("elemento"):
			item["elemento"] = h.equipado["arma"]["elemento"]
	return item


# --- que poderes ---

## Três Lendárias de um lado do corpo só ("gume" ou "pano"), o que um chefe de masmorra dá. Encaixes diferentes; poderes que lhe faltam primeiro.
static func do_lado(sorte: RandomNumberGenerator, h: Heroi, poder: int, cidades: int, lado: String) -> Array[Dictionary]:
	var r: Dictionary = _r()["cidade"]
	var livres: Array = (_r()["vai_em"][lado] as Array).duplicate()
	var saida: Array[Dictionary] = []
	for id: String in _tres(sorte, h, r, lado):
		var encaixe: String = livres.pop_at(sorte.randi() % livres.size())
		saida.append(Poderes.por(Itens.de_raridade(sorte, encaixe, poder, r["raridade"], "", cidades), id, sorte.randf()))
	return saida


## Tantas Lendárias de um encaixe só: poderes diferentes, primeiro os que lhe faltam, e destes os que servem à barra.
static func do_encaixe(sorte: RandomNumberGenerator, h: Heroi, poder: int, cidades: int, encaixe: String, quantas: int) -> Array[Dictionary]:
	var abertos: Array = Poderes.itens().keys().filter(func(id: String) -> bool: return h.abre_o_poder(id) and Poderes.cabe(id, encaixe))
	var novos := abertos.filter(func(id: String) -> bool: return not h.ja_tem_o_poder(id))
	var ids: Array = []
	for par: Array in [[novos.filter(h.serve_o_poder), 1], [novos, quantas], [abertos, quantas]]:
		while ids.size() < int(par[1]):
			var podem := (par[0] as Array).filter(func(id: String) -> bool: return id not in ids)
			if podem.is_empty():
				break
			ids.append(podem[sorte.randi() % podem.size()])
	var saida: Array[Dictionary] = []
	for id: String in ids:
		saida.append(Poderes.por(Itens.de_raridade(sorte, encaixe, poder, _r()["cidade"]["raridade"], "", cidades), id, sorte.randf()))
	return saida


# --- o poder que falta (Cisterna) ---

## Os que o nível e as armas dele já abrem e que ele não tem em lado nenhum.
static func que_faltam(h: Heroi) -> Array:
	return Poderes.itens().keys().filter(func(id: String) -> bool: return h.abre_o_poder(id) and not h.ja_tem_o_poder(id))


## O melhor que ele tem deste poder, no Livro ou em peça, de 0 a 1. -1 = não o tem.
static func melhor_sorte(h: Heroi, id: String) -> float:
	var melhor := float(h.livro.get(id, -1.0))
	for i: Dictionary in h.equipado.values() + h.bolsa + h.bau:
		if Poderes.da_peca(i) == id:
			melhor = maxf(melhor, Poderes.sorte_da_peca(i))
	return melhor


## Três Lendárias com poderes que lhe faltam: parte serve à barra de agora, o resto é de habilidades que ele não usa. Faltando menos de
## três, o resto são os mais fracos que ele tem, com `repetido_mais` pontos a mais. Tudo no máximo: três como no baú das Ondas.
static func do_que_falta(sorte: RandomNumberGenerator, h: Heroi, poder: int, cidades: int, regra: Dictionary) -> Array[Dictionary]:
	var n := int(regra["escolhe_1_de"])
	var novos := que_faltam(h)
	var ids: Array = []
	for par: Array in [[novos.filter(h.serve_o_poder), int(regra["servem_ja"])], [novos.filter(func(id: String) -> bool: return not h.serve_o_poder(id)), n], [novos, n]]:
		while ids.size() < int(par[1]):
			var podem := (par[0] as Array).filter(func(id: String) -> bool: return id not in ids and _ha_encaixe(ids + [id]))
			if podem.is_empty():
				break
			ids.append(podem[sorte.randi() % podem.size()])
	var tem: Array = Poderes.itens().keys().filter(func(id: String) -> bool: return h.abre_o_poder(id) and id not in novos)
	tem.sort_custom(func(a: String, b: String) -> bool: return melhor_sorte(h, a) < melhor_sorte(h, b))
	if novos.is_empty() and tudo_no_maximo(h):
		return do_bau(sorte, h, poder, cidades)
	for id: String in tem:
		if ids.size() < n and _ha_encaixe(ids + [id]):
			ids.append(id)
	var livres := Itens.ENCAIXES.duplicate()
	var saida: Array[Dictionary] = []
	for id: String in ids:
		var onde := livres.filter(func(e: String) -> bool: return Poderes.cabe(id, e))
		var encaixe: String = onde[sorte.randi() % onde.size()]
		livres.erase(encaixe)
		var forte := sorte.randf() if id in novos else minf(melhor_sorte(h, id) + float(regra["repetido_mais"]) / 100.0, 1.0)
		saida.append(Poderes.por(Itens.de_raridade(sorte, encaixe, poder, _r()["cidade"]["raridade"], "", cidades), id, forte))
	return saida


## Tem todos os que já pode ter, e a 100.
static func tudo_no_maximo(h: Heroi) -> bool:
	return Poderes.itens().keys().filter(h.abre_o_poder).all(func(id: String) -> bool: return melhor_sorte(h, id) >= 1.0)


## De um encaixe cuja peça não traz poder (ou vazio), o mais fraco deles; se todas trazem, o mais fraco de todos.
static func sem_poder(h: Heroi) -> String:
	var sem := Itens.ENCAIXES.filter(func(e: String) -> bool: return Poderes.da_peca(h.equipado.get(e, {})) == "")
	return sem.reduce(func(a: String, b: String) -> String: return b if h.poder_vestido(b) < h.poder_vestido(a) else a) if not sem.is_empty() else mais_fraco(h)


## O encaixe onde ele veste menos Poder; um vazio é o mais fraco de todos.
static func mais_fraco(h: Heroi) -> String:
	var pior := Itens.ENCAIXES[0]
	for e: String in Itens.ENCAIXES:
		if h.poder_vestido(e) < h.poder_vestido(pior):
			pior = e
	return pior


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
