class_name LinhasDaPeca
extends Control
## O que a peça dá, em duas colunas: o número à direita da sua, o que é ao lado. Desenha tudo junto.

var letra := 23:
	set(v):
		letra = v
		_medir()
## [número, o que é]. Sem número, a frase ocupa a linha toda.
var _pares: Array[Array] = []
var _cortes: Array[Vector2] = []


func _init(a_letra := 23) -> void:
	letra = a_letra
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	resized.connect(_medir)


func por(item: Dictionary) -> void:
	_pares.clear()
	if not item.is_empty():
		_pares = Itens.pares(item)
	visible = not _pares.is_empty()
	_medir()


## [alto, baixo] de cada linha escrita, para o `Rolo` não cortar nenhuma.
func cortes() -> Array[Vector2]:
	return _cortes


func _corpo() -> int:
	return Estilo.corpo(letra)


func _coluna() -> float:
	var maior := 0.0
	for p in _pares:
		maior = maxf(maior, Estilo.numero().get_string_size(p[0], HORIZONTAL_ALIGNMENT_LEFT, -1, _corpo()).x)
	return maior


func _medir() -> void:
	if size.x < 10.0:
		return
	_cortes.clear()
	var y := 0.0
	var fonte := Estilo.texto()
	for p in _pares:
		var larg := size.x - (_coluna() + 11.0 if p[0] != "" else 0.0)
		var h := maxf(fonte.get_multiline_string_size(p[1], HORIZONTAL_ALIGNMENT_LEFT, larg, _corpo()).y, fonte.get_height(_corpo())) + 5.0
		_cortes.append(Vector2(y, y + h))
		y += h
	custom_minimum_size.y = y
	queue_redraw()


func _draw() -> void:
	if _cortes.size() != _pares.size():
		return
	var fonte := Estilo.texto()
	var col := _coluna()
	for i in _pares.size():
		var p := _pares[i]
		var y := _cortes[i].x + 4.0 + fonte.get_ascent(_corpo())  # a folga vai em cima: o acento de um "É" sobe acima da linha
		if p[0] != "":
			draw_string(Estilo.numero(), Vector2(0, y), p[0], HORIZONTAL_ALIGNMENT_RIGHT, col, _corpo(), Estilo.TEXTO)
		draw_multiline_string(fonte, Vector2(col + 11.0 if p[0] != "" else 0.0, y), p[1], HORIZONTAL_ALIGNMENT_LEFT, size.x - (col + 11.0 if p[0] != "" else 0.0), _corpo(), -1, Estilo.TEXTO)
