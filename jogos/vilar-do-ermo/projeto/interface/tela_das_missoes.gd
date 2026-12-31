class_name TelaDasMissoes
extends Control
## A página Missões: na mesma mesa do mapa, até três folhas com o que o vale tem para fazer agora. Toca-se numa folha para a ler à
## direita; o lacre marca o caminho e fecha. Só mostra o que o jogo já tem.

signal quer_ir(id: String)

## tipo -> [peça que segura a folha, tamanho dela, o que é, cor de quem lê]
const TIPOS := {"fortaleza": ["lacre_por_vencer", 200.0, "Fortaleza por vencer", Cartao.BRASA], "lugar": ["prego", 120.0, "Lugar do vale", Color("ffd36a")], "ondas": ["", 0.0, "Jogue quantas vezes quiser", Estilo.VERDE], "evento": ["mare", 112.0, "Acontece agora", Estilo.VERDE]}
## As três folhas na pintura `missoes.jpg` (`interface/nova/motor/mapa.py missoes`), nas medidas da tela de 1280 x 592.
const TIRA := Vector2(826, 156)
const PASSO := 168.0
const PRIMEIRA := Vector2(34, 76)

var _missoes: Array[Dictionary] = []
var _escolhida := 0
var _seguida := ""
var _mesa := Control.new()
var _veu := Control.new()
var _toques: Array[BotaoToque] = []
var _cartao := PanelContainer.new()
var _coluna := VBoxContainer.new()
var _ir := FichaDoHeroi.botao("Ir até lá", 40, Vector2(336, 104), true)
var _e := 1.0
var _canto := Vector2.ZERO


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
	_ir.tocado.connect(func() -> void: quer_ir.emit(_missoes[_escolhida]["id"]))
	add_child(_ir)
	_cartao.minimum_size_changed.connect(func() -> void: _arrumar.call_deferred())  # o texto só sabe a altura depois de saber a largura
	resized.connect(_arrumar)
	hide()


## O que o vale tem agora: a terra a vencer, o evento que corre e os lugares por fazer, do mais perto ao mais longe.
static func do_vale(j: Jornada) -> Array[Dictionary]:
	var saida: Array[Dictionary] = []
	var qual := j.mais_facil()
	var l := j.regiao.lugar(qual) if qual != "" else null
	if l:
		var total := l.quarteiroes.size()
		var feitos := total - j.mundo.faltam(l.id)
		saida.append({"id": l.id, "tipo": "fortaleza", "nome": "Vencer %s" % l.nome, "conta": "Quarteirões vencidos", "feitos": feitos, "de": total,
			"diz": "" if feitos < total else "Falta quem manda lá.", "ganha": [["bau", "Escolha 1 de 3 peças"], ["vela", "Ponto de viagem"]]})
	if j.atividades.ondas.aberta():
		var recorde := int(j.heroi.recordes.get("ondas_almas", 0))
		saida.append({"id": Ondas.ID, "tipo": "ondas", "nome": "Ondas na Ermida", "conta": "Recorde", "relogio": "%d Almas" % recorde if recorde > 0 else "ainda nenhum",
			"diz": "Cinco ondas e um chefe. Cair não tira nada.", "ganha": [["bau", "Quatro baús para abrir com Almas"], ["suprema", "Uma peça Lendária por partida"]]})
	var ev := j.regente.agora
	if ev:
		saida.append({"id": EventoDoMapa.ID, "tipo": "evento", "nome": ev.nome(), "conta": "Acaba em", "relogio": TextosDosEventos.relogio(ev.falta), "diz": " ".join(TextosDosEventos.no_mapa(ev).slice(1)), "ganha": TextosDosEventos.ganha(ev)})
	var todas := j.atividades.todas.filter(func(a: Atividade) -> bool: return a.id not in j.usados)
	todas.sort_custom(func(a: Atividade, b: Atividade) -> bool: return a.distancia() < b.distancia())
	for a: Atividade in todas:
		if saida.size() >= 3:
			break
		var t: Dictionary = TextosDosLugares.TEXTOS[a.local["tipo"]]
		saida.append({"id": a.id, "tipo": "lugar", "nome": a.local["nome"], "conta": "Daqui até lá", "relogio": "%d m" % roundi(a.distancia()), "diz": t["mapa"], "ganha": t["ganha"]})
	return saida


func abrir(j: Jornada) -> void:
	_missoes = do_vale(j)
	_seguida = j.destino
	show()
	var qual := 0
	for i in 3:
		_toques[i].visible = i < _missoes.size()
		if i < _missoes.size() and _missoes[i]["id"] == _seguida:
			qual = i
	_arrumar()
	_escolher(qual)


func _escolher(i: int) -> void:
	_escolhida = i
	Cartao.esvaziar(_coluna)
	_ir.visible = i < _missoes.size()
	_mesa.queue_redraw()
	if _missoes.is_empty():
		return
	var m := _missoes[i]
	_ir.text = "Jogar" if m["tipo"] == "ondas" else "Ir até lá"
	var t: Array = TIPOS[m["tipo"]]
	var n := Cartao.quebra(Estilo.nome(m["nome"], 32, NoDaArvore.PODE))
	n.add_theme_constant_override("line_spacing", -6)
	n.custom_minimum_size.x = 260.0
	_coluna.add_child(n)
	_coluna.add_child(Estilo.rotulo(t[2], 23, t[3]))
	_coluna.add_child(FichaDoHeroi._divisor())
	var rolo := Rolo.new(4)
	rolo.toca_e_vira = true
	if m["diz"] != "":
		rolo.dentro.add_child(Cartao.quebra(Estilo.rotulo(m["diz"], 23)))
	rolo.dentro.add_child(Estilo.rotulo("Prêmio", 22, Estilo.TEXTO_FRACO))
	for g: Array in m["ganha"]:
		rolo.dentro.add_child(Cartao.linha(g[0], g[1], Estilo.OURO))
	_coluna.add_child(rolo)
	Estilo.crescer(_coluna, minf(Estilo.letra, 1.1))
	Estilo.caber(_ir)
	_arrumar()


func _folhas() -> Rect2:
	return Rect2(_canto + PRIMEIRA * _e, Vector2(TIRA.x, PASSO * 2.0 + TIRA.y) * _e)


func _tira(i: int) -> Rect2:
	return Rect2(_canto + (PRIMEIRA + Vector2(0, PASSO * i)) * _e, TIRA * _e)


func _desenhar() -> void:
	_mesa.draw_texture_rect(Folhas.imagem("missoes.jpg"), Rect2(_canto + FolhaDoMapa.PINTURA.position * _e, FolhaDoMapa.PINTURA.size * _e), false)
	var pequena := size.y > size.x
	var m := clampf(_e, 0.72, 1.3)
	for i in _missoes.size():
		var r := _tira(i)
		var t: Array = TIPOS[_missoes[i]["tipo"]]
		var no_canto := Vector2(r.position.x + 82.0 * m, r.get_center().y)
		if _missoes[i]["id"] == Ondas.ID:
			TelaDasOndas.icone(_mesa, "s_fogo", no_canto, 112.0 * m, TelaDasOndas.ALMA)
		else:
			Folhas.no_meio(_mesa, "telas", t[0], no_canto, float(t[1]) * m)
		if _missoes[i].has("de"):
			_barra(Rect2(r.position.x + 164.0 * m, r.end.y - 40.0 * m, r.size.x - 220.0 * m, 14.0 * m), _missoes[i])
		if _missoes[i]["id"] == _seguida:
			Folhas.no_meio(_mesa, "luta", "s_marcador", Vector2(r.end.x - 42.0 * m, r.position.y + 38.0 * m), 28.0, FolhaDoMapa.ESCRITO_VERDE)
	if not _missoes.is_empty():
		Estilo.moldura("cantos").por(_mesa.get_canvas_item(), _tira(_escolhida).grow(3))
	for i in 3:
		var r := _tira(i)
		if i >= _missoes.size():
			_escrever("Nada mais por agora", Vector2(r.get_center().x, r.get_center().y + 8.0), 0, 24, Estilo.titulo(), Color(FolhaDoMapa.ESCRITO, 0.6), r.size.x)
			continue
		var q := _missoes[i]
		var x := r.position.x + 164.0 * m
		var fim := r.end.x - 40.0 * m
		var segue: bool = q["id"] == _seguida
		var larg_segue := 0.0
		if segue and not pequena:
			larg_segue = _escrever("Seguindo", Vector2(fim - 20.0, r.position.y + 45.0 * m), 1, 22, Estilo.texto(), FolhaDoMapa.ESCRITO_VERDE, 200.0) + 40.0
		elif segue:
			larg_segue = 44.0
		var meio := r.get_center().y + (-4.0 if q.has("de") else 4.0) * m
		_escrever(q["nome"], Vector2(x, meio - 10.0 * m), -1, 32 if not pequena else 25, Estilo.titulo(), FolhaDoMapa.ESCRITO, fim - x - larg_segue)
		var quanto: String = "%d de %d" % [q["feitos"], q["de"]] if q.has("de") else q["relogio"]
		_escrever("%s: %s" % [q["conta"], quanto], Vector2(x, meio + 22.0 * m), -1, 23 if not pequena else 21, Estilo.numero(), Color("2c1809"), fim - x)


## Quarteirões vencidos: uma casa por quarteirão, cheia ou vazia.
func _barra(r: Rect2, m: Dictionary) -> void:
	var n: int = m["de"]
	var larg := (r.size.x - 6.0 * (n - 1)) / n
	for k in n:
		var casa := Rect2(r.position.x + k * (larg + 6.0), r.position.y, larg, r.size.y)
		Folhas.liso(_mesa, "telas", casa, FolhaDoMapa.ESCRITO)
		Folhas.liso(_mesa, "telas", casa.grow(-2.0), Color("0e6b4c") if k < int(m["feitos"]) else Color("b59468"))


func _escrever(texto: String, onde: Vector2, lado: int, tam: int, fonte: Font, cor: Color, cabe: float) -> float:
	return Cartao.tinta(_mesa, texto, onde, lado, tam, fonte, cor, cabe)


func _arrumar() -> void:
	if size.x < 10.0:
		return
	var em_pe := size.y > size.x
	if em_pe:
		_e = size.x / (TIRA.x + 24.0)
		_canto = Vector2(12.0 - PRIMEIRA.x, 0) * _e + Vector2(0, Livro.alto(size) + 4.0 - PRIMEIRA.y * _e)
	else:
		var p := FolhaDoMapa.PINTURA
		_e = maxf(size.x / p.size.x, size.y / p.size.y)
		_canto = Vector2(0, clampf((size.y - 592.0 * _e) / 2.0, size.y - p.end.y * _e, -p.position.y * _e))
	for i in 3:
		_toques[i].position = _tira(i).position
		_toques[i].size = _tira(i).size
	_mesa.queue_redraw()
	_veu.queue_redraw()
	var fim := size.y - 14.0
	if em_pe:
		_ir.size = Vector2(372, 104)
		_ir.position = Vector2(size.x - 14.0 - 372.0, fim - 104.0)
		_cartao.position = Vector2(22, _folhas().end.y + 28.0)
		_cartao.size = Vector2(size.x - 44.0, _ir.position.y - _cartao.position.y - 12.0)
		return
	_ir.size = Vector2(372, 104)
	_ir.position = Vector2(size.x - 22.0 - 372.0, fim - 104.0)
	_cartao.position = Vector2(size.x - Mapa.LADO - 20.0, Mapa.onde_se_le(_folhas()))
	_cartao.size = Vector2(Mapa.LADO, _ir.position.y - _cartao.position.y - 10.0)
