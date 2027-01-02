class_name Escolha
extends Control
## Uma de três: a peça do prêmio em cartões grandes, e as escolhas curtas (para onde vai a peça, o que fazer no Santuário).
## A luta fica escura por trás e espera parada. Nas peças, tocar marca e o osso confirma.

signal escolheu(qual: int)

const VAO := 26.0
const SERVE := "Serve à sua barra"
## O primeiro prêmio ensina: o que ele recusa não se perde.
const ENSINA := "Os outros dois poderes ficam no Livro. O Rui os grava numa Rara."

var _titulo := Cartao.meio(Estilo.nome("", 40))
var _sub := Cartao.meio(Estilo.rotulo("", 23, Estilo.TEXTO_FRACO))
var _fila := Control.new()
var _aberto_em := 0
## -1 = nenhum.
var _ficar := FichaDoHeroi.botao("Toque numa peça", 38, Vector2(370, 98), true)
var _marcado := -1
var _itens: Array = []
var _de_peca := false
var _do_poder := false
## Nas curtas, pede-se para confirmar. O que o botão diz por marcar e depois; vazio = escolhe-se ao primeiro toque.
var _confirma: Array = []


func _init() -> void:
	name = "Escolha"


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var veu := ColorRect.new()
	veu.color = Color(0.02, 0.025, 0.035, 0.82)
	veu.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(veu)
	_fila.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_fila)
	add_child(_titulo)
	add_child(_sub)
	_ficar.name = "Ficar"
	_ficar.clip_text = true
	_ficar.resized.connect(Estilo.caber.bind(_ficar))
	_ficar.tocado.connect(func() -> void:
		if _marcado >= 0:
			_escolher(_marcado))
	add_child(_ficar)
	resized.connect(_arrumar)
	hide()


## `devida`: a cidade já era dele antes de haver Lendárias, e o prêmio esperou no mosteiro. `ensina`: os poderes das recusadas vão para o Livro.
func abrir_pecas(lugar: String, itens: Array, heroi: Heroi, _antigo := "", ouro := 0, devida := false, ensina := false) -> void:
	var leve := "Leve uma das %s" % ["duas", "três"][clampi(itens.size() - 2, 0, 1)]
	if devida:
		_abrir("O prêmio de %s" % lugar, leve)
	elif itens.all(func(i: Dictionary) -> bool: return i.has("elemento")) and itens.size() == 2:
		_abrir("Brasa ou geada?", "Leve um cajado. O outro se perde")
	else:
		_abrir("%s vencida" % lugar, ("" if ouro == 0 else "+%d de ouro. " % ouro) + leve)
	if ensina:
		_sub.text += ". " + ENSINA
	_itens = itens
	_de_peca = true
	for i in itens.size():
		_cartao_da_peca(i, itens[i], heroi)
	_ficar.show()
	_arrumar()
	Estilo.caber(_ficar)


## Os nomes que deu pagam uma peça: ele diz para onde. A do corpo aparece ao lado, para comparar.
func abrir_encaixe(heroi: Heroi, raridade: String) -> void:
	var r: Dictionary = Dados.tabela("pecas")["raridades"][raridade]
	_abrir("As gotas deram uma peça", "%s. Escolha para onde" % r["nome"])
	for i in Itens.ENCAIXES.size():
		var e := Itens.ENCAIXES[i]
		var tem: Dictionary = heroi.equipado.get(e, {})
		_curto(i, TextosDosEventos.ENCAIXES[e], "No corpo: Poder %d" % int(tem["poder"]) if not tem.is_empty() else "Nada no corpo", Color(String(r["cor"])), tem, e)
	_arrumar()


## Para onde vai a Lendária da masmorra: marca-se, e o botão confirma, porque não se volta atrás.
func abrir_para_onde(heroi: Heroi) -> void:
	abrir_encaixe(heroi, "lendario")
	_titulo.text = "Para onde vai a Lendária?"
	_sub.text = "Depois não se muda"
	_confirma = ["Toque num lugar", "Escolher"]
	_ficar.text = _confirma[0]
	_ficar.show()
	var fita := Estilo.rotulo("O mais fraco", 20, Color(0.1, 0.07, 0.05))
	fita.name = "Fita"
	fita.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	var pano := StyleBoxFlat.new()
	pano.bg_color = Estilo.DESTAQUE
	pano.set_content_margin_all(2.0)
	pano.content_margin_left = 12.0
	pano.content_margin_right = 12.0
	fita.add_theme_stylebox_override("normal", pano)
	_fila.get_child(Itens.ENCAIXES.find(Premios.mais_fraco(heroi))).add_child(fita)
	_arrumar()
	Estilo.caber(_ficar)


## As duas do encaixe que ele disse. Daqui não se volta.
func abrir_do_encaixe(encaixe: String, itens: Array, heroi: Heroi) -> void:
	abrir_pecas("", itens, heroi)
	_titulo.text = "Leve uma das %s" % ("duas" if itens.size() == 2 else "três")
	_sub.text = "%s. A outra se perde" % TextosDosEventos.ENCAIXES[encaixe]
	_arrumar()


## As três da Cisterna: o que se escolhe é o poder, e a peça vem por baixo.
func abrir_do_que_falta(itens: Array, heroi: Heroi) -> void:
	_do_poder = true
	abrir_pecas("", itens, heroi)
	_do_poder = false
	var novos := itens.filter(func(i: Dictionary) -> bool: return Premios.melhor_sorte(heroi, Poderes.da_peca(i)) < 0.0).size()
	_titulo.text = "%s poderes que você não tem" % ["Dois", "Três"][clampi(itens.size() - 2, 0, 1)] if novos == itens.size() else ("Um poder novo, ou um mais forte" if novos > 0 else "Um poder seu, mais forte")
	_sub.text = "Leve um. Ele entra logo no Livro, e a peça é sua"
	_arrumar()


## A mesma escolha, mas a peça saiu de um baú das Ondas.
func do_bau(nome: String) -> void:
	_titulo.text = "Baú: %s" % nome
	_arrumar()


## O que fazer neste Santuário. A última carta fecha sem fazer nada.
func abrir_santuario(opcoes: Array[String]) -> void:
	_abrir("Santuário", "O que fazer aqui?")
	for i in opcoes.size():
		var c: Array = TextosDoSantuario.CARTAO[opcoes[i]]
		_curto(i, c[0], c[1], Estilo.MELHOR, {}, "", "mare" if opcoes[i] == "mare" else "vela")
	_curto(opcoes.size(), "Nada", "Voltar ao jogo", Estilo.TEXTO, {}, "", "fecha")
	_arrumar()


func _abrir(titulo: String, sub: String) -> void:
	_titulo.text = titulo
	_sub.text = sub
	Cartao.esvaziar(_fila)
	_itens = []
	_de_peca = false
	_confirma = []
	_aberto_em = Time.get_ticks_msec()
	_marcado = -1
	_ficar.hide()
	_ficar.text = "Toque numa peça"
	_ficar.disabled = true
	show()


func _novo(i: int) -> BotaoToque:
	var b := BotaoToque.new("")
	b.name = "Opção %d" % (i + 1)
	b.tocado.connect(_tocou.bind(i))
	_fila.add_child(b)
	return b


func _cartao_da_peca(i: int, item: Dictionary, heroi: Heroi) -> void:
	var b := _novo(i)
	var c := VBoxContainer.new()
	c.name = "Miolo"
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.add_theme_constant_override("separation", 1)
	b.add_child(c)
	var foto := Control.new()
	foto.name = "Foto"
	foto.mouse_filter = Control.MOUSE_FILTER_IGNORE
	foto.draw.connect(func() -> void:
		var m := foto.size / 2.0
		Folhas.no_meio(foto, "telas", "halo", m, foto.size.y * 1.5, Color(Itens.cor(item), 0.75))
		Folhas.no_meio(foto, "itens", FolhaDeCelas.figura(item), m, foto.size.y * 1.02, Color(1.2, 1.2, 1.2)))
	c.add_child(foto)
	var cor := Itens.cor(item).lightened(0.12)
	var id := Poderes.da_peca(item)
	c.add_child(Cartao.meio(Estilo.nome(Poderes.nome(id) if _do_poder else Itens.nome(item), 29, cor)))
	var grau := HBoxContainer.new()
	grau.alignment = BoxContainer.ALIGNMENT_CENTER
	grau.add_theme_constant_override("separation", 7)
	var pontos := Control.new()
	pontos.custom_minimum_size = Vector2(Itens.pontos(item) * 16.0, 24)
	pontos.draw.connect(func() -> void:
		for k in Itens.pontos(item):
			Folhas.no_meio(pontos, "luta", "s_losango", Vector2(8.0 + k * 16.0, 14), 15.0, cor))
	grau.add_child(pontos)
	grau.add_child(Estilo.rotulo("%s, Poder %d" % [Itens.nome(item) if _do_poder else FichaDoHeroi.que_e(item), int(item["poder"])], 21, cor))
	c.add_child(grau)
	c.add_child(FichaDoHeroi._divisor())
	var rolo := Rolo.new(4)
	c.add_child(rolo)
	if id != "":
		var tinha := Premios.melhor_sorte(heroi, id)
		if not _do_poder:
			rolo.dentro.add_child(Cartao.quebra(Estilo.nome(Poderes.nome(id), 25, cor)))
		elif tinha >= 0.0:
			rolo.dentro.add_child(Cartao.quebra(Estilo.nome("De %d para %d" % [roundi(tinha * 100.0), roundi(Poderes.sorte_da_peca(item) * 100.0)], 24, Estilo.MELHOR)))
		rolo.dentro.add_child(Cartao.quebra(Estilo.rotulo(Poderes.texto(id, Poderes.sorte_da_peca(item), false) + ".", 23)))
	var linhas := LinhasDaPeca.new(22)
	linhas.por(item)
	rolo.dentro.add_child(linhas)
	var no_alto := Ficha.mudancas(heroi, item).filter(func(m: Dictionary) -> bool: return Ficha.DE_ONDE.has(m["id"]))
	if not no_alto.is_empty():
		rolo.dentro.add_child(Cartao.quebra(Estilo.rotulo("Se vestir: " + ", ".join(no_alto.map(func(m: Dictionary) -> String: return Ficha.mudanca_escrita(m))) + ".", 22, Estilo.TEXTO_FRACO)))
	if id != "":
		c.add_child(_se_serve(heroi, id))


## Embaixo, com o botão da habilidade que o poder muda: serve já, ou o que falta.
func _se_serve(heroi: Heroi, id: String) -> Control:
	var serve := heroi.serve_o_poder(id)
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 10)
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var muda := String(Poderes.de(id).get("muda", ""))
	if Folhas.tem("luta", "ic_" + muda):
		var s := Control.new()
		s.custom_minimum_size = Vector2(44, 44)
		s.draw.connect(func() -> void:
			Folhas.no_meio(s, "luta", "redondo", s.size / 2.0, 48.0)
			Folhas.no_meio(s, "luta", "ic_" + muda + ("" if serve else "_cinza"), s.size / 2.0, 34.0))
		h.add_child(s)
	else:
		h.add_child(Cartao.sinal("certo" if serve else "vela", Estilo.MELHOR if serve else Estilo.APAGADO, 30.0))
	var l := Cartao.quebra(Estilo.nome(SERVE if serve else heroi.porque_dorme(id).trim_suffix(" na barra"), 21, Estilo.MELHOR if serve else Estilo.TEXTO_FRACO))
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(l)
	return h


## Um cartão de escolha curta: sinal ou peça, nome e uma linha.
func _curto(i: int, titulo: String, sub: String, cor: Color, item: Dictionary, encaixe := "", sinal := "") -> void:
	var b := _novo(i)
	Estilo.vestir(b)
	var c := VBoxContainer.new()
	c.name = "Miolo"
	c.alignment = BoxContainer.ALIGNMENT_CENTER
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.add_theme_constant_override("separation", 2)
	b.add_child(c)
	if encaixe != "":
		var cela := CelaDeItem.new("icone", 74.0)
		cela.encaixe = encaixe
		cela.mouse_filter = Control.MOUSE_FILTER_IGNORE
		cela.ready.connect(func() -> void: cela.set_process_input(false))  # senão comia o toque do cartão
		cela.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		cela.por(item)
		c.add_child(cela)
	else:
		var s := Cartao.sinal(sinal, cor, 48.0)
		s.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		c.add_child(s)
	c.add_child(Cartao.meio(Estilo.nome(titulo, 28, cor.lightened(0.15))))
	c.add_child(Cartao.meio(Estilo.rotulo(sub, 22, Estilo.TEXTO_FRACO)))


func _arrumar() -> void:
	var quantos := _fila.get_child_count()
	if size.x < 10.0 or quantos == 0:
		return
	var em_pe := size.y > size.x
	var baixa := not em_pe and size.y < 660.0
	var letra := minf(Estilo.letra, 1.1)
	for l: Label in [_titulo, _sub]:
		l.size.x = size.x - 40.0
		l.position.x = 20.0
	_titulo.position.y = 6.0 if baixa else 14.0
	_titulo.size.y = 48.0
	_sub.position.y = _titulo.position.y + 50.0
	var do_sub := Estilo.texto().get_multiline_string_size(_sub.text, HORIZONTAL_ALIGNMENT_CENTER, size.x - 40.0, Estilo.corpo(23)).y
	_sub.size.y = do_sub
	var topo := _sub.position.y + do_sub + (18.0 if baixa else 26.0)
	var fim := size.y - (116.0 if _ficar.visible else 24.0)
	_ficar.size = _ficar.custom_minimum_size
	_ficar.position = Vector2((size.x - _ficar.size.x) / 2.0, size.y - 108.0)
	_fila.size = size
	var colunas := (1 if em_pe else quantos) if _de_peca else (2 if em_pe else 3)
	var filas := ceili(float(quantos) / colunas)
	var larg := minf((size.x - 56.0 - VAO * (colunas - 1)) / colunas, 440.0 if not em_pe else 680.0)
	var alto := (fim - topo - VAO * (filas - 1)) / filas
	if not _de_peca:
		alto = minf(alto, 262.0)
		topo += (fim - topo - alto * filas - VAO * (filas - 1)) * 0.4
	for i in quantos:
		var b := _fila.get_child(i) as BotaoToque
		var linha := i / colunas
		var nesta := mini(colunas, quantos - linha * colunas)
		var r := Rect2((size.x - larg * nesta - VAO * (nesta - 1)) / 2.0 + (i % colunas) * (larg + VAO), topo + linha * (alto + VAO), larg, alto)
		var marcado := i == _marcado
		if _ficar.visible:
			if marcado:  # o marcado sai do lugar para a frente
				r = r.grow_individual(8.0, 10.0, 8.0, 8.0)
			for e: String in ["normal", "hover", "pressed", "hover_pressed"]:
				b.add_theme_stylebox_override(e, Estilo.moldura("grossa" if marcado else "fina"))
		b.modulate = Color(0.6, 0.6, 0.6) if not _confirma.is_empty() and _marcado >= 0 and not marcado else Color.WHITE
		b.position = r.position
		b.size = r.size
		var miolo := b.get_node("Miolo") as VBoxContainer
		var folga := (24.0 if not baixa else 16.0) if _de_peca else 12.0
		if _de_peca:
			(miolo.get_node("Foto") as Control).custom_minimum_size.y = 58.0 if baixa else 84.0 if em_pe else clampf(alto * 0.3, 72.0, 150.0)
		miolo.position = Vector2(folga, folga)
		miolo.size = r.size - Vector2(folga, folga) * 2.0
		if b.has_node("Fita"):
			var fita := b.get_node("Fita") as Label
			fita.size = Vector2.ZERO
			fita.position = Vector2(7, 7)
	Estilo.crescer(_fila, letra)


## Meio segundo de espera: o dedo que ainda batia não escolhe sem querer.
func _tocou(i: int) -> void:
	if Time.get_ticks_msec() - _aberto_em < 500 and not Robo.is_processing():
		return
	if not _de_peca and _confirma.is_empty():
		_escolher(i)
		return
	_marcado = i
	_ficar.disabled = false
	_ficar.text = "Ficar com esta" if _de_peca else _confirma[1]
	Estilo.caber(_ficar)
	Som.tocar("toque", -10.0)
	_arrumar()


func _escolher(i: int) -> void:
	Som.tocar("vestir", -4.0)
	hide()
	escolheu.emit(i)
