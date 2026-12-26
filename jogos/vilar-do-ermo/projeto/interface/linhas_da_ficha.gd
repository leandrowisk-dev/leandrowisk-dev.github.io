class_name LinhasDaFicha
extends Control
## Uma família da ficha: o título e as linhas, nome à esquerda e valor à direita. Desenha tudo junto (um rótulo por linha custava
## dois desenhos cada) e aperta a letra um pouco se uma linha não couber; se nem assim, o valor desce para a linha de baixo.

const LETRA := 21
const MENOR := Estilo.MENOR
const FOLGA := 8.0

var _titulo: String
## [nome, valor, cor do nome, cor do valor]
var _linhas: Array[Array]


func _init(titulo: String, linhas: Array[Array]) -> void:
	_titulo = titulo
	_linhas = linhas
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	custom_minimum_size.x = 200


func _ready() -> void:
	resized.connect(_medir)
	_medir()


func _largura(texto: String, letra: int) -> float:
	return get_theme_default_font().get_string_size(texto, HORIZONTAL_ALIGNMENT_LEFT, -1, letra).x


func _cabe(linha: Array, letra: int) -> bool:
	return _largura(linha[0], letra) + _largura(linha[1], letra) + FOLGA <= size.x


func _letra() -> int:
	for letra in range(LETRA, MENOR, -1):
		if _linhas.all(func(l: Array) -> bool: return _cabe(l, letra)):
			return letra
	return MENOR


func _altura(letra: int) -> float:
	return get_theme_default_font().get_height(letra)


func _medir() -> void:
	var letra := _letra()
	var fileiras := _linhas.size() + _linhas.filter(func(l: Array) -> bool: return not _cabe(l, letra)).size()
	custom_minimum_size.y = _altura(LETRA + 2) + fileiras * _altura(letra)
	queue_redraw()


func _draw() -> void:
	var fonte := get_theme_default_font()
	var letra := _letra()
	var y := fonte.get_ascent(LETRA + 2)
	draw_string(fonte, Vector2(0, y), _titulo, HORIZONTAL_ALIGNMENT_LEFT, -1, LETRA + 2, Estilo.CALOR.lightened(0.25))
	y = _altura(LETRA + 2) + fonte.get_ascent(letra)
	for l in _linhas:
		draw_string(fonte, Vector2(0, y), l[0], HORIZONTAL_ALIGNMENT_LEFT, -1, letra, l[2])
		if not _cabe(l, letra):
			y += _altura(letra)
		draw_string(fonte, Vector2(size.x - _largura(l[1], letra), y), l[1], HORIZONTAL_ALIGNMENT_LEFT, -1, letra, l[3])
		y += _altura(letra)
