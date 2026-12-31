class_name CelaDeItem
extends BotaoToque
## A casa de uma peça: a foto dela, aro e losangos da raridade, o Poder embaixo, um cadeado se está trancada e,
## ao lado do Poder, a `nota` que a tela quiser (o preço).

## O dedo ficou em cima.
signal segurado

const SEGURA_S := 0.45

var item: Dictionary = {}
var encaixe := ""
var escolhida := false
## Esta tela não faz nada com ela: fica cinza.
var apagada := false
var nota := ""
## Está num bolso ou num nicho já pintado: não leva casa por baixo.
var solta := false
## A escolhida leva cantos em vez do quadro.
var com_cantos := false
## Responde ao ficar: tocar escolhe logo, e a já escolhida só responde ao levantar.
var segura := false
var _no_dedo := -1
var _ha := 0.0
var _responde := false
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


func _process(delta: float) -> void:
	if _no_dedo < 0:
		set_process(false)
		return
	_ha += delta
	if _ha >= SEGURA_S:
		_no_dedo = -1
		if not item.is_empty() and is_visible_in_tree():
			segurado.emit()


func _input(evento: InputEvent) -> void:
	if not segura:
		super(evento)
		return
	if Toque.encostou(self, evento):
		_no_dedo = (evento as InputEventScreenTouch).index
		_ha = 0.0
		_responde = escolhida
		set_process(true)
		if not _responde:
			tocado.emit()
	elif _no_dedo >= 0 and Toque.soltou(evento, _no_dedo):
		_no_dedo = -1
		if _responde and Toque.dentro(self, (evento as InputEventScreenTouch).position):
			tocado.emit()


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
