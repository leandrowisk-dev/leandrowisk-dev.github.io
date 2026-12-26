class_name Itens
extends RefCounted
## Peças: sorteio, nome, texto e valor. Uma peça é só um dicionário {encaixe, familia, poder, raridade, fixa, extras, elemento}.
## `familia` diz o nome, o visual e, na arma, o tipo de golpe (dados/familias.json). `poder` vai de 10 a 60 e não muda o visual.
## `fixa` e `extras` guardam os números já arredondados: são os que valem e os que se mostram, e a peça guardada nunca muda.

const ENCAIXES: Array[String] = ["arma", "cabeca", "peito", "bracos", "pernas", "pes"]
const TEXTOS := {"dano_pct": "+%s%% de dano", "vida_maxima": "+%s de vida", "lacaio_dano_pct": "+%s%% dano dos lacaios", "lacaio_vida_pct": "+%s%% vida dos lacaios",
	"reducao_dano_pct": "%s%% menos dano", "recarga_pct": "%s%% menos recarga", "vida_por_abate": "+%s de vida por abate", "mana_do_corpo_pct": "+%s%% de mana do corpo", "xp_pct": "+%s%% de experiência"}
const DO_ELEMENTO := {"fogo": "O 2º golpe queima", "frio": "O 2º golpe atrasa"}
const DO_TIPO := {"pa": "Lenta: 2 pancadas atordoam"}
## Quanto cada campo pesa na comparação grosseira.
const PESO := {"dano_pct": 1.0, "vida_maxima": 1.0, "lacaio_dano_pct": 1.0, "lacaio_vida_pct": 1.0, "reducao_dano_pct": 2.5, "recarga_pct": 1.6, "vida_por_abate": 5.0,
	"mana_do_corpo_pct": 0.4, "xp_pct": 0.6}


## O maior Poder que cai com `n` conquistas feitas.
static func teto_da_queda(n: int) -> int:
	var t: Array = _r()["quedas"]["teto_do_poder_por_conquistas"]
	return mini(int(t[mini(n, t.size() - 1)]), int(_r()["itens"]["poder"]["maximo_no_normal"]))


## Qualquer número nos 10 abaixo do teto. Não gasta o sorteio do jogo.
static func poder_da_queda(sorte: RandomNumberGenerator, n: int) -> int:
	var r: Dictionary = _r()["itens"]["poder"]
	return maxi(teto_da_queda(n) - int(_a_parte(sorte, "poder") * int(r["cai_ate_abaixo"])), int(r["de"]))


static func sortear(sorte: RandomNumberGenerator, poder: int, minima := "simples", encaixe := "") -> Dictionary:
	var onde := encaixe if encaixe != "" else ENCAIXES[sorte.randi() % ENCAIXES.size()]
	var rara := _raridade(sorte, minima)
	var extras := {}
	var todos: Array = (_r()["itens"]["extras"] as Dictionary).keys().filter(func(k: String) -> bool: return not k.begins_with("_"))
	for i in int(_r()["itens"]["raridades"][rara]["extras"]):
		var qual: String = todos.pop_at(sorte.randi() % todos.size())
		var faixa: Array = _r()["itens"]["extras"][qual]
		extras[qual] = maxi(roundi(sorte.randf_range(faixa[0], faixa[1]) * (0.6 + 0.02 * poder)), 1)
	var item := feita(onde, poder, _familia(sorte, onde), rara, extras)
	var r: Dictionary = Dados.tabela("elementos")["arma"]
	if onde == "arma" and _a_parte(sorte, "elemento") < float(r["chance"]):
		item["elemento"] = r["um_de"][int(_a_parte(sorte, "qual") * (r["um_de"] as Array).size())]
	return item


## Uma peça com estes dados e a linha fixa do Poder dela.
static func feita(encaixe: String, poder: int, da_familia: String, rara := "simples", extras := {}) -> Dictionary:
	var f: Dictionary = _r()["itens"]["encaixes"][encaixe]
	return {"encaixe": encaixe, "familia": da_familia, "poder": poder, "raridade": rara,
		"fixa": {f["base"]: snappedf(float(f["a_cada_10"]) * poder / 10.0, pow(10.0, -int(f["casas"])))}, "extras": extras}


## Uma das famílias que caem neste encaixe. Na arma, primeiro o tipo.
static func _familia(sorte: RandomNumberGenerator, encaixe: String) -> String:
	var todas := familias(encaixe)
	var tipo := "pa" if _a_parte(sorte, "pa") < float(Dados.tabela("elementos")["arma"]["parte_de_pa"]) else "cajado"
	var caem := todas.keys().filter(func(id: String) -> bool: return todas[id]["cai"] and (encaixe != "arma" or todas[id]["tipo"] == tipo))
	return caem[int(_a_parte(sorte, "familia") * caem.size())]


## As famílias que cabem num encaixe.
static func familias(encaixe: String) -> Dictionary:
	return Dados.tabela("familias")["arma" if encaixe == "arma" else "armadura"]


static func _da_familia(item: Dictionary) -> Dictionary:
	return familias(item["encaixe"])[item["familia"]]


## Que peça do elenco se vê no corpo (kits/<encaixe>/<modelo>).
static func modelo(item: Dictionary) -> String:
	var f := _da_familia(item)
	return f["modelo"] if item["encaixe"] == "arma" else f["modelo"][item["encaixe"]]


## O tipo de golpe da arma (dados/armas.json); "" no que não é arma.
static func tipo(item: Dictionary) -> String:
	return _da_familia(item)["tipo"] if item["encaixe"] == "arma" else ""


## Um número de 0 a 1 que não gasta o sorteio do jogo.
static func _a_parte(sorte: RandomNumberGenerator, o_que: String) -> float:
	return float(hash([sorte.state, o_que]) % 1000) / 1000.0


## Tomada a primeira cidade: um cajado de cada elemento, para ele ficar com um.
static func de_elemento(sorte: RandomNumberGenerator, poder: int) -> Array[Dictionary]:
	var r: Dictionary = Dados.tabela("elementos")["arma"]
	var saida: Array[Dictionary] = []
	for e: String in r["um_de"]:
		var item := sortear(sorte, poder, "marcado", "arma")
		while item["raridade"] != r["oferta_raridade"]:
			item = sortear(sorte, poder, "marcado", "arma")
		if tipo(item) != "cajado":
			item["familia"] = r["oferta_familia"]
		item["elemento"] = e
		saida.append(item)
	return saida


## Três peças de encaixes diferentes, para o prêmio da conquista número `n` (0 = a primeira).
static func premio(sorte: RandomNumberGenerator, n: int) -> Array[Dictionary]:
	var regra: Dictionary = _r()["quedas"]["premio_de_conquista"]
	var poderes: Array = regra["poder_por_ordem"]
	var poder := mini(int(poderes[mini(n, poderes.size() - 1)]), int(_r()["itens"]["poder"]["maximo_no_normal"]))
	var encaixes := ENCAIXES.duplicate()
	var saida: Array[Dictionary] = []
	for i in int(regra["escolhe_1_de"]):
		saida.append(sortear(sorte, poder, regra["raridade_minima"], encaixes.pop_at(sorte.randi() % encaixes.size())))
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


## Quanto a peça dá num campo: a linha fixa e as sorteadas.
static func valor(item: Dictionary, campo: String) -> float:
	return float((item["fixa"] as Dictionary).get(campo, 0.0)) + float((item["extras"] as Dictionary).get(campo, 0.0))


static func nota(item: Dictionary) -> float:
	var n := 0.0
	for campo: String in PESO:
		n += valor(item, campo) * float(PESO[campo])
	return n


static func vale_em_xp(item: Dictionary) -> int:
	var b: Dictionary = _r()["bolsa"]
	return roundi(float(b["desfazer_xp_a_cada_10_de_poder"]) * int(item["poder"]) / 10.0) * int(b["desfazer_vezes_por_raridade"][item["raridade"]])


## "Lanterna dos Mortos", "Pá de Coveiro de geada", "Capuz do Copista".
static func nome(item: Dictionary) -> String:
	var f := _da_familia(item)
	if item["encaixe"] != "arma":
		return "%s %s" % [f["pecas"][item["encaixe"]], f["de"]]
	return f["nome"] + (" " + String(Dados.tabela("elementos")["arma"]["nome"][item["elemento"]]) if item.has("elemento") else "")


## "Lavrado, Poder 17"
static func grau(item: Dictionary) -> String:
	return "%s, Poder %d" % [raridade(item), int(item["poder"])]


static func raridade(item: Dictionary) -> String:
	return _r()["itens"]["raridades"][item["raridade"]]["nome"]


static func cor(item: Dictionary) -> Color:
	return Color(String(_r()["itens"]["raridades"][item["raridade"]]["cor"]))


## Uma linha por atributo, o fixo primeiro.
static func linhas(item: Dictionary) -> Array[String]:
	var saida: Array[String] = []
	for campo: String in (item["fixa"] as Dictionary).keys() + (item["extras"] as Dictionary).keys().filter(func(c: String) -> bool: return not item["fixa"].has(c)):
		if TEXTOS.has(campo):
			saida.append(TEXTOS[campo] % numero(valor(item, campo)))
	if item.has("elemento"):
		saida.append(DO_ELEMENTO[item["elemento"]])
	if DO_TIPO.has(tipo(item)):
		saida.append(DO_TIPO[tipo(item)])
	return saida


## "12", ou "3,4" quando há meio.
static func numero(v: float) -> String:
	var redondo := snappedf(v, 0.1)
	return str(roundi(redondo)) if is_equal_approx(redondo, roundf(redondo)) else ("%.1f" % redondo).replace(".", ",")


## O que veio do arquivo salvo é mesmo uma peça?
static func serve(item: Variant) -> bool:
	return item is Dictionary and item.get("encaixe") in ENCAIXES and _r()["itens"]["raridades"].has(item.get("raridade", "")) \
		and familias(item["encaixe"]).has(item.get("familia", "")) and (item.get("poder") is float or item.get("poder") is int) \
		and int(item["poder"]) >= int(_r()["itens"]["poder"]["de"]) and int(item["poder"]) <= int(_r()["itens"]["poder"]["ate"]) \
		and item.get("fixa") is Dictionary and item.get("extras") is Dictionary \
		and (not item.has("elemento") or (Dados.tabela("elementos")["elementos"] as Dictionary).has(item["elemento"]))


## A peça de um jogo salvo antes do Poder (nível 1 a 6, linha, tipo), com os mesmos números. A que não se entende volta como veio.
static func de_nivel(velha: Dictionary) -> Dictionary:
	var n: Variant = velha.get("nivel")
	var e: Variant = velha.get("encaixe")
	if e not in ENCAIXES or not (n is float or n is int) or velha.get("tipo", "cajado") not in ["cajado", "pa"] or not velha.get("extras") is Dictionary:
		return velha
	var t: Dictionary = Dados.tabela("familias")["de_nivel"]
	var qual := "arma" if e == "arma" else "armadura"
	if not t[qual].has(str(int(n))):
		return velha
	var da_familia: String = t[qual][str(int(n))]
	if velha.get("tipo") == "pa":
		da_familia = t["arma_pa"]
	elif velha.get("linha") == "b":
		da_familia = t[qual + "_b"]
	var nova := velha.merged(feita(e, int(n) * 10, da_familia, str(velha.get("raridade", "")), velha["extras"]), true)
	for campo: String in ["nivel", "linha", "tipo"]:
		nova.erase(campo)
	return nova


static func _r() -> Dictionary:
	return Dados.tabela("rpg")
