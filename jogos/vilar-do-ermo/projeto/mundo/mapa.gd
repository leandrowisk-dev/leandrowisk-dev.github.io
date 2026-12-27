class_name Mapa
extends Control
## A página Mapa: o vale pintado, os marcos em que se toca e um cartão com o que há lá. Uma ação só: ir até lá, ou viajar para onde há vela.
## Quem abre pausa o jogo.

signal marcou(id: String)
signal viajou(id: String)
signal fechou

var estado: EstadoDoMundo
var folha := FolhaDoMapa.new()
## Contas ganhas até aqui, para o perigo.
var contas_ganhas := 0
## Por que não dá para viajar agora ("" = dá).
var sem_viagem := ""
## Lugar -> o que os mortos contaram dele, linha por linha. Quem abre preenche.
var sabido: Dictionary = {}
## O evento de agora: {id: {nome, foto, linhas}}. O desenho vai em `folha.evento`.
var do_evento: Dictionary = {}
## O que se lê do mosteiro, além de onde é.
var do_mosteiro: Array[String] = []
## Lugar do campo -> {estado, feito, linhas, ganha}.
var do_campo: Dictionary = {}
## Aberto dentro do Livro: a barra dele já tem o fechar.
var no_livro := false
var _quadro := Control.new()
var _cartao := PanelContainer.new()
var _coluna := VBoxContainer.new()
var _rolo: Rolo
var _ir := FichaDoHeroi.botao("Ir até lá", 38, Vector2(336, 100), true)
var _fechar := FichaDoHeroi.botao("Fechar", 27, Vector2(160, 74))
var _viaja := false


func _init(o_estado: EstadoDoMundo) -> void:
	name = "Mapa"
	estado = o_estado
	folha.estado = estado


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(Estilo.veludo())
	add_child(folha)
	folha.tocou.connect(escolher)
	_quadro.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_quadro.draw.connect(func() -> void: Estilo.moldura("fina_vazia").por(_quadro.get_canvas_item(), Rect2(Vector2.ZERO, _quadro.size)))
	add_child(_quadro)
	_cartao.add_theme_stylebox_override("panel", Estilo.moldura("grossa", 20.0))
	_cartao.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_cartao)
	_coluna.add_theme_constant_override("separation", 3)
	_cartao.add_child(_coluna)
	_ir.name = "Ir até lá"
	_ir.clip_text = true
	_ir.resized.connect(Estilo.caber.bind(_ir))
	_ir.tocado.connect(func() -> void:
		if _viaja:
			viajou.emit(folha.escolhido)
		else:
			marcou.emit(folha.escolhido))
	add_child(_ir)
	_fechar.tocado.connect(func() -> void: fechou.emit())
	add_child(_fechar)
	resized.connect(_arrumar)
	_cartao.minimum_size_changed.connect(func() -> void: _arrumar.call_deferred())
	hide()


func abrir(jogador: Vector3, frente: Vector3, destino: String) -> void:
	folha.jogador = jogador
	folha.frente = frente
	folha.destino = destino
	_fechar.visible = not no_livro
	show()
	_arrumar()
	folha.atualizar()
	escolher(destino if destino != "" else (do_evento.keys()[0] if not do_evento.is_empty() else _sugestao()))


## O primeiro lugar da ordem que ainda não é dele.
func _sugestao() -> String:
	for l in estado.regiao.lugares:
		if not estado.tomado(l.id):
			return l.id
	return "mosteiro"


## De 1 a 5 crânios, pelo aviso que o jogo já fazia por extenso.
func perigo(id: String) -> int:
	return {"fácil": 1 if estado.forca(id) == 0 else 2, "justo": 3, "perigoso": 4}.get(estado.aviso(id, contas_ganhas), 5)


func escolher(id: String) -> void:
	if not is_visible_in_tree():
		return
	folha.escolhido = id
	folha.queue_redraw()
	Cartao.esvaziar(_coluna)
	_rolo = Rolo.new(3)
	var l := estado.regiao.lugar(id)
	_viaja = id == "mosteiro" or l != null and estado.tomado(id)
	if l:
		_da_fortaleza(l)
	elif do_evento.has(id):
		var ev: Dictionary = do_evento[id]
		_cabeca(ev["foto"], ev["nome"], "mare", "Agora", Color("9fd0ff"))
		_textos(ev["linhas"])
		_ganha("Você ganha", ev.get("ganha", []))
	elif id == "mosteiro":
		_cabeca("mosteiro", "São Romão do Ermo", "abadia", "Sua casa", Estilo.VERDE)
		_titulo("Lá você encontra")
		_os_de_casa()
		_textos(do_mosteiro)
	else:
		for q in estado.regiao.locais.lista:
			if q["id"] == id:
				var c: Dictionary = do_campo.get(id, {"estado": "Já esteve lá" if estado.visitas[id] == EstadoDoMundo.Visita.VISITADO else "Visto de longe", "feito": false, "linhas": [] as Array[String], "ganha": []})
				_cabeca(q["tipo"], q["nome"], "certo" if c["feito"] else "marcador", c["estado"], Estilo.VERDE if c["feito"] else Estilo.AVISO)
				_textos(c["linhas"], 24)
				_ganha("Você ganha", c["ganha"])
	_coluna.add_child(_rolo)
	_ir.disabled = _viaja and sem_viagem != ""
	_ir.text = (sem_viagem if sem_viagem != "" else "Viajar") if _viaja else ("Tirar destino" if folha.destino == id else "Ir até lá")
	Estilo.crescer(_coluna, minf(Estilo.letra, 1.1))
	Estilo.caber(_ir)
	_arrumar()


func _da_fortaleza(l: Planta) -> void:
	if estado.tomado(l.id):
		_cabeca(l.id, l.nome, "certo", "Fortaleza vencida", Estilo.VERDE)
		_titulo("Lá você encontra")
		_os_de_casa()
		return
	_cabeca(l.id, l.nome, "torre", "Fortaleza por vencer", Cartao.BRASA)
	_rolo.dentro.add_child(Cartao.perigo(perigo(l.id)))
	_titulo("Quem a vence ganha")
	for g: Array in [["bau", "Escolha 1 de 3 peças", Estilo.RARIDADES["raro"]], ["vela", "Ponto de viagem", Cartao.VELA], ["balanca", "Mercadora e ferreiro", Estilo.TEXTO]]:
		_rolo.dentro.add_child(Cartao.linha(g[0], g[1], g[2]))
	var sabe: Array[String] = []
	for linha: String in sabido.get(l.id, []):
		if not linha.ends_with("?"):
			sabe.append(linha)
	if not sabe.is_empty():
		_titulo("Os mortos contaram")
		_textos(sabe)


func _ganha(titulo: String, quais: Array) -> void:
	if not quais.is_empty():
		_titulo(titulo)
	for g: Array in quais:
		_rolo.dentro.add_child(Cartao.linha(g[0], g[1], Estilo.OURO))


func _os_de_casa() -> void:
	var grade := GridContainer.new()
	grade.columns = 2
	for g: Array in [["balanca", "Mercadora"], ["martelo", "Ferreiro"], ["bau", "Baú"], ["elo", "Santuário"]]:
		var l := Cartao.linha(g[0], g[1], Estilo.TEXTO, 21)
		l.add_theme_constant_override("separation", 6)
		l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		grade.add_child(l)
	_rolo.dentro.add_child(grade)


func _cabeca(foto: String, nome_dele: String, peca: String, que_e: String, cor: Color) -> void:
	var baixa := size.x > size.y and size.y < 660.0
	_coluna.add_child(Cartao.foto(foto, 84.0 if baixa else 138.0 if size.x > size.y else 220.0))
	var n := Cartao.meio(Estilo.nome(nome_dele, 28 if baixa else 32))
	n.name = "Nome do lugar"
	n.custom_minimum_size.x = 260.0  # sem largura à partida media-se de pé, letra a letra, e esticava o cartão
	_coluna.add_child(n)
	var linha := HBoxContainer.new()
	linha.alignment = BoxContainer.ALIGNMENT_CENTER
	linha.add_child(Cartao.sinal(peca, cor, 24.0))
	linha.add_child(Estilo.rotulo(que_e, 23, cor))
	_coluna.add_child(linha)
	_coluna.add_child(FichaDoHeroi._divisor())


func _titulo(texto: String) -> void:
	_rolo.dentro.add_child(Estilo.nome(texto, 26))


func _textos(linhas: Array, letra := 23) -> void:
	for l: String in linhas:
		_rolo.dentro.add_child(Cartao.quebra(Estilo.rotulo(l, letra, Estilo.TEXTO)))


func _arrumar() -> void:
	const M := 14.0
	var topo := Livro.alto(size) + 6.0 if no_livro else M + 4.0
	var r: Rect2
	if size.y > size.x:  # em pé: o vale em cima, o cartão e o osso embaixo
		r = Rect2(M, topo, size.x - M * 2.0, minf(size.y * 0.42, (size.x - M * 2.0) * 0.9))
		_ir.size = Vector2(360, 104)
		_ir.position = Vector2((size.x - _ir.size.x) / 2.0, size.y - 124.0)
		_cartao.position = Vector2(M + 10.0, r.end.y + 26.0)
		_cartao.size = Vector2(size.x - M * 2.0 - 20.0, _ir.position.y - _cartao.position.y - 24.0)
	else:
		r = Rect2(M, topo, size.x - 364.0, size.y - topo - M)
		_ir.size = Vector2(336, 100)
		_ir.position = Vector2(size.x - 344.0, size.y - 112.0)
		_cartao.position = Vector2(size.x - 336.0, topo + 12.0)
		_cartao.size = Vector2(320, _ir.position.y - _cartao.position.y - 20.0)
	folha.position = r.position
	folha.size = r.size
	_quadro.position = r.position
	_quadro.size = r.size
	_quadro.queue_redraw()
	_fechar.position = Vector2(r.position.x + 12.0, r.end.y - 88.0)
