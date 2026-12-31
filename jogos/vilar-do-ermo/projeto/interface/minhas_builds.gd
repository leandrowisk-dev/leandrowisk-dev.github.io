class_name MinhasBuilds
extends Control
## "Minhas builds", na página Habilidades: um botão por build guardada e um "+" para guardar a de agora. Um toque noutra troca tudo; um toque
## na que está em uso abre-a para lhe mudar o nome, guardar por cima ou apagar. Sem nenhuma, só o convite para guardar a primeira.

signal quer_guardar
signal quer_abrir(qual: int)
signal quer_trocar(qual: int)

const TITULO := 36.0
const VAO := 8.0

var heroi: Heroi
var pode_trocar := false
var _titulo := Estilo.nome("Minhas builds", 27)
var _mais := FichaDoHeroi.botao("", 27, Vector2(84, 54))
var _botoes: Array[BotaoToque] = []


func _init() -> void:
	name = "Minhas builds"
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _ready() -> void:
	add_child(_titulo)
	_mais.name = "Guardar build"
	_mais.add_theme_font_override("font", Estilo.texto())
	_mais.clip_text = true
	_mais.resized.connect(Estilo.caber.bind(_mais))
	_mais.tocado.connect(func() -> void: quer_guardar.emit())
	_mais.draw.connect(func() -> void:
		if _mais.text == "":
			Folhas.no_meio(_mais, "luta", "s_mais", _mais.size / 2.0, 28.0, Estilo.TEXTO))
	add_child(_mais)
	for i in Builds.CABEM:
		var b := FichaDoHeroi.botao("", 24, Vector2.ZERO)
		b.name = "Build %d" % (i + 1)
		b.add_theme_font_override("font", Estilo.texto())
		b.clip_text = true
		b.resized.connect(Estilo.caber.bind(b))
		b.draw.connect(_marcar.bind(b, i))
		b.tocado.connect(func() -> void:
			if heroi.build_de_agora == i:
				quer_abrir.emit(i)
			else:
				quer_trocar.emit(i))
		_botoes.append(b)
		add_child(b)
	resized.connect(_arrumar)


func mostrar(quem: Heroi, fora_da_luta: bool) -> void:
	heroi = quem
	pode_trocar = fora_da_luta
	var n := Builds.quantas(heroi)
	_mais.visible = Builds.cabe(heroi)
	_mais.text = "Guardar a de agora" if n == 0 else ""
	for i in _botoes.size():
		var b := _botoes[i]
		b.visible = i < n
		if i < n:
			b.text = heroi.builds[i]["nome"]
			FichaDoHeroi.pintar(b, i == heroi.build_de_agora)
			b.queue_redraw()
	_arrumar()


## A altura que pede: uma fila de botões até duas builds, duas filas com mais.
func alto_que_pede(em_pe: bool) -> float:
	return TITULO + (62.0 if em_pe or heroi == null or Builds.quantas(heroi) <= 2 else 116.0) + 6.0


func _arrumar() -> void:
	if heroi == null or size.x < 10.0:
		return
	var n := Builds.quantas(heroi)
	_titulo.position = Vector2(0, 2)
	_titulo.size = Vector2(size.x, 32)
	var y := TITULO + 6.0
	if n == 0:
		_por(_mais, Rect2(0, y, size.x - 4.0, 58))
		return
	_por(_mais, Rect2(size.x - 90.0, -12, 86, 50))
	var por_fila := n if size.x > 480.0 or n <= 2 else 2
	var filas := ceili(n / float(por_fila))
	var larg := (size.x - 4.0 - VAO * (por_fila - 1)) / por_fila
	var alto := 58.0 if filas == 1 else 52.0
	for i in n:
		_por(_botoes[i], Rect2((i % por_fila) * (larg + VAO), y + (i / por_fila) * (alto + 6.0), larg, alto))
		Estilo.caber(_botoes[i])


func _por(c: Control, r: Rect2) -> void:
	c.position = r.position
	c.size = r.size


## A de agora: o risco por baixo e o buril de quem a pode mudar. Mudada desde que se guardou: o risco parte-se. Peça que já não existe: aviso.
func _marcar(b: Control, i: int) -> void:
	if heroi == null or i >= Builds.quantas(heroi):
		return
	if i == heroi.build_de_agora:
		var c := b.size.x / 2.0
		var y := b.size.y - 11.0
		if Builds.igual_a(heroi, i):
			b.draw_rect(Rect2(c - 34.0, y, 68, 3), Estilo.DESTAQUE)
		else:
			for k in 3:
				b.draw_rect(Rect2(c - 34.0 + k * 26.0, y, 16, 3), Estilo.DESTAQUE)
		Folhas.no_meio(b, "luta", "s_buril", Vector2(b.size.x - 21.0, b.size.y / 2.0), 20.0, Estilo.ABA_ABERTA)
	elif not pode_trocar:
		Folhas.no_meio(b, "luta", "s_cadeado", Vector2(b.size.x - 21.0, b.size.y / 2.0), 20.0, Estilo.TEXTO_FRACO)
	if Builds.faltam(heroi, i) > 0:
		Folhas.no_meio(b, "luta", "aviso", Vector2(17, 16), 27.0)
		b.draw_string(Estilo.numero(), Vector2(7, 23), "!", HORIZONTAL_ALIGNMENT_CENTER, 20.0, 20, Color.WHITE)
