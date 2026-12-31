class_name Builds
extends RefCounted
## As builds que o jogador guarda: até 4, com o nome que ele lhes der. Cada uma leva o que está escrito na árvore, a barra e as peças vestidas.
## Começa vazio: quem monta é ele. A peça não se copia: leva uma marca, e a build lembra a marca; vendida ou desmanchada, fica de fora e diz-se.

const CABEM := 4
const LETRAS := 14


static func quantas(h: Heroi) -> int:
	return h.builds.size()


static func cabe(h: Heroi) -> bool:
	return h.builds.size() < CABEM


## O nome que ele escreveu, limpo. "" = o primeiro "Build N" livre.
static func nome_certo(h: Heroi, escrito: String, fora := -1) -> String:
	var n := " ".join(escrito.strip_edges().replace("\n", " ").replace("\t", " ").split(" ", false)).left(LETRAS).strip_edges()
	if n != "":
		return n
	var i := 1
	while range(h.builds.size()).any(func(k: int) -> bool: return k != fora and h.builds[k]["nome"] == "Build %d" % i):
		i += 1
	return "Build %d" % i


## Guarda o que ele tem agora. `i` = por cima dessa; -1 = uma nova. Devolve o lugar dela, ou -1 se não cabe.
static func guardar(h: Heroi, nome := "", i := -1) -> int:
	if i < 0 and not cabe(h) or i >= h.builds.size():
		return -1
	h.provar("")
	var pecas := {}
	for e: String in h.equipado:
		pecas[e] = {"marca": _marcar(h, h.equipado[e]), "nome": _com_poder(h.equipado[e])}
	var b := {"nome": nome_certo(h, nome if nome != "" or i < 0 else h.builds[i]["nome"], i), "nos": h.nos.duplicate(), "espacos": h.espacos.duplicate(), "pecas": pecas}
	if i < 0:
		h.builds.append(b)
		i = h.builds.size() - 1
	else:
		h.builds[i] = b
	h.build_de_agora = i
	h.mudou.emit()
	return i


static func dar_nome(h: Heroi, i: int, nome: String) -> void:
	h.builds[i]["nome"] = nome_certo(h, nome, i)


static func apagar(h: Heroi, i: int) -> void:
	h.builds.remove_at(i)
	h.build_de_agora = -1 if h.build_de_agora == i else h.build_de_agora - int(h.build_de_agora > i)
	h.mudou.emit()


## Troca tudo por ela, só fora da luta. Devolve o que ficou de fora: as peças que já não existem, e os pontos que não couberam.
## O lugar de uma peça que falta, ou que a build não tinha, fica com o que ele veste.
static func usar(h: Heroi, i: int, fora_da_luta := true) -> Dictionary:
	if not fora_da_luta or i < 0 or i >= h.builds.size():
		return {"trocou": false, "faltam": []}
	var b := h.builds[i]
	h.trocar_a_arvore(b["nos"], b["espacos"])
	var faltam: Array[Dictionary] = []
	for e: String in b["pecas"]:
		if not _vestir(h, e, int(b["pecas"][e]["marca"])):
			faltam.append({"encaixe": e, "nome": b["pecas"][e]["nome"], "fica": _com_poder(h.equipado[e]) if h.equipado.has(e) else ""})
	h.build_de_agora = i
	h.mudou.emit()
	return {"trocou": true, "faltam": faltam}


## O que ele tem é o que ela guardou? Peça que falta não conta: já não há como a vestir.
static func igual_a(h: Heroi, i: int) -> bool:
	if i < 0 or i >= h.builds.size():
		return false
	var b := h.builds[i]
	if not _iguais(b["nos"], h.nos) or b["espacos"] != (h.espacos as Array):
		return false
	for e: String in b["pecas"]:
		var marca := int(b["pecas"][e]["marca"])
		if (not h.equipado.has(e) or marca_de(h.equipado[e]) != marca) and existe(h, marca):
			return false
	return true


static func faltam(h: Heroi, i: int) -> int:
	return (h.builds[i]["pecas"] as Dictionary).values().filter(func(p: Dictionary) -> bool: return not existe(h, int(p["marca"]))).size()


static func existe(h: Heroi, marca: int) -> bool:
	return (h.equipado.values() + h.bolsa + h.bau).any(func(p: Dictionary) -> bool: return marca_de(p) == marca)


## As builds que usam esta peça, pelo nome.
static func com_a_peca(h: Heroi, item: Dictionary) -> Array[String]:
	var saida: Array[String] = []
	var marca := marca_de(item)
	for b in h.builds:
		if marca > 0 and (b["pecas"] as Dictionary).values().any(func(p: Dictionary) -> bool: return int(p["marca"]) == marca):
			saida.append(b["nome"])
	return saida


static func marca_de(item: Dictionary) -> int:
	return int(item["marca"]) if item.get("marca") is float or item.get("marca") is int else 0


static func _com_poder(item: Dictionary) -> String:
	return "%s, Poder %d" % [Itens.nome(item), int(item["poder"])]


## Uma marca nunca se repete: nem as das peças que já se foram, enquanto uma build se lembrar delas.
static func _marcar(h: Heroi, item: Dictionary) -> int:
	if marca_de(item) == 0:
		var maior := 0
		for p: Dictionary in h.equipado.values() + h.bolsa + h.bau:
			maior = maxi(maior, marca_de(p))
		for b in h.builds:
			for p: Dictionary in (b["pecas"] as Dictionary).values():
				maior = maxi(maior, int(p["marca"]))
		item["marca"] = maxi(maior, h.marca_mais_alta) + 1
		h.marca_mais_alta = item["marca"]
	return marca_de(item)


## Da bolsa ou do baú para o corpo; a que sai fica no lugar da que entra, por isso cabe sempre.
static func _vestir(h: Heroi, encaixe: String, marca: int) -> bool:
	if h.equipado.has(encaixe) and marca_de(h.equipado[encaixe]) == marca:
		return true
	for monte: Array[Dictionary] in [h.bolsa, h.bau]:
		for k in monte.size():
			if marca_de(monte[k]) == marca and monte[k]["encaixe"] == encaixe:
				var nova := monte[k]
				if h.equipado.has(encaixe):
					monte[k] = h.equipado[encaixe]
				else:
					monte.remove_at(k)
				nova.erase("sucata")
				h.equipado[encaixe] = nova
				return true
	return false


static func _iguais(a: Dictionary, b: Dictionary) -> bool:
	return a.size() == b.size() and a.keys().all(func(id: String) -> bool: return b.has(id) and int(a[id]) == int(b[id]))


## O que veio do save, build a build: a torta deita-se fora, a boa fica. Save antigo não tem nenhuma.
static func do_save(v: Variant) -> Array[Dictionary]:
	var saida: Array[Dictionary] = []
	for b: Variant in v if v is Array else []:
		if saida.size() >= CABEM or not b is Dictionary or not b.get("nome") is String or not b.get("nos") is Dictionary or not b.get("espacos") is Array or not b.get("pecas") is Dictionary:
			continue
		var nos := {}
		for id: Variant in b["nos"]:
			if id is String and (b["nos"][id] is float or b["nos"][id] is int):
				nos[id] = int(b["nos"][id])
		var pecas := {}
		for e: Variant in b["pecas"]:
			var p: Variant = b["pecas"][e]
			if e in Itens.ENCAIXES and p is Dictionary and (p.get("marca") is float or p.get("marca") is int) and p.get("nome") is String:
				pecas[e] = {"marca": int(p["marca"]), "nome": p["nome"]}
		saida.append({"nome": String(b["nome"]).left(LETRAS), "nos": nos, "espacos": (b["espacos"] as Array).map(func(x: Variant) -> String: return x if x is String else ""), "pecas": pecas})
	return saida
