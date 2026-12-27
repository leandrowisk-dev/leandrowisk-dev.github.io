class_name BarraDoChefe
extends Control
## No alto da tela: nome e vida do chefe acordado, ou quanto falta do dobre e quantos lacaios o empurram.

## Até onde vai a moldura de ossos; por baixo, a barra de cambalear.
const ALTO := 98.0
const VERMELHO := Color("d8452a")

var jornada: Jornada
var _chefe: Lutador
var _visto := 1.0
var _dobre := -1.0
var _no_circulo := 0
var _precisa := 0


func _init() -> void:
	size = Vector2(504, 108)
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
	visible = _dobre >= 0.0 or de_pe
	if de_pe:
		_visto = move_toward(_visto, float(_chefe.vida) / _chefe.vida_maxima, delta * 0.6)
	if visible:
		queue_redraw()


func _draw() -> void:
	if _dobre >= 0.0:
		var texto := TextosDoDobre.lacaios_na_praca(_no_circulo, _precisa)
		_barra(texto, _dobre, _dobre, Estilo.VERDE if _no_circulo >= _precisa else (Estilo.CALOR if _no_circulo > 0 else Estilo.VIDA_BAIXA))
	elif is_instance_valid(_chefe):
		_barra(_chefe.nome.left(1).to_upper() + _chefe.nome.substr(1), _visto, float(_chefe.vida) / _chefe.vida_maxima, VERMELHO)
		_cambalear((_chefe as Campones).estados)


## Quanto falta para ele cambalear: enche com o que o trava.
func _cambalear(e: Estados) -> void:
	if e.barra <= 0.0:
		return
	var b := Rect2(size.x * 0.2, ALTO - 2.0, size.x * 0.6, 8.0)
	Folhas.liso(self, "luta", b.grow(2.0), Color("0c0708"))
	Folhas.liso(self, "luta", Rect2(b.position, Vector2(b.size.x * e.quanto_da_barra(), b.size.y)), Estilo.AVISO)


## Nome em cima; embaixo a vida, dentro da moldura de ossos (1008x132 no arquivo; a vida corre de 80 a 928, de 54 a 82).
func _barra(texto: String, visto: float, parte: float, cor: Color) -> void:
	var e := size.x / 1008.0
	var alto := ALTO - 132.0 * e
	var b := Rect2(80.0 * e, alto + 54.0 * e, 848.0 * e, 28.0 * e)
	Folhas.liso(self, "luta", b, Color("0c0708"))
	Folhas.liso(self, "luta", Rect2(b.position, Vector2(b.size.x * visto, b.size.y)), Color(1, 0.93, 0.8, 0.75))
	Folhas.liso(self, "luta", Rect2(b.position, Vector2(b.size.x * parte, b.size.y)), cor)
	Folhas.liso(self, "luta", Rect2(b.position, Vector2(b.size.x * parte, b.size.y * 0.35)), Color(1, 1, 1, 0.18))
	Folhas.por(self, "luta", "chefe", Rect2(0, alto, size.x, 132.0 * e))
	var fonte := Estilo.titulo()
	var letra := Estilo.que_caiba(texto, 34, size.x, fonte)
	draw_string_outline(fonte, Vector2(0, alto + 2.0), texto, HORIZONTAL_ALIGNMENT_CENTER, size.x, letra, 8, Color(0.02, 0.02, 0.02, 0.9))
	draw_string(fonte, Vector2(0, alto + 2.0), texto, HORIZONTAL_ALIGNMENT_CENTER, size.x, letra, Estilo.TEXTO)
