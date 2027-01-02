class_name Mapa
extends Control
## A página Mapa: o pergaminho em cima da mesa, as marcas em que se toca e, à direita, o que há lá. Uma ação só, no lacre: viajar, ou ir
## até lá a pé. A fortaleza por vencer não tem ponto de viagem: viaja-se para o que é dele mais perto, e o fio mostra o resto.
## Quem abre pausa o jogo.

signal marcou(id: String)
## `depois` = o destino que fica marcado à chegada, ou "".
signal viajou(id: String, depois: String)
signal fechou

## Em pé, a altura que se guarda para ler o cartão.
const LEITURA_EM_PE := 430.0
## As duas linhas da legenda, entre a folha e o cartão.
const LEGENDA_EM_PE := 112.0

## Quer jogar as Ondas: a entrada abre.
signal quer_ondas
## Quer jogar esta masmorra: a entrada dela abre.
signal quer_masmorra(leva: String)

const LADO := 362.0
const BREU := Color(0.024, 0.016, 0.012)
## Viajar só compensa se poupar pelo menos isto a pé.
const POUPA := 25.0

var estado: EstadoDoMundo
var folha := FolhaDoMapa.new()
## Contas ganhas até aqui, para o perigo.
var contas_ganhas := 0
## Por que não dá para viajar agora ("" = dá).
var sem_viagem := ""
## Lugar -> o que os mortos contaram dele, linha por linha. Quem abre preenche.
var sabido: Dictionary = {}
## O evento de agora: {id: {nome, linhas}}. O desenho vai em `folha.evento`.
var do_evento: Dictionary = {}
## O que se lê do mosteiro, além de onde é.
var do_mosteiro: Array[String] = []
## Lugar do campo -> {estado, feito, linhas, ganha}.
var do_campo: Dictionary = {}
## As Ondas, se já se abriram: {id (o lugar onde são), degrau, recorde}. Vazio = ainda não.
var das_ondas: Dictionary = {}
## As masmorras já abertas, pelo lugar onde são: {leva, nome, sala, linhas: [[sinal, texto]], regras: [texto], resta}.
var das_masmorras: Dictionary = {}
## Aberto dentro do Livro: a barra dele já tem o fechar.
var no_livro := false
var _veu := Control.new()
var _cartao := PanelContainer.new()
var _coluna := VBoxContainer.new()
var _rolo: Rolo
var _ir := FichaDoHeroi.botao("Ir até lá", 40, Vector2(336, 104), true)
## Só marca o caminho, ou tira a marca.
var _marca := FichaDoHeroi.botao("Só marcar", 24, Vector2(160, 62))
var _fechar := FichaDoHeroi.botao("Fechar", 27, Vector2(160, 74))
## O ponto de viagem de onde se parte, ou "" = a pé.
var _viaja := ""


func _init(o_estado: EstadoDoMundo) -> void:
	name = "Mapa"
	estado = o_estado
	folha.estado = estado


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(folha)
	folha.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	folha.tocou.connect(escolher)
	_veu.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_veu.draw.connect(func() -> void: escurecer(_veu, folha.livre))
	_veu.draw.connect(_legenda)
	add_child(_veu)
	_veu.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_cartao.add_theme_stylebox_override("panel", StyleBoxEmpty.new())
	_cartao.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_cartao)
	_coluna.add_theme_constant_override("separation", 2)
	_coluna.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_cartao.add_child(_coluna)
	_ir.name = "Ir até lá"
	_ir.tocado.connect(func() -> void:
		var id := folha.escolhido
		if id == das_ondas.get("id", ""):
			quer_ondas.emit()
		elif das_masmorras.has(id):
			quer_masmorra.emit(das_masmorras[id]["leva"])
		elif _viaja != "":
			viajou.emit(_viaja, id if id != _viaja else "")
		elif folha.destino == id:
			fechou.emit()
		else:
			marcou.emit(id))
	_marca.name = "Marcar"
	_marca.tocado.connect(func() -> void: marcou.emit(folha.escolhido))
	_marca.add_theme_font_override("font", Estilo.texto())
	for b: BotaoToque in [_ir, _marca]:
		b.clip_text = true
		b.resized.connect(Estilo.caber.bind(b))
		add_child(b)
	_fechar.tocado.connect(func() -> void: fechou.emit())
	add_child(_fechar)
	resized.connect(_arrumar)
	_cartao.minimum_size_changed.connect(func() -> void: _arrumar.call_deferred())
	hide()


## A mesa apaga-se por baixo das abas e onde se lê. As missões usam o mesmo.
static func escurecer(em: Control, folha_dele: Rect2) -> void:
	var t := em.size
	if t.y > t.x:
		_degrade(em, Rect2(0, 0, t.x, 170), Color(BREU, 0.95), Color(BREU, 0.0), false)
		_degrade(em, Rect2(0, folha_dele.end.y - 10.0, t.x, 60), Color(BREU, 0.0), Color(BREU, 0.66), false)
		em.draw_rect(Rect2(0, folha_dele.end.y + 50.0, t.x, t.y), Color(BREU, 0.66))
		return
	var x := folha_dele.end.x - 10.0
	var y := onde_se_le(folha_dele)  # as velas ficam acesas por cima do que se lê
	var nada := Color(BREU, 0.0)
	var meio := Color(BREU, 0.72)
	_degrade(em, Rect2(0, 0, x - 60.0, 84), Color(BREU, 0.95), nada, false)
	_quatro(em, Rect2(x - 60.0, 0, 90, 84), Color(BREU, 0.95), nada, nada, nada)
	_quatro(em, Rect2(x, y - 50.0, 70, 60), nada, nada, meio, nada)
	_degrade(em, Rect2(x + 70.0, y - 50.0, t.x - x - 70.0, 60), nada, meio, false)
	_degrade(em, Rect2(x, y + 10.0, 70, t.y - y - 10.0), nada, meio, true)
	em.draw_rect(Rect2(x + 70.0, y + 10.0, t.x - x - 70.0, t.y - y - 10.0), meio)


static func _quatro(em: Control, r: Rect2, a: Color, b: Color, c: Color, d: Color) -> void:
	em.draw_polygon(PackedVector2Array([r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)]), PackedColorArray([a, b, c, d]))


## Deitado, o cartão usa o que a folha deixa livre, até à medida em que ainda se lê bem.
static func largura_de_ler(tela: Vector2, folha_dele: Rect2) -> float:
	return clampf(tela.x - folha_dele.end.x - 60.0, LADO, 440.0)


## O alto do cartão numa tela deitada: por baixo das velas da pintura.
static func onde_se_le(folha_dele: Rect2) -> float:
	return folha_dele.position.y + 70.0 * folha_dele.size.x / FolhaDoMapa.FOLHA.size.x


static func _degrade(em: Control, r: Rect2, de: Color, ate: Color, deitado: bool) -> void:
	_quatro(em, r, de, ate if deitado else de, ate, de if deitado else ate)


## O que quer dizer cada marca, na mesa, logo por baixo da folha: nunca em cima do mapa.
func _legenda() -> void:
	var pares: Array[Array] = [["lacre_por_vencer", "por vencer", 66.0], ["lacre_vencida", "sua", 66.0], ["mare", "acontece agora", 36.0], ["prego", "por fazer", 76.0], ["prego_feito", "feito", 76.0], ["", "você", 0.0]]
	var onde: Array[Vector2] = []
	if size.y > size.x:
		for i in pares.size():
			onde.append(Vector2(44.0 + (i % 3) * 180.0, folha.livre.end.y + 34.0 + (i / 3) * 44.0))
	else:
		var x := folha.livre.position.x + 100.0  # a pedra que segura a folha fica à vista
		for p in pares:
			onde.append(Vector2(x, folha.livre.end.y + 28.0))
			x += 62.0 + Estilo.texto().get_string_size(p[1], HORIZONTAL_ALIGNMENT_LEFT, -1, 20).x
	for i in pares.size() - 1:
		Folhas.no_meio(_veu, "telas", pares[i][0], onde[i], pares[i][2], Estilo.DESTAQUE if pares[i][0] == "mare" else Color.WHITE)
	FolhaDoMapa.alfinete(_veu, onde[-1], 0.0, 0.8)
	for i in pares.size():
		_veu.draw_string(Estilo.texto(), onde[i] + Vector2(23, 6), pares[i][1], HORIZONTAL_ALIGNMENT_LEFT, -1, 20, Estilo.TEXTO)


func abrir(jogador: Vector3, frente: Vector3, destino: String) -> void:
	folha.jogador = jogador
	folha.frente = frente
	folha.destino = destino
	folha.das_ondas = das_ondas
	folha.das_masmorras = das_masmorras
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


## Por onde se chega: {de ("" = de onde ele está), metros, fio}. Só a fortaleza por vencer se alcança pelo ponto dele mais perto.
func _chegada(id: String) -> Dictionary:
	var ate := folha.onde_fica(id)
	var da_vila := estado.regiao.lugar(id) != null
	if ate == Vector2.INF or id == "mosteiro" or da_vila and estado.tomado(id):
		return {}  # tem ponto de viagem próprio
	var melhor := _a_pe(folha.jogador, ate)
	melhor["de"] = ""
	if da_vila and sem_viagem == "":
		var pontos: Array = ["mosteiro"] + estado.regiao.lugares.map(func(l: Planta) -> String: return l.id)
		for ponto: String in pontos.filter(func(p: String) -> bool: return p == "mosteiro" or estado.tomado(p)):
			var onde := estado.destino_de_viagem(ponto)
			if onde.distance_to(Regiao.em3(ate)) > float(melhor["metros"]) - POUPA:
				continue  # nem em linha reta compensa
			var c := _a_pe(onde, ate)
			if c["metros"] < melhor["metros"] - (POUPA if melhor["de"] == "" else 0.0):
				melhor = c
				melhor["de"] = ponto
	return melhor


func _a_pe(de: Vector3, ate: Vector2) -> Dictionary:
	var p := estado.regiao.terreno.caminho(de, Regiao.em3(ate)) if estado.regiao.terreno != null else PackedVector3Array()
	var chao := PackedVector2Array([Vector2(de.x, de.z)])
	for q in p:
		chao.append(Vector2(q.x, q.z))
	if chao.size() == 1:
		chao.append(ate)
	var metros := 0.0
	for i in range(1, chao.size()):
		metros += chao[i].distance_to(chao[i - 1])
	return {"metros": metros, "fio": _alisar(chao)}


## O caminho vem aos degraus da grade: guarda um ponto a cada 6 m e arredonda os cantos.
static func _alisar(p: PackedVector2Array) -> PackedVector2Array:
	var saida := PackedVector2Array([p[0]])
	for q in p:
		if q.distance_to(saida[-1]) > 6.0:
			saida.append(q)
	saida.append(p[-1])
	for vez in 2:
		var lisa := PackedVector2Array([saida[0]])
		for i in saida.size() - 1:
			lisa.append(saida[i].lerp(saida[i + 1], 0.25))
			lisa.append(saida[i].lerp(saida[i + 1], 0.75))
		lisa.append(saida[-1])
		saida = lisa
	return saida


func escolher(id: String) -> void:
	if not is_visible_in_tree():
		return
	folha.escolhido = id
	Cartao.esvaziar(_coluna)
	_rolo = Rolo.new(4)
	_rolo.toca_e_vira = true
	var l := estado.regiao.lugar(id)
	var chega := _chegada(id)
	folha.fio = chega.get("fio", PackedVector2Array())
	folha.queue_redraw()
	_viaja = id if chega.is_empty() else String(chega["de"])
	if l:
		_da_fortaleza(l, chega)
	elif do_evento.has(id):
		var ev: Dictionary = do_evento[id]
		_cabeca(ev["nome"], "Acontece agora", Estilo.DESTAQUE)
		_textos(ev["linhas"])
		_ganha("Você ganha", ev.get("ganha", []))
	elif id == "mosteiro":
		_cabeca("São Romão do Ermo", String(Classe.atual()["cara"]["casa"]), Estilo.DESTAQUE)
		_titulo("Lá você encontra")
		_os_de_casa()
		_textos(do_mosteiro)
	elif id == das_ondas.get("id", ""):
		_das_ondas()
	elif das_masmorras.has(id):
		_da_masmorra(das_masmorras[id])
	else:
		for q in estado.regiao.locais.lista:
			if q["id"] == id:
				var c: Dictionary = do_campo.get(id, {"estado": "Já esteve lá" if estado.visitas[id] == EstadoDoMundo.Visita.VISITADO else "Visto de longe", "feito": false, "linhas": [] as Array[String], "ganha": []})
				_cabeca(q["nome"], c["estado"], Estilo.MELHOR if c["feito"] else Estilo.AVISO)
				_textos(c["linhas"], 24)
				_ganha("Você ganha", c["ganha"])
	if l == null and not chega.is_empty():
		_rolo.dentro.add_child(FichaDoHeroi._divisor())
		_como_chega(chega)
	_coluna.add_child(_rolo)
	_ir.disabled = chega.is_empty() and sem_viagem != ""
	_ir.text = "Viajar" if _viaja != "" and not _ir.disabled else (sem_viagem if _ir.disabled else "Ir até lá")
	if id == das_ondas.get("id", ""):
		_ir.disabled = false
		_ir.text = "Jogar"
	elif das_masmorras.has(id):
		_ir.disabled = false
		_ir.text = "Jogar" if int(das_masmorras[id]["sala"]) == 0 else "Continuar"
	_marca.visible = not chega.is_empty() and (_viaja != "" or folha.destino == id)
	_marca.text = "Tirar destino" if folha.destino == id else "Só marcar"
	Estilo.crescer(_coluna, 1.3 if size.y > size.x else minf(Estilo.letra, 1.1))
	Estilo.caber(_ir)
	_arrumar()


## O lugar das Ondas: a mesma marca diz o degrau, e o lacre abre a entrada.
func _das_ondas() -> void:
	_cabeca("Ondas na Ermida", "Jogue quantas vezes quiser", Estilo.DESTAQUE)
	var degrau := int(das_ondas["degrau"])
	_rolo.dentro.add_child(Cartao.linha("fogo", "Degrau %d" % degrau, Estilo.DESTAQUE, 26))
	if int(das_ondas["recorde"]) > 0:
		_rolo.dentro.add_child(Cartao.linha("suprema", "Recorde: %d Brasas" % int(das_ondas["recorde"]), Estilo.OURO))
	_textos(["Vencer abre o degrau %d." % (degrau + 1)])
	var c: Dictionary = do_campo.get(das_ondas["id"], {})
	if not c.is_empty() and not c["feito"]:  # a Ermida ainda tem o que é dela
		_titulo("Na Ermida, ainda por fazer")
		_textos((c["linhas"] as Array).slice(0, 1), 22, Estilo.TEXTO_FRACO)


## O lugar de uma masmorra aberta: o que se ganha lá em baixo, e por fim o que o lugar ainda tem de seu.
func _da_masmorra(da_masmorra: Dictionary) -> void:
	_cabeca(da_masmorra["nome"], "Jogue quantas vezes quiser" if int(da_masmorra["sala"]) == 0 else "Você parou na sala %d" % (int(da_masmorra["sala"]) + 1), Estilo.AVISO)
	for l: Array in da_masmorra["linhas"]:
		_rolo.dentro.add_child(Cartao.linha(l[0], l[1], Estilo.OURO))
	_textos(da_masmorra["regras"])
	var c: Dictionary = do_campo.get(da_masmorra["id"], {})
	if not c.is_empty() and not c["feito"]:
		_titulo(da_masmorra["resta"])
		_textos((c["linhas"] as Array).slice(0, 1), 22, Estilo.TEXTO_FRACO)


func _como_chega(chega: Dictionary) -> void:
	var metros := roundi(chega["metros"])
	_textos(["Você chega por %s. Dali são %d m, seguindo o fio." % [_nome_do_ponto(_viaja), metros] if _viaja != "" else "Daqui são %d m, seguindo o fio." % metros], 22, Estilo.TEXTO_FRACO)


func _nome_do_ponto(id: String) -> String:
	return "São Romão" if id == "mosteiro" else estado.regiao.lugar(id).nome


func _da_fortaleza(l: Planta, chega: Dictionary) -> void:
	if estado.tomado(l.id):
		_cabeca(l.nome, "Fortaleza vencida", Estilo.MELHOR)
		_titulo("Lá você encontra")
		_os_de_casa()
		return
	_cabeca(l.nome, "Fortaleza por vencer", Cartao.BRASA)
	_rolo.dentro.add_child(Cartao.perigo(perigo(l.id)))
	_como_chega(chega)
	var total := l.quarteiroes.size()
	var feitos := total - estado.faltam(l.id)
	if feitos > 0:
		_rolo.dentro.add_child(Cartao.linha("certo", "Quarteirões vencidos: %d de %d" % [feitos, total], Estilo.MELHOR, 22))
	_titulo("Prêmio, uma vez só")
	for g: Array in [["bau", "Escolha 1 de 3 peças", Estilo.RARIDADES["raro"]], ["vela", "Ponto de viagem e lojas", Cartao.VELA]]:
		_rolo.dentro.add_child(Cartao.linha(g[0], g[1], g[2]))
	var sabe: Array[String] = []
	for linha: String in sabido.get(l.id, []):
		if not linha.ends_with("?"):
			sabe.append(linha)
	if not sabe.is_empty():
		_titulo("Correu a notícia")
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


func _cabeca(nome_dele: String, que_e: String, cor: Color) -> void:
	var n := Cartao.quebra(Estilo.nome(nome_dele, 34, NoDaArvore.PODE))
	n.add_theme_constant_override("line_spacing", -6)
	n.name = "Nome do lugar"
	n.custom_minimum_size.x = 260.0  # sem largura à partida media-se de pé, letra a letra, e esticava o cartão
	_coluna.add_child(n)
	_coluna.add_child(Estilo.rotulo(que_e, 23, cor))
	_coluna.add_child(FichaDoHeroi._divisor())


func _titulo(texto: String) -> void:
	_rolo.dentro.add_child(Estilo.rotulo(texto, 22, Estilo.TEXTO_FRACO))


func _textos(linhas: Array, letra := 23, cor := Estilo.TEXTO) -> void:
	for l: String in linhas:
		_rolo.dentro.add_child(Cartao.quebra(Estilo.rotulo(l, letra, cor)))


func _arrumar() -> void:
	folha._arrumar()
	_veu.queue_redraw()
	const M := 14.0
	var fim := size.y - M
	var largo := largura_de_ler(size, folha.livre)
	if size.y > size.x:  # em pé: a folha em cima, a leitura e o lacre embaixo
		_ir.size = Vector2(minf(372.0, size.x * 0.56), 104)
		fim = minf(fim, folha.livre.end.y + LEGENDA_EM_PE + LEITURA_EM_PE + 118.0)  # o lacre não foge para o fundo de uma tela muito alta
		_ir.position = Vector2(size.x - M - _ir.size.x, fim - 104.0)
		_marca.size = Vector2(_ir.position.x - 30.0, 76)
		_marca.position = Vector2(18, fim - 90.0)
		_cartao.position = Vector2(22, folha.livre.end.y + LEGENDA_EM_PE)
		_cartao.size = Vector2(size.x - 44.0, _ir.position.y - _cartao.position.y - 14.0)
		_fechar.position = Vector2(size.x - 174.0, 8)
		return
	_ir.size = Vector2(372, 104)
	_ir.position = Vector2(size.x - 22.0 - 372.0, fim - 104.0)
	_marca.size = Vector2(largo - 8.0, 56)
	_marca.position = Vector2(size.x - largo - 20.0, _ir.position.y - 60.0)
	_cartao.position = Vector2(size.x - largo - 20.0, onde_se_le(folha.livre))
	_cartao.size = Vector2(largo, (_marca.position.y if _marca.visible else _ir.position.y) - _cartao.position.y - 10.0)
	_fechar.position = Vector2(size.x - 174.0, 6)
