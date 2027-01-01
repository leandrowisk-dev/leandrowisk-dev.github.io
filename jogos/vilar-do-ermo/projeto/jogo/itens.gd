class_name Itens
extends RefCounted
## Peças: sorteio, nome, texto e valor. Uma peça é só um dicionário {encaixe, familia, poder, raridade, fixa, extras, elemento, trancada, sucata}.
## `familia` diz o nome, o visual e, na arma, o tipo de golpe (dados/familias.json). `poder` vai de 10 a 60 e não muda o visual.
## `fixa` e `extras` guardam os números já arredondados: são os que valem e os que se mostram. Só o Ferreiro lhes mexe (`Oficina`), que
## junta à peça {de, melhorias, ferro, trocas, linha_trocada, a_escolher}. O que falta ali vale zero, e `de`, o que ela tem.

const ENCAIXES: Array[String] = ["arma", "cabeca", "peito", "bracos", "pernas", "pes"]
const DO_ELEMENTO := {"fogo": "O 2º golpe queima", "frio": "O 2º golpe atrasa"}
const DO_TIPO := {"pa": "Lenta: 2 pancadas atordoam", "tenebrario": "Sete golpes acendem 7 velas; o 8º apaga-as em volta, com o dobro",
	"varinha": "+10% de crítico no golpe. O 4º tiro atravessa 3 e deixa-os Vulneráveis"}
## Quem sorteia sem dizer quantas cidades já tomou recebe de tudo.
const COM_TODAS := 99

## O maior Poder que cai para um herói deste nível, nesta dificuldade.
static func teto_da_queda(nivel: int, dificuldade := "") -> int:
	return _poder_no_nivel("queda", nivel, dificuldade)


static func _poder_no_nivel(o_que: String, nivel: int, dificuldade: String) -> int:
	if Dificuldade.e_tormento(dificuldade):  # quem lá chega já passou da tabela dos níveis
		return Dificuldade.teto_do_poder(dificuldade)
	var t: Dictionary = _r()["quedas"]["poder_por_nivel"]
	var linhas: Array = t[dificuldade if t.has(dificuldade) else Dificuldade.padrao()][o_que]
	var poder := 0
	for l: Array in linhas:
		if nivel >= int(l[0]):
			poder = int(l[1])
	return mini(poder, int(_r()["itens"]["poder"]["maximo_no_normal"]))


## Qualquer número nos 10 abaixo do teto, e em Tormento nunca abaixo do teto do Normal. Não gasta o sorteio do jogo.
static func poder_da_queda(sorte: RandomNumberGenerator, nivel: int, dificuldade := "") -> int:
	var r: Dictionary = _r()["itens"]["poder"]
	return maxi(teto_da_queda(nivel, dificuldade) - int(_a_parte(sorte, "poder") * int(r["cai_ate_abaixo"])), int(Dificuldade.de(dificuldade)["poder"]["ao_menos"]) if Dificuldade.e_tormento(dificuldade) else int(r["de"]))


## `cidades` = quantas já tomou: há armaduras que só caem depois da primeira. `dificuldade` = a que manda nas chances de cada raridade.
static func sortear(sorte: RandomNumberGenerator, poder: int, minima := "comum", encaixe := "", cidades := COM_TODAS, dificuldade := "") -> Dictionary:
	var onde := encaixe if encaixe != "" else ENCAIXES[sorte.randi() % ENCAIXES.size()]
	return de_raridade(sorte, onde, poder, _raridade(sorte, minima, dificuldade), "", cidades)


## Uma peça sorteada, com encaixe e raridade certos. Sem `da_familia`, uma das que caem.
static func de_raridade(sorte: RandomNumberGenerator, onde: String, poder: int, rara: String, da_familia := "", cidades := COM_TODAS) -> Dictionary:
	var regra: Dictionary = _p()["raridades"][rara]
	var extras := {}
	var todas := linhas_de(onde)
	for i in int(regra["linhas"]):
		var qual: String = todas.pop_at(sorte.randi() % todas.size())
		extras[qual] = sortear_linha(sorte, qual, poder, rara)
	var da_fixa: Array = _p()["sorte_da_linha_fixa"]
	var item := feita(onde, poder, da_familia if da_familia != "" else _familia(sorte, onde, cidades), rara, extras, lerpf(da_fixa[0], da_fixa[1], _a_parte(sorte, "fixa")))
	var r: Dictionary = Dados.tabela("elementos")["arma"]
	if onde == "arma" and _a_parte(sorte, "elemento") < float(r["chance"]):
		item["elemento"] = r["um_de"][int(_a_parte(sorte, "qual") * (r["um_de"] as Array).size())]
	return item


## As linhas que podem sair num encaixe.
static func linhas_de(encaixe: String) -> Array:
	return (_p()["linhas"] as Dictionary).keys().filter(func(k: String) -> bool: return encaixe in _p()["linhas"][k].get("sai_em", []))


static func sortear_linha(sorte: RandomNumberGenerator, qual: String, poder: int, rara: String) -> float:
	var entre := faixa(qual, poder)
	return arredondar(qual, lerpf(entre.x, entre.y, sorte.randf_range(float(_p()["raridades"][rara]["sorte_minima"]), 1.0)))


## Uma peça com estes dados e as linhas fixas da família dela. `sorte` = de 0,9 a 1,1; a armadura não varia.
static func feita(encaixe: String, poder: int, da_familia: String, rara := "comum", extras := {}, sorte := 1.0) -> Dictionary:
	var do_encaixe: Dictionary = {} if encaixe == "arma" else _p()["fixas"][encaixe]
	var propria := encaixe == "arma" or (_p()["fixas_de"] as Dictionary).has(da_familia)
	var linha_dela: Dictionary = do_encaixe
	if propria:
		linha_dela = familias(encaixe)[da_familia]["linha"] if encaixe == "arma" else _p()["fixas_de"][da_familia][encaixe]
	var da_peca := {}
	for campo: String in linha_dela:
		da_peca[campo] = float(linha_dela[campo]) * (sorte if propria or campo != "armadura" else 1.0)
	if propria and do_encaixe.has("armadura"):  # o Arreio dá armadura por ser peito e por ser Arreio: soma
		da_peca["armadura"] = float(da_peca.get("armadura", 0.0)) + float(do_encaixe["armadura"])
	var fixa := {}
	for campo: String in da_peca:
		fixa[campo] = arredondar(campo, float(da_peca[campo]) * poder / 10.0)
	return {"encaixe": encaixe, "familia": da_familia, "poder": poder, "raridade": rara, "fixa": fixa, "extras": extras}


## Entre que números esta linha pode sair numa peça deste Poder.
static func faixa(campo: String, poder: int) -> Vector2:
	var f: Array = _p()["linhas"][campo]["faixa"]
	return Vector2(f[0], f[1]) * (0.6 + 0.02 * poder)


## Com as casas da linha, e nunca zero.
static func arredondar(campo: String, v: float) -> float:
	var passo := pow(10.0, -int(_p()["linhas"][campo]["casas"]))
	return maxf(snappedf(v, passo), passo)


## Uma das famílias que caem neste encaixe. Na arma, primeiro se é pá ou varinha; o Tenebrário sai entre os cajados.
static func _familia(sorte: RandomNumberGenerator, encaixe: String, cidades: int) -> String:
	var todas := familias(encaixe)
	var r: Dictionary = Dados.tabela("elementos")["arma"]
	var x := _a_parte(sorte, "pa")
	var de_que := "pa" if x < float(r["parte_de_pa"]) else ("varinha" if x < float(r["parte_de_pa"]) + float(r["parte_de_varinha"]) else "")
	var caem := que_caem(encaixe, cidades).filter(func(id: String) -> bool: return encaixe != "arma" or (String(todas[id]["tipo"]) if todas[id]["tipo"] in ["pa", "varinha"] else "") == de_que)
	return caem[int(_a_parte(sorte, "familia") * caem.size())]


## As famílias deste encaixe que já caem para quem tomou estas cidades.
static func que_caem(encaixe: String, cidades: int) -> Array:
	var todas := familias(encaixe)
	return todas.keys().filter(func(id: String) -> bool: return todas[id]["cai"] and cidades >= int(todas[id].get("desde_cidades", 0)))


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
		var item := sortear(sorte, poder, "magico", "arma")
		while item["raridade"] != r["oferta_raridade"]:
			item = sortear(sorte, poder, "magico", "arma")
		if tipo(item) != "cajado":
			item["familia"] = r["oferta_familia"]
		item["elemento"] = e
		saida.append(item)
	return saida


## O Poder das peças do prêmio de uma cidade. As peças são de `Premios`.
static func poder_do_premio(nivel: int, dificuldade := "") -> int:
	return _poder_no_nivel("premio", nivel, dificuldade)


## A chance de cada raridade numa peça sorteada, da mais comum à mais rara. A primeira fica com o que as outras deixam.
static func chances(dificuldade := "") -> Dictionary:
	var todas: Dictionary = _p()["raridades"]
	var dela: Dictionary = Dificuldade.de(dificuldade).get("chances", {})
	var saida := {}
	var resto := 1.0
	for i in range(1, todas.size()):
		var qual: String = todas.keys()[i]
		saida[qual] = float(dela.get(qual, todas[qual]["chance"]))
		resto -= float(saida[qual])
	return {todas.keys()[0]: resto}.merged(saida)


static func _raridade(sorte: RandomNumberGenerator, minima: String, dificuldade := "") -> String:
	var todas := chances(dificuldade)
	var nomes := todas.keys()
	var x := sorte.randf()
	for i in nomes.size():
		x -= float(todas[nomes[i]])
		if x <= 0.0:
			return nomes[maxi(i, nomes.find(minima))]
	return minima


## Quanto a peça dá num campo: a linha fixa e as sorteadas.
static func valor(item: Dictionary, campo: String) -> float:
	return float((item["fixa"] as Dictionary).get(campo, 0.0)) + float((item["extras"] as Dictionary).get(campo, 0.0))


## A raridade com que nasceu: a Rara gravada tem cor e nome de Lendária, mas os preços continuam os de Rara.
static func nascida(item: Dictionary) -> String:
	return item.get("nasceu", item["raridade"])


## Trancada, não se vende nem se desmancha.
static func trancada(item: Dictionary) -> bool:
	return item.get("trancada", false) == true


## Marcada para o malho: o botão de muitas do Ferreiro leva-a, seja de que raridade for.
static func e_sucata(item: Dictionary) -> bool:
	return item.get("sucata", false) == true


## "Lanterna dos Mortos", "Pá de Coveiro de geada", "Capuz do Copista".
static func nome(item: Dictionary) -> String:
	var f := _da_familia(item)
	if item["encaixe"] != "arma":
		return "%s %s" % [f["pecas"][item["encaixe"]], f["de"]]
	return f["nome"] + (" " + String(Dados.tabela("elementos")["arma"]["nome"][item["elemento"]]) if item.has("elemento") else "")


## "Raro, Poder 17"
static func grau(item: Dictionary) -> String:
	return "%s, Poder %d" % [raridade(item), int(item["poder"])]


static func raridade(item: Dictionary) -> String:
	return _p()["raridades"][item["raridade"]]["nome"]


## Quantos degraus acima de Comum.
static func pontos(item: Dictionary) -> int:
	return int(_p()["raridades"][item["raridade"]]["pontos"])


static func cor(item: Dictionary) -> Color:
	return Color(String(_p()["raridades"][item["raridade"]]["cor"]))


## O que a peça diz de si: a linha fixa, as sorteadas (com a faixa de onde saíram, se `com_faixa`), o elemento e o jeito de bater.
static func linhas(item: Dictionary, com_faixa := false) -> Array[String]:
	var saida: Array[String] = []
	for campo: String in item["fixa"]:
		if _p()["linhas"].has(campo):
			saida.append(linha(campo, item["fixa"][campo]))
	for campo: String in item["extras"]:
		if _p()["linhas"].has(campo):
			saida.append(linha(campo, item["extras"][campo]))
			if com_faixa and _p()["linhas"][campo].has("faixa"):
				var f := faixa(campo, int(item["poder"]))
				saida[-1] += " (%s a %s)" % [numero(arredondar(campo, f.x)), numero(arredondar(campo, f.y))]
	if item.has("elemento"):
		saida.append(DO_ELEMENTO[item["elemento"]])
	if DO_TIPO.has(tipo(item)):
		saida.append(DO_TIPO[tipo(item)])
	return saida


## O mesmo para se ler de relance: [["+18%", "Dano"], ["", "O 2º golpe queima"]]. A linha fixa e a sorteada do mesmo efeito vão somadas.
static func pares(item: Dictionary) -> Array[Array]:
	var soma := {}
	for grupo: String in ["fixa", "extras"]:
		for campo: String in item[grupo]:
			if _p()["linhas"].has(campo):
				soma[campo] = float(soma.get(campo, 0.0)) + float(item[grupo][campo])
	var saida: Array[Array] = []
	for campo: String in soma:
		saida.append(par(campo, soma[campo]))
	if item.has("elemento"):
		saida.append(["", DO_ELEMENTO[item["elemento"]]])
	if DO_TIPO.has(tipo(item)):
		saida.append(["", DO_TIPO[tipo(item)]])
	return saida


## ["+18%", "Dano"]
static func par(campo: String, v: float) -> Array:
	var texto := linha(campo, v)
	var corte := texto.find(" ")
	var que := texto.substr(corte + 1).trim_prefix("de ").trim_prefix("do ")
	return [texto.left(corte), que.left(1).to_upper() + que.substr(1)]


## "+6% de dano"
static func linha(campo: String, v: float) -> String:
	return String(_p()["linhas"][campo]["texto"]).format({"v": numero(v)})


## "12", ou "3,4" quando há meio.
static func numero(v: float) -> String:
	var redondo := snappedf(v, 0.1)
	return str(roundi(redondo)) if is_equal_approx(redondo, roundf(redondo)) else ("%.1f" % redondo).replace(".", ",")


## O que veio do arquivo salvo é mesmo uma peça?
static func serve(item: Variant) -> bool:
	return item is Dictionary and item.get("encaixe") in ENCAIXES and _p()["raridades"].has(item.get("raridade", "")) \
		and familias(item["encaixe"]).has(item.get("familia", "")) and (item.get("poder") is float or item.get("poder") is int) \
		and int(item["poder"]) >= int(_r()["itens"]["poder"]["de"]) and int(item["poder"]) <= int(_r()["itens"]["poder"]["ate"]) \
		and item.get("fixa") is Dictionary and item.get("extras") is Dictionary \
		and (not item.has("poder_lendario") or item["poder_lendario"] is Dictionary and (Dados.tabela("poderes")["itens"] as Dictionary).has(item["poder_lendario"].get("id")) \
			and (item["poder_lendario"].get("sorte") is float or item["poder_lendario"].get("sorte") is int)) \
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
	var fixa: Array = t["fixa"][e]
	var nova := velha.merged({"familia": da_familia, "poder": int(n) * 10, "raridade": str(velha.get("raridade", "")),
		"fixa": {fixa[0]: snappedf(float(fixa[1]) * int(n), pow(10.0, -int(fixa[2])))}}, true)
	for campo: String in ["nivel", "linha", "tipo"]:
		nova.erase(campo)
	return nova


## A peça de um jogo salvo antes das linhas de agora: raridade e linhas com os nomes novos, os mesmos números. Só a cura por queda
## vira Roubo de vida, com o valor do meio da faixa para o Poder dela.
static func de_linhas_velhas(velha: Dictionary) -> Dictionary:
	var g: Dictionary = _p()["guardada"]
	if g["raridades"].has(velha.get("raridade")):
		velha["raridade"] = g["raridades"][velha["raridade"]]
	for monte: String in ["fixa", "extras"]:
		if not velha.get(monte) is Dictionary:
			continue
		var novas := {}
		for campo: Variant in velha[monte]:
			if g["convertidas"].has(campo):
				var v := faixa(g["convertidas"][campo], int(velha["poder"])) if velha.get("poder") is float or velha.get("poder") is int else Vector2.ZERO
				novas[g["convertidas"][campo]] = arredondar(g["convertidas"][campo], (v.x + v.y) / 2.0)
			else:
				novas[g["linhas"].get(campo, campo)] = velha[monte][campo]
		velha[monte] = novas
	return velha


static func _p() -> Dictionary:
	return Dados.tabela("pecas")


static func _r() -> Dictionary:
	return Dados.tabela("rpg")
