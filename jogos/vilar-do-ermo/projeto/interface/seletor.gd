class_name Seletor
extends HBoxContainer
## Botões lado a lado, com um escolhido: cheio, de borda grossa e com uma marca, para se ler também sem cor.

signal escolheu(id: String)

const MARCA := 7.0

var escolhido := ""
var _botoes: Dictionary = {}
var _trancados: Array = []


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


## Estes não se podem escolher ainda: apagados e com um cadeado.
func trancar(quais: Array) -> void:
	_trancados = quais
	for id: String in _botoes:
		(_botoes[id] as BotaoToque).disabled = id in quais
		(_botoes[id] as Control).queue_redraw()


func mostrar(qual: String) -> void:
	escolhido = qual
	for id: String in _botoes:
		FichaDoHeroi.pintar(_botoes[id], id == qual)
		(_botoes[id] as Control).queue_redraw()


func _marcar(b: Control, id: String) -> void:
	if id in _trancados:
		Folhas.no_meio(b, "luta", "s_cadeado", Vector2(b.size.x - 22.0, b.size.y / 2.0), 26.0, Estilo.TEXTO_FRACO)
	if id == escolhido:
		var c := Vector2(b.size.x / 2.0, 11.0)
		b.draw_colored_polygon(PackedVector2Array([c + Vector2(-MARCA * 1.5, 0), c + Vector2(MARCA * 1.5, 0), c + Vector2(0, MARCA)]), Estilo.TEXTO)
