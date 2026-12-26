class_name Medidor
extends Control
## No alto, à esquerda: vida (com o escudo por cima), mana, experiência, o nível e os lacaios.

const VIDA := Rect2(66, 6, 330, 32)
const MANA := Rect2(66, 47, 330, 20)
const XP := Rect2(66, 76, 330, 6)
const CONTA := 15.0

var vida := 100.0
var vida_maxima := 100.0
var escudo := 0.0
## Segundos que a Guarda ainda dura, e quanto durava ao ligar.
var _guarda := 0.0
var _guarda_toda := 1.0
var mana := 100.0
var mana_maxima := 100.0
var contas := 0
var total := 3
var nivel := 1
## De 0 a 1.
var xp := 0.0
var _pouca := 0.35
var _xp_visto := 0.0
var _vida_vista := 100.0
var _relogio := 0.0
var _salto := 0.0
## Faltou mana para o que ele pediu: a barra pisca.
var _faltou := 0.0


func _init() -> void:
	custom_minimum_size = Vector2(470, 118)
	size = custom_minimum_size
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _ready() -> void:
	_pouca = float(Dados.tabela("regras")["vida"]["pouca"])
	total = int(Dados.tabela("regras")["limites"]["lacaios_vivos"])
	Eventos.contas_maximas.connect(func(n: int) -> void: total = n)
	Eventos.partida_comecou.connect(func(v: int, m: int) -> void:
		vida = v
		vida_maxima = m
		_vida_vista = v
		contas = 0)
	Eventos.vida_mudou.connect(func(v: int, m: int, e: int) -> void:
		if v < vida:
			_salto = 1.0
		vida = v
		vida_maxima = m
		escudo = e)
	Eventos.mana_mudou.connect(func(m: int, maxima: int) -> void:
		mana = m
		mana_maxima = maxima)
	Eventos.guarda_ligou.connect(func(s: float) -> void:
		_guarda = s
		_guarda_toda = maxf(s, 0.01))
	Eventos.recusou.connect(func(acao: String) -> void:
		var h: Dictionary = Classe.atual()["habilidades"]
		if h.has(acao) and mana < float(h[acao]["mana"]):
			_faltou = 1.0)
	Eventos.contas_mudaram.connect(func(n: int) -> void: contas = n)


func _process(delta: float) -> void:
	_guarda = maxf(_guarda - delta, 0.0)
	_relogio += delta
	_salto = move_toward(_salto, 0.0, delta * 4.0)
	_faltou = move_toward(_faltou, 0.0, delta * 2.0)
	_vida_vista = lerpf(_vida_vista, vida, 1.0 - exp(-4.0 * delta))
	_xp_visto = xp if xp < _xp_visto else move_toward(_xp_visto, xp, delta * 0.8)
	queue_redraw()


## Retângulos lisos: saem todos juntos; moldura arredondada custaria um desenho cada.
func _barra(b: Rect2, parte: float, cor: Color, borda: Color, rastro := 0.0) -> void:
	draw_rect(b.grow(4), borda)
	draw_rect(b.grow(1.5), Color(0.075, 0.07, 0.085))
	var cheia := func(p: float, alto := 1.0) -> Rect2: return Rect2(b.position, Vector2(b.size.x * clampf(p, 0.0, 1.0), b.size.y * alto))
	if rastro > parte:  # quanto acabou de sair
		draw_rect(cheia.call(rastro), Color(1, 0.93, 0.8, 0.75))
	draw_rect(cheia.call(parte), cor)
	draw_rect(cheia.call(parte, 0.35), Color(1, 1, 1, 0.16))


## Um escudo dentro da barra da vida, no fim dela, que se esvazia enquanto a Guarda passa.
func _desenhar_a_guarda(c: Vector2) -> void:
	var forma := func(r: float) -> PackedVector2Array:
		return PackedVector2Array([c + Vector2(-0.85, -0.95) * r, c + Vector2(0.85, -0.95) * r, c + Vector2(0.85, 0.1) * r, c + Vector2(0, 1.15) * r, c + Vector2(-0.85, 0.1) * r])
	draw_colored_polygon(forma.call(17.0), Color(0.05, 0.05, 0.07))
	draw_colored_polygon(forma.call(13.0), Color(0.35, 0.37, 0.42))
	draw_colored_polygon(forma.call(13.0 * clampf(_guarda / _guarda_toda, 0.25, 1.0)), Estilo.ESCUDO)


func _draw() -> void:
	var pouca := vida < vida_maxima * _pouca
	var pulso := 0.5 + 0.5 * sin(_relogio * 9.0) if pouca else 0.0
	var b := VIDA.grow(3.0 * _salto)
	_barra(b, vida / vida_maxima, Estilo.VIDA_BAIXA.lerp(Color(1.0, 0.72, 0.6), pulso) if pouca else Estilo.VIDA, Estilo.VIDA_BAIXA if pouca else Estilo.BORDA, _vida_vista / vida_maxima)
	if escudo > 0.0:  # por cima da vida, a partir da esquerda
		draw_rect(Rect2(b.position, Vector2(b.size.x * minf(escudo / vida_maxima, 1.0), b.size.y * 0.4)), Estilo.ESCUDO)
	if _guarda > 0.0:
		_desenhar_a_guarda(Vector2(b.end.x - 22, b.get_center().y))
	_barra(MANA, mana / mana_maxima, Estilo.MANA.lerp(Color.WHITE, 0.6 * _faltou), Estilo.BORDA.lerp(Color(0.6, 0.8, 1.0), _faltou))
	draw_rect(XP.grow(2), Color(0.075, 0.07, 0.085, 0.9))
	draw_rect(Rect2(XP.position, Vector2(XP.size.x * _xp_visto, XP.size.y)), Color(0.93, 0.8, 0.42))
	# cada conta acesa é um lacaio de pé
	var y := 102.0
	var vao := 50 if total <= 4 else 40
	var fim := 90 + (total - 1) * vao + 28
	draw_rect(Rect2(66, y - 2, fim - 66, 4), Color(0.42, 0.35, 0.27))
	for i in total:
		Caras.por(self, "conta-1" if i < contas else "conta-0", Rect2(Vector2(90 + i * vao, y) - Vector2(CONTA, CONTA) * 1.33, Vector2(CONTA, CONTA) * 2.66))
	Caras.por(self, "vida-0" if pouca else "vida-1", Rect2(0, 3, 62, 62))
	var fonte := get_theme_default_font()
	# os que passam do limite (cortejo) aparecem como número
	var textos: Array[Array] = [
		[b.position + Vector2(12, 26), "%d / %d" % [int(vida), int(vida_maxima)] + (" +%d" % int(escudo) if escudo > 0.0 else ""), mini(Estilo.corpo(25), 29)],
		[MANA.position + Vector2(12, 17), "%d" % int(mana), mini(Estilo.corpo(19), 21)],
		[Vector2(fim + 6, y + 9), "Lacaios" if contas <= total else "+%d" % (contas - total), mini(Estilo.corpo(26), 29)],
		[Vector2(406, 34), "Nv %d" % nivel, Estilo.que_caiba("Nv %d" % nivel, 27, 90.0)]]
	for t in textos:
		draw_string_outline(fonte, t[0], t[1], HORIZONTAL_ALIGNMENT_LEFT, -1, t[2], 7, Color(0.03, 0.03, 0.04, 0.9))
	for t in textos:
		draw_string(fonte, t[0], t[1], HORIZONTAL_ALIGNMENT_LEFT, -1, t[2], Estilo.TEXTO)
