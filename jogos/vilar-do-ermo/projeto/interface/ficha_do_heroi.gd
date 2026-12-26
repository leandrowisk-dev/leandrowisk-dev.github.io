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
var _muda := TextoDaPeca.novo_muda()
var _moedas := Moedas.new()
var _bolsa := VBoxContainer.new()
var _vestidas: Dictionary = {}
var _celas: Array[CelaDeItem] = []
var _grade_corpo := GridContainer.new()
var _grade := GridContainer.new()
var _nome := Estilo.rotulo("", 28)
var _texto := Estilo.rotulo("", 24, Estilo.TEXTO_FRACO)
## O poder lendário da peça.
var _poder := Estilo.rotulo("", 23)
## O que três da mesma armadura dão.
var _junto := Estilo.rotulo("", 23, Estilo.TEXTO_FRACO)
## Tudo o que se diz da peça por baixo do nome. O que não cabe rola: a letra não encolhe.
var _rolo := Rolo.new()
var _vestir: BotaoToque
var _trancar: BotaoToque
## A largura de cada coisa da linha de cima, deitado. Em pé, encolhem juntas.
var _no_alto: Dictionary = {}
var _escolha := -1
var _do_corpo := ""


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
		var b := botao(aba, 27, Vector2(116, 76), aba == "Bolsa")
		b.name = "Aba " + aba
		b.tocado.connect(mostrar_aba.bind(aba))
		_abas[aba] = b
		topo.add_child(b)
	_para_arvore = botao("Árvore", 27, Vector2(172, 76))
	_para_arvore.name = "Aba Árvore"
	_para_arvore.tocado.connect(func() -> void: pediu_arvore.emit())
	topo.add_child(_para_arvore)
	var vao := Control.new()
	vao.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	topo.add_child(vao)
	topo.add_child(_moedas)
	var fechar := botao("Fechar", 27, Vector2(120, 76))
	fechar.tocado.connect(func() -> void: fechou.emit())
	topo.add_child(fechar)
	for b: Button in [_abas["Bolsa"], _abas["Herói"], _para_arvore, fechar]:
		b.clip_text = true  # a largura é a do lugar; `caber` encolhe a letra
		b.resized.connect(Estilo.caber.bind(b))
	_no_alto = {_abas["Bolsa"]: 116.0, _abas["Herói"]: 116.0, _para_arvore: 180.0, fechar: 120.0, _moedas: Moedas.LADO.x}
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
	for e in Itens.ENCAIXES:
		var c := CelaDeItem.new("Vestida " + NOMES_DE_ENCAIXE[e])
		c.encaixe = e
		c.tocado.connect(_tocar_no_corpo.bind(e))
		_vestidas[e] = c
		_grade_corpo.add_child(c)
	for i in int(Dados.tabela("ouro")["bolsa"]):
		var c := CelaDeItem.new("Peça %d" % (i + 1))
		c.tocado.connect(_tocar_na_bolsa.bind(i))
		_celas.append(c)
		_grade.add_child(c)
	FolhaDeCelas.juntar(_celas + Array(_vestidas.values(), TYPE_OBJECT, &"Button", CelaDeItem))
	var baixo := HBoxContainer.new()
	baixo.add_theme_constant_override("separation", 12)
	_bolsa.add_child(baixo)
	var textos := VBoxContainer.new()
	textos.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	textos.add_theme_constant_override("separation", 0)
	baixo.add_child(textos)
	_nome.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	textos.add_child(_nome)
	textos.add_child(_rolo)
	_poder.name = "Poder"
	for l: Control in [_poder, _texto, _muda, _junto]:  # o que decide primeiro
		if l is Label:
			(l as Label).autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		_rolo.dentro.add_child(l)
	var acoes := VBoxContainer.new()
	acoes.add_theme_constant_override("separation", 8)
	baixo.add_child(acoes)
	_vestir = botao("Vestir", 28, Vector2(230, 80), true)
	_vestir.tocado.connect(vestir_escolhida)
	acoes.add_child(_vestir)
	_trancar = botao("Trancar", 24, Vector2(230, 64))
	_trancar.name = "Trancar"
	_trancar.tocado.connect(_trancar_escolhida)
	acoes.add_child(_trancar)
	_rolo.por_botao_em(acoes)
	baixo.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_bolsa.size_flags_vertical = Control.SIZE_EXPAND_FILL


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


func _escolhida() -> Dictionary:
	return heroi.bolsa[_escolha] if _escolha >= 0 else heroi.equipado.get(_do_corpo, {})


## Trancada, não se vende nem se desmancha: nem pelos botões de muitas.
func _trancar_escolhida() -> void:
	var item := _escolhida()
	if item.is_empty():
		return
	heroi.trancar(item, not Itens.trancada(item))
	Som.tocar("machado_preso", -8.0)
	atualizar()


func atualizar() -> void:
	_moedas.por(heroi)
	_para_arvore.text = "Árvore" if heroi.pontos == 0 else "Árvore (+%d)" % heroi.pontos
	Estilo.caber(_para_arvore)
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
	var item := _escolhida()
	_vestir.disabled = _escolha < 0
	_trancar.disabled = item.is_empty()
	_trancar.text = "Destrancar" if Itens.trancada(item) else "Trancar"
	_rolo.ao_alto()
	_muda.visible = _escolha >= 0
	TextoDaPeca.mudancas(_muda, heroi, item)
	TextoDaPeca.por_junto(_junto, heroi, item)
	TextoDaPeca.por_poder(_poder, heroi, item)
	if item.is_empty():
		_nome.text = "Toque numa peça" if not heroi.bolsa.is_empty() else "A bolsa está vazia"
		_nome.add_theme_color_override("font_color", Estilo.TEXTO)
		_texto.text = "Peças caem de quem morre, dos baús e das cidades tomadas."
		return
	TextoDaPeca.por_nome(_nome, item)
	_texto.text = TextoDaPeca.das_linhas(item)


func _arrumar() -> void:
	const M := 16.0
	for c: Control in _no_alto:
		c.custom_minimum_size.x = float(_no_alto[c]) * (0.88 if size.y > size.x else 1.0)
	if size.y > size.x:  # em pé: embaixo, com o Venâncio em cima
		_por_celas(6, 7, 88.0)
		_pagina.colunas(2)
		_quadro.position = Vector2(M, size.y * 0.285)
		_quadro.size = Vector2(size.x - M * 2.0, size.y * 0.715 - M - 20.0)
	else:
		_por_celas(2, 8, 83.0)
		_pagina.colunas(4)
		var larg := clampf(size.x * 0.7, 1004.0, 1020.0)
		_quadro.size = Vector2(larg, size.y - M * 2.0)
		_quadro.position = Vector2(size.x - larg - M, M)


func _por_celas(no_corpo: int, na_bolsa: int, lado: float) -> void:
	_grade_corpo.columns = no_corpo
	_grade.columns = na_bolsa
	for c: CelaDeItem in _vestidas.values() + _celas:
		c.custom_minimum_size = Vector2(lado, lado)
