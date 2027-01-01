class_name TelaDoFirmar
extends Control
## O baú da masmorra: uma lista dos poderes que ele veste ou tem no Livro, com a força de agora e a que ficava. Tocar marca, o botão firma.

## `id` = o poder, ou "" para guardar os pontos.
signal escolheu(id: String)

var _titulo := Cartao.meio(Estilo.nome("Firmar um poder", 40, Estilo.DESTAQUE))
var _sub := Cartao.meio(Estilo.rotulo("", 23, Estilo.TEXTO_FRACO))
var _caixa := PanelContainer.new()
var _rolo := Rolo.new(8)
var _grade := GridContainer.new()
var _diz := Cartao.quebra(Estilo.rotulo("", 23))
var _firmar := FichaDoHeroi.botao("Toque num poder", 34, Vector2(360, 92), true)
var _guardar := FichaDoHeroi.botao("Guardar", 28, Vector2(220, 80))
var _pontos := 0
var _marcado := ""
var _linhas: Dictionary = {}
var _aberta_em := 0


func _init() -> void:
	name = "Firmar"


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var veu := ColorRect.new()
	veu.color = Color(0.02, 0.025, 0.035, 0.82)
	veu.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(veu)
	_caixa.add_theme_stylebox_override("panel", Estilo.moldura("grossa", 20.0))
	_caixa.add_child(_rolo)
	_grade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_grade.add_theme_constant_override("h_separation", 16)
	_grade.add_theme_constant_override("v_separation", 8)
	_rolo.dentro.add_child(_grade)
	_diz.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_diz.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	for no: Control in [_titulo, _sub, _caixa, _diz, _firmar, _guardar]:
		add_child(no)
	_firmar.name = "Firmar"
	_firmar.clip_text = true
	_firmar.tocado.connect(func() -> void:
		if _marcado != "":
			_sair(_marcado))
	_guardar.name = "Guardar"
	_guardar.tocado.connect(_sair.bind(""))
	resized.connect(_arrumar)
	hide()


func abrir(heroi: Heroi, pontos: int) -> void:
	_pontos = pontos
	_marcado = ""
	_linhas.clear()
	_aberta_em = Time.get_ticks_msec()
	Cartao.esvaziar(_grade)
	var todos := Firmar.lista(heroi)
	_sub.text = "+%d pontos de força, na peça e no Livro" % pontos
	for q in todos:
		_grade.add_child(_linha(heroi, q))
	_firmar.visible = not todos.is_empty()
	_firmar.disabled = true
	_firmar.text = "Toque num poder"
	_diz.text = "Toque num poder para ver como fica" if not todos.is_empty() else "Você ainda não tem um poder. Os pontos ficam guardados."
	_caixa.visible = not todos.is_empty()
	_rolo.ao_alto()
	show()
	_arrumar()


func _linha(heroi: Heroi, q: Dictionary) -> BotaoToque:
	var b := BotaoToque.new("")
	var id: String = q["id"]
	b.name = "Poder %d" % (_linhas.size() + 1)
	b.custom_minimum_size = Vector2(0, 64)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.disabled = int(q["tem"]) >= 100
	Estilo.vestir(b)
	var h := HBoxContainer.new()
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	h.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 14)
	h.add_theme_constant_override("separation", 12)
	b.add_child(h)
	h.add_child(Cartao.sinal("certo" if q["veste"] else "vela", Estilo.MELHOR if q["veste"] else Estilo.APAGADO, 30.0))
	var nome := Estilo.nome(Poderes.nome(id), 25, Estilo.LENDARIO_ESCRITO if not b.disabled else Estilo.TEXTO_FRACO)
	nome.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	nome.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	nome.clip_text = true
	nome.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	h.add_child(nome)
	var vai := mini(int(q["tem"]) + _pontos, 100)
	var conta := Estilo.rotulo("Cheio" if b.disabled else "%d para %d" % [q["tem"], vai], 24, Estilo.TEXTO_FRACO if b.disabled else Estilo.MELHOR)
	conta.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(conta)
	_linhas[id] = b
	b.tocado.connect(func() -> void:
		if not _rolo.arrastou():
			_marcar(heroi, id, int(q["tem"]), vai))
	return b


func _marcar(_heroi: Heroi, id: String, tem: int, vai: int) -> void:
	_marcado = id
	for outro: String in _linhas:
		Estilo.vestir(_linhas[outro], outro == id)
	_diz.text = "Agora: %s.\nFica: %s." % [Poderes.texto(id, tem / 100.0), Poderes.texto(id, vai / 100.0)]
	_firmar.disabled = false
	_firmar.text = "Firmar"
	Som.tocar("toque", -10.0)
	_arrumar()


func _arrumar() -> void:
	if size.x < 10.0:
		return
	var em_pe := size.y > size.x
	var larg := minf(size.x - 40.0, 1180.0)
	var x := (size.x - larg) / 2.0
	for l: Label in [_titulo, _sub]:
		l.position.x = 20.0
		l.size = Vector2(size.x - 40.0, 48.0 if l == _titulo else 32.0)
	_titulo.position.y = 8.0 if not em_pe else 60.0
	_sub.position.y = _titulo.position.y + 50.0
	var topo := _sub.position.y + 40.0
	var fim := size.y - (112.0 if not em_pe else 150.0)
	_grade.columns = 1 if em_pe else 2
	var do_diz := 76.0 if not em_pe else 210.0
	_diz.position = Vector2(x, fim - do_diz)
	_diz.size = Vector2(larg, do_diz - 8.0)
	_caixa.position = Vector2(x, topo)
	_caixa.size = Vector2(larg, fim - do_diz - 10.0 - topo)
	_firmar.size = _firmar.custom_minimum_size
	_guardar.size = _guardar.custom_minimum_size
	var junto := _firmar.size.x + 24.0 + _guardar.size.x if _firmar.visible else _guardar.size.x
	_firmar.position = Vector2((size.x - junto) / 2.0, size.y - 104.0 - (30.0 if em_pe else 0.0))
	_guardar.position = Vector2((size.x + junto) / 2.0 - _guardar.size.x, _firmar.position.y + 6.0)
	Estilo.caber(_firmar)


## Meio segundo de espera: o dedo que ainda batia não escolhe sem querer.
func _sair(id: String) -> void:
	if Time.get_ticks_msec() - _aberta_em < 500 and not Robo.is_processing():
		return
	Som.tocar("vestir", -4.0)
	hide()
	escolheu.emit(id)
