class_name JanelaDaBuild
extends Control
## O cartão por cima da página Habilidades: dar nome a uma build, guardar por cima, apagar, e dizer o que ficou de fora numa troca.

signal mudou

var heroi: Heroi
var _caixa := PanelContainer.new()
var _coluna := VBoxContainer.new()
var _nome: LineEdit


func _init() -> void:
	name = "Janela da build"


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var veu := ColorRect.new()
	veu.color = Color(0, 0, 0, 0.74)
	add_child(veu)
	veu.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_caixa.add_theme_stylebox_override("panel", Estilo.moldura("grossa", 32.0))
	_coluna.add_theme_constant_override("separation", 12)
	_caixa.add_child(_coluna)
	add_child(_caixa)
	_caixa.minimum_size_changed.connect(func() -> void: _arrumar.call_deferred())
	resized.connect(_arrumar)
	hide()


func guardar_nova(h: Heroi) -> void:
	heroi = h
	_abrir("Guardar esta build", "Leva as habilidades, a barra e as peças que você veste.")
	_por_o_nome("", Builds.nome_certo(h, ""))
	_fila([["Voltar", hide, false], ["Guardar", func() -> void: _feito(Builds.guardar(heroi, _nome.text) >= 0), true]])


func abrir(h: Heroi, i: int, pode_trocar: bool) -> void:
	heroi = h
	var igual := Builds.igual_a(h, i)
	_abrir(h.builds[i]["nome"], "É a que você usa agora." if igual else "Você mudou alguma coisa desde que a guardou.")
	_faltas(i)
	_por_o_nome(h.builds[i]["nome"], Builds.nome_certo(h, "", i))
	if igual:
		_fila([["Apagar build", _certeza.bind(i, pode_trocar), false], ["Pronto", func() -> void: _dar_nome(i), true]])
	else:
		_fila([["Apagar build", _certeza.bind(i, pode_trocar), false], ["Voltar à guardada" if pode_trocar else "Pronto", func() -> void:
			_dar_nome(i, not pode_trocar)
			if pode_trocar:
				trocar(heroi, i, true), false]])
		_fila([["Guardar por cima", func() -> void: _feito(Builds.guardar(heroi, _nome.text, i) >= 0), true]])


## Troca e, se alguma peça ficou de fora, diz qual e o que ficou no lugar dela.
func trocar(h: Heroi, i: int, pode: bool) -> void:
	heroi = h
	var foi := Builds.usar(h, i, pode)
	if not foi["trocou"]:
		Som.tocar("recusa", -4.0)
		_abrir("Agora não", "Para trocar de build, saia da luta.")
		_fila([["Entendi", hide, true]])
		return
	Som.tocar("vestir", -2.0)
	mudou.emit()
	var faltam: Array = foi["faltam"]
	if faltam.is_empty():
		hide()
		return
	_abrir("%s, sem %s" % [h.builds[i]["nome"], "uma peça" if faltam.size() == 1 else "%d peças" % faltam.size()], "O resto da build está no lugar. Você não tem mais:")
	for f: Dictionary in faltam:
		_coluna.add_child(Cartao.linha("fecha", "%s. %s" % [f["nome"], "Ficou %s." % f["fica"] if f["fica"] != "" else "Esse lugar ficou vazio."], Estilo.PIOR, 24))
	_coluna.add_child(Cartao.meio(Estilo.rotulo("Vista outra e guarde por cima para acertar a build.", 23, Estilo.TEXTO_FRACO)))
	_fila([["Entendi", hide, true]])


func _certeza(i: int, pode_trocar: bool) -> void:
	_abrir("Apagar %s?" % heroi.builds[i]["nome"], "Só se apaga a lista. As peças e os pontos continuam seus.")
	_fila([["Apagar mesmo", func() -> void:
		Builds.apagar(heroi, i)
		_feito(true), false], ["Ficar com ela", func() -> void: abrir(heroi, i, pode_trocar), true]])


func _faltas(i: int) -> void:
	var n := Builds.faltam(heroi, i)
	if n > 0:
		_coluna.add_child(Cartao.linha("fecha", "%s desta build não existe%s mais." % ["Uma peça" if n == 1 else "%d peças" % n, "" if n == 1 else "m"], Estilo.PIOR, 24))


func _dar_nome(i: int, fecha := true) -> void:
	if _nome.text.strip_edges() != "":
		Builds.dar_nome(heroi, i, _nome.text)
	if fecha:
		_feito(true)


func _feito(bem: bool) -> void:
	Som.tocar("pronta" if bem else "recusa", -4.0)
	hide()
	mudou.emit()


# --- as partes ---

func _abrir(titulo: String, linha: String) -> void:
	Cartao.esvaziar(_coluna)
	_coluna.add_child(Cartao.meio(Estilo.nome(titulo, 38)))
	_coluna.add_child(Cartao.meio(Estilo.rotulo(linha, 24, Estilo.TEXTO_FRACO)))
	show()
	_arrumar()


func _por_o_nome(texto: String, sugere: String) -> void:
	_nome = LineEdit.new()
	_nome.name = "Nome da build"
	_nome.max_length = Builds.LETRAS
	_nome.text = texto
	_nome.placeholder_text = sugere
	_nome.alignment = HORIZONTAL_ALIGNMENT_CENTER
	_nome.custom_minimum_size.y = 72.0
	_nome.context_menu_enabled = false
	_nome.add_theme_font_override("font", Estilo.numero())
	_nome.add_theme_font_size_override("font_size", 30)
	_nome.add_theme_color_override("font_color", Estilo.TEXTO)
	_nome.add_theme_color_override("font_placeholder_color", Estilo.TEXTO_FRACO)
	_nome.add_theme_color_override("caret_color", Estilo.DESTAQUE)
	var fundo := StyleBoxFlat.new()
	fundo.bg_color = Color(0.03, 0.028, 0.03, 0.92)
	fundo.border_color = Color("8d7a55")
	fundo.set_border_width_all(2)
	fundo.set_content_margin_all(10.0)
	for e: String in ["normal", "focus", "read_only"]:
		_nome.add_theme_stylebox_override(e, fundo)
	var rotulo := Cartao.meio(Estilo.rotulo("Nome: toque para escrever", 22, Estilo.TEXTO_FRACO))
	_coluna.add_child(rotulo)
	_coluna.add_child(_nome)
	if OS.has_feature("web") and DisplayServer.is_touchscreen_available():  # no celular, a caixa do próprio navegador é que abre o teclado
		_nome.editable = false
		_nome.gui_input.connect(func(e: InputEvent) -> void:
			if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT and not e.pressed:
				_nome.text = _do_navegador(_nome.text))


static func _do_navegador(texto: String) -> String:
	var r: Variant = JavaScriptBridge.eval("window.prompt('Nome da build:', %s)" % JSON.stringify(texto), true)
	return (r as String).left(Builds.LETRAS) if r is String else texto


func _fila(botoes: Array) -> void:
	var fila := HBoxContainer.new()
	fila.alignment = BoxContainer.ALIGNMENT_CENTER
	fila.add_theme_constant_override("separation", 14)
	for q: Array in botoes:  # [texto, o que faz, é o lacre]
		var b := FichaDoHeroi.botao(q[0], 30 if q[2] else 25, Vector2(0, 92 if q[2] else 80), q[2])
		b.name = q[0]
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL if botoes.size() > 1 else Control.SIZE_SHRINK_CENTER
		b.custom_minimum_size.x = 0.0 if botoes.size() > 1 else 372.0
		b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		b.size_flags_stretch_ratio = 1.5 if q[2] else 1.0
		b.clip_text = true
		b.resized.connect(Estilo.caber.bind(b))
		b.tocado.connect(func() -> void:
			Som.tocar("toque", -10.0)
			(q[1] as Callable).call())
		fila.add_child(b)
	_coluna.add_child(fila)
	_arrumar()


## Encostado ao alto numa tela deitada: o teclado do celular sobe por baixo.
func _arrumar() -> void:
	if size.x < 10.0:
		return
	var larg := minf(size.x - 36.0, 620.0)
	_caixa.size = Vector2(larg, 0)
	var alto := _caixa.get_combined_minimum_size().y
	_caixa.position = Vector2((size.x - larg) / 2.0, maxf((size.y - alto) * 0.42, 8.0))
	_caixa.size = Vector2(larg, alto)
