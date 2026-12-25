class_name Itens
extends RefCounted
## Peças: sorteio, nome, texto e valor. Uma peça é só um dicionário {encaixe, nivel, raridade, extras, linha}.
## `linha` só muda o que se vê e o nome (dados/linhas.json). Sem ela, a primeira família.

const ENCAIXES: Array[String] = ["arma", "cabeca", "peito", "bracos", "pernas", "pes"]
const NOMES := {"arma": "Báculo", "cabeca": "Capuz", "peito": "Hábito", "bracos": "Braçais", "pernas": "Grevas", "pes": "Botas"}
const NOMES_DE_FERRO := {"cabeca": "Elmo", "peito": "Couraça", "bracos": "Manoplas"}
const TEXTOS := {"dano_pct": "+%d%% de dano", "vida_maxima": "+%d de vida", "lacaio_dano_pct": "+%d%% dano dos lacaios", "lacaio_vida_pct": "+%d%% vida dos lacaios",
	"reducao_dano_pct": "%d%% menos dano", "recarga_pct": "%d%% menos recarga", "vida_por_abate": "+%d de vida por abate", "mana_do_corpo_pct": "+%d%% de mana do corpo", "xp_pct": "+%d%% de experiência"}
const DO_ELEMENTO := {"fogo": "O 2º golpe queima", "frio": "O 2º golpe atrasa"}
const DO_TIPO := {"pa": "Lenta: 2 pancadas atordoam"}
## Quanto cada campo pesa na comparação grosseira.
const PESO := {"dano_pct": 1.0, "vida_maxima": 1.0, "lacaio_dano_pct": 1.0, "lacaio_vida_pct": 1.0, "reducao_dano_pct": 2.5, "recarga_pct": 1.6, "vida_por_abate": 5.0,
	"mana_do_corpo_pct": 0.4, "xp_pct": 0.6}


## Nível de item que cai com `n` conquistas feitas.
static func nivel_da_queda(n: int) -> int:
	var t: Array = _r()["quedas"]["nivel_do_item_por_conquistas"]
	return mini(int(t[mini(n, t.size() - 1)]), int(_r()["itens"]["nivel_maximo_fatia_2"]))


static func sortear(sorte: RandomNumberGenerator, nivel: int, minima := "simples", encaixe := "") -> Dictionary:
	var item := {"encaixe": encaixe if encaixe != "" else ENCAIXES[sorte.randi() % ENCAIXES.size()], "nivel": nivel, "raridade": _raridade(sorte, minima), "extras": {}}
	var todos: Array = (_r()["itens"]["extras"] as Dictionary).keys().filter(func(k: String) -> bool: return not k.begins_with("_"))
	for i in int(_r()["itens"]["raridades"][item["raridade"]]["extras"]):
		var qual: String = todos.pop_at(sorte.randi() % todos.size())
		var faixa: Array = _r()["itens"]["extras"][qual]
		item["extras"][qual] = maxi(roundi(sorte.randf_range(faixa[0], faixa[1]) * (0.6 + 0.2 * nivel)), 1)
	var de_outra := _aparencia(sorte, item["encaixe"])
	if de_outra != "":
		item["linha"] = de_outra
	if item["encaixe"] == "arma":
		var r: Dictionary = Dados.tabela("elementos")["arma"]
		if _a_parte(sorte, "pa") < float(r["parte_de_pa"]):
			item["tipo"] = "pa"
		if _a_parte(sorte, "elemento") < float(r["chance"]):
			item["elemento"] = r["um_de"][int(_a_parte(sorte, "qual") * (r["um_de"] as Array).size())]
	return item


## Um número de 0 a 1 que não gasta o sorteio do jogo.
static func _a_parte(sorte: RandomNumberGenerator, o_que: String) -> float:
	return float(hash([sorte.state, o_que]) % 1000) / 1000.0


## Tomada a primeira cidade: um báculo de cada elemento, para ele ficar com um.
static func de_elemento(sorte: RandomNumberGenerator, nivel: int) -> Array[Dictionary]:
	var r: Dictionary = Dados.tabela("elementos")["arma"]
	var saida: Array[Dictionary] = []
	for e: String in r["um_de"]:
		var item := sortear(sorte, nivel, "marcado", "arma")
		while item["raridade"] != r["oferta_raridade"]:
			item = sortear(sorte, nivel, "marcado", "arma")
		item.erase("tipo")
		item["elemento"] = e
		saida.append(item)
	return saida


## Não tira número nenhum do sorteio do jogo: olha em que ponto ele vai e faz a conta à parte. A luta e as peças saem iguais.
static func _aparencia(sorte: RandomNumberGenerator, encaixe: String) -> String:
	for id: String in Dados.tabela("linhas"):
		if id.begins_with("_"):
			continue
		var l: Dictionary = Dados.tabela("linhas")[id]
		if encaixe in (l["caem"] as Array) and float(hash([sorte.state, id]) % 1000) < float(l["chance"]) * 1000.0:
			return id
	return ""


## "" = a primeira família.
static func linha(item: Dictionary) -> String:
	var id := str(item.get("linha", ""))
	return id if Dados.tabela("linhas").has(id) else ""


## Três peças de encaixes diferentes, para o prêmio da conquista número `n` (0 = a primeira).
static func premio(sorte: RandomNumberGenerator, n: int) -> Array[Dictionary]:
	var regra: Dictionary = _r()["quedas"]["premio_de_conquista"]
	var niveis: Array = regra["nivel_por_ordem"]
	var nivel := mini(int(niveis[mini(n, niveis.size() - 1)]), int(_r()["itens"]["nivel_maximo_fatia_2"]))
	var encaixes := ENCAIXES.duplicate()
	var saida: Array[Dictionary] = []
	for i in int(regra["escolhe_1_de"]):
		saida.append(sortear(sorte, nivel, regra["raridade_minima"], encaixes.pop_at(sorte.randi() % encaixes.size())))
	return saida


static func _raridade(sorte: RandomNumberGenerator, minima: String) -> String:
	var todas: Dictionary = _r()["itens"]["raridades"]
	var nomes := todas.keys()
	var x := sorte.randf()
	for i in nomes.size():
		x -= float(todas[nomes[i]]["chance"])
		if x <= 0.0:
			return nomes[maxi(i, nomes.find(minima))]
	return minima


## Quanto a peça dá num campo, contando o atributo fixo do encaixe.
static func valor(item: Dictionary, campo: String) -> float:
	var fixo: Dictionary = _r()["itens"]["encaixes"][item["encaixe"]]
	var v := float(fixo["por_nivel"]) * int(item["nivel"]) if fixo["base"] == campo else 0.0
	return v + float((item["extras"] as Dictionary).get(campo, 0.0))


static func nota(item: Dictionary) -> float:
	var n := 0.0
	for campo: String in PESO:
		n += valor(item, campo) * float(PESO[campo])
	return n


static func vale_em_xp(item: Dictionary) -> int:
	var b: Dictionary = _r()["bolsa"]
	return int(b["desfazer_xp_por_nivel_do_item"]) * int(item["nivel"]) * int(b["desfazer_vezes_por_raridade"][item["raridade"]])


static func nome(item: Dictionary) -> String:
	var n := int(item["nivel"])
	var de: String = " " + Dados.tabela("elementos")["arma"]["nome"][item["elemento"]] if item.has("elemento") else ""
	if item.get("tipo", "") != "":
		return "%s, nível %d%s" % [Dados.tabela("armas")[item["tipo"]]["familia"], n, de]
	if linha(item) != "":
		return "%s %s" % [Dados.tabela("linhas")[linha(item)]["pecas"][item["encaixe"]], _r()["itens"]["niveis_visuais"][str(n)]]
	var base: String = NOMES_DE_FERRO.get(item["encaixe"], NOMES[item["encaixe"]]) if n >= 2 else NOMES[item["encaixe"]]
	return "%s %s%s" % [base, _r()["itens"]["niveis_visuais"][str(n)], de]


static func raridade(item: Dictionary) -> String:
	return _r()["itens"]["raridades"][item["raridade"]]["nome"]


static func cor(item: Dictionary) -> Color:
	return Color(String(_r()["itens"]["raridades"][item["raridade"]]["cor"]))


## Uma linha por atributo, o fixo primeiro.
static func linhas(item: Dictionary) -> Array[String]:
	var fixo: String = _r()["itens"]["encaixes"][item["encaixe"]]["base"]
	var saida: Array[String] = [TEXTOS[fixo] % roundi(valor(item, fixo))]
	for campo: String in item["extras"]:
		if campo != fixo and TEXTOS.has(campo):
			saida.append(TEXTOS[campo] % roundi(float(item["extras"][campo])))
	if item.has("elemento"):
		saida.append(DO_ELEMENTO[item["elemento"]])
	if item.has("tipo"):
		saida.append(DO_TIPO[item["tipo"]])
	return saida


## O que veio do arquivo salvo é mesmo uma peça?
static func serve(item: Variant) -> bool:
	return item is Dictionary and item.get("encaixe") in ENCAIXES and _r()["itens"]["raridades"].has(item.get("raridade", "")) \
		and (item.get("nivel") is float or item.get("nivel") is int) and _r()["itens"]["niveis_visuais"].has(str(int(item["nivel"]))) and int(item["nivel"]) >= 1 and item.get("extras") is Dictionary \
		and Dados.tabela("armas").has(item.get("tipo", "cajado")) and (not item.has("elemento") or (Dados.tabela("elementos")["elementos"] as Dictionary).has(item["elemento"]))


static func _r() -> Dictionary:
	return Dados.tabela("rpg")
