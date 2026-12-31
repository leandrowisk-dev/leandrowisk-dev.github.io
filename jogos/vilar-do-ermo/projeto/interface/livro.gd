class_name Livro
extends Control
## A barra de cima do Livro: quatro abas, sempre as mesmas e sempre no mesmo lugar, ouro e ferro, a engrenagem e o fechar.
## A página é de quem a abre; esta barra fica por cima dela.

## "heroi", "arvore", "mapa", "missoes", "opcoes" ou "fechar".
signal pediu(o_que: String)

const ABAS := {"heroi": ["Aba Herói", "Herói", 112.0], "arvore": ["Aba Árvore", "Habilidades", 192.0], "mapa": ["Aba Mapa", "Mapa", 104.0], "missoes": ["Aba Missões", "Missões", 146.0]}
const VAO := 6.0

var aberta := ""
var _abas: Dictionary = {}
var _moedas := Moedas.new()
var _opcoes := _de_sinal("Opções", "engrenagem")
var _fechar := _de_sinal("Fechar", "fecha")
var _por_ver: Dictionary = {}


func _init() -> void:
	name = "Livro"
	mouse_filter = Control.MOUSE_FILTER_IGNORE


## Quanto a barra ocupa em cima: as páginas começam abaixo disto.
static func alto(tela: Vector2) -> float:
	return 78.0 if tela.x > tela.y else 158.0


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	for id: String in ABAS:
		var b := BotaoToque.new(ABAS[id][1])
		b.name = ABAS[id][0]
		b.clip_text = true
		Estilo.por_letra(b, 30)
		b.resized.connect(Estilo.caber.bind(b))
		b.tocado.connect(func() -> void:
			if aberta != id:
				Som.tocar("toque", -10.0)
				pediu.emit(id))
		b.draw.connect(func() -> void: BotaoDoLivro.aviso(b, Vector2(b.size.x - 12.0, 15.0), int(_por_ver.get(id, 0))))
		_abas[id] = b
		add_child(b)
	add_child(_moedas)
	for b: BotaoToque in [_opcoes, _fechar]:
		add_child(b)
	_opcoes.tocado.connect(func() -> void: pediu.emit("opcoes"))
	_fechar.tocado.connect(func() -> void: pediu.emit("fechar"))
	resized.connect(_arrumar)
	hide()


static func _de_sinal(nome: String, sinal: String) -> BotaoToque:
	var b := BotaoToque.new("")
	b.name = nome
	b.size = Vector2(68, 66)
	for e: String in ["normal", "hover", "pressed", "hover_pressed"]:
		b.add_theme_stylebox_override(e, StyleBoxEmpty.new())
	b.draw.connect(func() -> void:
		Folhas.no_meio(b, "luta", "s_" + sinal, b.size / 2.0 + Vector2(0, 2), 38.0, Color(0, 0, 0, 0.7))
		Folhas.no_meio(b, "luta", "s_" + sinal, b.size / 2.0, 36.0, Estilo.TEXTO))
	return b


func abrir(qual: String, heroi: Heroi) -> void:
	aberta = qual
	show()
	_moedas.visible = qual == "heroi"
	atualizar(heroi)
	_arrumar()


func atualizar(heroi: Heroi) -> void:
	if heroi == null:
		return
	_moedas.por(heroi)
	_por_ver = {"arvore": heroi.pontos, "heroi": heroi.novas}
	for id: String in _abas:
		Estilo.vestir_aba(_abas[id], id == aberta)
		(_abas[id] as Control).queue_redraw()


func _arrumar() -> void:
	var em_pe := size.y > size.x
	var x := 22.0 if not em_pe else 10.0
	var folga := 1.0 if not em_pe else (size.x - 20.0 - VAO * 3.0) / 554.0
	for id: String in ABAS:
		var b: BotaoToque = _abas[id]
		b.size = Vector2(float(ABAS[id][2]) * folga, 70)
		b.position = Vector2(x, 3.0 if not em_pe else 80.0)
		x += b.size.x + VAO
	_fechar.position = Vector2(size.x - 88.0 if not em_pe else size.x - 78.0, 4)
	_opcoes.position = _fechar.position - Vector2(74, 0)
	_moedas.size = Vector2(236, 66)
	_moedas.position = Vector2(_opcoes.position.x - 246.0, 4) if not em_pe else Vector2(14, 4)
