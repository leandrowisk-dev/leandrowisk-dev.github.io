class_name Arvore
extends RefCounted
## A página do livro onde se gastam os pontos, como está em dados/arvore_livre.json: por habilidade, os graus e três ramos de escolhas;
## à parte, as Especializações. Aqui só se lê, e tudo vira uma lista de nós. Quem tem os nós escritos é o `Heroi`.
## Tipos: "habilidade" (vai à barra), "ultimate" (a Suprema), "molde" (o Golpe e Os mortos se erguem), "ajuste" e "transformacao"
## (escolhas: `de` = a habilidade, `ramo` = uma só por ramo) e "caminho" (Especialização: uma por `familia`).

const RAMOS: Array[String] = ["ajuste_1", "ajuste_2", "transformacao"]
const ESPECIAL := "especial"
const TIPO := {"suprema": "ultimate"}

static var _lido: Dictionary = {}
static var _nos: Dictionary = {}
## {habilidade: {ramo, ou "" = os três: [escolhas]}}: a luta pergunta a cada passo.
static var _por_dono: Dictionary = {}


## {id: nó}, na ordem do livro.
static func itens() -> Dictionary:
	var r := _r()
	if not is_same(r, _lido):
		_lido = r
		_nos = _montar(r)
		_por_dono = {}
		for id: String in _nos:
			if _nos[id].has("ramo"):
				var dela: Dictionary = _por_dono.get_or_add(_nos[id]["de"], {})
				for ramo: String in ["", _nos[id]["ramo"]]:
					(dela.get_or_add(ramo, [] as Array[String]) as Array[String]).append(id)
	return _nos


static func _montar(r: Dictionary) -> Dictionary:
	var saida := {}
	var da_classe: Dictionary = Classe.atual()["habilidades"]
	for id: String in r["especializacoes"]:
		var e: Dictionary = r["especializacoes"][id]
		saida[id] = e.merged({"tipo": "caminho", "galho": ESPECIAL, "graus": 1, "custo": int(r["regras"]["especializacoes"]["custa_pontos"]),
			"nivel": int(r["regras"]["especializacoes"]["niveis"][0])})
	for h: String in r["itens"]:
		var x: Dictionary = r["itens"][h]
		var ficha: Dictionary = da_classe.get(h, {})
		saida[h] = {"nome": x["nome"], "tipo": TIPO.get(x["tipo"], x["tipo"]), "galho": x["grupo"], "nivel": int(x["abre"]), "custo": 1, "simbolo": x["simbolo"],
			"graus": int(r["regras"]["graus_comprados"]), "valores": x["graus"], "gratis": x["gratis"], "diz": x.get("diz", ""), "etiquetas": x["etiquetas"], "funcoes": x["funcoes"],
			"de_peca": int(x.get("graus_de_peca", r["regras"]["graus_de_peca"])),
			"papel": ficha.get("papel", []), "produz": ficha.get("produz", []), "aproveita": ficha.get("aproveita", []), "na_mao": ficha.get("na_mao", "")}
		for ramo: String in RAMOS:
			for e: Dictionary in x["ramos"][ramo]["escolhas"]:
				saida[e["id"]] = e.merged({"tipo": "ajuste" if ramo != "transformacao" else ramo, "ramo": ramo, "de": h, "galho": x["grupo"],
					"graus": 1, "custo": 1, "nivel": maxi(int(x["ramos"][ramo]["abre"]), int(x["abre"]))})
	return saida


static func existe(id: String) -> bool:
	return itens().has(id)


static func item(id: String) -> Dictionary:
	return itens()[id]


## Os grupos, na ordem: as Especializações ficam no fim, com página própria.
static func abas() -> Dictionary:
	return (_r()["grupos"] as Dictionary).merged({ESPECIAL: {"nome": "Especial", "o_que_e": "As Especializações", "simbolo": "suprema"}})


static func regras() -> Dictionary:
	return _r()["regras"]


## O 1º grau vem sem ponto?
static func de_graca(id: String) -> int:
	return 1 if item(id).get("gratis", false) else 0


## O nível em que o nó abre. A escolha abre com o ramo dela, a primeira Especialização no 5.
static func nivel(id: String) -> int:
	return int(item(id)["nivel"])


## O valor de um campo no grau `g` (1 a 5 comprados, 6 com peça).
static func valor(id: String, campo: String, g: int) -> float:
	var v: Array = item(id)["valores"][campo]
	return float(v[clampi(g, 1, v.size()) - 1])


## Os nós de uma aba e de um tipo, na ordem do livro.
static func da_aba(aba: String, tipo: String, de := "") -> Array[String]:
	var saida: Array[String] = []
	for id: String in itens():
		var i := item(id)
		if i["galho"] == aba and i["tipo"] == tipo and (de == "" or i.get("de", "") == de):
			saida.append(id)
	return saida


## As escolhas de uma habilidade; `ramo` "" = os três. Só para ler.
static func escolhas(habilidade: String, ramo := "") -> Array[String]:
	itens()
	return (_por_dono.get(habilidade, {}) as Dictionary).get(ramo, [] as Array[String])


## Os pontos que quem está neste nível já ganhou, gastos ou não.
static func pontos_no(no_nivel: int) -> int:
	var p: Dictionary = regras()["pontos"]
	var n := (no_nivel - 1) * int(p["por_nivel_desde_o_2"])
	for q: float in p["um_a_mais_nos_niveis"]:
		n += int(no_nivel >= int(q))
	return n


## Quantas Especializações cabem neste nível.
static func especializacoes_no(no_nivel: int) -> int:
	return (regras()["especializacoes"]["niveis"] as Array).filter(func(q: float) -> bool: return no_nivel >= int(q)).size()


## Quantas habilidades cabem na barra neste nível.
static func espacos(no_nivel: int) -> int:
	var n := 0
	for e: Dictionary in regras()["espacos"]:
		if no_nivel >= int(e["nivel"]):
			n = int(e["habilidades"])
	return n


static func _r() -> Dictionary:
	return Dados.tabela("arvore_livre")
