class_name BotaoToque
extends Button
## Botão retangular (painéis e pausa) que responde ao encostar do dedo.
## Dentro de um `Rolo` responde ao levantar, se o dedo não arrastou: senão não se podia rolar começando em cima dele.

signal tocado

var _rolo: Rolo
var _dedo := -1


func _init(texto := "") -> void:
	text = texto
	Toque.preparar(self)


func _enter_tree() -> void:
	_rolo = null
	var pai := get_parent()
	while pai is Control and _rolo == null:
		if pai is Rolo and (pai as Rolo).mais != self:
			_rolo = pai
		pai = pai.get_parent()


func _input(evento: InputEvent) -> void:
	if _rolo == null:
		if Toque.encostou(self, evento):
			tocado.emit()
		return
	var toque := evento as InputEventScreenTouch
	if toque == null or not is_visible_in_tree():
		return
	if toque.pressed and _rolo.mostra(toque.position) and Toque.dentro(self, toque.position):
		_dedo = toque.index
	elif not toque.pressed and toque.index == _dedo:
		_dedo = -1
		if not _rolo.arrastou() and Toque.dentro(self, toque.position):
			tocado.emit()
