class_name TelaDoPatio
extends Control
## A moldura das telas do pátio: abas em cima, o ouro e o Ferro, a fala da visita, os montes à esquerda e a peça escolhida à direita.
## Cobre tudo e o jogo espera parado. Cada tela diz as suas abas, os seus montes e o que o botão faz.

signal fechou
## Algo mudou de dono ou de preço: quem escuta salva já.
signal mexeu

const FOLGA := 16.0

var heroi: Heroi
var mosteiro: Mosteiro
var aba := ""
## A peça escolhida, a própria. Vazia = nenhuma.
var escolhida: Dictionary = {}
var _lida: Dictionary = {}
var _abas: Dictionary = {}
var _quadro := PanelContainer.new()
var _coluna := VBoxContainer.new()
var _moedas := Moedas.new()
var _fechar: BotaoToque
var _fala := Estilo.rotulo("", 25, Estilo.CALOR.lightened(0.45))
## O miolo: deitado, lado a lado; em pé, um por cima do outro.
var _corpo := BoxContainer.new()
var _topo := HBoxContainer.new()
## Em pé, quatro abas não cabem ao lado do ouro: vão para uma linha delas.
var _fila_das_abas := HBoxContainer.new()
var _esquerda := VBoxContainer.new()
## A peça: os textos e, por baixo (no baú, ao lado), os botões.
var _direita := BoxContainer.new()
var _fila := BoxContainer.new()
var _textos := VBoxContainer.new()
var _pergunta := Pergunta.new()
# a peça escolhida
var _nome := Estilo.rotulo("", 28)
var _texto := Estilo.rotulo("", 24, Estilo.TEXTO_FRACO)
var _poder := Estilo.rotulo("", 23)
var _muda := TextoDaPeca.novo_muda()
var _junto := Estilo.rotulo("", 23, Estilo.TEXTO_FRACO)
var _miolo := VBoxContainer.new()
## Os textos da peça e o miolo da tela rolam quando não cabem: a letra não encolhe.
var _rolo := Rolo.new(8)
## O que tem de estar sempre à vista, por baixo do que rola: o preço, o poder que se lê.
var _pe := VBoxContainer.new()
var _falta := Estilo.rotulo("", 23, Estilo.VIDA_BAIXA.lightened(0.25))
var _fazer := FichaDoHeroi.botao("", 28, Vector2(290, 88), true)
var _trancar := FichaDoHeroi.botao("Trancar", 24, Vector2(170, 88))


func _init(nome: String, abas: Array[String]) -> void:
	name = nome
	for a in abas:
		var b := FichaDoHeroi.botao(a, 27, Vector2(190, 76))
		b.name = "Aba " + a
		b.tocado.connect(func() -> void:
			Som.tocar("toque", -10.0)
			mostrar_aba(a))
		_abas[a] = b


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_quadro.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var vazia := StyleBoxEmpty.new()
	vazia.set_content_margin_all(FOLGA)
	_quadro.add_theme_stylebox_override("panel", vazia)
	add_child(Estilo.veludo())
	add_child(_quadro)
	_quadro.add_child(_coluna)
	_coluna.add_theme_constant_override("separation", 8)
	var topo := _topo
	for f: HBoxContainer in [_topo, _fila_das_abas]:
		f.add_theme_constant_override("separation", 10)
		_coluna.add_child(f)
	for a: String in _abas:
		topo.add_child(_abas[a])
	var vao := Control.new()
	vao.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	topo.add_child(vao)
	topo.add_child(_moedas)
	_fechar = FichaDoHeroi.botao("Fechar", 27, Vector2(120, 76))
	_fechar.name = "Fechar"
	_fechar.tocado.connect(fechar_tela)
	topo.add_child(_fechar)
	for b: Button in _abas.values() + [_fechar, _fazer, _trancar]:
		b.clip_text = true
		b.resized.connect(Estilo.caber.bind(b))
	_fala.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_coluna.add_child(_fala)
	_corpo.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_corpo.add_theme_constant_override("separation", 22)
	_coluna.add_child(_corpo)
	_coluna.add_child(_pergunta)
	_esquerda.add_theme_constant_override("separation", 8)
	_direita.add_theme_constant_override("separation", 8)
	_direita.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_direita.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_corpo.add_child(_esquerda)
	_corpo.add_child(_direita)
	_montar()
	_montar_a_peca()
	resized.connect(_arrumar)
	hide()


func _montar_a_peca() -> void:
	for l: Label in [_nome, _texto, _poder, _junto, _falta]:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_miolo.add_theme_constant_override("separation", 6)
	_textos.add_theme_constant_override("separation", 8)
	_textos.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_textos.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_direita.vertical = true
	_direita.add_child(_textos)
	for c: Control in [_poder, _texto, _miolo, _muda, _junto]:
		_rolo.dentro.add_child(c)
	var cabeca := HBoxContainer.new()  # o "Ver mais" ao lado do nome: o texto fica com a altura toda
	cabeca.add_theme_constant_override("separation", 12)
	_nome.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	cabeca.add_child(_nome)
	_rolo.por_botao_em(cabeca)
	for c: Control in [cabeca, _rolo, _pe, _falta]:
		_textos.add_child(c)
	_fila.add_theme_constant_override("separation", 12)
	_direita.add_child(_fila)
	_fazer.name = "Fazer"
	_fazer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_fazer.tocado.connect(func() -> void:
		if not _fazer.disabled:
			_fazer_com_a_peca())
	_fila.add_child(_fazer)
	_trancar.name = "Trancar"
	_trancar.tocado.connect(_trancar_a_escolhida)
	_fila.add_child(_trancar)


# --- o que cada tela diz ---

func _montar() -> void:
	pass


## Atualiza os montes da esquerda.
func _por_montes() -> void:
	pass


## Atualiza o que é só desta tela na peça escolhida: `_miolo`, `_fazer` e `_falta`.
func _por_a_peca() -> void:
	pass


func _fazer_com_a_peca() -> void:
	pass


func _medir_montes(_em_pe: bool, _largo: float) -> void:
	pass


func _sem_peca() -> String:
	return "Toque numa peça"


# --- abrir e fechar ---

func abrir(de_quem: Heroi, do_mosteiro: Mosteiro, fala: String) -> void:
	heroi = de_quem
	mosteiro = do_mosteiro
	heroi.ver_a_bolsa()
	escolhida = {}
	_fala.text = fala
	_fala.visible = fala != ""
	_pergunta.esquecer()
	show()
	_arrumar()
	mostrar_aba(_abas.keys()[0] if not _abas.is_empty() else "")
	for i in 3:  # texto que quebra linha só sabe a altura depois de medido
		await get_tree().process_frame
		_arrumar()


func fechar_tela() -> void:
	_pergunta.esquecer()
	hide()
	fechou.emit()


func mostrar_aba(qual: String) -> void:
	aba = qual
	escolhida = {}
	for a: String in _abas:
		FichaDoHeroi.pintar(_abas[a], a == qual)
	_pergunta.esquecer()
	atualizar()


func escolher(item: Dictionary) -> void:
	escolhida = item
	Som.tocar("toque", -10.0)
	atualizar()


func atualizar() -> void:
	_corpo.visible = not _pergunta.visible
	_moedas.por(heroi)
	_por_montes()
	for monte: Control in [_miolo, _pe]:
		for c in monte.get_children():
			monte.remove_child(c)
			c.queue_free()
	var tem := not escolhida.is_empty()
	_texto.visible = true
	_muda.visible = tem
	_fazer.visible = tem
	_trancar.visible = tem
	_trancar.text = "Destrancar" if Itens.trancada(escolhida) else "Trancar"
	Estilo.caber(_trancar)
	_falta.text = ""
	_falta.add_theme_color_override("font_color", Estilo.VIDA_BAIXA.lightened(0.25))
	TextoDaPeca.por_poder(_poder, heroi, escolhida)
	TextoDaPeca.por_junto(_junto, heroi, escolhida)
	if tem:
		TextoDaPeca.por_nome(_nome, escolhida)
		_texto.text = TextoDaPeca.das_linhas(escolhida)
		TextoDaPeca.mudancas(_muda, heroi, escolhida)
	else:
		_nome.text = _sem_peca()
		_nome.add_theme_color_override("font_color", Estilo.TEXTO)
		_texto.text = ""
	_por_a_peca()
	_falta.visible = _falta.text != ""
	_texto.visible = _texto.visible and _texto.text != ""
	_rolo.visible = tem or _miolo.get_child_count() > 0
	Estilo.crescer(_direita)
	if not is_same(escolhida, _lida):  # outra peça: lê-se do começo
		_lida = escolhida
		_rolo.ao_alto()


## Pede a certeza no lugar do miolo.
func perguntar(texto: String, sim: String, faz: Callable) -> void:
	_corpo.hide()
	_pergunta.perguntar(texto, sim, func() -> void:
		faz.call()
		_corpo.show())
	if not _pergunta.visibility_changed.is_connected(_depois_da_pergunta):
		_pergunta.visibility_changed.connect(_depois_da_pergunta)


func _depois_da_pergunta() -> void:
	_corpo.visible = not _pergunta.visible


func _trancar_a_escolhida() -> void:
	if escolhida.is_empty():
		return
	heroi.trancar(escolhida, not Itens.trancada(escolhida))
	Som.tocar("machado_preso", -8.0)
	atualizar()


## O botão grande: o que diz e, se não pode, o que falta por escrito.
func _botao(texto: String, falta := "") -> void:
	_fazer.text = texto
	_fazer.disabled = falta != ""
	_fazer.add_theme_color_override("font_disabled_color", Estilo.VIDA_BAIXA.lightened(0.25) if falta != "" else Estilo.TEXTO)
	_falta.text = falta
	Estilo.caber(_fazer)


## "Faltam 30 de ouro e 2 de Ferro". "" = chega.
func falta_para_pagar(ouro: int, ferro := 0) -> String:
	var faltam: Array[String] = []
	for par: Array in [[ouro - heroi.ouro, "ouro"], [ferro - heroi.ferro, "Ferro"]]:
		if par[0] > 0:
			faltam.append("%d de %s" % par)
	return "" if faltam.is_empty() else "Faltam " + " e ".join(faltam)


func cor_do_preco(ouro: int, ferro := 0, tinta := Estilo.OURO) -> Color:
	return tinta if heroi.pode_pagar(ouro, ferro) else Estilo.VIDA_BAIXA.lightened(0.25)


func _arrumar() -> void:
	# desenhada para 720 de altura: em tela baixa encolhe inteira, em vez de sair por baixo
	var tela := get_viewport_rect().size
	var k := minf(1.0, tela.y / 720.0) if tela.x > tela.y else 1.0
	scale = Vector2(k, k)
	size = tela / k
	var em_pe := size.y > size.x
	_corpo.vertical = em_pe
	var a_parte := em_pe and _abas.size() > 3
	_fila_das_abas.visible = a_parte
	for a: String in _abas:
		var b: Control = _abas[a]
		b.custom_minimum_size.x = 142.0 if em_pe else (196.0 if _abas.size() < 4 else 176.0)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL if a_parte else Control.SIZE_FILL
		if (b.get_parent() == _fila_das_abas) != a_parte:
			b.reparent(_fila_das_abas if a_parte else _topo, false)
			if not a_parte:
				_topo.move_child(b, _abas.keys().find(a))
	_moedas.custom_minimum_size.x = 110.0 if em_pe else Moedas.LADO.x
	_fechar.custom_minimum_size.x = 112.0 if em_pe else 120.0
	_medir_montes(em_pe, size.x)
