class_name Oficina
extends RefCounted
## O que Rui faz: desmanchar, melhorar e trocar uma linha. Nada falha e nada muda a cara da peça.
## A peça melhorada guarda `de` = {poder, fixa, extras}, como nasceu, e os números de agora saem sempre daí: o arredondamento nunca se junta.

## O maior Poder a que se melhora: o do maior Tormento que ele abriu, esteja ligado ou não.
static func teto(heroi: Heroi) -> int:
	return Dificuldade.teto_do_poder(Dificuldade.do_degrau(heroi.degrau_aberto()))


# --- desmanchar ---

static func desmanchar(heroi: Heroi, item: Dictionary) -> int:
	var rende := Precos.desmancha(item)
	if not heroi.tirar(item):
		return 0
	_guardar_no_livro(heroi, item)
	heroi.ganhar_ferro(rende)
	return rende


## Todas as da bolsa até esta raridade e as marcadas para sucata, menos as trancadas. Devolve o Ferro que deram.
static func desmanchar_ate(heroi: Heroi, raridade: String) -> int:
	var rende := 0
	for item in heroi.soltas_ate(raridade, true):
		rende += desmanchar(heroi, item)
	return rende


# --- melhorar ---

## O que impede de melhorar, sem falar de preço: "" = nada.
static func parada(heroi: Heroi, item: Dictionary) -> String:
	if int(item["poder"]) >= teto(heroi):
		return "Já está no teto: Poder %d" % teto(heroi)
	if int(item.get("melhorias", 0)) >= int(_r()["melhorar"]["vezes"]):
		return "Já foi melhorada %d vezes" % int(_r()["melhorar"]["vezes"])
	return ""


static func poder_seguinte(heroi: Heroi, item: Dictionary) -> int:
	return mini(int(item["poder"]) + int(_r()["melhorar"]["poder"]), teto(heroi))


static func pode_melhorar(heroi: Heroi, item: Dictionary) -> bool:
	var p := Precos.melhorar(item)
	return parada(heroi, item) == "" and heroi.pode_pagar(p.x, p.y)


static func melhorar(heroi: Heroi, item: Dictionary) -> bool:
	var p := Precos.melhorar(item)
	if parada(heroi, item) != "" or not heroi.pagar(p.x, p.y):
		return false
	item["de"] = nascenca(item)
	item["melhorias"] = int(item.get("melhorias", 0)) + 1
	item["ferro"] = int(item.get("ferro", 0)) + p.y
	_refazer(item, poder_seguinte(heroi, item))
	heroi.mudou.emit()
	return true


## A peça como ficaria depois da próxima melhoria (a tela mostra os dois números).
static func melhorada(heroi: Heroi, item: Dictionary) -> Dictionary:
	var nova := item.duplicate(true)
	nova["de"] = nascenca(item)
	_refazer(nova, poder_seguinte(heroi, item))
	return nova


## Como ela nasceu. A que nunca passou pelo Ferreiro é o que tem.
static func nascenca(item: Dictionary) -> Dictionary:
	if item.get("de") is Dictionary and (item["de"] as Dictionary).has_all(["poder", "fixa", "extras"]):
		return item["de"]
	return {"poder": int(item["poder"]), "fixa": (item["fixa"] as Dictionary).duplicate(), "extras": (item["extras"] as Dictionary).duplicate()}


static func _refazer(item: Dictionary, poder: int) -> void:
	var de: Dictionary = item["de"]
	item["poder"] = poder
	for monte: String in ["fixa", "extras"]:
		var novas := {}
		for campo: String in de[monte]:
			novas[campo] = _no_poder(campo, float(de[monte][campo]), int(de["poder"]), poder, monte == "fixa")
		item[monte] = novas


static func _no_poder(campo: String, v: float, de: int, para: int, fixa: bool) -> float:
	if de == para or not (Dados.tabela("pecas")["linhas"] as Dictionary).has(campo):
		return v
	return Itens.arredondar(campo, v * (float(para) / de if fixa else (0.6 + 0.02 * para) / (0.6 + 0.02 * de)))


# --- gravar um poder ---

static func _guardar_no_livro(heroi: Heroi, item: Dictionary) -> bool:
	return item.has("poder_lendario") and heroi.aprender(Poderes.da_peca(item), Poderes.sorte_da_peca(item))


## Aceita ser gravada, seja qual for o poder?
static func aceita_poder(item: Dictionary) -> bool:
	return item["raridade"] in Dados.tabela("poderes")["gravar"]["em"]


## Os poderes do Livro que vão nesta peça.
static func do_livro_para(heroi: Heroi, item: Dictionary) -> Array:
	return Poderes.itens().keys().filter(func(id: String) -> bool: return heroi.livro.has(id) and Poderes.cabe(id, item["encaixe"]))


## O que impede de gravar este poder nesta peça, sem falar de preço: "" = nada.
static func porque_nao_grava(heroi: Heroi, item: Dictionary, id: String) -> String:
	if not aceita_poder(item):
		return "Só em peça Rara ou Lendária"
	if not heroi.livro.has(id):
		return "Ainda não está no Livro"
	if not Poderes.cabe(id, item["encaixe"]):
		return "Não vai nesta peça"
	if Poderes.da_peca(item) == id and Poderes.sorte_da_peca(item) >= float(heroi.livro[id]):
		return "Já está aqui"
	return ""


static func pode_gravar(heroi: Heroi, item: Dictionary, id: String) -> bool:
	var p := Precos.gravar(item)
	return porque_nao_grava(heroi, item, id) == "" and heroi.pode_pagar(p.x, p.y)


## O poder do Livro passa para a peça, e o que ela tinha vai para o Livro. A Rara fica Lendária na cor e no nome; os preços dela não mudam.
static func gravar(heroi: Heroi, item: Dictionary, id: String) -> bool:
	var p := Precos.gravar(item)
	if porque_nao_grava(heroi, item, id) != "" or not heroi.pagar(p.x, p.y):
		return false
	_guardar_no_livro(heroi, item)
	if item["raridade"] != Dados.tabela("poderes")["gravar"]["fica"]:
		item["nasceu"] = item["raridade"]
		item["raridade"] = Dados.tabela("poderes")["gravar"]["fica"]
	Poderes.por(item, id, float(heroi.livro[id]))
	heroi.mudou.emit()
	return true


## Por onde ele começa a Gravar: [peça sem poder, poder do Livro que serve à barra], e com que pagar. A vestida de mais Poder primeiro. [] = ainda não há.
static func primeira_gravacao(heroi: Heroi) -> Array:
	var vestidos := heroi.poderes_vestidos()
	for monte: Array in [heroi.equipado.values(), heroi.bolsa.duplicate()]:
		monte.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return int(a["poder"]) > int(b["poder"]))
		for item: Dictionary in monte:
			if Poderes.da_peca(item) != "":
				continue
			for id: String in do_livro_para(heroi, item):
				if heroi.serve_o_poder(id) and not vestidos.has(id) and pode_gravar(heroi, item, id):
					return [item, id]
	return []


# --- trocar linha ---

## As linhas que se podem trocar nesta peça: as sorteadas; depois da primeira vez, só a mesma.
static func trocaveis(item: Dictionary) -> Array[String]:
	var saida: Array[String] = []
	var so: String = item.get("linha_trocada", "")
	for campo: String in item["extras"]:
		if (Dados.tabela("pecas")["linhas"] as Dictionary).has(campo) and (so == "" or not item["extras"].has(so) or campo == so):
			saida.append(campo)
	return saida


## As linhas pagas e ainda por escolher: [[campo, valor de nascença]...]. A peça leva-as consigo, e o save também.
static func a_escolher(item: Dictionary) -> Array:
	return item["a_escolher"] if item.get("a_escolher") is Array else []


static func pode_trocar(heroi: Heroi, item: Dictionary, campo: String) -> bool:
	var p := Precos.trocar(item)
	return campo in trocaveis(item) and a_escolher(item).is_empty() and heroi.pode_pagar(p.x, p.y)


## Paga e sorteia. Quem chama salva antes de mostrar.
static func pagar_troca(heroi: Heroi, item: Dictionary, campo: String, acaso: int) -> bool:
	var p := Precos.trocar(item)
	if not pode_trocar(heroi, item, campo) or not heroi.pagar(p.x, p.y):
		return false
	var de := nascenca(item)
	item["de"] = de
	item["trocas"] = int(item.get("trocas", 0)) + 1
	item["linha_trocada"] = campo
	var sorte := RandomNumberGenerator.new()
	sorte.seed = hash([acaso, heroi.ouro, heroi.ferro, item["trocas"], item["extras"]])
	var cabem := Itens.linhas_de(item["encaixe"]).filter(func(k: String) -> bool: return k == campo or not (item["extras"] as Dictionary).has(k))
	var tres: Array = []
	for i in mini(int(_r()["trocar_linha"]["mostra"]), cabem.size()):
		var qual: String = cabem.pop_at(sorte.randi() % cabem.size())
		var valor := Itens.sortear_linha(sorte, qual, int(de["poder"]), Itens.nascida(item))
		for vez in 20:  # a mesma linha tem de vir com outro número: a antiga já está à escolha
			if qual != campo or not is_equal_approx(valor, float(de["extras"][campo])):
				break
			valor = Itens.sortear_linha(sorte, qual, int(de["poder"]), Itens.nascida(item))
		tres.append([qual, valor])
	item["a_escolher"] = tres
	heroi.mudou.emit()
	return true


## Quanto a linha à espera vale no Poder de agora.
static func valor_agora(item: Dictionary, nova: Array) -> float:
	return _no_poder(nova[0], float(nova[1]), int(nascenca(item)["poder"]), int(item["poder"]), false)


## Fica com uma das três, ou com a antiga (-1).
static func escolher(heroi: Heroi, item: Dictionary, qual: int) -> void:
	var tres := a_escolher(item)
	item.erase("a_escolher")
	if qual >= 0 and qual < tres.size():
		var velho: String = item["linha_trocada"]
		var novas := {}
		for campo: String in item["de"]["extras"]:  # no lugar da antiga, para a ordem das linhas não mudar
			if campo == velho:
				novas[tres[qual][0]] = float(tres[qual][1])
			else:
				novas[campo] = item["de"]["extras"][campo]
		item["de"]["extras"] = novas
		item["linha_trocada"] = tres[qual][0]
		_refazer(item, int(item["poder"]))
	heroi.mudou.emit()


static func _r() -> Dictionary:
	return Dados.tabela("ouro")
