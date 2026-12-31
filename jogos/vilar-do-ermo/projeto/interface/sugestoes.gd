class_name Sugestoes
extends RefCounted
## Até três coisas a fazer com um ponto, cada uma com o seu motivo. Só diz o que o jogo sabe: o que está na barra, o que uma habilidade
## produz e outra aproveita, o que falta. Não conta usos nem golpes: isso ainda não se mede.

const ESTADOS := {"corpo": "deixa corpos", "lacaio": "ergue lacaios", "congelamento": "congela", "queimadura": "queima", "sangramento": "sangra", "atordoamento": "atordoa", "lentidao": "deixa lentos"}


## [{id, titulo, motivo}]. Sem ponto que dê para gastar, as próximas a abrir, com o nível.
static func tres(heroi: Heroi, pode_refazer: bool) -> Array[Dictionary]:
	var saida: Array[Dictionary] = []
	for faz: Callable in [_de_graca, _aprofunda, _combina, _falta, _aprofunda, _grau, _grau, _grau]:
		if saida.size() == 3:
			break
		var s: Dictionary = faz.call(heroi, pode_refazer, saida.map(func(x: Dictionary) -> String: return LugaresDaArvore.ramo_de(x["id"])))
		if not s.is_empty():
			saida.append(s)
	return saida if not saida.is_empty() else a_seguir(heroi)


static func a_seguir(heroi: Heroi) -> Array[Dictionary]:
	var saida: Array[Dictionary] = []
	var vistos: Array[String] = []
	var todos := Arvore.itens().keys().filter(func(id: String) -> bool: return Arvore.nivel(id) > heroi.nivel and (not Arvore.item(id).has("de") or heroi.grau(Arvore.item(id)["de"]) > 0))
	todos.sort_custom(func(a: String, b: String) -> bool: return Arvore.nivel(a) < Arvore.nivel(b))
	for id: String in todos:
		var r := LugaresDaArvore.ramo_de(id)
		if r not in vistos and saida.size() < 3:
			vistos.append(r)
			saida.append({"id": id, "titulo": Arvore.item(id)["nome"], "motivo": "Abre no nível %d" % Arvore.nivel(id)})
	return saida


static func _pode(heroi: Heroi, id: String, pode_refazer: bool) -> bool:
	return not heroi.tem(id) and heroi.no_lugar_de(id) == "" and heroi.falta_para(id, pode_refazer) == ""


static func _s(id: String, motivo: String, titulo := "") -> Dictionary:
	return {"id": id, "titulo": titulo if titulo != "" else String(Arvore.item(id)["nome"]), "motivo": motivo}


static func _de_graca(heroi: Heroi, r: bool, _ja: Array) -> Dictionary:
	for id in Arvore.da_aba(Arvore.ESPECIAL, "caminho"):
		var pede: Variant = Arvore.item(id).get("pede")
		if _pode(heroi, id, r) and (pede == null or pede in heroi.abertas()):
			return _s(id, "Especialização: não gasta ponto")
	return {}


## Uma escolha aberta de uma habilidade que ele leva: primeiro a que a muda mais.
static func _aprofunda(heroi: Heroi, r: bool, ja: Array) -> Dictionary:
	for ramo: String in ["transformacao", "ajuste_2", "ajuste_1"]:
		for h: String in heroi.abertas() + (["golpe"] as Array[String]):
			for id: String in Arvore.escolhas(h, ramo) if h not in ja else [] as Array[String]:
				if _pode(heroi, id, r):
					return _s(id, "%s: %s" % [LugaresDaArvore.nome(h), "vale em todo golpe" if h == "golpe" else "está na sua barra"])
	return {}


## Uma habilidade por aprender que faz par com uma da barra.
static func _combina(heroi: Heroi, r: bool, ja: Array) -> Dictionary:
	for id in LugaresDaArvore.habilidades():
		if id in ja or not _pode(heroi, id, r):
			continue
		var c := par(heroi, id)
		if not c.is_empty():
			return _s(id, "Combina com " + LugaresDaArvore.nome(c["com"]))
	return {}


static func _falta(heroi: Heroi, r: bool, ja: Array) -> Dictionary:
	for u in Classe.supremas(Classe.atual()):
		if heroi.ultimate() == "" and u not in ja and _pode(heroi, u, r):
			return _s(u, "Tem botão próprio na luta")
	if heroi.espacos.slice(0, Arvore.espacos(heroi.nivel)).has(""):
		for id in LugaresDaArvore.habilidades():
			if Arvore.item(id)["tipo"] == "habilidade" and id not in ja and _pode(heroi, id, r):
				return _s(id, "Há um lugar vazio na barra")
	return {}


static func _grau(heroi: Heroi, r: bool, ja: Array) -> Dictionary:
	for id: String in heroi.abertas() + (["erguer", "golpe"] as Array[String]):
		if id not in ja and heroi.grau(id) > 0 and heroi.falta_para(id, r) == "":
			return _s(id, "Grau %d: mais forte" % (heroi.comprado(id) + 1), LugaresDaArvore.nome(id))
	return {}


## Com que habilidade da barra esta faz par: {com, porque}. {} = nenhuma. Uma escolha conta com o que ela própria põe e aproveita.
static func par(heroi: Heroi, id: String) -> Dictionary:
	var dele := LugaresDaArvore.ramo_de(id)
	if dele == Arvore.ESPECIAL:
		return {}
	var i := Arvore.item(id)
	for outra in heroi.abertas():
		if outra == dele or not Arvore.existe(outra):
			continue
		var o := Arvore.item(outra)
		for e: String in o["produz"]:
			if e in i.get("aproveita", []):
				return {"com": outra, "porque": "que %s" % ESTADOS.get(e, e)}
		for e: String in i.get("produz", []):
			if e in o["aproveita"]:
				return {"com": outra, "porque": "que aproveita: esta %s" % ESTADOS.get(e, e)}
	return {}
