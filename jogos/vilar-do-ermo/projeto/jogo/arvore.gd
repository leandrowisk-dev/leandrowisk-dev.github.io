class_name Arvore
extends RefCounted
## A página do livro onde se gastam os pontos, como está em dados/arvore.json: habilidades, variações, passivas e Caminhos.
## Aqui só se lê. Quem tem os nós escritos é o `Heroi`.


static func itens() -> Dictionary:
	return _r()["itens"]


static func existe(id: String) -> bool:
	return itens().has(id)


static func item(id: String) -> Dictionary:
	return itens()[id]


static func abas() -> Dictionary:
	return _r()["abas"]


static func builds() -> Dictionary:
	return _r()["builds"]


## Quantos graus vêm com o nível, sem ponto.
static func de_graca(id: String) -> int:
	return 1 if item(id).get("gratis", false) else 0


## O nível em que o nó abre. A variação abre com a habilidade dela.
static func nivel(id: String) -> int:
	var i := item(id)
	return maxi(int(i["nivel"]), int(item(i["de"])["nivel"])) if i.has("de") else int(i["nivel"])


## Os nós de uma aba e de um tipo, na ordem do livro.
static func da_aba(aba: String, tipo: String, de := "") -> Array[String]:
	var saida: Array[String] = []
	for id: String in itens():
		var i := item(id)
		if i["galho"] == aba and i["tipo"] == tipo and (de == "" or i.get("de", "") == de):
			saida.append(id)
	return saida


static func variacoes(habilidade: String) -> Array[String]:
	return da_aba(item(habilidade)["galho"], "variacao", habilidade)


## Quantas habilidades cabem na barra neste nível.
static func espacos(no_nivel: int) -> int:
	var n := 0
	for e: Dictionary in _r()["regras"]["espacos"]:
		if no_nivel >= int(e["nivel"]):
			n = int(e["habilidades"])
	return n


static func _r() -> Dictionary:
	return Dados.tabela("arvore")
