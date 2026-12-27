class_name CelaDeItem
extends BotaoToque
## A casa de uma peça: a foto dela, aro e losangos da raridade, o Poder embaixo, um cadeado se está trancada e,
## ao lado do Poder, a `nota` que a tela quiser (o preço).

var item: Dictionary = {}
var encaixe := ""
var escolhida := false
## Esta tela não faz nada com ela: fica cinza.
var apagada := false
var nota := ""
## Sobe a ficha dele no que ela mede: seta verde.
var melhor := false
var cor_da_nota := Estilo.OURO


## Quem desenha esta cela e as vizinhas de uma vez. Sozinha (o ícone de um cartão), desenha-se a si.
var folha: FolhaDeCelas


func _init(nome: String, lado := 99.0) -> void:
	super("")
	name = nome
	custom_minimum_size = Vector2(lado, lado)
	for e: String in ["normal", "hover", "pressed", "hover_pressed"]:
		add_theme_stylebox_override(e, StyleBoxEmpty.new())


func _ready() -> void:
	if folha == null:
		FolhaDeCelas.juntar([self] as Array[CelaDeItem])


func por(qual: Dictionary, marcada := false, a_nota := "", tinta := Estilo.OURO) -> void:
	item = qual
	nota = a_nota
	cor_da_nota = tinta
	escolhida = marcada
	if folha:
		folha.queue_redraw()


## A que segura a folha não encolhe ao toque: levava as vizinhas atrás.
func _afundar() -> void:
	if folha == null or folha.get_parent() != self:
		super()
