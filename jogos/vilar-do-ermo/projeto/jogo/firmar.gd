class_name Firmar
extends RefCounted
## Firmar um poder: subir a força dele, de 0 a 100, na peça que se veste e no Livro. Só contas; a tela é `TelaDoFirmar`.
## O que não couber, ou o que ele guardar, fica em `Heroi.masmorras.firmeza` para a próxima.


## Os que veste e os do Livro: [{id, tem}], em pontos. Conta o maior dos dois. Primeiro os que veste, depois os mais fracos.
static func lista(h: Heroi) -> Array[Dictionary]:
	var saida: Array[Dictionary] = []
	var vestidos := h.poderes_vestidos()
	for id: String in Poderes.itens():
		if vestidos.has(id) or h.livro.has(id):
			saida.append({"id": id, "tem": roundi(100.0 * maxf(float(vestidos.get(id, 0.0)), float(h.livro.get(id, 0.0)))), "veste": vestidos.has(id)})
	saida.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a["veste"] if a["veste"] != b["veste"] else int(a["tem"]) < int(b["tem"]))
	return saida


static func tudo_cheio(h: Heroi) -> bool:
	var todos := lista(h)
	return not todos.is_empty() and todos.all(func(q: Dictionary) -> bool: return int(q["tem"]) >= 100)


## Sobe este poder. Devolve os pontos que sobram, ou `pontos` inteiros se não há esse poder ou já está cheio.
static func firmar(h: Heroi, id: String, pontos: int) -> int:
	for q in lista(h):
		if q["id"] != id:
			continue
		var fica := mini(int(q["tem"]) + pontos, 100)
		h.aprender(id, fica / 100.0)
		for item: Dictionary in h.equipado.values():
			if Poderes.da_peca(item) == id:
				Poderes.por(item, id, fica / 100.0)
		h.mudou.emit()
		return pontos - (fica - int(q["tem"]))
	return pontos
