class_name BarraDoChefe
extends Control
## No alto da tela: nome e vida do chefe acordado, ou quanto falta do dobre e quantos lacaios o empurram.

## Onde fica o meio da lança; por baixo dela, a barra de cambalear. A janela vai de 40 a 380 dos 420 da imagem.
const MEIO := 51.0
const LANCA := Vector2(420, 44)
const VERMELHO := Color.WHITE

var jornada: Jornada
var _chefe: Lutador
var _visto := 1.0
var _dobre := -1.0
var _no_circulo := 0
var _precisa := 0


func _init() -> void:
	size = Vector2(420, 84)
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
		_barra(texto, _dobre, _dobre, Estilo.MELHOR if _no_circulo >= _precisa else (Estilo.CALOR if _no_circulo > 0 else Estilo.VIDA_BAIXA))
	elif is_instance_valid(_chefe):
		_barra(_chefe.nome.left(1).to_upper() + _chefe.nome.substr(1), _visto, float(_chefe.vida) / _chefe.vida_maxima, VERMELHO)
		_cambalear((_chefe as Campones).estados)


## Quanto falta para ele cambalear: enche com o que o trava.
func _cambalear(e: Estados) -> void:
	if e.barra <= 0.0:
		return
	var b := Rect2(size.x * 0.22, MEIO + 20.0, size.x * 0.56, 6.0)
	Folhas.liso(self, "luta", b.grow(2.0), Color("0c0708"))
	Folhas.liso(self, "luta", Rect2(b.position, Vector2(b.size.x * e.quanto_da_barra(), b.size.y)), Estilo.AVISO)


## Nome em cima; embaixo a vida, dentro da lança. Só o sangue do chefe tem a textura; o dobre leva cor lisa.
func _barra(texto: String, visto: float, parte: float, cor: Color) -> void:
	var b := Rect2(62.0, MEIO - 9.0, size.x - 124.0, 18.0)
	Folhas.liso(self, "luta", b, Color(0.016, 0.012, 0.012))
	Folhas.liso(self, "luta", Rect2(b.position, Vector2(b.size.x * visto, b.size.y)), Color(1, 0.86, 0.66, 0.8))
	if cor == VERMELHO:
		Folhas.por(self, "luta", "chefe_vida", Rect2(b.position, Vector2(b.size.x * parte, b.size.y)), cor, Rect2(0, 0, parte, 1))
	else:
		Folhas.liso(self, "luta", Rect2(b.position, Vector2(b.size.x * parte, b.size.y)), cor.darkened(0.15))
	Folhas.liso(self, "luta", Rect2(b.position + Vector2(0, 5), Vector2(b.size.x * parte, 1.5)), Color(1, 0.9, 0.85, 0.3))
	Folhas.por(self, "luta", "chefe", Rect2(Vector2(0, MEIO - LANCA.y / 2.0), LANCA))
	var fonte := Estilo.titulo()
	var letra := Estilo.que_caiba(texto, 30, size.x, fonte)
	draw_string_outline(fonte, Vector2(0, 25), texto, HORIZONTAL_ALIGNMENT_CENTER, size.x, letra, 8, Color(0.02, 0.02, 0.02, 0.9))
	draw_string(fonte, Vector2(0, 25), texto, HORIZONTAL_ALIGNMENT_CENTER, size.x, letra, Estilo.TEXTO)
