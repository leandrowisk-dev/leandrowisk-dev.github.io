class_name TextoDaPeca
extends RefCounted
## O que qualquer tela diz de uma peça: nome, linhas e o que muda nos números se ele a vestir.

const DO_PODER := Color(1.0, 0.66, 0.3)
const DORME := Color(0.62, 0.6, 0.58)


## [o poder por extenso, a cor]: laranja se trabalha, cinza se dorme (e diz porquê). ["", ...] = a peça não tem poder.
static func do_poder(heroi: Heroi, item: Dictionary, com_faixa := true) -> Array:
	var id := Poderes.da_peca(item)
	if id == "":
		return ["", DO_PODER]
	var sorte := Poderes.sorte_da_peca(item)
	var texto := "%s: %s." % [Poderes.nome(id), Poderes.texto(id, sorte, com_faixa)]
	if not heroi.serve_o_poder(id):
		return ["%s %s." % [texto, heroi.porque_dorme(id)], DORME]
	var tem := heroi.poderes_vestidos()
	if tem.has(id) and not heroi.vestida(item) and Itens.ENCAIXES.any(func(e: String) -> bool: return e != item["encaixe"] and Poderes.da_peca(heroi.equipado.get(e, {})) == id):
		texto += " Já vestido noutra peça: vale uma vez" + (", pelo melhor número." if sorte > float(tem[id]) else ".")
	return [texto, DO_PODER]


static func por_poder(l: Label, heroi: Heroi, item: Dictionary) -> void:
	var t := do_poder(heroi, item) if not item.is_empty() else ["", DO_PODER]
	l.text = t[0]
	l.visible = l.text != ""
	l.add_theme_color_override("font_color", t[1])


## Antes de a perder: a build que a usa. "" = nenhuma.
static func da_build(heroi: Heroi, item: Dictionary) -> String:
	var quais: Array[String] = Builds.com_a_peca(heroi, item)
	return "" if quais.is_empty() else "É da sua build %s." % " e ".join(quais)


## Uma peça num cartão estreito: o que o Livro ganha se a desmanchar. "" = não tem poder.
static func do_livro(heroi: Heroi, item: Dictionary) -> String:
	var id := Poderes.da_peca(item)
	if id == "":
		return ""
	if not heroi.livro.has(id):
		return "Guarda: %s" % Poderes.nome(id)
	return "%s já está no Livro%s" % [Poderes.nome(id), ", e este é melhor" if Poderes.sorte_da_peca(item) > float(heroi.livro[id]) else ""]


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


static func por_junto(l: Label, heroi: Heroi, item: Dictionary) -> void:
	l.text = do_conjunto(heroi, item) if not item.is_empty() else ""
	l.visible = l.text != ""


static func das_linhas(item: Dictionary, com_faixa := true) -> String:
	return "; ".join(Itens.linhas(item, com_faixa))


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
		em.push_color(Estilo.MELHOR if m["fica"] > m["era"] else Estilo.VIDA_BAIXA.lightened(0.25))
		em.add_text("    " + Ficha.mudanca_escrita(m).replace(" ", "\u00a0"))  # cada número numa linha só
		em.pop()
