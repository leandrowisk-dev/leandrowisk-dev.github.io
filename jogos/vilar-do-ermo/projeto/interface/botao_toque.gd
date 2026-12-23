class_name BotaoToque
extends Button
## Botão retangular (painéis e pausa) que responde ao encostar do dedo.

signal tocado


func _init(texto := "") -> void:
	text = texto
	Toque.preparar(self)


func _input(evento: InputEvent) -> void:
	if Toque.encostou(self, evento):
		tocado.emit()
