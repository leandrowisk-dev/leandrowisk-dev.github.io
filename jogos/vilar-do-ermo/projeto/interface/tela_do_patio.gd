class_name TelaDoPatio
extends Control
## A loja-molde: abas em cima, quem atende à esquerda, os montes no meio, a peça escolhida à direita, o preço e o osso embaixo.
## Cobre tudo e o jogo espera parado. Cada tela diz as suas abas, os seus montes e o que o osso faz.

signal fechou
## Algo mudou de dono ou de preço: quem escuta salva já.
signal mexeu
## A engrenagem.
signal quer_opcoes

const LARGURA_DAS_ABAS := {"Desmanchar": 180.0, "Trocar linha": 184.0, "Recomprar": 170.0}

var heroi: Heroi
var mosteiro: Mosteiro
var aba := ""
## A peça escolhida, a própria. Vazia = nenhuma.
var escolhida: Dictionary = {}
var _lida: Dictionary = {}
var _abas: Dictionary = {}
var _corpo := Control.new()
var _moedas := Moedas.new()
var _fechar := Livro._de_sinal("Fechar", "fecha")
var _opcoes := Livro._de_sinal("Opções", "engrenagem")
## Quem atende. Nulo no baú.
var _quem: JanelaDeQuem
var _do_monte := PanelContainer.new()
var _montes := VBoxContainer.new()
var _rolo_dos_montes := Rolo.new(10)
var _quadro := PanelContainer.new()
var _pergunta := Pergunta.new()
var _na_pergunta := PanelContainer.new()
# a peça escolhida
var _cela := CelaDeItem.new("Escolhida", 100.0)
var _nome := Estilo.nome("", 31)
var _grau := Estilo.rotulo("", 22, Estilo.TEXTO_FRACO)
var _estado := HBoxContainer.new()
var _compara := Comparacao.new()
var _linhas := LinhasDaPeca.new(23)
var _texto := Estilo.rotulo("", 23)
var _poder := Estilo.rotulo("", 23)
var _junto := Estilo.rotulo("", 22, Estilo.TEXTO_FRACO)
var _miolo := VBoxContainer.new()
## O que se diz da peça rola quando não cabe: a letra não encolhe.
var _rolo := Rolo.new(8)
## O que tem de estar sempre à vista, por baixo do que rola: o poder que se lê, o aviso.
var _pe := VBoxContainer.new()
var _falta := Estilo.rotulo("", 23, Estilo.PIOR)
var _preco := Control.new()
var _custo := Vector2i.ZERO
var _recebe := false
var _fazer := FichaDoHeroi.botao("", 40, Vector2(330, 96), true)
var _trancar := BotaoToque.new("")


func _init(nome: String, abas: Array[String]) -> void:
	name = nome
	if JanelaDeQuem.RETRATOS.has(nome):
		_quem = JanelaDeQuem.new(nome)
	for a in abas:
		var b := BotaoToque.new(a)
		b.name = "Aba " + a
		Estilo.por_letra(b, 27)
		b.clip_text = true
		b.resized.connect(Estilo.caber.bind(b))
		b.tocado.connect(func() -> void:
			Som.tocar("toque", -10.0)
			mostrar_aba(a))
		_abas[a] = b


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(Estilo.veludo())
	_corpo.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_corpo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_corpo)
	for a: String in _abas:
		add_child(_abas[a])
	add_child(_moedas)
	_fechar.tocado.connect(fechar_tela)
	add_child(_fechar)
	_opcoes.tocado.connect(func() -> void: quer_opcoes.emit())
	add_child(_opcoes)
	if _quem:
		_corpo.add_child(_quem)
	_do_monte.add_theme_stylebox_override("panel", Estilo.moldura("fina", 17.0))
	_do_monte.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_corpo.add_child(_do_monte)
	_do_monte.add_child(_montes)
	_montes.add_child(_rolo_dos_montes)
	_montar()
	_montar_a_peca()
	_na_pergunta.add_theme_stylebox_override("panel", Estilo.moldura("grossa", 34.0))
	_na_pergunta.add_child(_pergunta)
	add_child(_na_pergunta)
	_na_pergunta.hide()
	_pergunta.visibility_changed.connect(func() -> void:
		_na_pergunta.visible = _pergunta.visible
		_corpo.visible = not _pergunta.visible)
	for c: Control in [_quadro, _do_monte]:
		c.minimum_size_changed.connect(func() -> void: _arrumar.call_deferred())
	resized.connect(_arrumar)
	hide()


func _montar_a_peca() -> void:
	_quadro.add_theme_stylebox_override("panel", Estilo.moldura("grossa", 22.0))
	_quadro.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_corpo.add_child(_quadro)
	var coluna := VBoxContainer.new()
	coluna.add_theme_constant_override("separation", 4)
	_quadro.add_child(coluna)
	var cabeca := HBoxContainer.new()
	cabeca.add_theme_constant_override("separation", 16)
	coluna.add_child(cabeca)
	_cela.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	cabeca.add_child(_cela)
	var ditos := VBoxContainer.new()
	ditos.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ditos.alignment = BoxContainer.ALIGNMENT_CENTER
	ditos.add_theme_constant_override("separation", -2)
	cabeca.add_child(ditos)
	_nome.add_theme_constant_override("line_spacing", -6)
	_estado.add_theme_constant_override("separation", 7)
	for c: Control in [_nome, _grau, _estado]:
		ditos.add_child(c)
	_trancar.name = "Trancar"
	_trancar.custom_minimum_size = Vector2(74, 74)
	_trancar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_trancar.draw.connect(func() -> void:
		var presa := Itens.trancada(escolhida)
		Folhas.no_meio(_trancar, "luta", "s_cadeado", _trancar.size / 2.0, 36.0, Estilo.OURO if presa else Estilo.APAGADO))
	_trancar.tocado.connect(_trancar_a_escolhida)
	cabeca.add_child(_trancar)
	coluna.add_child(FichaDoHeroi._divisor())
	coluna.add_child(_rolo)
	for l: Label in [_nome, _texto, _poder, _junto, _falta]:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.custom_minimum_size.x = 200.0
	_falta.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_miolo.add_theme_constant_override("separation", 6)
	for c: Control in [_compara, _miolo, _poder, _linhas, _texto, _junto]:
		_rolo.dentro.add_child(c)
	coluna.add_child(_pe)
	coluna.add_child(_falta)
	_preco.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_preco.draw.connect(_desenhar_o_preco)
	_corpo.add_child(_preco)
	_fazer.name = "Fazer"
	_fazer.clip_text = true
	_fazer.resized.connect(Estilo.caber.bind(_fazer))
	_fazer.tocado.connect(func() -> void:
		if not _fazer.disabled:
			_fazer_com_a_peca())
	_corpo.add_child(_fazer)


# --- o que cada tela diz ---

func _montar() -> void:
	pass


## Atualiza os montes do meio.
func _por_montes() -> void:
	pass


## Atualiza o que é só desta tela na peça escolhida: `_miolo`, a comparação, `_botao` e `_custa`.
func _por_a_peca() -> void:
	pass


func _fazer_com_a_peca() -> void:
	pass


## `r` = o lugar dos montes, já sem a moldura.
func _medir_montes(_em_pe: bool, _r: Vector2) -> void:
	pass


func _sem_peca() -> String:
	return "Toque numa peça"


# --- abrir e fechar ---

func abrir(de_quem: Heroi, do_mosteiro: Mosteiro, fala: String) -> void:
	heroi = de_quem
	mosteiro = do_mosteiro
	heroi.ver_a_bolsa()
	escolhida = {}
	if _quem:
		_quem.fala = fala
	_pergunta.esquecer()
	show()
	_arrumar()
	mostrar_aba(_abas.keys()[0] if not _abas.is_empty() else "")


func fala() -> String:
	return _quem.fala if _quem else ""


func fechar_tela() -> void:
	_pergunta.esquecer()
	hide()
	fechou.emit()


func mostrar_aba(qual: String) -> void:
	aba = qual
	escolhida = {}
	for a: String in _abas:
		Estilo.vestir_aba(_abas[a], a == qual)
	_pergunta.esquecer()
	_rolo_dos_montes.ao_alto()
	atualizar()


func escolher(item: Dictionary) -> void:
	escolhida = item
	Som.tocar("toque", -10.0)
	atualizar()


func atualizar() -> void:
	_moedas.por(heroi)
	_por_montes()
	for monte: Control in [_miolo, _pe, _estado]:
		Cartao.esvaziar(monte)
	var tem := not escolhida.is_empty()
	_cela.visible = tem
	_fazer.visible = tem
	_trancar.visible = tem
	_preco.hide()
	_custo = Vector2i.ZERO
	_falta.text = ""
	_texto.text = ""
	_compara.hide()
	TextoDaPeca.por_poder(_poder, heroi, escolhida)
	TextoDaPeca.por_junto(_junto, heroi, escolhida)
	_linhas.por(escolhida)
	if tem:
		_cela.por(escolhida)
		_nome.text = Itens.nome(escolhida)
		_nome.add_theme_color_override("font_color", Itens.cor(escolhida).lightened(0.12))
		_grau.text = FichaDoHeroi.que_e(escolhida)
	else:
		_nome.text = _sem_peca()
		_nome.add_theme_color_override("font_color", Estilo.TEXTO)
		_grau.text = ""
	_nome.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT if tem else HORIZONTAL_ALIGNMENT_CENTER
	Estilo.vestir(_trancar, Itens.trancada(escolhida))
	_trancar.queue_redraw()
	_por_a_peca()
	_grau.visible = _grau.text != ""
	_falta.visible = _falta.text != "" and _fazer.text != _falta.text
	_texto.visible = _texto.text != ""
	Estilo.crescer(_quadro)
	Estilo.caber(_fazer)
	if not is_same(escolhida, _lida):  # outra peça: lê-se do começo
		_lida = escolhida
		_rolo.ao_alto()
	_arrumar()


## O que ele veste contra esta, em números da ficha.
func _por_a_comparacao() -> void:
	if heroi.vestida(escolhida):
		_dizer_o_estado("certo", "Está vestida", Estilo.TEXTO_FRACO)
		return
	var c := Comparacao.da_ficha(heroi, escolhida, 3 if _baixa() else 4)
	_compara.por("No corpo", "Com esta", c[0], _baixa())
	var melhor := FichaDoHeroi.melhora(heroi, escolhida)
	if melhor:
		_dizer_o_estado("sobe", "Melhor que a sua", Estilo.MELHOR)
	if not (c[1] as Array).is_empty():
		_texto.text = "Com ela: " + ", ".join(c[1]) + "."


func _dizer_o_estado(peca: String, texto: String, cor: Color) -> void:
	_estado.add_child(Cartao.sinal(peca, cor, 22.0))
	_estado.add_child(Estilo.rotulo(texto, 22, cor))


func _baixa() -> bool:
	return size.x > size.y and size.y < 660.0


## Pede a certeza no lugar de tudo.
func perguntar(texto: String, sim: String, faz: Callable) -> void:
	_corpo.hide()
	_na_pergunta.show()
	_pergunta.perguntar(texto, sim, faz)
	Estilo.crescer(_pergunta)


func _trancar_a_escolhida() -> void:
	if escolhida.is_empty():
		return
	heroi.trancar(escolhida, not Itens.trancada(escolhida))
	Som.tocar("machado_preso", -8.0)
	atualizar()


## O osso: o que faz e, se não pode, o que falta. O que falta para pagar vai no próprio osso; o resto lê-se por cima.
func _botao(texto: String, falta := "") -> void:
	_fazer.text = falta if falta.begins_with("Falta") else texto
	_fazer.disabled = falta != ""
	_falta.text = falta


## A chapa do preço. `recebe`: é o que ele ganha, com um mais.
func _custa(ouro: int, ferro := 0, recebe := false) -> void:
	_custo = Vector2i(ouro, ferro)
	_recebe = recebe
	_preco.show()
	_preco.queue_redraw()


func _desenhar_o_preco() -> void:
	Estilo.moldura("fio").por(_preco.get_canvas_item(), Rect2(Vector2.ZERO, _preco.size))
	var partes: Array[Array] = []
	if _custo.x > 0:
		partes.append([_custo.x, Moedas.moeda, cor_do_preco(_custo.x, 0, Estilo.TEXTO)])
	if _custo.y > 0:
		partes.append([_custo.y, Moedas.barra, cor_do_preco(0, _custo.y, Estilo.TEXTO)])
	var w := (_preco.size.x - 24.0) / maxi(partes.size(), 1)
	for i in partes.size():
		var texto := ("+" if _recebe else "") + Moedas.milhar(partes[i][0])
		var letra := Estilo.que_caiba(texto, 29, w - 42.0, Estilo.numero())
		var larg := Estilo.numero().get_string_size(texto, HORIZONTAL_ALIGNMENT_LEFT, -1, letra).x
		var x := 12.0 + i * w + (w - larg - 36.0) / 2.0
		(partes[i][1] as Callable).call(_preco, Vector2(x + 14.0, _preco.size.y / 2.0), 13.0)
		_preco.draw_string(Estilo.numero(), Vector2(x + 36.0, _preco.size.y / 2.0 + letra * 0.35), texto, HORIZONTAL_ALIGNMENT_LEFT, -1, letra, Estilo.MELHOR if _recebe else partes[i][2])


## "Faltam 30 de ouro e 2 de Ferro". "" = chega.
func falta_para_pagar(ouro: int, ferro := 0) -> String:
	var faltam: Array[String] = []
	for par: Array in [[ouro - heroi.ouro, "ouro"], [ferro - heroi.ferro, "Ferro"]]:
		if par[0] > 0:
			faltam.append("%d de %s" % par)
	return "" if faltam.is_empty() else "Faltam " + " e ".join(faltam)


func cor_do_preco(ouro: int, ferro := 0, tinta := Estilo.OURO) -> Color:
	return tinta if heroi.pode_pagar(ouro, ferro) else Estilo.PIOR


func _dizer_no_pe(texto: String, cor: Color, letra := 23) -> void:
	_pe.add_child(Cartao.meio(Estilo.rotulo(texto, letra, cor)))


func _arrumar() -> void:
	if size.x < 10.0:
		return
	var em_pe := size.y > size.x
	_fechar.position = Vector2(size.x - (78.0 if em_pe else 88.0), 4)
	_opcoes.position = _fechar.position - Vector2(74, 0)
	_moedas.size = Vector2(236, 66)
	_moedas.position = Vector2(14, 4) if em_pe else Vector2(_opcoes.position.x - 246.0, 4)
	var pedem := 0.0
	for a: String in _abas:
		pedem += float(LARGURA_DAS_ABAS.get(a, 146.0))
	var cabe := size.x - 20.0 if em_pe else _moedas.position.x - 22.0
	var k := (cabe - 6.0 * (_abas.size() - 1)) / maxf(pedem, 1.0) if em_pe else minf(1.0, (cabe - 6.0 * (_abas.size() - 1)) / maxf(pedem, 1.0))
	var x := 10.0 if em_pe else 22.0
	for a: String in _abas:
		var b: Control = _abas[a]
		b.size = Vector2(float(LARGURA_DAS_ABAS.get(a, 146.0)) * minf(k, 1.6), 70)
		b.position = Vector2(x, 80.0 if em_pe else 3.0)
		x += b.size.x + 6.0
	var topo := (158.0 if not _abas.is_empty() else 80.0) if em_pe else 86.0
	if em_pe:
		var l := size.x - 28.0
		if _quem:
			_quem.position = Vector2(14, topo)
			_quem.size = Vector2(l, 138)
			topo += 146.0
		var pe := size.y - 122.0
		var do_meio := (pe - topo) * 0.42
		_do_monte.position = Vector2(14, topo)
		_do_monte.size = Vector2(l, do_meio)
		_quadro.position = Vector2(14, topo + do_meio + 10.0)
		_quadro.size = Vector2(l, pe - topo - do_meio - 22.0)
		_preco.position = Vector2(14, size.y - 116.0)
		_preco.size = Vector2(l * 0.38, 92)
		_fazer.position = Vector2(14.0 + l * 0.4, size.y - 118.0)
		_fazer.size = Vector2(l * 0.6, 100)
	else:
		if _quem:
			_quem.position = Vector2(4, topo)
			_quem.size = Vector2(320, size.y - topo - 16.0)
		_do_monte.position = Vector2(330 if _quem else 14, topo + 6.0)
		_do_monte.size = Vector2(342 if _quem else 658, size.y - topo - 22.0)
		_quadro.position = Vector2(690, topo + 8.0)
		_quadro.size = Vector2(size.x - 706.0, size.y - topo - 134.0)
		_preco.position = Vector2(694, size.y - 107.0)
		_preco.size = Vector2(226, 88)
		_fazer.position = Vector2(928, size.y - 114.0)
		_fazer.size = Vector2(size.x - 938.0, 100)
	_na_pergunta.size = Vector2(minf(size.x - 40.0, 820.0), minf(size.y - 200.0, 420.0))
	_na_pergunta.position = (size - _na_pergunta.size) / 2.0 + Vector2(0, 30)
	_cela.custom_minimum_size = Vector2.ONE * (78.0 if _baixa() else 100.0)
	_medir_montes(em_pe, _do_monte.size - Vector2(34, 34))
