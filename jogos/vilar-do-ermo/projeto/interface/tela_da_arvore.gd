class_name TelaDaArvore
extends Control
## A página Habilidades: grupos à esquerda, as habilidades do grupo em cima, a escolhida no centro com o que a muda em volta,
## e a leitura à direita. Tocar só mostra; quem gasta o ponto é o osso (ou o mais, ao lado dos graus).
## O que há em cada página vem de `PaginasDaArvore`.

const M := 14.0

var heroi: Heroi
## Só no marco se apaga, se troca e se prova.
var pode_refazer := false
var _grupo := "principal"
var _pagina := ""
var _escolhido := ""
var _nos: Dictionary = {}
var _abas: Dictionary = {}
## Páginas sem habilidade no centro: "grupo/página" -> botão.
var _listas: Dictionary = {}
var _centro := Control.new()
var _mais := BotaoToque.new("")
var _painel := PanelContainer.new()
var _cabeca := Control.new()
## O que o texto passa do lugar rola: o osso fica sempre à vista.
var _rolo := Rolo.new(8)
var _escrever := FichaDoHeroi.botao("Usar 1 ponto", 36, Vector2(336, 98), true)
var _provar := FichaDoHeroi.botao("Provar", 26, Vector2(336, 74))
var _raspar := FichaDoHeroi.botao("Apagar tudo", 23, Vector2(150, 74))
var _certeza := false
var _espacos: Array[BotaoToque] = []
var _linha := Estilo.nome("", 27)
var _baixo := Control.new()
var _area := Rect2()


func _init() -> void:
	name = "Árvore"


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(Estilo.veludo())
	for g in PaginasDaArvore.grupos():
		var curto := String(Arvore.abas()[g]["nome"]).get_slice(" ", 0)
		var b := BotaoToque.new("")
		b.name = "Aba " + curto
		b.draw.connect(_desenhar_grupo.bind(b, g, curto))
		b.tocado.connect(_abrir_grupo.bind(g))
		_abas[g] = b
		add_child(b)
		for p in PaginasDaArvore.do_grupo(g):
			if p["centro"] == "":
				var l := FichaDoHeroi.botao(p["nome"], 25, Vector2(100, 60))
				l.name = "Página %s %s" % [curto, p["nome"]]
				l.tocado.connect(_abrir_pagina.bind(p["id"]))
				_listas["%s/%s" % [g, p["id"]]] = l
				add_child(l)
	_centro.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_centro.draw.connect(_desenhar_o_centro)
	add_child(_centro)
	for id: String in Arvore.itens():
		var n := NoDaArvore.novo(id)
		n.tocado.connect(tocar_no.bind(id))
		_nos[id] = n
		add_child(n)
	_mais.name = "Mais"
	Estilo.vestir(_mais)
	_mais.draw.connect(func() -> void: Folhas.no_meio(_mais, "luta", "s_mais", _mais.size / 2.0, 38.0, Estilo.TEXTO if not _mais.disabled else Estilo.APAGADO))
	_mais.tocado.connect(func() -> void:
		if not _mais.disabled:
			tocar_no(_pagina)
			_ao_escrever())
	add_child(_mais)
	add_child(_painel)
	_painel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_painel.add_theme_stylebox_override("panel", Estilo.moldura("grossa", 21.0))
	_painel.minimum_size_changed.connect(func() -> void: _arrumar.call_deferred())
	var coluna := VBoxContainer.new()
	coluna.add_theme_constant_override("separation", 6)
	_painel.add_child(coluna)
	_cabeca.custom_minimum_size.y = 76.0
	_cabeca.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_cabeca.draw.connect(_desenhar_a_cabeca)
	coluna.add_child(_cabeca)
	coluna.add_child(_rolo)
	_escrever.name = "Escrever"
	_escrever.tocado.connect(func() -> void:
		if not _escrever.disabled:
			_ao_escrever())
	_provar.name = "Provar"
	_provar.tocado.connect(func() -> void:
		if not _provar.disabled:
			_ao_provar())
	add_child(_baixo)
	_baixo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_baixo.add_child(_linha)
	for i in 4:
		var b := BotaoToque.new("")
		b.name = "Espaço %d" % (i + 1)
		b.size = Vector2(80, 80)
		for e: String in ["normal", "hover", "pressed", "hover_pressed"]:
			b.add_theme_stylebox_override(e, StyleBoxEmpty.new())
		b.tocado.connect(_ao_tocar_no_espaco.bind(i))
		b.draw.connect(_desenhar_espaco.bind(b, i))
		_espacos.append(b)
		_baixo.add_child(b)
	_raspar.name = "Apagar"
	_raspar.tocado.connect(_ao_raspar)
	_baixo.add_child(_raspar)
	for b: BotaoToque in [_escrever, _provar, _raspar] + _listas.values():
		b.clip_text = true
		b.resized.connect(Estilo.caber.bind(b))
	add_child(_provar)
	add_child(_escrever)
	resized.connect(_arrumar)
	hide()


func abrir(quem: Heroi, em_marco: bool, aba := "") -> void:
	heroi = quem
	pode_refazer = em_marco
	_certeza = false
	show()
	_ir_ao_grupo(aba.to_lower() if Arvore.abas().has(aba.to_lower()) else _grupo)
	atualizar()


func _ir_ao_grupo(g: String) -> void:
	_grupo = g
	var p := PaginasDaArvore.do_grupo(g)[0]
	_pagina = p["id"]
	_escolhido = p["centro"]


func _abrir_grupo(g: String) -> void:
	_ir_ao_grupo(g)
	_mudou()


func _abrir_pagina(p: String) -> void:
	_pagina = p
	_escolhido = ""
	_mudou()


func _mudou() -> void:
	_certeza = false
	_rolo.ao_alto()
	Som.tocar("toque", -10.0)
	atualizar()


## Só mostra o que é, e vai à página dele.
func tocar_no(id: String) -> void:
	_grupo = Arvore.item(id)["galho"]
	if Arvore.item(id)["tipo"] in ["habilidade", "ultimate", "molde"]:
		_pagina = id
	elif not _da_pagina().has(id):
		_pagina = PaginasDaArvore.de_no(id)
	_escolhido = id
	_mudou()


func _da_pagina() -> Array:
	var p := _pagina_aberta()
	return p["ajustes"] + p["transforma"]


func _pagina_aberta() -> Dictionary:
	var todas := PaginasDaArvore.do_grupo(_grupo)
	for p in todas:
		if p["id"] == _pagina:
			return p
	return todas[0]


func _ao_escrever() -> void:
	var valeu := _escolhido != "" and heroi.escrever(_escolhido, pode_refazer)
	Som.tocar("pronta" if valeu else "recusa", -4.0)
	atualizar()


## O segundo botão: devolve um ponto do que é dele, ou empresta o que ainda não aprendeu.
func _ao_provar() -> void:
	if heroi.tem(_escolhido):
		heroi.tirar_grau(_escolhido, pode_refazer)
		Som.tocar("ossos", -6.0)
		atualizar()
		return
	heroi.provar("" if heroi.provando == _escolhido else _escolhido)
	Som.tocar("vestir", -4.0)
	atualizar()


## Dois toques: é de graça, mas ninguém quer apagar sem querer.
func _ao_raspar() -> void:
	if not pode_refazer or heroi.gastos() == 0:
		Som.tocar("recusa", -6.0)
		return
	_certeza = not _certeza
	if _certeza:
		Som.tocar("toque", -8.0)
	else:
		heroi.raspar()
		Som.tocar("ossos", -4.0)
	atualizar()


func _ao_tocar_no_espaco(i: int) -> void:
	if _levavel() and heroi.levar(_escolhido, i):
		Som.tocar("vestir", -4.0)
		atualizar()
	elif i < heroi.espacos.size() and heroi.espacos[i] != "" and Arvore.existe(heroi.espacos[i]):
		tocar_no(heroi.espacos[i])


## O nó tocado é uma habilidade que ele já pode levar?
func _levavel() -> bool:
	return _escolhido != "" and Arvore.item(_escolhido)["tipo"] == "habilidade" and heroi.aberta(_escolhido) and _escolhido not in heroi.espacos


func atualizar() -> void:
	if heroi == null:
		return
	var p := _pagina_aberta()
	for g: String in _abas:
		Estilo.vestir(_abas[g], g == _grupo)
		(_abas[g] as Control).queue_redraw()
	for chave: String in _listas:
		var l: BotaoToque = _listas[chave]
		l.visible = chave.get_slice("/", 0) == _grupo
		Estilo.vestir(l, chave.get_slice("/", 1) == _pagina)
	for id: String in _nos:
		var n: NoDaArvore = _nos[id]
		n.visible = Arvore.item(id)["galho"] == _grupo if n.forma == "pagina" else id in p["ajustes"] or id in p["transforma"]
		if n.visible:
			n.por(heroi, pode_refazer, id == _escolhido, id == _pagina)
	_mais.visible = p["centro"] != "" and int(Arvore.item(p["centro"])["graus"]) > 1 and not heroi.cheio(p["centro"])
	_mais.disabled = not _mais.visible or heroi.falta_para(p["centro"], pode_refazer) != ""
	_mais.queue_redraw()
	_linha.text = TextosDaArvore.pontos(heroi.pontos) if heroi.pontos > 0 else "Sem ponto"
	_linha.add_theme_color_override("font_color", Estilo.VERDE if heroi.pontos > 0 else Estilo.TEXTO_FRACO)
	_raspar.text = "Certeza?" if _certeza else "Apagar tudo"
	_raspar.visible = pode_refazer and heroi.gastos() > 0
	for i in _espacos.size():
		_espacos[i].visible = i < Arvore.espacos(heroi.nivel)
		_espacos[i].queue_redraw()
	_dizer()
	_arrumar()


# --- a leitura ---

func _dizer() -> void:
	Cartao.esvaziar(_rolo.dentro)
	_provar.hide()
	_escrever.hide()
	_cabeca.visible = _escolhido != ""
	_cabeca.queue_redraw()
	if _escolhido != "":
		_dizer_o_no()
	else:
		_rolo.dentro.add_child(Cartao.meio(Estilo.nome("Escolha uma", 30)))
		_falar("Cada especialização muda uma regra e cobra por isso. Não gasta ponto.", 24)
		_falar("A primeira abre no nível 5; no 10, outra de outra família.", 23, Estilo.TEXTO_FRACO)
	Estilo.crescer(_rolo)


func _dizer_o_no() -> void:
	var i := Arvore.item(_escolhido)
	for par in TextosDaArvore.do_no(heroi, _escolhido):
		_falar(par[0], 24 if par[1] else 22, Estilo.TEXTO if par[1] else Estilo.TEXTO_FRACO)
	var falta := heroi.falta_para(_escolhido, pode_refazer)
	var cheio := heroi.cheio(_escolhido)
	var troca := TextosDaArvore.troca(heroi, _escolhido)
	if falta != "" and not cheio:
		_rolo.dentro.add_child(Cartao.linha("cadeado", falta + ".", Cartao.BRASA, 22))
	elif troca != "":
		_rolo.dentro.add_child(Cartao.linha("troca", troca, NoDaArvore.PODE, 22))
	if _levavel():
		_rolo.dentro.add_child(Cartao.linha("marcador", "Toque num lugar da barra para levá-la.", Estilo.VERDE, 22))
	_escrever.show()
	_escrever.disabled = cheio or falta != ""
	_escrever.text = "Já é sua" if cheio else ("Usar 1 ponto" if heroi.custo(_escolhido) > 0 else "Escolher")
	Estilo.caber(_escrever)
	var tira := heroi.tem(_escolhido)
	_provar.visible = tira or i["tipo"] == "habilidade" and heroi.grau(_escolhido) == 0 and heroi.nivel >= Arvore.nivel(_escolhido)
	_provar.disabled = not pode_refazer
	if tira:
		_provar.text = ("Tirar 1 ponto" if heroi.custo(_escolhido) > 0 else "Tirar") if pode_refazer else "Tirar: fora da luta"
	else:
		_provar.text = "Parar de provar" if heroi.provando == _escolhido else ("Provar de graça" if pode_refazer else "Provar: fora da luta")
	Estilo.caber(_provar)


func _falar(texto: String, letra: int, cor := Estilo.TEXTO) -> void:
	_rolo.dentro.add_child(Cartao.quebra(Estilo.rotulo(texto, letra, cor)))


func _desenhar_a_cabeca() -> void:
	if _escolhido == "" or heroi == null:
		return
	var i := Arvore.item(_escolhido)
	var meio := Vector2(38, 38)
	if i["tipo"] in ["habilidade", "ultimate", "molde"]:
		Caras.por(_cabeca, "%s-%d" % [_escolhido, 1 if heroi.grau(_escolhido) > 0 else 0], Rect2(2, 2, 72, 72))
	else:
		Caras.anel(_cabeca, "suprema" if i["tipo"] != "ajuste" else "redondo", meio, 74.0 if i["tipo"] == "ajuste" else 58.0)
		Folhas.no_meio(_cabeca, "luta", "s_" + PaginasDaArvore.sinal(_escolhido), meio, 34.0, Estilo.VERDE if heroi.tem(_escolhido) else Estilo.TEXTO)
	var larg := _cabeca.size.x - 88.0
	var nome: String = i["nome"]
	var tam := Estilo.que_caiba(nome, 30, larg, Estilo.titulo())
	_cabeca.draw_string(Estilo.titulo(), Vector2(86, 36), nome, HORIZONTAL_ALIGNMENT_LEFT, larg, tam, Estilo.TEXTO)
	var g := int(i["graus"])
	_cabeca.draw_string(Estilo.texto(), Vector2(86, 63), "Grau %d de %d" % [heroi.grau(_escolhido), g] if g > 1 else TextosDaArvore.TIPOS[i["tipo"]], HORIZONTAL_ALIGNMENT_LEFT, larg, 22, Estilo.TEXTO_FRACO)


# --- desenho do meio ---

func _desenhar_grupo(b: BotaoToque, g: String, nome: String) -> void:
	var aberto := g == _grupo
	var cor := Estilo.ABA_ABERTA if aberto else Estilo.TEXTO
	var pode := heroi != null and heroi.pontos > 0 and _nos.keys().any(func(id: String) -> bool: return Arvore.item(id)["galho"] == g and heroi.falta_para(id, pode_refazer) == "")
	if size.y > size.x:
		var letra := Estilo.que_caiba(nome, 22, b.size.x - 12.0, Estilo.titulo())
		Folhas.no_meio(b, "luta", "s_" + PaginasDaArvore.do_grupo_sinal(g), Vector2(b.size.x / 2.0, 29), 30.0, cor)
		b.draw_string(Estilo.titulo(), Vector2(0, b.size.y - 13.0), nome, HORIZONTAL_ALIGNMENT_CENTER, b.size.x, letra, cor)
	else:
		Folhas.no_meio(b, "luta", "s_" + PaginasDaArvore.do_grupo_sinal(g), Vector2(30, b.size.y / 2.0), 30.0, cor)
		b.draw_string(Estilo.titulo(), Vector2(54, b.size.y / 2.0 + 9.0), nome, HORIZONTAL_ALIGNMENT_LEFT, -1, Estilo.que_caiba(nome, 24, b.size.x - 74.0, Estilo.titulo()), cor)
	if pode:
		var p := Vector2(b.size.x - 15.0, 15.0)
		Folhas.no_meio(b, "luta", "conta", p, 26.0, NoDaArvore.PODE)
		Folhas.no_meio(b, "luta", "s_mais", p, 15.0, NoDaArvore.PODE)


## A habilidade no aro grande, a espinha até às transformações e uma costela para cada ajuste: verde na que está escrita.
func _desenhar_o_centro() -> void:
	var p := _pagina_aberta()
	if heroi == null or not _centro.visible:
		return
	var canto := _centro.position
	var meio := _centro.size.x / 2.0
	var ajustes: Array = p["ajustes"]
	if p["centro"] == "" and (ajustes.is_empty() or ajustes.size() > 1 and (_nos[ajustes[1]] as Control).position.x < _centro.position.x + meio):
		return
	var de := 118.0 * _aperto() if p["centro"] != "" else 0.0
	var ate := _centro.size.y
	var e := Folhas.regiao("telas", "espinha").size
	var larg := 30.0
	var passo := e.y * larg / e.x
	var y := de - 6.0
	while y < ate:
		var parte := minf(1.0, (ate - y) / passo)
		Folhas.por(_centro, "telas", "espinha", Rect2(meio - larg / 2.0, y, larg, passo * parte), Color.WHITE, Rect2(0, 0, 1, parte))
		y += passo
	for i in ajustes.size():
		var n: NoDaArvore = _nos[ajustes[i]]
		var a_esquerda := n.position.x + n.size.x / 2.0 < canto.x + meio
		var beira := (n.position.x + n.size.x if a_esquerda else n.position.x) - canto.x
		var alto := n.position.y - canto.y + n.size.y * 0.25
		var r := Rect2(minf(beira, meio), alto, absf(meio - beira), 26.0)
		if a_esquerda:
			Folhas.por(_centro, "telas", "costela" if n.grau > 0 else "costela_apagada", r)
		else:
			_centro.draw_set_transform(Vector2(r.position.x * 2.0 + r.size.x, 0), 0.0, Vector2(-1, 1))
			Folhas.por(_centro, "telas", "costela" if n.grau > 0 else "costela_apagada", r)
			_centro.draw_set_transform(Vector2.ZERO)
	if p["centro"] == "":
		return
	var id: String = p["centro"]
	var i := Arvore.item(id)
	var alto_do_aro := 112.0 * _aperto()
	Caras.por(_centro, "%s-%d" % [id, 1 if heroi.grau(id) > 0 else 0], Rect2(meio - alto_do_aro / 2.0, 0, alto_do_aro, alto_do_aro))
	var nome: String = i["nome"]
	var cabe := meio - alto_do_aro / 2.0 - 16.0
	var tam := Estilo.que_caiba(nome, 32, cabe, Estilo.titulo())
	_centro.draw_string(Estilo.titulo(), Vector2(0, alto_do_aro * 0.5 + 2.0), nome, HORIZONTAL_ALIGNMENT_LEFT, cabe, tam, Estilo.TEXTO)
	var h: Dictionary = heroi.habilidades().get(id, {"mana": 0})
	Folhas.no_meio(_centro, "luta", "s_mana", Vector2(10, alto_do_aro * 0.5 + 25.0), 20.0, Color("7db4ff"))
	_centro.draw_string(Estilo.texto(), Vector2(26, alto_do_aro * 0.5 + 32.0), "%d de mana" % int(h["mana"]) if int(h["mana"]) > 0 else ("Não gasta mana" if i["tipo"] != "molde" else "Vale sempre"), HORIZONTAL_ALIGNMENT_LEFT, cabe - 26.0, 22, Estilo.TEXTO_FRACO)
	var g := int(i["graus"])
	var x := meio + alto_do_aro / 2.0 + 16.0
	_centro.draw_string(Estilo.titulo(), Vector2(x, alto_do_aro * 0.5 - 4.0), "Grau %d" % heroi.grau(id) if g > 1 else ("Suprema" if i["tipo"] == "ultimate" else ""), HORIZONTAL_ALIGNMENT_LEFT, -1, 24, Estilo.TEXTO)
	if g > 1:
		for k in g:
			Folhas.no_meio(_centro, "luta", "s_losango", Vector2(x + 12.0 + k * 33.0, alto_do_aro * 0.5 + 24.0), 28.0, Estilo.VERDE if k < heroi.grau(id) else Color("565c60"))


func _desenhar_espaco(b: BotaoToque, i: int) -> void:
	if heroi == null:
		return
	var h := heroi.espacos[i] if i < heroi.espacos.size() else ""
	if _levavel():
		Folhas.no_meio(b, "luta", "halo", b.size / 2.0, 120.0, Color(NoDaArvore.PODE, 0.7))
	if h != "":
		Caras.por(b, "%s-%s" % [h, "1" if heroi.aberta(h) else "0"], Rect2(Vector2(4, 4), b.size - Vector2(8, 8)))
	else:
		Folhas.no_meio(b, "luta", "redondo", b.size / 2.0, 76.0, Color(0.7, 0.7, 0.7))


# --- lugares na tela ---

## Quanto as alturas encolhem numa tela baixa. Nada desce de 58 px de toque.
func _aperto() -> float:
	return clampf(_area.size.y / 520.0, 0.72, 1.0)


func _arrumar() -> void:
	if size.x < 10.0 or _nos.is_empty():
		return
	var em_pe := size.y > size.x
	var topo := Livro.alto(size) + 8.0
	var botoes: Array = _abas.values()
	var fim: float
	if em_pe:
		var larg := (size.x - M * 2.0 - 6.0 * (botoes.size() - 1)) / botoes.size()
		for i in botoes.size():
			_por(botoes[i], Rect2(M + i * (larg + 6.0), topo, larg, 86))
		_area = Rect2(M, topo + 96.0, size.x - M * 2.0, 560)
		_por(_baixo, Rect2(M, _area.end.y + 10.0, _area.size.x, 84))
		_por(_painel, Rect2(M, _area.end.y + 104.0, _area.size.x, size.y - _area.end.y - 104.0 - 124.0))
		_por(_provar, Rect2(M, size.y - 106.0, _area.size.x * 0.42, 80))
		_por(_escrever, Rect2(size.x - M - _area.size.x * 0.55, size.y - 114.0, _area.size.x * 0.55, 100))
		fim = _area.end.y
	else:
		var passo := (size.y - topo - 8.0) / botoes.size()
		for i in botoes.size():
			_por(botoes[i], Rect2(M, topo + i * passo, 176, minf(passo - 6.0, 92.0)))
		var painel := 336.0
		_por(_escrever, Rect2(size.x - painel - 8.0, size.y - 110.0, painel, 100))
		_por(_provar, Rect2(size.x - painel, size.y - 194.0, painel - 16.0, 76))
		var ate := _provar.position.y if _provar.visible else _escrever.position.y
		_por(_painel, Rect2(size.x - painel, topo + 4.0, painel - 14.0, ate - topo - 18.0))
		_area = Rect2(206, topo, size.x - painel - 206.0 - 24.0, size.y - topo - 98.0)
		_por(_baixo, Rect2(_area.position.x, size.y - 90.0, _area.size.x, 84))
		fim = _area.end.y
	_por_a_pagina(fim)
	var quantos := 3 if heroi == null else Arvore.espacos(heroi.nivel)
	for i in 4:
		_espacos[i].position = Vector2(i * 84.0, 2.0)
	_raspar.size = Vector2(160, 74)
	_raspar.position = Vector2(_baixo.size.x - 160.0, 5)
	_linha.position = Vector2(quantos * 84.0 + 14.0, 22)


func _por(c: Control, r: Rect2) -> void:
	c.position = r.position
	c.size = r.size


func _por_a_pagina(fim: float) -> void:
	var p := _pagina_aberta()
	var k := _aperto()
	var em_cima: Array[Control] = []
	for q in PaginasDaArvore.do_grupo(_grupo):
		em_cima.append(_nos[q["centro"]] if q["centro"] != "" else _listas["%s/%s" % [_grupo, q["id"]]])
	var n := em_cima.size()
	var larg := minf((_area.size.x - 10.0 * (n - 1)) / n, 260.0)
	for i in n:
		_por(em_cima[i], Rect2(_area.position.x + i * (larg + 10.0), _area.position.y, larg, 84.0 * k))
	var y := _area.position.y + 84.0 * k + 8.0
	_centro.position = Vector2(_area.position.x, y)
	if p["centro"] != "":
		_por(_mais, Rect2(_area.end.x - 92.0, y + 14.0 * k, 88, 84.0 * k + 4.0))
		y += 124.0 * k
	var ajustes: Array = p["ajustes"]
	var transforma: Array = p["transforma"]
	var resta := fim - y
	var colunas := 2 if resta / maxf(ceilf(ajustes.size() / 2.0), 1.0) >= 80.0 else 3
	var filas := ceili(ajustes.size() / float(colunas))
	var do_ajuste := 0.0
	if filas > 0:
		do_ajuste = minf(92.0, resta / filas) if transforma.is_empty() else minf(92.0, (resta - 126.0) / filas)
		var w := _area.size.x * (0.42 if colunas == 2 else 0.325)
		for i in ajustes.size():
			_por(_nos[ajustes[i]], Rect2(_area.position.x + (_area.size.x - w) * (i % colunas) / (colunas - 1), y + floorf(i / float(colunas)) * do_ajuste, w, do_ajuste - 4.0 * k))
		y += filas * do_ajuste + 2.0
	_centro.size = Vector2(_area.size.x, y - _centro.position.y)
	if not transforma.is_empty():
		var w := (_area.size.x - 14.0 * (transforma.size() - 1)) / transforma.size()
		for i in transforma.size():
			_por(_nos[transforma[i]], Rect2(_area.position.x + i * (w + 14.0), y, w, minf(fim - y - 6.0, 176.0)))
	_centro.queue_redraw()
