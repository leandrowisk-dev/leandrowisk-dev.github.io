class_name TelaDasMissoes
extends Control
## A página Missões: na mesma mesa do mapa, sempre três folhas, cada uma com uma meta (`Metas`): o que fazer, o que dá e quanto falta.
## Toca-se numa folha para a ler à direita; o lacre marca o caminho, ou abre a tela de que ela fala. Só mostra o que o jogo já tem.

## Um lugar do mapa, as Ondas, a masmorra, `Metas.TORMENTO` ou `Metas.ARVORE`.
signal quer_ir(id: String)

## tipo -> [peça que segura a folha ("" = o sinal da meta, no anel), tamanho dela, cor do sinal e de quanto falta]
const TIPOS := {"fortaleza": ["lacre_por_vencer", 200.0, Cartao.BRASA], "lugar": ["", 0.0, Estilo.AVISO], "evento": ["mare", 112.0, Estilo.DESTAQUE], "ondas": ["", 0.0, Estilo.DESTAQUE], "masmorra": ["", 0.0, Estilo.AVISO],
	"tormento": ["", 0.0, Cartao.BRASA], "recorde": ["", 0.0, Estilo.OURO], "pontos": ["", 0.0, Estilo.DESTAQUE], "nivel": ["", 0.0, Estilo.DESTAQUE], "poder": ["", 0.0, Estilo.LENDARIO_ESCRITO], "livro": ["", 0.0, Estilo.LENDARIO_ESCRITO],
	"peca": ["", 0.0, Estilo.FERRO], "mare": ["", 0.0, Estilo.DESTAQUE], "ouro": ["", 0.0, Estilo.OURO], "quedas": ["", 0.0, Cartao.BRASA]}

const TINTA := Color("1e0f05")
## A barra: ouro velho num sulco escuro, para se ler de longe sobre o pergaminho.
const VAZIA := Color("5a4129")
const CHEIA := Color("f0b84a")
const SEGUINDO := Color("8a1a0e")
## Até quantas a barra tem uma casa por cada; acima disto é corrida.
const CASAS := 12

var _missoes: Array[Dictionary] = []
var _escolhida := 0
var _seguida := ""
var _mesa := Control.new()
var _veu := Control.new()
var _toques: Array[BotaoToque] = []
var _cartao := PanelContainer.new()
var _coluna := VBoxContainer.new()
var _ir := FichaDoHeroi.botao("Ir até lá", 40, Vector2(336, 104), true)
var _da := Mesa.new()


func _init() -> void:
	name = "Missões"
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	for c: Control in [_mesa, _veu]:
		c.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(c)
		c.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	clip_contents = true
	_mesa.draw.connect(_desenhar)
	_veu.draw.connect(func() -> void: Mapa.escurecer(_veu, _folhas().grow(10)))
	for i in 3:
		var b := BotaoToque.new("")
		b.name = "Missão %d" % (i + 1)
		for e: String in ["normal", "hover", "pressed", "hover_pressed"]:
			b.add_theme_stylebox_override(e, StyleBoxEmpty.new())
		b.tocado.connect(func() -> void: _escolher(i))
		add_child(b)
		_toques.append(b)
	_cartao.add_theme_stylebox_override("panel", StyleBoxEmpty.new())
	_cartao.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_cartao)
	_coluna.add_theme_constant_override("separation", 3)
	_coluna.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_cartao.add_child(_coluna)
	_ir.name = "Ir até lá"
	_ir.tocado.connect(func() -> void: quer_ir.emit(_missoes[_escolhida]["leva"]))
	add_child(_ir)
	_cartao.minimum_size_changed.connect(func() -> void: _arrumar.call_deferred())  # o texto só sabe a altura depois de saber a largura
	resized.connect(_arrumar)
	hide()


func abrir(j: Jornada) -> void:
	_missoes = Metas.do_vale(j)
	_seguida = j.destino
	show()
	var qual := 0
	for i in 3:
		_toques[i].visible = i < _missoes.size()
		if _segue(i):
			qual = i
	_arrumar()
	_escolher(qual)


func _escolher(i: int) -> void:
	_escolhida = i
	Cartao.esvaziar(_coluna)
	_mesa.queue_redraw()
	if _missoes.is_empty():
		return
	var m := _missoes[i]
	_ir.visible = m["leva"] != ""
	_ir.text = m["botao"]
	var t: Array = TIPOS[m["tipo"]]
	var n := Cartao.quebra(Estilo.nome(m["nome"], 32, NoDaArvore.PODE))
	n.add_theme_constant_override("line_spacing", -6)
	n.custom_minimum_size.x = 260.0
	_coluna.add_child(n)
	_coluna.add_child(Cartao.quebra(Estilo.rotulo(_quanto(m), 23, t[2])))
	_coluna.add_child(FichaDoHeroi._divisor())
	var rolo := Rolo.new(4)
	rolo.toca_e_vira = true
	if m["diz"] != "":
		rolo.dentro.add_child(Cartao.quebra(Estilo.rotulo(m["diz"], 23)))
	rolo.dentro.add_child(Estilo.rotulo("Prêmio", 22, Estilo.TEXTO_FRACO))
	for g: Array in m["ganha"]:
		rolo.dentro.add_child(Cartao.linha(g[0], g[1], Estilo.OURO))
	_coluna.add_child(rolo)
	Estilo.crescer(_coluna, 1.3 if size.y > size.x else minf(Estilo.letra, 1.1))
	rolo.dentro.minimum_size_changed.connect(func() -> void: _arrumar.call_deferred())
	Estilo.caber(_ir)
	_arrumar()


## É esta a que ele já vai: duas metas no mesmo lugar, só a primeira o diz.
func _segue(i: int) -> bool:
	if _seguida == "" or i >= _missoes.size() or _missoes[i]["leva"] != _seguida:
		return false
	return not range(i).any(func(k: int) -> bool: return _missoes[k]["leva"] == _seguida)


## "Experiência: 120 de 360"
static func _quanto(m: Dictionary) -> String:
	return "%s: %s" % [m["conta"], "%d de %d" % [m["feitos"], m["de"]] if m.has("de") else m["relogio"]]


func _folhas() -> Rect2:
	return _da.folhas()


func _tira(i: int) -> Rect2:
	return _da.tira(i)


func _desenhar() -> void:
	Mesa.pintar(_mesa, "missoes.jpg", _da.pintura(), size)
	for i in _missoes.size():
		_desenhar_a_folha(i)
	if not _missoes.is_empty():
		Estilo.moldura("cantos").por(_mesa.get_canvas_item(), _tira(_escolhida).grow(3))


## Três linhas: o que fazer, o que dá, e a barra com quanto falta.
func _desenhar_a_folha(i: int) -> void:
	var q := _missoes[i]
	var r := _tira(i)
	var m := _da.da_letra()
	var pequena := m < 0.9
	var t: Array = TIPOS[q["tipo"]]
	var no_canto := Vector2(r.position.x + 82.0 * m, r.get_center().y)
	if q.has("lugar"):  # o mesmo sinal que o mapa lhe dá
		Folhas.no_meio(_mesa, "luta", "redondo", no_canto, 112.0 * m)
		_mesa.draw_set_transform(no_canto, 0.0, Vector2.ONE * 3.2 * m)
		FolhaDoMapa.sinal(_mesa, q["lugar"], Vector2.ZERO, t[2])
		_mesa.draw_set_transform(Vector2.ZERO)
	elif t[0] == "":
		TelaDasOndas.icone(_mesa, q["sinal"], no_canto, 112.0 * m, t[2])
	else:
		Folhas.no_meio(_mesa, "telas", t[0], no_canto, float(t[1]) * m, Estilo.DESTAQUE if t[0] == "mare" else Color.WHITE)
	var x := r.position.x + 164.0 * m
	var fim := r.end.x - 44.0 * m
	var meio := r.get_center().y
	var larg_segue := 0.0
	if _segue(i):
		Folhas.no_meio(_mesa, "luta", "s_marcador", Vector2(r.end.x - 42.0 * m, r.position.y + 38.0 * m), 28.0, SEGUINDO)
		larg_segue = 44.0
		if size.x > size.y:
			larg_segue = _escrever("Seguindo", Vector2(fim - 20.0, r.position.y + 45.0 * m), 1, 22, Estilo.texto(), SEGUINDO, 200.0) + 40.0
	_escrever(q["nome"], Vector2(x, meio - 20.0 * m), -1, 32 if not pequena else 25, Estilo.titulo(), FolhaDoMapa.ESCRITO, fim - x - larg_segue)
	_escrever(q["da"], Vector2(x, meio + 12.0 * m), -1, 24 if not pequena else 22, Estilo.texto(), TINTA, fim - x)
	var em_baixo := meio + 44.0 * m
	if not q.has("de"):
		_escrever(_quanto(q), Vector2(x, em_baixo), -1, 22 if not pequena else 20, Estilo.texto(), TINTA, fim - x)
		return
	var da_barra := Rect2(x, em_baixo - 15.0 * m, fim - x - 170.0 * m, 14.0 * m)
	barra(_mesa, da_barra, q["feitos"], q["de"])
	_escrever("%d de %d" % [q["feitos"], q["de"]], Vector2(da_barra.end.x + 14.0 * m, em_baixo), -1, 24 if not pequena else 22, Estilo.texto(), TINTA, 160.0 * m)


## Uma casa por cada, cheia ou vazia; se são muitas, uma barra corrida.
static func barra(em: CanvasItem, r: Rect2, feitos: int, n: int) -> void:
	if n > CASAS:
		Folhas.liso(em, "telas", r, FolhaDoMapa.ESCRITO)
		Folhas.liso(em, "telas", r.grow(-2.0), VAZIA)
		var cheia := r.grow(-2.0)
		cheia.size.x *= clampf(float(feitos) / n, 0.0, 1.0)
		if cheia.size.x >= 1.0:
			Folhas.liso(em, "telas", cheia, CHEIA)
		return
	var larg := (r.size.x - 6.0 * (n - 1)) / n
	for k in n:
		var casa := Rect2(r.position.x + k * (larg + 6.0), r.position.y, larg, r.size.y)
		Folhas.liso(em, "telas", casa, FolhaDoMapa.ESCRITO)
		Folhas.liso(em, "telas", casa.grow(-2.0), CHEIA if k < feitos else VAZIA)


func _escrever(texto: String, onde: Vector2, lado: int, tam: int, fonte: Font, cor: Color, cabe: float) -> float:
	return Cartao.tinta(_mesa, texto, onde, lado, tam, fonte, cor, cabe)


## O que a coluna pede para se ler sem rolar.
func _alto_do_texto() -> float:
	var y := 0.0
	for c: Control in _coluna.get_children():
		y += (c as Rolo).dentro.get_combined_minimum_size().y + 12.0 if c is Rolo else c.get_combined_minimum_size().y
	return maxf(y + 3.0 * _coluna.get_child_count(), 200.0)


func _arrumar() -> void:
	if size.x < 10.0:
		return
	var em_pe := size.y > size.x
	_da = Mesa.das_folhas(size, Livro.alto(size) + 4.0)
	for i in 3:
		_toques[i].position = _tira(i).position
		_toques[i].size = _tira(i).size
	_mesa.queue_redraw()
	_veu.queue_redraw()
	var fim := size.y - 14.0
	if em_pe:
		_ir.size = Vector2(372, 104)
		_cartao.position = Vector2(22, _folhas().end.y + 28.0)
		_ir.position = Vector2((size.x - 372.0) / 2.0, minf(fim - 104.0, _cartao.position.y + _alto_do_texto() + 34.0))  # logo por baixo do que se lê
		_cartao.size = Vector2(size.x - 44.0, _ir.position.y - _cartao.position.y - 12.0)
		return
	_ir.size = Vector2(372, 104)
	_ir.position = Vector2(size.x - 22.0 - 372.0, fim - 104.0)
	_cartao.position = Vector2(size.x - Mapa.LADO - 20.0, Mapa.onde_se_le(_folhas()))
	_cartao.size = Vector2(Mapa.LADO, _ir.position.y - _cartao.position.y - 10.0)
