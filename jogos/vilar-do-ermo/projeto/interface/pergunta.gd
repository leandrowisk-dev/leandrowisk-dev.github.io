class_name Pergunta
extends CenterContainer
## "Tem a certeza?" no lugar do miolo da tela. Só o primeiro botão faz; o outro volta.

var _texto := Estilo.rotulo("", 32)
var _sim := FichaDoHeroi.botao("", 28, Vector2(300, 92), true)
var _nao := FichaDoHeroi.botao("Voltar", 28, Vector2(220, 92))
var _faz := Callable()


func _init() -> void:
	name = "Pergunta"
	size_flags_vertical = Control.SIZE_EXPAND_FILL
	var c := VBoxContainer.new()
	c.add_theme_constant_override("separation", 26)
	add_child(c)
	_texto.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_texto.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_texto.custom_minimum_size.x = 600
	c.add_child(_texto)
	var fila := HBoxContainer.new()
	fila.alignment = BoxContainer.ALIGNMENT_CENTER
	fila.add_theme_constant_override("separation", 24)
	c.add_child(fila)
	fila.add_child(_nao)
	fila.add_child(_sim)
	_sim.name = "Sim"
	_sim.tocado.connect(func() -> void: _responder(true))
	_nao.tocado.connect(func() -> void: _responder(false))
	hide()


func perguntar(texto: String, sim: String, faz: Callable) -> void:
	_texto.text = texto
	_sim.text = sim
	_faz = faz
	show()


func _responder(sim: bool) -> void:
	hide()
	var faz := _faz
	_faz = Callable()
	if sim and faz.is_valid():
		faz.call()


## Fechar a tela a meio da pergunta é não.
func esquecer() -> void:
	_faz = Callable()
	hide()
