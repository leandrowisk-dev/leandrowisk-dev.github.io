class_name TelaDoMundo
extends CanvasLayer
## O que a tela mostra andando pelo mundo: direcional, botão do mapa, botão de usar, onde se está e o destino.

signal pediu_mapa
signal pediu_usar

const MARGEM := 26.0

var mapa: Mapa
var _jogo := Control.new()
var _botao_mapa := BotaoToque.new("Mapa")
var _usar := BotaoToque.new("Usar")
var _onde := Estilo.rotulo("", 26)
var _destino := Estilo.rotulo("", 24, Estilo.CALOR.lightened(0.3))
var _aviso := Estilo.rotulo("", 42)
var _anda: Tween


func _init(o_mapa: Mapa) -> void:
	name = "Tela"
	mapa = o_mapa


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_jogo.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_jogo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_jogo)
	var polegar := Direcional.new()
	polegar.process_mode = Node.PROCESS_MODE_PAUSABLE
	_jogo.add_child(polegar)
	for b: BotaoToque in [_botao_mapa, _usar]:
		b.add_theme_font_size_override("font_size", 28)
		for e: String in ["normal", "hover", "pressed", "hover_pressed"]:
			b.add_theme_stylebox_override(e, Estilo.caixa(Estilo.FUNDO, Estilo.BORDA if b == _botao_mapa else Estilo.VERDE, 14, 3))
		_jogo.add_child(b)
	_botao_mapa.size = Vector2(130, 84)
	_usar.size = Vector2(170, 110)
	_usar.hide()
	_botao_mapa.tocado.connect(func() -> void: pediu_mapa.emit())
	_usar.tocado.connect(func() -> void: pediu_usar.emit())
	_aviso.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_aviso.modulate.a = 0.0
	for r: Label in [_onde, _destino, _aviso]:
		_jogo.add_child(r)
	add_child(mapa)
	get_viewport().size_changed.connect(_arrumar)
	_arrumar()


func jogando(sim: bool) -> void:
	_jogo.visible = sim


func anunciar(texto: String, cor := Estilo.TEXTO) -> void:
	_aviso.text = texto
	_aviso.add_theme_color_override("font_color", cor)
	if _anda:
		_anda.kill()
	_anda = create_tween()
	_anda.tween_property(_aviso, "modulate:a", 1.0, 0.3)
	_anda.tween_interval(1.8)
	_anda.tween_property(_aviso, "modulate:a", 0.0, 0.6)


func dizer_onde(texto: String) -> void:
	_onde.text = texto


func dizer_destino(texto: String) -> void:
	_destino.text = texto


func pode_usar(sim: bool) -> void:
	_usar.visible = sim


func _arrumar() -> void:
	var janela := get_window()
	var em_pe := janela.size.y > janela.size.x
	janela.content_scale_factor = 1.75 if em_pe else 1.0
	var tela := get_viewport().get_visible_rect().size
	_botao_mapa.position = Vector2(tela.x - MARGEM - _botao_mapa.size.x, 22)
	_usar.position = tela - Vector2(MARGEM + _usar.size.x, MARGEM + _usar.size.y + (90.0 if em_pe else 0.0))
	_onde.position = Vector2(MARGEM, 22)
	_destino.position = Vector2(MARGEM, 58)
	_aviso.size = Vector2(tela.x, 60)
	_aviso.position = Vector2(0, tela.y * 0.2)
