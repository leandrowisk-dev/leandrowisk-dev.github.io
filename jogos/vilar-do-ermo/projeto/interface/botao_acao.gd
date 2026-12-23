class_name BotaoAcao
extends Button
## Botão redondo de ação, com desenho, nome e estado apagado. Apagado ainda se toca: treme e recusa.

var acao := ""
var cor := Estilo.TEXTO
var aceso := true
var _tremor := 0.0
var _afundo := 0.0


static func criar(a_acao: String, texto: String, tamanho: float, a_cor: Color) -> BotaoAcao:
	var b := BotaoAcao.new()
	b.text = texto
	Toque.preparar(b)
	b.name = texto
	b.acao = a_acao
	b.cor = a_cor
	b.custom_minimum_size = Vector2(tamanho, tamanho)
	b.size = b.custom_minimum_size
	b.pivot_offset = b.size / 2.0
	b.add_theme_font_size_override("font_size", 26 if tamanho < 150 else 30)
	b._pintar()
	return b


func _ready() -> void:
	Eventos.recusou.connect(func(a: String) -> void:
		if a == acao:
			_tremor = 0.32)


func _input(evento: InputEvent) -> void:
	if Toque.encostou(self, evento, true):
		_afundo = 1.0
		Eventos.botao_apertado.emit(acao)


func acender(sim: bool) -> void:
	if sim != aceso:
		aceso = sim
		_pintar()
		queue_redraw()


func _pintar() -> void:
	var raio := int(size.x / 2.0)
	var fundo := Color(Estilo.FUNDO_CLARO, 0.9) if aceso else Color(0.1, 0.1, 0.11, 0.62)
	var s := Estilo.caixa(fundo, cor if aceso else Color(0.4, 0.39, 0.38, 0.6), raio, 5 if aceso else 3)
	s.content_margin_top = size.x * 0.52
	for estado: String in ["normal", "hover", "pressed", "disabled", "hover_pressed"]:
		add_theme_stylebox_override(estado, s)
	for estado: String in ["font_color", "font_hover_color", "font_pressed_color", "font_hover_pressed_color"]:
		add_theme_color_override(estado, Estilo.TEXTO if aceso else Estilo.APAGADO)


func _process(delta: float) -> void:
	_afundo = move_toward(_afundo, 0.0, delta * 6.0)
	_tremor = maxf(_tremor - delta, 0.0)
	scale = Vector2.ONE * (1.0 - 0.09 * _afundo)
	rotation = 0.09 * sin(_tremor * 60.0) * _tremor / 0.32


func _draw() -> void:
	var c := Vector2(size.x / 2.0, size.y * 0.36)
	var u := size.x / 100.0
	var tom := cor if aceso else Estilo.APAGADO
	match acao:
		"atacar":  # báculo descendo e o arco do golpe
			draw_line(c + Vector2(-17, 15) * u, c + Vector2(11, -11) * u, tom, 5.0 * u, true)
			draw_circle(c + Vector2(14, -14) * u, 7.0 * u, tom)
			draw_arc(c + Vector2(-8, 8) * u, 31.0 * u, -0.35, 0.75, 14, tom, 3.5 * u, true)
		"erguer":  # caveira subindo do chão
			draw_circle(c + Vector2(0, -5) * u, 13.0 * u, tom)
			draw_rect(Rect2(c + Vector2(-7, 3) * u, Vector2(14, 9) * u), tom)
			var furo := Color(0.12, 0.11, 0.12)
			for x: float in [-5.0, 5.0]:
				draw_circle(c + Vector2(x, -4) * u, 3.6 * u, furo)
			draw_line(c + Vector2(0, 7) * u, c + Vector2(0, 12) * u, furo, 1.8 * u)
			for x: float in [-23.0, 23.0]:
				draw_polyline([c + Vector2(x - 5, 2) * u, c + Vector2(x, -5) * u, c + Vector2(x + 5, 2) * u], tom, 3.0 * u, true)
				draw_line(c + Vector2(x, -4) * u, c + Vector2(x, 11) * u, tom, 3.0 * u, true)
		"colher":  # chama
			draw_colored_polygon(Estilo.chama(c, 19.0 * u), tom)
			draw_colored_polygon(Estilo.chama(c + Vector2(0, 6) * u, 9.5 * u), Color(0.12, 0.11, 0.12, 0.85))
