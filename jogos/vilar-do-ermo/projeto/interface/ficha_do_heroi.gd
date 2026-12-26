class_name FichaDoHeroi
extends Control
## Tela de personagem: a bolsa com as peças, e o herói com os números dele. O jogo fica parado e o Venâncio aparece ao lado. Os pontos gastam-se na `TelaDaArvore`.

signal fechou
signal pediu_arvore

const NOMES_DE_ENCAIXE := {"arma": "Arma", "cabeca": "Cabeça", "peito": "Peito", "bracos": "Braços", "pernas": "Pernas", "pes": "Pés"}

var heroi: Heroi
var _quadro := PanelContainer.new()
var _coluna := VBoxContainer.new()
var _para_arvore: BotaoToque
var _abas: Dictionary = {}
## A página do herói: os quatro do alto, os primários e as linhas por família.
var _pagina := PaginaDoHeroi.new()
## O que muda se vestir a peça escolhida.
var _muda := RichTextLabel.new()
var _bolsa := VBoxContainer.new()
var _vestidas: Dictionary = {}
var _celas: Array[CelaDeItem] = []
var _grade_corpo := GridContainer.new()
var _grade := GridContainer.new()
var _nome := Estilo.rotulo("", 32)
var _texto := Estilo.rotulo("", 24, Estilo.TEXTO_FRACO)
var _vestir: BotaoToque
var _desfazer: BotaoToque
var _escolha := -1
var _do_corpo := ""
var _r: Dictionary = Dados.tabela("rpg")


func _init() -> void:
	name = "Ficha"
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_quadro.add_theme_stylebox_override("panel", Estilo.caixa(Color(Estilo.FUNDO, 0.95), Estilo.BORDA, 12, 3, 14))
	add_child(_quadro)
	_quadro.add_child(_coluna)
	_coluna.add_theme_constant_override("separation", 10)
	var topo := HBoxContainer.new()
	topo.add_theme_constant_override("separation", 10)
	_coluna.add_child(topo)
	for aba: String in ["Bolsa", "Herói"]:
		var b := botao(aba, 27, Vector2(130, 76), aba == "Bolsa")
		b.name = "Aba " + aba
		b.tocado.connect(mostrar_aba.bind(aba))
		_abas[aba] = b
		topo.add_child(b)
	_para_arvore = botao("Árvore", 27, Vector2(185, 76))
	_para_arvore.name = "Aba Árvore"
	_para_arvore.tocado.connect(func() -> void: pediu_arvore.emit())
	topo.add_child(_para_arvore)
	var vao := Control.new()
	vao.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	topo.add_child(vao)
	var fechar := botao("Fechar", 27, Vector2(120, 76))
	fechar.tocado.connect(func() -> void: fechou.emit())
	topo.add_child(fechar)
	_montar_bolsa()
	_coluna.add_child(_pagina)
	resized.connect(_arrumar)
	hide()


static func botao(texto: String, letra: int, tamanho: Vector2, forte := false) -> BotaoToque:
	var b := BotaoToque.new(texto)
	b.custom_minimum_size = tamanho
	Estilo.por_letra(b, letra)
	pintar(b, forte)
	return b


static func pintar(b: Button, forte: bool) -> void:
	var s := Estilo.caixa(Color(0.42, 0.25, 0.13) if forte else Estilo.FUNDO_CLARO, Estilo.CALOR if forte else Estilo.BORDA, 10, 3, 6)
	for e: String in ["normal", "hover", "pressed", "hover_pressed"]:
		b.add_theme_stylebox_override(e, s)
	b.add_theme_stylebox_override("disabled", Estilo.caixa(Color(0.1, 0.1, 0.11, 0.7), Color(0.3, 0.29, 0.28), 10, 3, 6))


func _montar_bolsa() -> void:
	_coluna.add_child(_bolsa)
	_bolsa.add_theme_constant_override("separation", 8)
	var celas := HFlowContainer.new()
	celas.add_theme_constant_override("h_separation", 26)
	celas.add_theme_constant_override("v_separation", 8)
	_bolsa.add_child(celas)
	for par: Array in [["No corpo", _grade_corpo], ["Na bolsa", _grade]]:
		var c := VBoxContainer.new()
		c.add_child(Estilo.rotulo(par[0], 22, Estilo.TEXTO_FRACO))
		c.add_child(par[1])
		celas.add_child(c)
	for g: GridContainer in [_grade_corpo, _grade]:
		g.add_theme_constant_override("h_separation", 6)
		g.add_theme_constant_override("v_separation", 6)
	_grade_corpo.columns = 3
	for e in Itens.ENCAIXES:
		var c := CelaDeItem.new("Vestida " + NOMES_DE_ENCAIXE[e])
		c.encaixe = e
		c.tocado.connect(_tocar_no_corpo.bind(e))
		_vestidas[e] = c
		_grade_corpo.add_child(c)
	for i in int(_r["bolsa"]["espacos"]):
		var c := CelaDeItem.new("Peça %d" % (i + 1))
		c.tocado.connect(_tocar_na_bolsa.bind(i))
		_celas.append(c)
		_grade.add_child(c)
	var baixo := HBoxContainer.new()
	baixo.add_theme_constant_override("separation", 12)
	_bolsa.add_child(baixo)
	var textos := VBoxContainer.new()
	textos.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	textos.add_theme_constant_override("separation", 0)
	baixo.add_child(textos)
	_nome.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	textos.add_child(_nome)
	_texto.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	textos.add_child(_texto)
	_muda.fit_content = true
	_muda.scroll_active = false
	_muda.mouse_filter = Control.MOUSE_FILTER_IGNORE
	Estilo.por_letra(_muda, 22, "normal_font_size")
	var acoes := VBoxContainer.new()
	acoes.add_theme_constant_override("separation", 8)
	baixo.add_child(acoes)
	_vestir = botao("Vestir", 28, Vector2(230, 80), true)
	_vestir.tocado.connect(vestir_escolhida)
	acoes.add_child(_vestir)
	_desfazer = botao("Desfazer", 22, Vector2(230, 70))
	_desfazer.name = "Desfazer"
	_desfazer.tocado.connect(_desfazer_escolhida)
	acoes.add_child(_desfazer)
	_bolsa.add_child(_muda)


func abrir(quem: Heroi) -> void:
	heroi = quem
	_escolha = -1
	_do_corpo = ""
	if heroi.novas > 0:  # já abre na última que ele apanhou
		_escolha = heroi.bolsa.size() - 1
	heroi.ver_a_bolsa()
	show()
	mostrar_aba("Bolsa")
	for i in 3:  # texto que quebra linha só sabe a altura depois de medido: ajusta de novo
		_arrumar()
		await get_tree().process_frame


func mostrar_aba(qual: String) -> void:
	_bolsa.visible = qual == "Bolsa"
	_pagina.visible = qual == "Herói"
	for a: String in _abas:
		pintar(_abas[a], a == qual)
	atualizar()


func _tocar_na_bolsa(i: int) -> void:
	if i >= heroi.bolsa.size():
		return
	if i == _escolha:
		vestir_escolhida()
		return
	_escolha = i
	_do_corpo = ""
	Som.tocar("toque", -10.0)
	atualizar()


func _tocar_no_corpo(e: String) -> void:
	_escolha = -1
	_do_corpo = e
	Som.tocar("toque", -10.0)
	atualizar()


func vestir_escolhida() -> void:
	if _escolha < 0:
		return
	_do_corpo = heroi.bolsa[_escolha]["encaixe"]
	heroi.vestir(_escolha)
	_escolha = -1
	Som.tocar("vestir", -4.0)
	atualizar()


func _desfazer_escolhida() -> void:
	if _escolha < 0:
		return
	heroi.desfazer(_escolha)
	_escolha = mini(_escolha, heroi.bolsa.size() - 1)
	Som.tocar("ossos", -6.0)
	atualizar()


func atualizar() -> void:
	_para_arvore.text = "Árvore" if heroi.pontos == 0 else "Árvore (+%d)" % heroi.pontos
	_para_arvore.add_theme_color_override("font_color", Estilo.VERDE if heroi.pontos > 0 else Estilo.TEXTO)
	if _pagina.visible:
		_pagina.por(heroi)
		return
	for e: String in _vestidas:
		(_vestidas[e] as CelaDeItem).por(heroi.equipado.get(e, {}), e == _do_corpo)
	for i in _celas.size():
		if i < heroi.bolsa.size():
			_celas[i].por(heroi.bolsa[i], i == _escolha)
		else:
			_celas[i].por({})
	_dizer_a_peca()


func _dizer_a_peca() -> void:
	var item: Dictionary = {}
	if _escolha >= 0:
		item = heroi.bolsa[_escolha]
	elif _do_corpo != "":
		item = heroi.equipado.get(_do_corpo, {})
	_vestir.disabled = _escolha < 0
	_desfazer.disabled = _escolha < 0
	_desfazer.text = "Desfazer" if _escolha < 0 or heroi.no_topo() else "Desfazer: +%d de exp." % Itens.vale_em_xp(item)
	_dizer_o_que_muda(item)
	if item.is_empty():
		_nome.text = "Toque numa peça" if not heroi.bolsa.is_empty() else "A bolsa está vazia"
		_nome.add_theme_color_override("font_color", Estilo.TEXTO)
		_texto.text = "Peças caem de quem morre, dos baús e das cidades tomadas."
		return
	_nome.text = "%s, %s" % [Itens.nome(item), Itens.grau(item)]
	_nome.add_theme_color_override("font_color", Itens.cor(item).lightened(0.15))
	_texto.text = "; ".join(Itens.linhas(item, true))
	Estilo.caber_em(_texto, Vector2(360.0 if size.y > size.x else 540.0, 170.0))  # peça lendária de oito linhas


## Os números da ficha que mudam com a peça escolhida, os do alto primeiro. É a ficha feita duas vezes: não há nota nem seta.
func _dizer_o_que_muda(item: Dictionary) -> void:
	_muda.clear()
	if _escolha < 0:
		return
	var velho: Dictionary = heroi.equipado.get(item["encaixe"], {})
	var no_lugar := "Se vestir" if velho.is_empty() else "Se trocar %s, Poder %d" % [Itens.nome(velho), int(velho["poder"])]
	var mudam := Ficha.mudancas(heroi, item)
	_muda.push_color(Estilo.TEXTO)
	_muda.add_text(no_lugar + (":" if not mudam.is_empty() else ": nada muda"))
	_muda.pop()
	for m in mudam:
		_muda.push_color(Estilo.VERDE if m["fica"] > m["era"] else Estilo.VIDA_BAIXA.lightened(0.25))
		_muda.add_text("    " + Ficha.mudanca_escrita(m).replace(" ", "\u00a0"))  # cada número numa linha só
		_muda.pop()


func _arrumar() -> void:
	const M := 16.0
	if size.y > size.x:  # em pé: embaixo, com o Venâncio em cima
		_grade.columns = 6
		_pagina.colunas(2)
		_quadro.position = Vector2(M, size.y * 0.31)
		_quadro.size = Vector2(size.x - M * 2.0, size.y * 0.69 - M - 20.0)
	else:
		_grade.columns = 6
		_pagina.colunas(4)
		var larg := clampf(size.x * 0.7, 1004.0, 1020.0)
		_quadro.size = Vector2(larg, size.y - M * 2.0)
		_quadro.position = Vector2(size.x - larg - M, M)
