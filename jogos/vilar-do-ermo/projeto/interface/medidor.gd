class_name Medidor
extends Control
## Barra de calor, a da experiência por baixo, o nível e as contas do terço.

const BARRA := Rect2(66, 10, 330, 40)
const CONTA := 15.0

var calor := 100.0
var maximo := 100.0
var baixo := 30.0
var contas := 0
var total := 3
var nivel := 1
## De 0 a 1.
var xp := 0.0
var _xp_visto := 0.0
var _visto := 100.0
var _relogio := 0.0
var _salto := 0.0


func _init() -> void:
	custom_minimum_size = Vector2(470, 118)
	size = custom_minimum_size
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _ready() -> void:
	baixo = float(Dados.tabela("regras")["venancio"]["calor_baixo"])
	total = int(Dados.tabela("regras")["limites"]["lacaios_vivos"])
	Eventos.contas_maximas.connect(func(n: int) -> void: total = n)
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
	_xp_visto = xp if xp < _xp_visto else move_toward(_xp_visto, xp, delta * 0.8)
	queue_redraw()


func _draw() -> void:
	var pouco := calor <= baixo
	var pulso := 0.5 + 0.5 * sin(_relogio * 9.0) if pouco else 0.0
	var cor := Estilo.CALOR_BAIXO.lerp(Color(1.0, 0.72, 0.4), pulso) if pouco else Estilo.CALOR
	# retângulos lisos: saem todos juntos; moldura arredondada custaria um desenho cada
	var b := BARRA.grow(3.0 * _salto)
	draw_rect(b.grow(5), Estilo.BORDA if not pouco else cor)
	draw_rect(b.grow(2), Color(0.075, 0.07, 0.085))
	var dentro := b.grow(-1)
	# rastro claro: quanto acabou de sair
	draw_rect(Rect2(dentro.position, Vector2(dentro.size.x * clampf(_visto / maximo, 0, 1), dentro.size.y)), Color(1, 0.93, 0.8, 0.75))
	draw_rect(Rect2(dentro.position, Vector2(dentro.size.x * clampf(calor / maximo, 0, 1), dentro.size.y)), cor)
	draw_rect(Rect2(dentro.position, Vector2(dentro.size.x * clampf(calor / maximo, 0, 1), dentro.size.y * 0.35)), Color(1, 1, 1, 0.16))
	if calor > maximo:  # brasa: o que passou do máximo, por cima da barra cheia
		draw_rect(Rect2(dentro.position, Vector2(dentro.size.x * clampf((calor - maximo) / float(Dados.tabela("locais")["tipos"]["carvoaria"]["brasa_maxima"]), 0.0, 1.0), dentro.size.y)), Color(1.0, 0.84, 0.36))
	var fio := Rect2(66, 58, 330, 8)
	draw_rect(fio.grow(2), Color(0.075, 0.07, 0.085, 0.9))
	draw_rect(Rect2(fio.position, Vector2(fio.size.x * _xp_visto, fio.size.y)), Color(0.72, 0.78, 0.95))
	# o terço: cada conta acesa é um lacaio de pé
	var y := 96.0
	var vao := 50 if total <= 4 else 40
	var fim := 90 + (total - 1) * vao + 28
	draw_rect(Rect2(66, y - 2, fim - 66, 4), Color(0.42, 0.35, 0.27))
	for i in total:
		Caras.por(self, "conta-1" if i < contas else "conta-0", Rect2(Vector2(90 + i * vao, y) - Vector2(CONTA, CONTA) * 1.33, Vector2(CONTA, CONTA) * 2.66))
	Caras.por(self, "chama-0" if pouco else "chama-1", Rect2(1, -3, 66, 66))
	var fonte := get_theme_default_font()
	var texto := "%d" % int(calor)
	var onde := b.position + Vector2(12, 31)
	# os que passam das contas (cortejo) aparecem como número
	var do_nivel := "Nv %d" % nivel
	var nome := "Lacaios" if contas <= total else "+%d" % (contas - total)
	draw_string_outline(fonte, onde, texto, HORIZONTAL_ALIGNMENT_LEFT, -1, 28, 7, Color(0.05, 0.03, 0.02, 0.9))
	draw_string_outline(fonte, Vector2(fim + 6, y + 9), nome, HORIZONTAL_ALIGNMENT_LEFT, -1, 28, 7, Color(0.03, 0.03, 0.04, 0.9))
	draw_string_outline(fonte, Vector2(406, 40), do_nivel, HORIZONTAL_ALIGNMENT_LEFT, -1, 28, 7, Color(0.03, 0.03, 0.04, 0.9))
	draw_string(fonte, Vector2(406, 40), do_nivel, HORIZONTAL_ALIGNMENT_LEFT, -1, 28, Estilo.TEXTO)
	draw_string(fonte, onde, texto, HORIZONTAL_ALIGNMENT_LEFT, -1, 28, Estilo.TEXTO)
	draw_string(fonte, Vector2(fim + 6, y + 9), nome, HORIZONTAL_ALIGNMENT_LEFT, -1, 28, Estilo.TEXTO)
