class_name FichaDoHeroi
extends Control
## A página Herói do Livro: ele vestido, as peças dele, a bolsa e a comparação. Responde a uma pergunta: visto isto ou não?
## A que ele tem fica ao lado da nova, e os números dizem o que sobe e o que desce. "Atributos" troca a bolsa pelos números todos.

const NOMES_DE_ENCAIXE := {"arma": "Arma", "cabeca": "Cabeça", "peito": "Peito", "bracos": "Braços", "pernas": "Pernas", "pes": "Pés"}
## O que ele veste, à volta da janela: três de cada lado.
const DE_CADA_LADO := [["cabeca", "peito", "bracos"], ["arma", "pernas", "pes"]]

var heroi: Heroi
var _boneco := Boneco.new()
var _amendoa := Control.new()
## Os quatro números do alto, por baixo dele. Tocar mostra todos.
var _numeros := BotaoToque.new("")
var _pagina := PaginaDoHeroi.new()
var _dos_atributos := PanelContainer.new()
## Tudo o que é a bolsa: os dois cartões, a grade e os botões.
var _bolsa := Control.new()
var _cartao_vestida := PanelContainer.new()
var _da_vestida := VBoxContainer.new()
var _cela_vestida := CelaDeItem.new("A vestida", 78.0)
var _nome_vestida := Estilo.nome("", 25)
var _grau_vestida := Estilo.rotulo("", 20, Estilo.TEXTO_FRACO)
var _texto_vestida := Estilo.rotulo("", 21)
var _linhas_vestida := LinhasDaPeca.new(21)
var _linhas := LinhasDaPeca.new(24)
## O cartão em foco: a peça que ele está a ver.
var _quadro := PanelContainer.new()
var _nome := Estilo.nome("", 32)
var _grau := Estilo.rotulo("", 22, Estilo.TEXTO_FRACO)
var _placar := Control.new()
var _texto := Estilo.rotulo("", 24)
var _nome_do_poder := Estilo.nome("", 27)
## O poder lendário da peça.
var _poder := Estilo.rotulo("", 23)
## O que três da mesma armadura dão.
var _junto := Estilo.rotulo("", 21, Estilo.TEXTO_FRACO)
## O que ainda muda e não coube no placar.
var _muda := Estilo.rotulo("", 21, Estilo.TEXTO_FRACO)
## Tudo o que se diz da peça por baixo do placar. O que não cabe rola: a letra não encolhe.
var _rolo := Rolo.new()
var _vestidas: Dictionary = {}
var _celas: Array[CelaDeItem] = []
var _chapa_da_grade := Panel.new()
var _quantas := Estilo.rotulo("", 21, Estilo.TEXTO_FRACO)
var _vestir := botao("Vestir", 40, Vector2(100, 96), true)
var _trancar := botao("Trancar", 27, Vector2(100, 76))
## Onde ficam os botões calados, e quanto disso é de Trancar quando são dois.
var _pe := Rect2()
var _parte := 0.0
var _escolha := -1
var _do_corpo := ""
## [nome, valor, diferença] do placar.
var _no_placar: Array[Array] = []


func _init() -> void:
	name = "Ficha"
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(Estilo.veludo())
	_amendoa.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_amendoa.draw.connect(_desenhar_a_janela)
	add_child(_amendoa)
	add_child(_boneco)
	var vestidas: Array[CelaDeItem] = []
	for e in Itens.ENCAIXES:
		var c := CelaDeItem.new("Vestida " + NOMES_DE_ENCAIXE[e], 84.0)
		c.encaixe = e
		c.tocado.connect(_tocar_no_corpo.bind(e))
		_vestidas[e] = c
		vestidas.append(c)
	FolhaDeCelas.juntar(vestidas)  # antes de entrarem em cena: sozinha, cada uma faria a sua folha
	for c in vestidas:
		add_child(c)
	_numeros.name = "Atributos"
	for e: String in ["normal", "hover", "pressed", "hover_pressed"]:
		_numeros.add_theme_stylebox_override(e, Estilo.moldura("fio"))
	_numeros.draw.connect(_desenhar_os_numeros)
	_numeros.tocado.connect(func() -> void: mostrar_aba("Bolsa" if _dos_atributos.visible else "Herói"))
	add_child(_numeros)
	_montar_bolsa()
	_dos_atributos.add_theme_stylebox_override("panel", Estilo.moldura("fina", 20.0))
	_pagina.show()
	_dos_atributos.add_child(_pagina)
	add_child(_dos_atributos)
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
	_cartao_vestida.add_theme_stylebox_override("panel", Estilo.moldura("fio", 11.0))
	_bolsa.add_child(_cartao_vestida)
	_cartao_vestida.add_child(_da_vestida)
	_da_vestida.add_theme_constant_override("separation", 4)
	_da_vestida.add_child(_no_meio(Estilo.nome("Vestida", 23, Estilo.TEXTO_FRACO)))
	_cela_vestida.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_da_vestida.add_child(_cela_vestida)
	for l: Label in [_nome_vestida, _grau_vestida]:
		_da_vestida.add_child(_no_meio(l))
	_da_vestida.add_child(_divisor())
	var rolo := Rolo.new()
	_texto_vestida.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_texto_vestida.add_theme_constant_override("line_spacing", 5)
	rolo.dentro.add_child(_texto_vestida)
	rolo.dentro.add_child(_linhas_vestida)
	_da_vestida.add_child(rolo)
	_quadro.add_theme_stylebox_override("panel", Estilo.moldura("grossa", 20.0))
	_bolsa.add_child(_quadro)
	_quadro.draw.connect(func() -> void: Folhas.no_meio(_quadro, "telas", "cranio", Vector2(_quadro.size.x / 2.0, -1.0), 52.0))
	var coluna := VBoxContainer.new()
	coluna.add_theme_constant_override("separation", 4)
	_quadro.add_child(coluna)
	coluna.add_child(_no_meio(_nome))
	coluna.add_child(_no_meio(_grau))
	_placar.custom_minimum_size.y = 90.0
	_placar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_placar.draw.connect(_desenhar_o_placar)
	coluna.add_child(_placar)
	coluna.add_child(_rolo)
	_poder.name = "Poder"
	_rolo.dentro.add_child(_linhas)
	for l: Label in [_texto, _nome_do_poder, _poder, _muda, _junto]:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		_rolo.dentro.add_child(l)
	_chapa_da_grade.add_theme_stylebox_override("panel", Estilo.moldura("fio"))
	_chapa_da_grade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_bolsa.add_child(_chapa_da_grade)
	for i in int(Dados.tabela("ouro")["bolsa"]):
		var c := CelaDeItem.new("Peça %d" % (i + 1), 74.0)
		c.tocado.connect(_tocar_na_bolsa.bind(i))
		_celas.append(c)
	FolhaDeCelas.juntar(_celas)
	for c in _celas:
		_bolsa.add_child(c)
	_quantas.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_bolsa.add_child(_quantas)
	_vestir.tocado.connect(vestir_escolhida)
	_trancar.name = "Trancar"
	_trancar.tocado.connect(_trancar_escolhida)
	_rolo.por_botao_em(_bolsa)
	_rolo.mais.visibility_changed.connect(_arrumar_o_pe)
	for b: BotaoToque in [_vestir, _trancar]:
		b.clip_text = true
		b.resized.connect(Estilo.caber.bind(b))
		_bolsa.add_child(b)


static func _no_meio(l: Label) -> Label:
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.add_theme_constant_override("line_spacing", -4)
	return l


static func _divisor() -> Control:
	var d := Control.new()
	d.custom_minimum_size.y = 14.0
	d.mouse_filter = Control.MOUSE_FILTER_IGNORE
	d.draw.connect(func() -> void: Folhas.por(d, "telas", "divisor", Rect2(Vector2(4, 0), d.size - Vector2(8, 0))))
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
	if not Ator.so_regras:
		_boneco.mostrar(heroi)
	mostrar_aba("Bolsa")
	for i in 3:  # texto que quebra linha só sabe a altura depois de medido: ajusta de novo
		_arrumar()
		await get_tree().process_frame


## "Bolsa", ou "Herói" para os números todos.
func mostrar_aba(qual: String) -> void:
	_bolsa.visible = qual == "Bolsa"
	_dos_atributos.visible = qual == "Herói"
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
	if _boneco._janela:
		_boneco.mostrar(heroi)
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
	_numeros.queue_redraw()
	for e: String in _vestidas:
		(_vestidas[e] as CelaDeItem).por(heroi.equipado.get(e, {}), _escolha < 0 and e == _do_corpo and _bolsa.visible)
	if _dos_atributos.visible:
		_pagina.por(heroi)
		return
	for i in _celas.size():
		var item: Dictionary = heroi.bolsa[i] if i < heroi.bolsa.size() else {}
		_celas[i].melhor = not item.is_empty() and melhora(heroi, item)
		_celas[i].por(item, not item.is_empty() and i == _escolha)
	_quantas.text = "%d de %d" % [heroi.bolsa.size(), _celas.size()]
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
	var dele: Dictionary = heroi.equipado.get(item["encaixe"], {}) if na_bolsa else {}
	_vestir.disabled = not na_bolsa
	_vestir.text = "Vestir" if na_bolsa else ("Já vestida" if not item.is_empty() else "Vestir")
	Estilo.caber(_vestir)
	_trancar.disabled = item.is_empty()
	_trancar.text = "Destrancar" if Itens.trancada(item) else "Trancar"
	_rolo.ao_alto()
	# a que ele tem
	_cela_vestida.visible = na_bolsa and not dele.is_empty()
	_nome_vestida.text = Itens.nome(dele) if not dele.is_empty() else ("Nada em %s" % String(NOMES_DE_ENCAIXE[item["encaixe"]]).to_lower() if na_bolsa else "")
	_grau_vestida.text = que_e(dele) if not dele.is_empty() else ""
	_grau_vestida.visible = _grau_vestida.text != ""
	_texto_vestida.text = "" if na_bolsa else "Toque numa peça da bolsa para comparar com a que ele tem."
	_texto_vestida.visible = _texto_vestida.text != ""
	_linhas_vestida.por(dele)
	if not dele.is_empty():
		_cela_vestida.por(dele)
	# a que ele vê
	var lendaria: bool = item.get("raridade", "") == "lendario"
	_nome.text = Itens.nome(item) if not item.is_empty() else ("Toque numa peça" if not heroi.bolsa.is_empty() else "A bolsa está vazia")
	_nome.add_theme_color_override("font_color", Itens.cor(item) if not item.is_empty() else Estilo.TEXTO)
	_grau.text = que_e(item) if not item.is_empty() else ""
	_grau.add_theme_color_override("font_color", Estilo.LENDARIO_ESCRITO if lendaria else Estilo.TEXTO_FRACO)
	_texto.visible = item.is_empty()
	_linhas.por(item)
	_texto.text = "" if not item.is_empty() else "Peças caem de quem morre, dos baús e das terras vencidas."
	_por_o_placar(item, na_bolsa)
	TextoDaPeca.por_junto(_junto, heroi, item)
	var p := TextoDaPeca.do_poder(heroi, item) if not item.is_empty() else ["", Estilo.TEXTO]
	var qual := Poderes.nome(Poderes.da_peca(item)) if p[0] != "" else ""
	_nome_do_poder.text = qual
	_nome_do_poder.visible = qual != ""
	_nome_do_poder.add_theme_color_override("font_color", Estilo.LENDARIO_ESCRITO if p[1] == TextoDaPeca.DO_PODER else Estilo.APAGADO)
	_poder.text = String(p[0]).trim_prefix(qual + ": ")
	_poder.visible = _poder.text != ""
	_poder.add_theme_color_override("font_color", Estilo.TEXTO if p[1] == TextoDaPeca.DO_PODER else Estilo.TEXTO_FRACO)


## O Poder e os números do alto que mudam, com quanto sobem ou descem. O resto do que muda vai em palavras.
func _por_o_placar(item: Dictionary, compara: bool) -> void:
	_no_placar.clear()
	_placar.visible = not item.is_empty()
	_muda.visible = false
	if item.is_empty():
		return
	var dele: Dictionary = heroi.equipado.get(item["encaixe"], {})
	_no_placar.append(["Poder", str(int(item["poder"])), int(item["poder"]) - int(dele.get("poder", 0)) if compara else 0])
	var resto: Array[String] = []
	if compara:
		for m in Ficha.mudancas(heroi, item):
			if m["id"] in ["dano", "vida", "resistir", "exercito"] and _no_placar.size() < 4:
				_no_placar.append([Ficha.nome(m["id"]), Ficha.escrito(m["id"], m["fica"]), snappedf(float(m["fica"]) - float(m["era"]), 1.0)])
			else:
				resto.append(Ficha.mudanca_escrita(m))
	else:
		var n := Ficha.numeros(heroi)
		for id: String in ["dano", "vida", "exercito"]:
			_no_placar.append([Ficha.nome(id), Ficha.escrito(id, n[id]), 0])
	_muda.text = "Com ela: " + ", ".join(resto) + "."
	_muda.visible = not resto.is_empty()
	_placar.queue_redraw()


func _desenhar_o_placar() -> void:
	Folhas.liso(_placar, "telas", Rect2(Vector2.ZERO, _placar.size), Color(0, 0, 0, 0.55))
	var w := _placar.size.x / maxi(_no_placar.size(), 1)
	var fonte := Estilo.numero()
	for i in _no_placar.size():
		var d := float(_no_placar[i][2])
		if d != 0.0:
			var texto := str(absi(roundi(d)))
			var larg := fonte.get_string_size(texto, HORIZONTAL_ALIGNMENT_LEFT, -1, 24).x + 17.0
			var x := i * w + (w - larg) / 2.0
			Folhas.por(_placar, "telas", "sobe", Rect2(x - 1.0, 44, 15, 15) if d > 0.0 else Rect2(x - 1.0, 59, 15, -15), Estilo.VERDE if d > 0.0 else Estilo.PIOR)
			_placar.draw_string(fonte, Vector2(x + 17.0, 59), texto, HORIZONTAL_ALIGNMENT_LEFT, -1, 24, Estilo.VERDE if d > 0.0 else Estilo.PIOR)
	for i in _no_placar.size():
		var valor: String = _no_placar[i][1]
		_placar.draw_string(fonte, Vector2(i * w, 35), valor, HORIZONTAL_ALIGNMENT_CENTER, w, 34 if fonte.get_string_size(valor, HORIZONTAL_ALIGNMENT_LEFT, -1, 34).x < w - 4.0 else 24, Estilo.TEXTO)
	for i in _no_placar.size():
		_placar.draw_string(Estilo.texto(), Vector2(i * w, 81), _no_placar[i][0], HORIZONTAL_ALIGNMENT_CENTER, w, 20, Estilo.TEXTO_FRACO)


## A luz verde por trás dele, a janela de costelas e o chão.
func _desenhar_a_janela() -> void:
	var r := Rect2(Vector2.ZERO, _amendoa.size)
	Folhas.por(_amendoa, "telas", "halo", r.grow_individual(-r.size.x * 0.02, -r.size.y * 0.02, -r.size.x * 0.02, -r.size.y * 0.02), Color(0.12, 0.68, 0.54, 0.75))
	_amendoa.draw_texture_rect(Folhas.imagem("amendoa.png"), r, false)
	Folhas.no_meio(_amendoa, "telas", "cranio", Vector2(r.size.x / 2.0, r.size.y * 0.055), r.size.y * 0.107)


func _desenhar_os_numeros() -> void:
	if heroi == null:
		return
	var n := Ficha.numeros(heroi)
	var ids := ["dano", "vida", "resistir", "exercito"]
	var w := (_numeros.size.x - 12.0) / 4.0
	for i in 4:
		_numeros.draw_string(Estilo.numero(), Vector2(6.0 + i * w, 35), Ficha.escrito(ids[i], n[ids[i]]), HORIZONTAL_ALIGNMENT_CENTER, w, 30, Estilo.TEXTO)
	for i in 4:
		_numeros.draw_string(Estilo.texto(), Vector2(6.0 + i * w, 58), Ficha.nome(ids[i]), HORIZONTAL_ALIGNMENT_CENTER, w, 20, Estilo.TEXTO_FRACO)
	var texto := "Voltar à bolsa" if _dos_atributos.visible else "Nível %d: atributos" % heroi.nivel
	var larg := Estilo.titulo().get_string_size(texto, HORIZONTAL_ALIGNMENT_LEFT, -1, 24).x
	var x := (_numeros.size.x - larg) / 2.0
	_numeros.draw_string(Estilo.titulo(), Vector2(x, 86), texto, HORIZONTAL_ALIGNMENT_LEFT, -1, 24, Estilo.TEXTO)
	Folhas.no_meio(_numeros, "luta", "s_segue", Vector2(x + larg + 13.0, 79), 17.0, Estilo.TEXTO)


func _por_grade(canto: Vector2, colunas: int, lado: float, vao: float) -> void:
	for i in _celas.size():
		_celas[i].custom_minimum_size = Vector2(lado, lado)
		_celas[i].size = Vector2(lado, lado)
		_celas[i].position = canto + Vector2(i % colunas, i / colunas) * (lado + vao)


func _arrumar() -> void:
	if size.x < 10.0:
		return
	var alto := Livro.alto(size)
	if size.y > size.x:
		_em_pe(alto)
	else:
		_deitada(alto)
	_pagina.colunas(2 if size.y > size.x or size.x < 1200.0 else 4 if size.x > 1400.0 else 3)


## Quatro colunas: ele, a vestida, a nova, a bolsa. Numa tela mais larga, o que sobra é dos cartões.
func _deitada(alto: float) -> void:
	var fim := size.y - 14.0
	var h := minf(506.0, fim - 104.0 - 10.0 - alto - 4.0)
	_por_ele(Rect2(9, alto + 4.0, 410, h))
	_numeros.position = Vector2(20, fim - 104.0)
	_numeros.size = Vector2(388, 104)
	var baixa := fim - alto < 560.0
	var colunas := 5 if baixa else 4
	var lado := (324.0 - 6.0 * (colunas - 1)) / colunas if baixa else 74.0
	lado = floorf(lado)
	var vao := 6.0 if baixa else 7.0
	var da_grade := lado * colunas + vao * (colunas - 1)
	var x := size.x - 20.0 - da_grade
	var y := alto + 16.0
	_por_grade(Vector2(x, y), colunas, lado, vao)
	var fileiras := ceili(_celas.size() / float(colunas))
	var pe := y + fileiras * (lado + vao)
	_quantas.position = Vector2(x, pe - 2.0)
	_quantas.size = Vector2(da_grade - 6.0, 26)
	_chapa_da_grade.position = Vector2(x - 10.0, y - 8.0)
	_chapa_da_grade.size = Vector2(da_grade + 20.0, pe + 26.0 - y + 10.0)
	_vestir.size = Vector2(336, 96)
	_vestir.position = Vector2(size.x - 16.0 - 336.0, fim - 98.0)
	var de := 434.0
	var ate := x - 22.0
	var larg_v := 184.0 + maxf(ate - de - 488.0, 0.0) * 0.4
	_pe = Rect2(de, fim - 86.0, ate - de, 74)
	_parte = larg_v
	_arrumar_o_pe()
	var base := _pe.position.y - 20.0
	Estilo.por_letra(_nome, 28 if baixa else 32)
	_por_cartoes(Rect2(de, alto + 22.0, larg_v, base - alto - 30.0), Rect2(de + larg_v + 16.0, alto + 18.0, ate - de - larg_v - 16.0, base - alto - 18.0))
	_dos_atributos.position = Vector2(de, alto + 14.0)
	_dos_atributos.size = Vector2(size.x - 20.0 - de, fim - alto - 20.0)


## Em pé: ele e a vestida em cima, a nova no meio, a bolsa e os botões embaixo, ao alcance do polegar.
func _em_pe(alto: float) -> void:
	var w := size.x
	var fim := size.y - 24.0
	_vestir.size = Vector2(minf(400.0, w * 0.58), 100)
	_vestir.position = Vector2(w - 12.0 - _vestir.size.x, fim - 100.0)
	_pe = Rect2(14, fim - 92.0, w - 50.0 - _vestir.size.x, 84)
	_parte = (_pe.size.x - 8.0) / 2.0
	_arrumar_o_pe()
	const COLUNAS := 8
	var lado := floorf((w - 40.0 - 6.0 * (COLUNAS - 1)) / COLUNAS)
	var alto_g := (lado + 6.0) * ceili(_celas.size() / float(COLUNAS)) + 26.0
	var y := _vestir.position.y - alto_g - 22.0
	_por_grade(Vector2(20, y), COLUNAS, lado, 6.0)
	_quantas.position = Vector2(20, y + alto_g - 28.0)
	_quantas.size = Vector2(w - 48.0, 26)
	_chapa_da_grade.position = Vector2(10, y - 9.0)
	_chapa_da_grade.size = Vector2(w - 20.0, alto_g + 14.0)
	var h := clampf((y - alto) * 0.5, 380.0, 506.0)
	_por_ele(Rect2(4, alto + 2.0, 410, h))
	_numeros.position = Vector2(14, alto + h + 8.0)
	_numeros.size = Vector2(388, 104)
	var x := 426.0
	_por_cartoes(Rect2(x, alto + 14.0, w - x - 14.0, h + 90.0), Rect2(22, alto + h + 134.0, w - 44.0, y - alto - h - 158.0))
	_dos_atributos.position = Vector2(14, alto + h + 126.0)
	_dos_atributos.size = Vector2(w - 28.0, fim - alto - h - 126.0)


## Trancar e, quando o texto não cabe, "Ver mais" ao lado dele, debaixo do cartão que rola.
func _arrumar_o_pe() -> void:
	var dois := _rolo.mais.visible
	_trancar.position = _pe.position
	_trancar.size = Vector2(_parte if dois else _pe.size.x, _pe.size.y)
	var vao := 16.0 if size.x > size.y else 8.0
	_rolo.mais.position = _pe.position + Vector2(_parte + vao, 0)
	_rolo.mais.size = Vector2(_pe.size.x - _parte - vao, _pe.size.y)


func _por_cartoes(vestida: Rect2, nova: Rect2) -> void:
	for par: Array in [[_cartao_vestida, vestida], [_quadro, nova]]:
		(par[0] as Control).position = (par[1] as Rect2).position
		(par[0] as Control).size = (par[1] as Rect2).size


## Ele na janela, e as seis casas à volta.
func _por_ele(r: Rect2) -> void:
	_amendoa.position = r.position
	_amendoa.size = r.size
	_amendoa.queue_redraw()
	_boneco.size = Vector2(r.size.y * 0.74, r.size.y * 0.97)
	_boneco.position = r.position + Vector2((r.size.x - _boneco.size.x) / 2.0, r.size.y * 0.02)
	var lado := minf(84.0, r.size.y / 3.0 - 14.0)
	for x in 2:
		for y in 3:
			var c: CelaDeItem = _vestidas[DE_CADA_LADO[x][y]]
			c.custom_minimum_size = Vector2(lado, lado)
			c.size = Vector2(lado, lado)
			c.position = r.position + Vector2(11.0 if x == 0 else r.size.x - 11.0 - lado, r.size.y * (0.087 + 0.277 * y))
