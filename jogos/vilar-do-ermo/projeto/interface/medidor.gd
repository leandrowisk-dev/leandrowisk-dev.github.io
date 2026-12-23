class_name Medidor
extends Control
## Barra de calor e as três contas do terço.

const BARRA := Rect2(66, 10, 330, 40)
const CONTA := 17.0

var calor := 100.0
var maximo := 100.0
var baixo := 30.0
var contas := 0
var total := 3
var _visto := 100.0
var _relogio := 0.0
var _salto := 0.0


func _init() -> void:
	custom_minimum_size = Vector2(410, 118)
	size = custom_minimum_size
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _ready() -> void:
	baixo = float(Dados.tabela("regras")["venancio"]["calor_baixo"])
	total = int(Dados.tabela("regras")["limites"]["lacaios_vivos"])
	Eventos.partida_comecou.connect(func(c: int, m: int) -> void:
		calor = c
		maximo = m
		_visto = c
		contas = 0)
	Eventos.calor_mudou.connect(func(c: int, m: int) -> void:
		calor = c
		maximo = m
		_salto = 1.0)
	Eventos.contas_mudaram.connect(func(n: int) -> void: contas = n)


func _process(delta: float) -> void:
	_relogio += delta
	_salto = move_toward(_salto, 0.0, delta * 4.0)
	_visto = lerpf(_visto, calor, 1.0 - exp(-4.0 * delta))
	queue_redraw()


func _draw() -> void:
	var pouco := calor <= baixo
	var pulso := 0.5 + 0.5 * sin(_relogio * 9.0) if pouco else 0.0
	var cor := Estilo.CALOR_BAIXO.lerp(Color(1.0, 0.72, 0.4), pulso) if pouco else Estilo.CALOR
	var b := BARRA.grow(3.0 * _salto)
	draw_style_box(Estilo.caixa(Estilo.FUNDO, Estilo.BORDA if not pouco else cor, 10, 3), b.grow(5))
	var dentro := b.grow(-2)
	# rastro claro: quanto acabou de sair
	draw_rect(Rect2(dentro.position, Vector2(dentro.size.x * clampf(_visto / maximo, 0, 1), dentro.size.y)), Color(1, 0.93, 0.8, 0.75))
	draw_rect(Rect2(dentro.position, Vector2(dentro.size.x * clampf(calor / maximo, 0, 1), dentro.size.y)), cor)
	draw_rect(Rect2(dentro.position, Vector2(dentro.size.x * clampf(calor / maximo, 0, 1), dentro.size.y * 0.35)), Color(1, 1, 1, 0.16))
	draw_circle(Vector2(34, 30), 31, Estilo.FUNDO)
	draw_arc(Vector2(34, 30), 31, 0, TAU, 40, Estilo.BORDA if not pouco else cor, 3.0, true)
	draw_colored_polygon(Estilo.chama(Vector2(34, 31), 21), cor)
	var fonte := get_theme_default_font()
	var texto := "%d" % int(calor)
	var onde := b.position + Vector2(12, 31)
	draw_string_outline(fonte, onde, texto, HORIZONTAL_ALIGNMENT_LEFT, -1, 28, 7, Color(0.05, 0.03, 0.02, 0.9))
	draw_string(fonte, onde, texto, HORIZONTAL_ALIGNMENT_LEFT, -1, 28, Estilo.TEXTO)
	# o terço: cada conta acesa é um lacaio de pé
	var y := 88.0
	draw_line(Vector2(66, y), Vector2(84 + total * 50, y), Color(0.42, 0.35, 0.27), 4.0)
	for i in total:
		var c := Vector2(90 + i * 50, y)
		draw_circle(c, CONTA + 3.5, Color(0.05, 0.05, 0.06, 0.9))
		if i < contas:
			draw_circle(c, CONTA, Estilo.VERDE)
			draw_circle(c + Vector2(-5, -5), 5, Color(1, 1, 1, 0.65))
		else:
			draw_arc(c, CONTA - 2, 0, TAU, 28, Color(0.6, 0.55, 0.47), 3.5, true)
	draw_string_outline(fonte, Vector2(94 + total * 50, y + 9), "Lacaios", HORIZONTAL_ALIGNMENT_LEFT, -1, 26, 7, Color(0.03, 0.03, 0.04, 0.9))
	draw_string(fonte, Vector2(94 + total * 50, y + 9), "Lacaios", HORIZONTAL_ALIGNMENT_LEFT, -1, 26, Estilo.TEXTO)
