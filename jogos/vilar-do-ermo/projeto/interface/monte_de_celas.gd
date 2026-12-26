class_name MonteDeCelas
extends VBoxContainer
## Um título e as celas de um monte de peças: a bolsa, o que ele veste, o baú, a banca. Diz em que peça se tocou.

signal tocou(item: Dictionary, qual: int)

var celas: Array[CelaDeItem] = []
var _titulo := Estilo.rotulo("", 22, Estilo.TEXTO_FRACO)
var _grade := GridContainer.new()


## `encaixes`: um por cela, para a vazia mostrar o desenho do que falta.
func _init(nome: String, quantas: int, encaixes: Array[String] = []) -> void:
	name = nome
	add_theme_constant_override("separation", 2)
	add_child(_titulo)
	_grade.add_theme_constant_override("h_separation", 6)
	_grade.add_theme_constant_override("v_separation", 6)
	add_child(_grade)
	for i in quantas:
		var c := CelaDeItem.new("%s %d" % [nome, i + 1])
		if i < encaixes.size():
			c.encaixe = encaixes[i]
		c.tocado.connect(func() -> void:
			if not c.item.is_empty():
				tocou.emit(c.item, i))
		celas.append(c)
		_grade.add_child(c)
	FolhaDeCelas.juntar(celas)


func medir(colunas: int, lado: float) -> void:
	_grade.columns = colunas
	for c in celas:
		c.custom_minimum_size = Vector2(lado, lado)


## `nota.call(item)` devolve [texto, cor] do canto de baixo de cada peça. `serve.call(item)`: as que não servem aqui ficam cinza.
func por(titulo: String, itens: Array, escolhida: Dictionary, nota := Callable(), serve := Callable()) -> void:
	_titulo.text = titulo
	for i in celas.size():
		var item: Dictionary = itens[i] if i < itens.size() else {}
		var n: Array = nota.call(item) if nota.is_valid() and not item.is_empty() else ["", Estilo.OURO]
		celas[i].apagada = serve.is_valid() and not item.is_empty() and not serve.call(item)
		celas[i].por(item, not item.is_empty() and is_same(item, escolhida), n[0], n[1])
