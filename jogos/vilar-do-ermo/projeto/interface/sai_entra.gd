class_name SaiEntra
extends Control
## O que muda nele com a peça, linha a linha: agora, com ela, e uma seta que diz se sobe ou desce.

const LINHA := 33.0
const TITULO := 27.0

## [nome, antes, depois, diferença] como em `Comparacao.linha`.
var _linhas: Array[Array] = []


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	size_flags_horizontal = Control.SIZE_EXPAND_FILL


func por(linhas: Array[Array]) -> void:
	_linhas = linhas
	visible = not linhas.is_empty()
	custom_minimum_size.y = TITULO + _linhas.size() * LINHA
	queue_redraw()


func cortes() -> Array[Vector2]:
	var saida: Array[Vector2] = []
	for i in _linhas.size():  # o cabeçalho anda com a primeira: sozinho não diz nada
		saida.append(Vector2(TITULO + i * LINHA if i > 0 else 0.0, TITULO + (i + 1) * LINHA))
	return saida


func _draw() -> void:
	var num := Estilo.numero()
	var fonte := Estilo.texto()
	var do_depois := size.x - 26.0
	var do_antes := do_depois - 82.0
	for par: Array in [["Agora", do_antes, Estilo.TEXTO_FRACO], ["Com ela", do_depois, Estilo.TEXTO]]:
		draw_string(fonte, Vector2(float(par[1]) - 120.0, 20), par[0], HORIZONTAL_ALIGNMENT_RIGHT, 120.0, 20, par[2])
	for i in _linhas.size():
		if i > 0:
			Folhas.liso(self, "telas", Rect2(0, TITULO + i * LINHA, size.x, 1), Color(0.75, 0.63, 0.42, 0.16))
	for i in _linhas.size():
		var l := _linhas[i]
		var y := TITULO + i * LINHA + 24.0
		var cabe := do_antes - 8.0 - num.get_string_size(l[1], HORIZONTAL_ALIGNMENT_LEFT, -1, Estilo.que_caiba(l[1], 22, 78.0, num)).x
		draw_string(fonte, Vector2(0, y), l[0], HORIZONTAL_ALIGNMENT_LEFT, cabe, Estilo.que_caiba(l[0], 22, cabe), Estilo.TEXTO)
		draw_string(num, Vector2(do_antes - 80.0, y), l[1], HORIZONTAL_ALIGNMENT_RIGHT, 80.0, Estilo.que_caiba(l[1], 22, 78.0, num), Estilo.TEXTO_FRACO)
		var cor := Estilo.TEXTO if l[3] >= 0.0 else Estilo.PIOR
		draw_string(num, Vector2(do_depois - 80.0, y), l[2], HORIZONTAL_ALIGNMENT_RIGHT, 80.0, Estilo.que_caiba(l[2], 24, 78.0, num), cor)
		if l[3] != 0.0:
			Folhas.por(self, "telas", "sobe", Rect2(size.x - 18.0, y - 17.0, 18, 18) if l[3] > 0.0 else Rect2(size.x - 18.0, y - 16.0, 18, -18), Estilo.MELHOR if l[3] > 0.0 else Estilo.PIOR)
