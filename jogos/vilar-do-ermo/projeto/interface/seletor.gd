class_name Seletor
extends HBoxContainer
## Botões lado a lado, com um escolhido: cheio, de borda grossa e com um risco por baixo, para se ler também sem cor.

signal escolheu(id: String)

var escolhido := ""
var _botoes: Dictionary = {}


## `quais` = [[id, texto]]. Cada botão se chama "<nome> <texto>".
static func novo(nome: String, quais: Array, atual: String, letra := 27, alto := 80.0) -> Seletor:
	var s := Seletor.new()
	s.name = nome
	s.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	s.add_theme_constant_override("separation", 10)
	for q: Array in quais:
		var b := FichaDoHeroi.botao(q[1], letra, Vector2(0, alto))
		b.name = "%s %s" % [nome, q[1]]
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.size_flags_stretch_ratio = 1.0
		b.clip_text = true  # a largura é a do lugar; `Estilo.caber` encolhe a letra se for preciso
		b.resized.connect(Estilo.caber.bind(b))
		b.draw.connect(s._marcar.bind(b, q[0]))
		b.tocado.connect(func() -> void:
			Som.tocar("toque", -8.0)
			s.escolheu.emit(q[0]))
		s._botoes[q[0]] = b
		s.add_child(b)
	s.mostrar(atual)
	return s


func mostrar(qual: String) -> void:
	escolhido = qual
	for id: String in _botoes:
		FichaDoHeroi.pintar(_botoes[id], id == qual)
		(_botoes[id] as Control).queue_redraw()


func _marcar(b: Control, id: String) -> void:
	if id == escolhido:
		b.draw_rect(Rect2(b.size.x / 2.0 - 32.0, b.size.y - 15.0, 64.0, 3.0), Estilo.DESTAQUE)
