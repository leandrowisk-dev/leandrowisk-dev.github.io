class_name TextoDaPeca
extends RefCounted
## O que qualquer tela diz de uma peça: nome, linhas e o que muda nos números se ele a vestir.

static func novo_muda() -> RichTextLabel:
	var t := RichTextLabel.new()
	t.fit_content = true
	t.scroll_active = false
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	Estilo.por_letra(t, 22, "normal_font_size")
	return t


static func por_nome(l: Label, item: Dictionary) -> void:
	l.text = "%s, %s" % [Itens.nome(item), Itens.grau(item)]
	l.add_theme_color_override("font_color", Itens.cor(item).lightened(0.15))


## "3 peças (com esta, 2): ..." O efeito de três da mesma armadura, e quantas ele tem contando com esta. "" = arma.
static func do_conjunto(heroi: Heroi, item: Dictionary) -> String:
	if item["encaixe"] == "arma":
		return ""
	var tem := heroi.do_conjunto(item["familia"])
	var veste: Dictionary = heroi.equipado.get(item["encaixe"], {})
	if veste.is_empty() or veste["familia"] != item["familia"]:
		tem += 1
	var com: int = Dados.tabela("conjuntos")["pecas"]
	return "%d peças (com esta, %d): %s" % [com, tem, Dados.tabela("pecas")["com_3"][item["familia"]]]


## As linhas da peça e, por baixo, o que três dela dão.
static func das_linhas(heroi: Heroi, item: Dictionary, com_faixa := true) -> String:
	var junto := do_conjunto(heroi, item)
	return "; ".join(Itens.linhas(item, com_faixa)) + ("" if junto == "" else "\n" + junto)


## Os números da ficha que mudam com a peça, os do alto primeiro. É a ficha feita duas vezes: não há nota nem seta.
static func mudancas(em: RichTextLabel, heroi: Heroi, item: Dictionary) -> void:
	em.clear()
	if item.is_empty() or heroi.vestida(item):
		return
	var velho: Dictionary = heroi.equipado.get(item["encaixe"], {})
	var no_lugar := "Se vestir" if velho.is_empty() else "Se trocar %s, Poder %d" % [Itens.nome(velho), int(velho["poder"])]
	var mudam := Ficha.mudancas(heroi, item)
	em.push_color(Estilo.TEXTO)
	em.add_text(no_lugar + (":" if not mudam.is_empty() else ": nada muda"))
	em.pop()
	for m in mudam:
		em.push_color(Estilo.VERDE if m["fica"] > m["era"] else Estilo.VIDA_BAIXA.lightened(0.25))
		em.add_text("    " + Ficha.mudanca_escrita(m).replace(" ", "\u00a0"))  # cada número numa linha só
		em.pop()
