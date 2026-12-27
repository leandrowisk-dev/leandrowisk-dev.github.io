class_name TelaDasMissoes
extends Control
## A página Missões do Livro: até três coisas que o vale tem para fazer agora, com o que falta e o que se ganha.
## "Ir até lá" marca o caminho e fecha. Só mostra o que o jogo já tem.

signal quer_ir(id: String)

const TINTAS := {"fortaleza": ["torre", "Fortaleza", Color("ff9a5a")], "lugar": ["marcador", "Lugar do vale", Color("ffd36a")], "evento": ["mare", "Agora", Color("8fb4ff")]}

var _cartoes: Array[PanelContainer] = []
var _botoes: Array[BotaoToque] = []
var _missoes: Array[Dictionary] = []
var _nada := Estilo.nome("Não há mais nada por fazer. O vale é seu.", 34)
var _seguida := ""


func _init() -> void:
	name = "Missões"
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(Estilo.veludo())
	_nada.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	add_child(_nada)
	for i in 3:
		var c := PanelContainer.new()
		c.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(c)
		c.minimum_size_changed.connect(func() -> void: _arrumar.call_deferred())  # o texto só sabe a altura depois de saber a largura
		_cartoes.append(c)
		var b := FichaDoHeroi.botao("Seguir", 30, Vector2(100, 84))
		b.name = "Missão %d" % (i + 1)
		b.tocado.connect(func() -> void: quer_ir.emit(_missoes[i]["id"]))
		add_child(b)
		_botoes.append(b)
	resized.connect(func() -> void:
		for i in _missoes.size():
			_por(i)
		_arrumar())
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
			"foto": l.id,
			"diz": "" if feitos < total else "Falta quem manda lá.", "ganha": [["bau", "Escolha 1 de 3 peças"], ["vela", "Ponto de viagem"]]})
	var ev := j.regente.agora
	if ev:
		saida.append({"id": EventoDoMapa.ID, "tipo": "evento", "nome": ev.nome(), "conta": "Acaba em", "relogio": TextosDosEventos.relogio(ev.falta), "foto": "transbordo" if ev is Transbordo else "nevoeiro", "diz": " ".join(TextosDosEventos.no_mapa(ev).slice(1)), "ganha": TextosDosEventos.ganha(ev)})
	var todas := j.atividades.todas.filter(func(a: Atividade) -> bool: return a.id not in j.usados)
	todas.sort_custom(func(a: Atividade, b: Atividade) -> bool: return a.distancia() < b.distancia())
	for a: Atividade in todas:
		if saida.size() >= 3:
			break
		var t: Dictionary = TextosDosLugares.TEXTOS[a.local["tipo"]]
		saida.append({"id": a.id, "tipo": "lugar", "nome": a.local["nome"], "conta": "Daqui até lá", "relogio": "%d m" % roundi(a.distancia()), "foto": a.local["tipo"], "diz": t["mapa"], "ganha": t["ganha"]})
	return saida


func abrir(j: Jornada) -> void:
	_missoes = do_vale(j)
	_seguida = j.destino
	if not _missoes.any(func(m: Dictionary) -> bool: return m["id"] == _seguida):
		_seguida = ""
	show()
	_nada.visible = _missoes.is_empty()
	for i in 3:
		_cartoes[i].visible = i < _missoes.size()
		_botoes[i].visible = i < _missoes.size()
		if i < _missoes.size():
			_por(i)
	_arrumar()


func _em_foco(i: int) -> bool:
	return _missoes[i]["id"] == _seguida or _seguida == "" and i == 0


func _por(i: int) -> void:
	var m := _missoes[i]
	var c := _cartoes[i]
	var foco := _em_foco(i)
	var baixa := size.y < 660.0 or size.y > size.x
	c.add_theme_stylebox_override("panel", Estilo.moldura("grossa" if foco else "fina", 24.0 if not baixa else 17.0))
	Estilo.vestir(_botoes[i], false, foco)
	_botoes[i].text = "Ir até lá" if foco else "Seguir"
	for f in c.get_children():
		c.remove_child(f)
		f.queue_free()
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 5)
	c.add_child(v)
	var t: Array = TINTAS[m["tipo"]]
	var foto := Cartao.foto(m["foto"], (100.0 if size.y > size.x else 72.0) if baixa else 146.0)
	v.add_child(foto)
	var alto := Control.new()
	alto.custom_minimum_size.y = 32.0
	alto.draw.connect(func() -> void:
		Estilo.moldura("normal").por(alto.get_canvas_item(), Rect2(4, -30, 56, 56))
		Folhas.no_meio(alto, "luta", "s_" + String(t[0]), Vector2(32, -2), 32.0, t[2])
		alto.draw_string(Estilo.texto(), Vector2(72, 23), t[1], HORIZONTAL_ALIGNMENT_LEFT, -1, 24, t[2])
		if m["id"] == _seguida:
			var larg := Estilo.texto().get_string_size("Seguindo", HORIZONTAL_ALIGNMENT_LEFT, -1, 24).x
			Folhas.no_meio(alto, "luta", "s_marcador", Vector2(alto.size.x - larg - 16.0, 15), 22.0, Estilo.VERDE)
			alto.draw_string(Estilo.texto(), Vector2(alto.size.x - larg, 23), "Seguindo", HORIZONTAL_ALIGNMENT_LEFT, -1, 24, Estilo.VERDE))
	v.add_child(alto)
	v.add_child(Cartao.quebra(Estilo.nome(m["nome"], 28 if baixa else 32)))
	var linha := HBoxContainer.new()
	var conta := Estilo.rotulo(m["conta"], 22, Estilo.TEXTO_FRACO)
	conta.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	linha.add_child(conta)
	var quanto := Estilo.rotulo("%d de %d" % [m["feitos"], m["de"]] if m.has("de") else m["relogio"], 26)
	quanto.theme_type_variation = &"Numero"
	linha.add_child(quanto)
	v.add_child(linha)
	if m.has("de"):
		var barra := Control.new()
		barra.custom_minimum_size.y = 16.0
		barra.draw.connect(func() -> void:
			var n: int = m["de"]
			var larg := (barra.size.x - 6.0 * (n - 1)) / n
			for k in n:
				var r := Rect2(k * (larg + 6.0), 1, larg, 13)
				Folhas.liso(barra, "telas", r, Color("5b625f"))
				Folhas.liso(barra, "telas", r.grow(-1.5), Color("3fb58f") if k < int(m["feitos"]) else Color("0a0d0d")))
		v.add_child(barra)
	v.add_child(FichaDoHeroi._divisor())
	var rolo := Rolo.new()
	v.add_child(rolo)
	if m["diz"] != "" and not baixa:
		rolo.dentro.add_child(Cartao.quebra(Estilo.rotulo(m["diz"], 23)))
	if not baixa:
		rolo.dentro.add_child(Estilo.nome("Prêmio", 26))
	for g: Array in m["ganha"]:
		rolo.dentro.add_child(Cartao.linha(g[0], g[1], Estilo.OURO))


func _arrumar() -> void:
	if size.x < 10.0:
		return
	var alto := Livro.alto(size) + 20.0
	_nada.position = Vector2(0, size.y * 0.45)
	_nada.size = Vector2(size.x, 60)
	if size.y > size.x:
		var h := (size.y - alto - 30.0) / 3.0
		for i in 3:
			_cartoes[i].position = Vector2(22, alto + i * h)
			_cartoes[i].size = Vector2(size.x - 44.0, h - 124.0)
			_botoes[i].size = Vector2(336, 92)
			_botoes[i].position = Vector2((size.x - 336.0) / 2.0, alto + (i + 1) * h - 112.0)
		return
	var larg := minf((size.x - 48.0 - 44.0) / 3.0, 440.0)
	var x := (size.x - larg * 3.0 - 44.0) / 2.0
	for i in 3:
		_cartoes[i].position = Vector2(x + i * (larg + 22.0), alto)
		_cartoes[i].size = Vector2(larg, size.y - alto - 128.0)
		_botoes[i].size = Vector2(324, 96 if _botoes[i].text == "Ir até lá" else 78)
		_botoes[i].position = Vector2(x + i * (larg + 22.0) + (larg - 324.0) / 2.0, size.y - 14.0 - 96.0 + (96.0 - _botoes[i].size.y) / 2.0)
