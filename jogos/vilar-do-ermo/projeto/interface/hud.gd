class_name Hud
extends CanvasLayer
## Tela do jogo: calor, contas, botões, pausa e painéis. Só escuta `Eventos` e devolve escolhas.

signal pediu(o_que: String)

const MARGEM := 30.0

var _jogo := Control.new()
var _medidor := Medidor.new()
var painel := Painel.new()
var _botoes: Dictionary = {}
var _pausa: BotaoToque
var _ferida := ColorRect.new()
var _dor := 0.0
var _zona := Estilo.rotulo("", 44)


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_montar_ferida()
	_jogo.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_jogo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_jogo)
	var polegar := Direcional.new()
	polegar.process_mode = Node.PROCESS_MODE_PAUSABLE
	_jogo.add_child(polegar)
	_jogo.add_child(_medidor)
	_medidor.position = Vector2(MARGEM, 22)
	_botoes["atacar"] = BotaoAcao.criar("atacar", "Atacar", 190, Color(0.96, 0.84, 0.62))
	_botoes["erguer"] = BotaoAcao.criar("erguer", "Erguer", 142, Estilo.VERDE)
	_botoes["colher"] = BotaoAcao.criar("colher", "Colher", 142, Estilo.CALOR)
	for b: BotaoAcao in _botoes.values():
		_jogo.add_child(b)
	_pausa = BotaoToque.new("II")
	_pausa.name = "Pausa"
	_pausa.size = Vector2(104, 84)
	_pausa.add_theme_font_size_override("font_size", 34)
	for estado: String in ["normal", "hover", "pressed", "hover_pressed"]:
		_pausa.add_theme_stylebox_override(estado, Estilo.caixa(Estilo.FUNDO, Estilo.BORDA, 14, 3))
	_pausa.tocado.connect(func() -> void: pediu.emit("pausar"))
	_jogo.add_child(_pausa)
	_zona.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_zona.modulate.a = 0.0
	_jogo.add_child(_zona)
	add_child(painel)
	painel.escolheu.connect(func(botao: String) -> void: pediu.emit(botao))
	Eventos.opcoes_mudaram.connect(_acender)
	Eventos.partida_comecou.connect(func(_c: int, _m: int) -> void: _acender(false, false))
	Eventos.venancio_ferido.connect(func(_quanto: int) -> void: _dor = 1.0)
	get_viewport().size_changed.connect(_arrumar)
	_arrumar()


## Mostra ou esconde o que só serve jogando.
func jogando(sim: bool) -> void:
	_jogo.visible = sim


func anunciar(texto: String) -> void:
	_zona.text = texto
	var t := create_tween()
	t.tween_property(_zona, "modulate:a", 1.0, 0.35)
	t.tween_interval(1.6)
	t.tween_property(_zona, "modulate:a", 0.0, 0.6)


func _acender(erguer: bool, colher: bool) -> void:
	(_botoes["erguer"] as BotaoAcao).acender(erguer)
	(_botoes["colher"] as BotaoAcao).acender(colher)


func _arrumar() -> void:
	# em pé a tela é estreita: aumenta tudo, senão o botão fica menor que o dedo
	var janela := get_window()
	var em_pe := janela.size.y > janela.size.x
	janela.content_scale_factor = 1.75 if em_pe else 1.0
	var tela := get_viewport().get_visible_rect().size
	var canto := tela - Vector2(MARGEM, MARGEM + (90.0 if em_pe else 0.0))
	(_botoes["atacar"] as Control).position = canto - Vector2(190, 190)
	(_botoes["erguer"] as Control).position = canto - Vector2(172, 348)
	(_botoes["colher"] as Control).position = canto - Vector2(350, 158)
	_pausa.position = Vector2(tela.x - MARGEM - _pausa.size.x, 22)
	_zona.size = Vector2(tela.x, 60)
	_zona.position = Vector2(0, tela.y * 0.2)


## Borda fria que pisca quando ele apanha.
func _montar_ferida() -> void:
	_ferida.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_ferida.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var s := Shader.new()
	s.code = "shader_type canvas_item; uniform float forca = 0.0; void fragment() { vec2 p = abs(UV - 0.5) * 2.0; float b = smoothstep(0.55, 1.15, length(p * p)); COLOR = vec4(0.45, 0.07, 0.06, b * forca); }"
	var m := ShaderMaterial.new()
	m.shader = s
	_ferida.material = m
	_ferida.visible = false
	add_child(_ferida)


func _process(delta: float) -> void:
	_dor = move_toward(_dor, 0.0, delta * 2.2)
	_ferida.visible = _dor > 0.01
	if _ferida.visible:
		(_ferida.material as ShaderMaterial).set_shader_parameter("forca", _dor * 0.85)
