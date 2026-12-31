class_name FichaDoHeroi
extends Control
## A página Herói do Livro: o muro com ele de pé debaixo do arco, as peças dele nas prateleiras, a bolsa de couro e a peça tocada. Responde a uma pergunta:
## visto isto ou não? A peça tocada já aparece no corpo, e os números dizem o que sobe e o que desce. Tocar nos números de baixo mostra todos.

const NOMES_DE_ENCAIXE := {"arma": "Arma", "cabeca": "Cabeça", "peito": "Peito", "bracos": "Braços", "pernas": "Pernas", "pes": "Pés"}
## As prateleiras na pintura do muro (1280 x 720): três de cada lado do arco, e onde ele pousa os pés.
const NICHOS := {"cabeca": Vector2(446, 230), "peito": Vector2(446, 336), "bracos": Vector2(446, 442), "arma": Vector2(818, 230), "pernas": Vector2(818, 336), "pes": Vector2(818, 442)}
const PES := Vector2(634, 594)
const PINTURA := Vector2(1280, 720)
## O que se vê dentro do arco é da classe (`cara.arco`), e o emblema dela é a pedra de fecho.
const ARCO := Rect2(482, 130, 300, 415)
const FECHO := Vector2(632, 106)
## O que não é o muro apaga-se para esta cor.
const BREU := Color(0.018, 0.015, 0.013)
## As duas bolsas pintadas: de bolso a bolso, margem de cima e do lado, tamanho.
const DEITADA := {"imagem": "bolsa_6x4.png", "colunas": 6, "passo": 61.0, "canto": Vector2(13, 26), "tamanho": Vector2(392, 283)}
const DE_PE := {"imagem": "bolsa_8x3.png", "colunas": 8, "passo": 69.0, "canto": Vector2(10, 26), "tamanho": Vector2(572, 245)}

var heroi: Heroi
var _muro := Control.new()
var _boneco := Boneco.new()
## O nível e os quatro números do alto, por baixo dele. Tocar mostra todos.
var _numeros := BotaoToque.new("")
var _pagina := PaginaDoHeroi.new()
var _dos_atributos := PanelContainer.new()
## Tudo o que é da bolsa: a peça tocada, os bolsos e os botões.
var _bolsa := Control.new()
var _couro := Control.new()
## A peça que ele está a ver: o Poder, a figura grande, a que sai, e por baixo o nome e o que rola.
var _quadro := VBoxContainer.new()
var _cabeca := Control.new()
var _nome := Estilo.nome("", 34)
var _grau := Estilo.rotulo("", 22, Estilo.TEXTO_FRACO)
var _nome_do_poder := Estilo.nome("", 24)
## O poder lendário da peça.
var _poder := Estilo.rotulo("", 24)
var _muda_nele := SaiEntra.new()
var _linhas := LinhasDaPeca.new(24)
var _titulo_das_linhas := Estilo.rotulo("", 20, Estilo.TEXTO_FRACO)
## O que três da mesma armadura dão.
var _junto := Estilo.rotulo("", 21, Estilo.TEXTO_FRACO)
var _texto := Estilo.rotulo("", 24)
## Tudo o que se diz da peça. O que não cabe rola com o dedo ou ao tocar: a letra não encolhe.
var _rolo := Rolo.new(8)
var _vestidas: Dictionary = {}
var _celas: Array[CelaDeItem] = []
var _quantas := Estilo.rotulo("", 22, Estilo.TEXTO_FRACO)
var _vestir := botao("Vestir", 46, Vector2(100, 100), true)
var _ordenar := botao("Ordenar", 24, Vector2(100, 62))
var _sucata := botao("Sucata", 24, Vector2(100, 62))
var _escolha := -1
var _do_corpo := ""
var _forma: Dictionary = DEITADA
## Onde a pintura começa na tela, e quanto cresce.
var _canto := Vector2.ZERO
var _vezes := 1.0


func _init() -> void:
	name = "Ficha"
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_muro.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_muro.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_muro.draw.connect(_desenhar_o_muro)
	add_child(_muro)
	_boneco.da_cripta = true
	add_child(_boneco)
	var vestidas: Array[CelaDeItem] = []
	for e in Itens.ENCAIXES:
		var c := CelaDeItem.new("Vestida " + NOMES_DE_ENCAIXE[e], 90.0)
		c.encaixe = e
		c.solta = true
		c.com_cantos = true
		c.segura = true
		c.tocado.connect(_tocar_no_corpo.bind(e))
		c.segurado.connect(func() -> void: _trancar(c.item))
		_vestidas[e] = c
		vestidas.append(c)
	FolhaDeCelas.juntar(vestidas)  # antes de entrarem em cena: sozinha, cada uma faria a sua folha
	for c in vestidas:
		add_child(c)
	_numeros.name = "Atributos"
	for e: String in ["normal", "hover", "pressed", "hover_pressed"]:
		_numeros.add_theme_stylebox_override(e, StyleBoxEmpty.new())
	_numeros.draw.connect(_desenhar_os_numeros)
	_numeros.tocado.connect(func() -> void: mostrar_aba("Bolsa" if _dos_atributos.visible else "Herói"))
	_montar_bolsa()
	_dos_atributos.add_theme_stylebox_override("panel", Estilo.moldura("fina", 20.0))
	_pagina.show()
	_dos_atributos.add_child(_pagina)
	add_child(_dos_atributos)
	add_child(_numeros)
	resized.connect(_arrumar)
	visibility_changed.connect(func() -> void:
		if not visible:
			_boneco.soltar())
	hide()


static func botao(texto: String, letra: int, tamanho: Vector2, forte := false) -> BotaoToque:
	var b := BotaoToque.new(texto)
	b.custom_minimum_size = tamanho
	Estilo.por_letra(b, letra)
	Estilo.vestir(b, false, forte)
	return b


static func pintar(b: Button, forte: bool) -> void:
	Estilo.vestir(b, forte)


func _montar_bolsa() -> void:
	_bolsa.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_bolsa)
	_bolsa.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_quadro.name = "Peça tocada"
	_quadro.add_theme_constant_override("separation", 2)
	_quadro.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_bolsa.add_child(_quadro)
	_cabeca.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_cabeca.draw.connect(_desenhar_a_cabeca)
	_nome.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_nome.add_theme_constant_override("line_spacing", -6)
	for c: Control in [_cabeca, _nome, _grau, _rolo]:
		_quadro.add_child(c)
	_rolo.toca_e_vira = true
	_poder.name = "Poder"
	for l: Label in [_nome_do_poder, _poder, _texto, _titulo_das_linhas, _junto]:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	for c: Control in [_texto, _nome_do_poder, _poder, _muda_nele, _titulo_das_linhas, _linhas, _junto]:
		_rolo.dentro.add_child(c)
	_couro.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_couro.draw.connect(func() -> void: _couro.draw_texture_rect(Folhas.imagem(_forma["imagem"]), Rect2(Vector2.ZERO, _couro.size), false))
	_bolsa.add_child(_couro)
	for i in int(Dados.tabela("ouro")["bolsa"]):
		var c := CelaDeItem.new("Peça %d" % (i + 1), 61.0)
		c.solta = true
		c.segura = true
		c.tocado.connect(_tocar_na_bolsa.bind(i))
		c.segurado.connect(func() -> void: _trancar(c.item))
		_celas.append(c)
	FolhaDeCelas.juntar(_celas)
	for c in _celas:
		_bolsa.add_child(c)
	_quantas.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_quantas.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_bolsa.add_child(_quantas)
	_vestir.tocado.connect(vestir_escolhida)
	_ordenar.tocado.connect(_por_em_ordem)
	_sucata.name = "Sucata"
	_sucata.tocado.connect(_marcar_sucata)
	Estilo.de_oficio(_ordenar, "ordenar")
	Estilo.de_oficio(_sucata, "martelo")
	for b: BotaoToque in [_vestir, _ordenar, _sucata]:
		b.clip_text = true
		b.resized.connect(Estilo.caber.bind(b))
		_bolsa.add_child(b)


static func _divisor() -> Control:
	var d := Control.new()
	d.custom_minimum_size.y = 14.0
	d.mouse_filter = Control.MOUSE_FILTER_IGNORE
	d.draw.connect(func() -> void: Folhas.por(d, "telas", "divisor", Rect2(4, 5, d.size.x - 8.0, 4)))
	return d


func abrir(quem: Heroi) -> void:
	heroi = quem
	_escolha = -1
	_do_corpo = "arma"
	if heroi.novas > 0:  # já abre na última que ele apanhou
		_escolha = heroi.bolsa.size() - 1
	elif not heroi.bolsa.is_empty():
		_escolha = 0
	heroi.ver_a_bolsa()
	show()
	_arrumar()
	mostrar_aba("Bolsa")
	for i in 3:  # texto que quebra linha só sabe a altura depois de medido: ajusta de novo
		_arrumar()
		await get_tree().process_frame


## "Bolsa", ou "Herói" para os números todos.
func mostrar_aba(qual: String) -> void:
	_bolsa.visible = qual == "Bolsa"
	_dos_atributos.visible = qual == "Herói"
	_boneco.visible = _bolsa.visible
	_arrumar()
	atualizar()


func _tocar_na_bolsa(i: int) -> void:
	if i >= heroi.bolsa.size():
		return
	if i == _escolha:
		vestir_escolhida()
		return
	_escolha = i
	Som.tocar("toque", -10.0)
	atualizar()


func _tocar_no_corpo(e: String) -> void:
	_escolha = -1
	_do_corpo = e
	Som.tocar("toque", -10.0)
	if not _bolsa.visible:
		mostrar_aba("Bolsa")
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


## Trancada, não se vende nem se desmancha: nem pelos botões de muitas. Faz-se deixando o dedo na peça.
func _trancar(item: Dictionary) -> void:
	if item.is_empty():
		return
	heroi.trancar(item, not Itens.trancada(item))
	Som.tocar("machado_preso", -8.0)
	atualizar()


func _marcar_sucata() -> void:
	if _escolha < 0:
		return
	heroi.marcar_sucata(_escolhida(), not Itens.e_sucata(_escolhida()))
	Som.tocar("malho", -10.0)
	atualizar()


func _por_em_ordem() -> void:
	var qual := _escolhida()
	heroi.ordenar(heroi.bolsa)
	if _escolha >= 0:  # a peça que ele via continua a ser a mesma
		_escolha = heroi.onde_esta(qual, heroi.bolsa)
	Som.tocar("vestir", -8.0)
	atualizar()


func atualizar() -> void:
	if heroi == null:
		return
	_numeros.queue_redraw()
	var item := _escolhida()
	var foco: String = item.get("encaixe", _do_corpo)
	for e: String in _vestidas:
		(_vestidas[e] as CelaDeItem).visible = _bolsa.visible
		(_vestidas[e] as CelaDeItem).por(heroi.equipado.get(e, {}), e == foco and _bolsa.visible)
	if _dos_atributos.visible:
		_pagina.por(heroi)
		_arrumar.call_deferred()  # o quadro cresceu enquanto não sabia a largura
		return
	if not Ator.so_regras and is_visible_in_tree():
		_boneco.mostrar(heroi, item)
	for i in _celas.size():
		var peca: Dictionary = heroi.bolsa[i] if i < heroi.bolsa.size() else {}
		_celas[i].melhor = not peca.is_empty() and melhora(heroi, peca)
		_celas[i].por(peca, not peca.is_empty() and i == _escolha)
	_quantas.text = "%d de %d" % [heroi.bolsa.size(), _celas.size()]
	_quantas.add_theme_color_override("font_color", Estilo.TEXTO_FRACO if heroi.cabe_na_bolsa() else Estilo.PIOR)
	_dizer_a_peca()


## Sobe mais do que desce nos quatro números do alto?
static func melhora(h: Heroi, item: Dictionary) -> bool:
	var saldo := 0.0
	for m in Ficha.mudancas(h, item):
		if m["id"] in ["dano", "vida", "resistir", "exercito"]:
			saldo += (float(m["fica"]) - float(m["era"])) / maxf(float(m["era"]), 1.0)
	return saldo > 0.001


## "Lendário, cajado": o Poder já vai no placar e na casa.
static func que_e(item: Dictionary) -> String:
	var tipo: String = {"pa": "pá", "tenebrario": "tenebrário", "cajado": "cajado", "varinha": "varinha"}.get(Itens.tipo(item), "") if item["encaixe"] == "arma" else ""
	return "%s, %s" % [Itens.raridade(item), tipo if tipo != "" else String(NOMES_DE_ENCAIXE[item["encaixe"]]).to_lower()]


func _dizer_a_peca() -> void:
	var item := _escolhida()
	var na_bolsa := _escolha >= 0
	_vestir.disabled = not na_bolsa
	_vestir.text = "Vestir" if na_bolsa or item.is_empty() else "Já vestida"
	Estilo.caber(_vestir)
	_ordenar.disabled = heroi.bolsa.size() < 2
	_sucata.disabled = not na_bolsa
	_sucata.text = "Poupar" if na_bolsa and Itens.e_sucata(item) else "Sucata"
	_rolo.ao_alto()
	_cabeca.queue_redraw()
	_nome.text = Itens.nome(item) if not item.is_empty() else ("Toque numa peça" if not heroi.bolsa.is_empty() else "A bolsa está vazia")
	_nome.add_theme_color_override("font_color", Itens.cor(item) if not item.is_empty() else Estilo.TEXTO)
	_grau.visible = not item.is_empty()
	if not item.is_empty():
		_grau.text = que_e(item) + ("  (trancada)" if Itens.trancada(item) else ("  (sucata para Rui)" if Itens.e_sucata(item) else ""))
	_texto.visible = item.is_empty()
	_texto.text = "" if not item.is_empty() else "Peças caem de quem morre, dos baús e das terras vencidas."
	var p := TextoDaPeca.do_poder(heroi, item) if not item.is_empty() else ["", Estilo.TEXTO]
	var qual := Poderes.nome(Poderes.da_peca(item)) if p[0] != "" else ""
	_nome_do_poder.text = qual
	_nome_do_poder.visible = qual != ""
	_nome_do_poder.add_theme_color_override("font_color", Estilo.LENDARIO_ESCRITO)  # dormir já vai escrito no texto
	_poder.text = String(p[0]).trim_prefix(qual + ": ")
	_poder.visible = _poder.text != ""
	_poder.add_theme_color_override("font_color", Estilo.TEXTO if p[1] == TextoDaPeca.DO_PODER else Estilo.TEXTO_FRACO)
	var muda: Array[Array] = []
	if na_bolsa:
		muda.assign((Comparacao.da_ficha(heroi, item, 99)[0] as Array).slice(1))  # o Poder já vai no alto
	_muda_nele.por(muda)
	_linhas.por(item)
	_titulo_das_linhas.text = "O que ela dá. Deixe o dedo nela para trancar."
	_titulo_das_linhas.visible = _linhas.visible
	TextoDaPeca.por_junto(_junto, heroi, item)


## O Poder com a diferença, a figura grande da peça e, num círculo à parte, a que sai do corpo.
func _desenhar_a_cabeca() -> void:
	var item := _escolhida()
	if item.is_empty():
		return
	var w := _cabeca.size.x
	var h := _cabeca.size.y
	var lado := minf(h + 6.0, w - 128.0)
	var c := Vector2(w - lado / 2.0 - 2.0, h / 2.0)
	Folhas.no_meio(_cabeca, "telas", "halo", c, lado * 1.15, Color(Itens.cor(item), 0.34 if item["raridade"] != "comum" else 0.16))
	_cabeca.draw_texture_rect(Folhas.imagem("grande/%s.png" % FolhaDeCelas.figura(item)), Rect2(c - Vector2.ONE * lado / 2.0, Vector2.ONE * lado), false)
	var num := Estilo.numero()
	var poder := str(int(item["poder"]))
	_cabeca.draw_string(num, Vector2(0, 40), poder, HORIZONTAL_ALIGNMENT_LEFT, -1, 46, Estilo.TEXTO)
	_cabeca.draw_string(Estilo.texto(), Vector2(0, 63), "Poder", HORIZONTAL_ALIGNMENT_LEFT, -1, 22, Estilo.TEXTO_FRACO)
	if _escolha < 0:
		return
	var sai: Dictionary = heroi.equipado.get(item["encaixe"], {})
	var d := int(item["poder"]) - int(sai.get("poder", 0))
	if d != 0:
		_cabeca.draw_string(num, Vector2(num.get_string_size(poder, HORIZONTAL_ALIGNMENT_LEFT, -1, 46).x + 8.0, 24), "%s%d" % ["+" if d > 0 else "−", absi(d)], HORIZONTAL_ALIGNMENT_LEFT, -1, 24, Estilo.MELHOR if d > 0 else Estilo.PIOR)
	var o := Vector2(33, h - 37.0) if h > 120.0 else Vector2(190, 38)  # em pé, ao lado do Poder: sobra lugar para as linhas
	Folhas.no_meio(_cabeca, "luta", "conta", o, 74.0, Color(0.7, 0.7, 0.7))
	if sai.is_empty():
		_cabeca.draw_string(Estilo.texto(), o + Vector2(44, 7), "Nada", HORIZONTAL_ALIGNMENT_LEFT, -1, 20, Estilo.TEXTO_FRACO)
		return
	Folhas.no_meio(_cabeca, "telas", "halo", o, 60.0, Color(Itens.cor(sai), 0.45))
	Folhas.no_meio(_cabeca, "itens", FolhaDeCelas.figura(sai), o, 52.0)
	_cabeca.draw_string(Estilo.texto(), o + Vector2(44, -4), "Sai", HORIZONTAL_ALIGNMENT_LEFT, -1, 20, Estilo.TEXTO_FRACO)
	_cabeca.draw_string(num, o + Vector2(44, 18), str(int(sai["poder"])), HORIZONTAL_ALIGNMENT_LEFT, -1, 22, Estilo.TEXTO)


## O muro, e o breu que o come: à esquerda onde se lê, em cima atrás das abas, embaixo atrás dos números.
func _desenhar_o_muro() -> void:
	_muro.draw_rect(Rect2(Vector2.ZERO, _muro.size), BREU)
	var r := Rect2(_canto, PINTURA * _vezes)
	var claro := Color.WHITE if _bolsa.visible else Color(0.32, 0.32, 0.32)
	_muro.draw_texture_rect(Folhas.imagem("muro.jpg"), r, false, claro)
	_muro.draw_texture_rect(Folhas.imagem(Classe.atual()["cara"]["arco"]), Rect2(r.position + ARCO.position * _vezes, ARCO.size * _vezes), false, claro)
	if _bolsa.visible:  # a luz dela escorre do arco para as pedras
		Folhas.por(_muro, "telas", "halo", Rect2(r.position + (ARCO.position - Vector2(130, 90)) * _vezes, (ARCO.size + Vector2(260, 150)) * _vezes), Color(Estilo.luz(), 0.13))
	var some := func(a: Rect2, de: float, ate: float, deitado: bool) -> void:
		var p := PackedVector2Array([a.position, Vector2(a.end.x, a.position.y), a.end, Vector2(a.position.x, a.end.y)])
		var x := Color(BREU, de)
		var y := Color(BREU, ate)
		_muro.draw_polygon(p, PackedColorArray([x, y, y, x] if deitado else [x, x, y, y]))
	var s := _muro.size
	some.call(Rect2(0, 0, s.x, Livro.alto(s) * 1.25), 0.92, 0.0, false)
	some.call(Rect2(r.position.x, r.position.y, r.size.x, 60), 1.0, 0.0, false)
	if s.x > s.y:
		some.call(Rect2(0, 0, 300, s.y), 0.95, 0.88, true)
		some.call(Rect2(300, 0, 130, s.y), 0.88, 0.0, true)
		some.call(Rect2(s.x - 420.0, 0, 90, s.y), 0.0, 0.45, true)
		some.call(Rect2(s.x - 330.0, 0, 330, s.y), 0.45, 0.6, true)
		some.call(Rect2(0, _numeros.position.y - 26.0, s.x, s.y - _numeros.position.y + 26.0), 0.0, 0.94, false)
	else:
		some.call(Rect2(0, _numeros.position.y - 40.0, s.x, 60), 0.0, 1.0, false)
		_muro.draw_rect(Rect2(0, _numeros.position.y + 20.0, s.x, s.y), BREU)
	if r.end.y < s.y:
		some.call(Rect2(0, r.end.y - 90.0, s.x, 90), 0.0, 1.0, false)
	if _bolsa.visible:
		var em_pe := s.y > s.x  # em pé as abas passam por cima da pedra de fecho: o emblema desce
		Folhas.no_meio(_muro, Folhas.da_classe(), "emblema", r.position + (FECHO + Vector2(0, 16.0 if em_pe else 0.0)) * _vezes, (60.0 if em_pe else 78.0) * _vezes)
		# a sombra dele no chão
		Folhas.por(_muro, "telas", "halo", Rect2(_canto + PES * _vezes - Vector2(150, 30), Vector2(300, 60)), Color(0, 0, 0, 0.95))


func _desenhar_os_numeros() -> void:
	if heroi == null:
		return
	var aberta := _dos_atributos.visible
	if aberta:  # os números já estão no quadro
		_numeros.draw_string(Estilo.texto(), Vector2(0, 40), "Voltar às peças", HORIZONTAL_ALIGNMENT_CENTER, _numeros.size.x, 26, Estilo.TEXTO)
		_numeros.draw_set_transform(Vector2(_numeros.size.x / 2.0 - 110.0, 32), PI)
		Folhas.no_meio(_numeros, "luta", "s_segue", Vector2.ZERO, 20.0, Estilo.DESTAQUE)
		_numeros.draw_set_transform(Vector2.ZERO)
		return
	var n := Ficha.numeros(heroi)
	var pares: Array[Array] = [[str(heroi.nivel), "Nível"]]
	for id: String in ["dano", "vida", "resistir", "exercito"]:
		pares.append([Ficha.escrito(id, n[id]), Ficha.nome(id)])
	var w := (_numeros.size.x - 30.0) / pares.size()
	for i in pares.size():
		_numeros.draw_string_outline(Estilo.numero(), Vector2(i * w, 29), pares[i][0], HORIZONTAL_ALIGNMENT_CENTER, w, 27, 6, Color(0, 0, 0, 0.8))
	for i in pares.size():
		_numeros.draw_string(Estilo.numero(), Vector2(i * w, 29), pares[i][0], HORIZONTAL_ALIGNMENT_CENTER, w, 27, Estilo.TEXTO)
	for i in pares.size():
		_numeros.draw_string(Estilo.texto(), Vector2(i * w, 52), pares[i][1], HORIZONTAL_ALIGNMENT_CENTER, w, 20, Estilo.TEXTO_FRACO)
	var c := Vector2(_numeros.size.x - 14.0, 33)
	Folhas.no_meio(_numeros, "luta", "s_segue", c, 20.0, Estilo.DESTAQUE)


func _arrumar() -> void:
	if size.x < 10.0:
		return
	var alto := Livro.alto(size)
	if size.y > size.x:
		_em_pe(alto)
	else:
		_deitada(alto)
	for e: String in NICHOS:
		var c: CelaDeItem = _vestidas[e]
		c.size = Vector2(88, 88) * _vezes
		c.custom_minimum_size = c.size
		c.position = _canto + (NICHOS[e] as Vector2) * _vezes - c.size / 2.0
	_boneco.size = Vector2(400, 500) * _vezes
	_boneco.position = _canto + PES * _vezes - Vector2(_boneco.size.x / 2.0, _boneco.size.y - 26.0 * _vezes)
	_por_grade()
	_muro.queue_redraw()
	_couro.queue_redraw()
	_pagina.colunas(2 if size.y > size.x else 4)


## À esquerda a peça, no meio ele, à direita a bolsa e o lacre: lê-se herói, peça, botão.
func _deitada(alto: float) -> void:
	_vezes = maxf(size.x / PINTURA.x, 1.0) if size.x / size.y > PINTURA.aspect() - 0.01 else 1.0
	_canto = (size - PINTURA * _vezes) / 2.0
	var fim := size.y - 10.0
	_forma = DEITADA
	_couro.size = _forma["tamanho"]
	_couro.position = Vector2(size.x - 12.0 - _couro.size.x, alto + 4.0)
	_vestir.size = Vector2(372, 104)
	_vestir.position = Vector2(size.x - 22.0 - _vestir.size.x, fim - _vestir.size.y)
	var y := minf(_couro.position.y + _couro.size.y + 14.0, _vestir.position.y - 72.0)
	_ordenar.size = Vector2(136, 62)
	_ordenar.position = Vector2(_couro.position.x + 8.0, y)
	_sucata.size = Vector2(130, 62)
	_sucata.position = Vector2(_ordenar.position.x + 148.0, y)
	_quantas.size = Vector2(88, 62)
	_quantas.position = Vector2(size.x - 26.0 - 88.0, y)
	_cabeca.custom_minimum_size = Vector2(0, 150)
	_quadro.position = Vector2(28, alto + 4.0)
	_quadro.size = Vector2(340, fim - alto - 4.0)
	_numeros.size = Vector2(440, 60)
	_numeros.position = Vector2(_canto.x + PES.x * _vezes - 220.0, size.y - 62.0)
	_dos_atributos.position = Vector2(24, alto + 8.0)
	_dos_atributos.size = Vector2(size.x - 48.0, _numeros.position.y - alto - 16.0)


## Em pé: ele em cima, a peça no meio, a bolsa e os botões embaixo, ao alcance do polegar.
func _em_pe(alto: float) -> void:
	var w := size.x
	var fim := size.y - 24.0
	_vezes = 1.0
	_canto = Vector2(w / 2.0 - PES.x, alto - 98.0)
	_forma = DE_PE
	var k := minf((w - 16.0) / (_forma["tamanho"] as Vector2).x, 1.2)
	_couro.size = (_forma["tamanho"] as Vector2) * k
	_vestir.size = Vector2(minf(372.0, w * 0.56), 104)
	_vestir.position = Vector2(w - 14.0 - _vestir.size.x, fim - 104.0)
	_couro.position = Vector2((w - _couro.size.x) / 2.0, _vestir.position.y - _couro.size.y - 14.0)
	var larg := (_vestir.position.x - 14.0 - 12.0 * 2.0) / 2.0
	_ordenar.size = Vector2(larg, 62)
	_ordenar.position = Vector2(14, fim - 66.0)
	_sucata.size = _ordenar.size
	_sucata.position = Vector2(26.0 + larg, fim - 66.0)
	_quantas.size = Vector2(120, 30)
	_quantas.position = Vector2(_vestir.position.x - 132.0, fim - 102.0)
	_numeros.size = Vector2(minf(560.0, w - 40.0), 60)
	_numeros.position = Vector2((w - _numeros.size.x) / 2.0, _canto.y + PES.y + 14.0)
	_cabeca.custom_minimum_size = Vector2(0, 88)
	_quadro.position = Vector2(24, _numeros.position.y + 70.0)
	_quadro.size = Vector2(w - 48.0, _couro.position.y - 8.0 - _quadro.position.y)
	_dos_atributos.position = Vector2(14, alto + 8.0)
	_dos_atributos.size = Vector2(w - 28.0, fim - 80.0 - alto)
	if _dos_atributos.visible:
		_numeros.position.y = fim - 62.0


func _por_grade() -> void:
	var k: float = _couro.size.x / (_forma["tamanho"] as Vector2).x
	var passo: float = float(_forma["passo"]) * k
	for i in _celas.size():
		_celas[i].custom_minimum_size = Vector2(passo, passo)
		_celas[i].size = Vector2(passo, passo)
		_celas[i].position = _couro.position + (_forma["canto"] as Vector2) * k + Vector2(i % int(_forma["colunas"]), i / int(_forma["colunas"])) * passo
