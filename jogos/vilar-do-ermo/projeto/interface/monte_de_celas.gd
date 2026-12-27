class_name MonteDeCelas
extends VBoxContainer
## Um título e as casas de um monte de peças: a bolsa, o que ele veste, o baú, a banca. Diz em que peça se tocou.

signal tocou(item: Dictionary, qual: int)

const DO_PRECO := 38.0

var celas: Array[CelaDeItem] = []
## O preço escrito por baixo de cada casa, com a moeda, em vez de dentro dela.
var preco_por_baixo := false
var _titulo := Estilo.nome("", 25)
var _grade := GridContainer.new()
var _precos: Array[Array] = []


## `encaixes`: um por casa, para a vazia mostrar o desenho do que falta.
func _init(nome: String, quantas: int, encaixes: Array[String] = []) -> void:
	name = nome
	add_theme_constant_override("separation", 4)
	add_child(_titulo)
	_titulo.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_titulo.set_meta("letra_teto", 1.0)
	add_child(_grade)
	_grade.draw.connect(_escrever_os_precos)
	for i in quantas:
		var c := CelaDeItem.new("%s %d" % [nome, i + 1])
		if i < encaixes.size():
			c.encaixe = encaixes[i]
		c.tocado.connect(func() -> void:
			if not c.item.is_empty():
				tocou.emit(c.item, i))
		celas.append(c)
	FolhaDeCelas.juntar(celas)
	for c in celas:
		_grade.add_child(c)


func medir(colunas: int, lado: float, vao := 8.0) -> void:
	_grade.columns = colunas
	_grade.add_theme_constant_override("h_separation", int(vao))
	_grade.add_theme_constant_override("v_separation", int(vao + (DO_PRECO if preco_por_baixo else 0.0)))
	for c in celas:
		c.custom_minimum_size = Vector2(lado, lado)


## `nota.call(item)` devolve [texto, cor] do preço ou da conta de cada peça. `serve.call(item)`: as que não servem aqui ficam cinza.
## Das vazias só se veem as que completam a fila: o resto era rolar para nada.
func por(titulo: String, itens: Array, escolhida: Dictionary, nota := Callable(), serve := Callable()) -> void:
	_titulo.text = titulo
	_precos.clear()
	var filas := maxi(ceili(float(itens.size()) / _grade.columns), 1)
	for i in celas.size():
		var item: Dictionary = itens[i] if i < itens.size() else {}
		var n: Array = nota.call(item) if nota.is_valid() and not item.is_empty() else ["", Estilo.OURO]
		celas[i].visible = i < filas * _grade.columns
		celas[i].apagada = serve.is_valid() and not item.is_empty() and not serve.call(item)
		celas[i].por(item, not item.is_empty() and is_same(item, escolhida), "" if preco_por_baixo else n[0], n[1])
		if preco_por_baixo and n[0] != "":
			_precos.append([celas[i], n[0], n[1]])
	_grade.queue_redraw()


func _escrever_os_precos() -> void:
	for p in _precos:
		var c: CelaDeItem = p[0]
		var larg := Estilo.numero().get_string_size(p[1], HORIZONTAL_ALIGNMENT_LEFT, -1, 24).x
		var o := c.position + Vector2((c.size.x - larg - 30.0) / 2.0, c.size.y + 22.0)
		Moedas.moeda(_grade, o + Vector2(11, 0), 11.0)
		_grade.draw_string(Estilo.numero(), o + Vector2(30, 9), p[1], HORIZONTAL_ALIGNMENT_LEFT, -1, 24, p[2] if p[2] != Estilo.OURO else Estilo.TEXTO)
