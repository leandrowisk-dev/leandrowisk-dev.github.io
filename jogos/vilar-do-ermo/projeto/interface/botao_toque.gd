class_name BotaoToque
extends Button
## Botão retangular (painéis e pausa) que responde ao encostar do dedo.
## Dentro de um `Rolo` responde ao levantar, se o dedo não arrastou: senão não se podia rolar começando em cima dele.

signal tocado

const ENCOLHE := 0.96

var _rolo: Rolo
var _dedo := -1


func _init(texto := "") -> void:
	text = texto
	Toque.preparar(self)
	resized.connect(func() -> void: pivot_offset = size / 2.0)
	tocado.connect(_afundar)


## O dedo sente que valeu: a peça afunda um instante.
func _afundar() -> void:
	if not is_inside_tree():
		return
	scale = Vector2.ONE * ENCOLHE
	create_tween().set_pause_mode(Tween.TWEEN_PAUSE_PROCESS).tween_property(self, "scale", Vector2.ONE, 0.12).set_delay(0.05)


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
