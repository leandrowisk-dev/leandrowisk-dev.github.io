class_name BarraDoChefe
extends Control
## No alto da tela: nome e vida do chefe acordado, ou quanto falta do dobre e quantos lacaios o empurram.

const VERMELHO := Color(0.78, 0.2, 0.16)

var jornada: Jornada
var _chefe: Lutador
var _visto := 1.0
var _dobre := -1.0
var _no_circulo := 0
var _precisa := 0


func _init() -> void:
	size = Vector2(430, 62)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	hide()


func _ready() -> void:
	Eventos.chefe_chegou.connect(func(quem: Node3D) -> void:
		_chefe = quem as Lutador
		_visto = 1.0)
	Eventos.partida_comecou.connect(func(_c: int, _m: int) -> void: _limpar())
	Eventos.voltou.connect(_limpar)
	Eventos.dobre_andou.connect(func(parte: float, lacaios: int, precisa: int) -> void:
		_dobre = parte
		_no_circulo = lacaios
		_precisa = precisa)
	Eventos.dobre_acabou.connect(func(_c: bool) -> void: _dobre = -1.0)


func _limpar() -> void:
	_chefe = null
	_dobre = -1.0


## O HUD chama mesmo com a barra escondida.
func passo(delta: float) -> void:
	var de_pe: bool = is_instance_valid(_chefe) and (_chefe.vivo() and (_chefe as Campones).acordado() or not _chefe.vivo() and _visto > 0.01 and _visto < 1.0)
	var tomam := is_instance_valid(jornada) and jornada.guerra.fase == Guerra.Fase.TOMAM and jornada.sem_luta > 1.0
	visible = _dobre >= 0.0 or de_pe or tomam
	if de_pe:
		_visto = move_toward(_visto, float(_chefe.vida) / _chefe.vida_maxima, delta * 0.6)
	if visible:
		queue_redraw()


func _draw() -> void:
	if _dobre >= 0.0:
		var texto := TextosDaGuerra.lacaios_na_praca(_no_circulo, _precisa)
		_barra(texto, _dobre, _dobre, Estilo.VERDE if _no_circulo >= _precisa else (Estilo.CALOR if _no_circulo > 0 else Estilo.VIDA_BAIXA))
	elif is_instance_valid(jornada) and jornada.guerra.fase == Guerra.Fase.TOMAM and not (is_instance_valid(_chefe) and _chefe.vivo()):
		var g := jornada.guerra
		_barra(("Você segura %s" if g.ele_defende() else "Tomam %s") % TextosDaGuerra.nome(g, g.alvo), g.barra(), g.barra(), Estilo.VERDE if g.ele_defende() else VERMELHO)
	elif is_instance_valid(_chefe):
		_barra(_chefe.nome, _visto, float(_chefe.vida) / _chefe.vida_maxima, VERMELHO)


func _barra(texto: String, visto: float, parte: float, cor: Color) -> void:
	var fonte := get_theme_default_font()
	var letra := Estilo.que_caiba(texto, 28, size.x)
	draw_string_outline(fonte, Vector2(0, 24), texto, HORIZONTAL_ALIGNMENT_CENTER, size.x, letra, 8, Color(0.03, 0.03, 0.04, 0.9))
	draw_string(fonte, Vector2(0, 24), texto, HORIZONTAL_ALIGNMENT_CENTER, size.x, letra, Estilo.TEXTO)
	var b := Rect2(0, 34, size.x, 24)
	draw_rect(b.grow(5), Estilo.BORDA)
	draw_rect(b.grow(2), Color(0.075, 0.07, 0.085))
	draw_rect(Rect2(b.position, Vector2(b.size.x * visto, b.size.y)), Color(1, 0.93, 0.8, 0.75))
	draw_rect(Rect2(b.position, Vector2(b.size.x * parte, b.size.y)), cor)
