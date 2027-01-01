class_name TelaDaArvore
extends Control
## A página Habilidades, em duas vistas. "arvore": a porta ferrada da vila, uma habilidade em cada ponta da ferragem, três caminhos para o ponto e as builds guardadas.
## "ramo": a ferragem de uma habilidade, com os graus, os dois ajustes e a transformação, e a leitura à direita. Tocar só mostra; quem gasta
## o ponto é o lacre. Os nós são lugares de toque; o desenho sai todo de `_desenhar`, por camadas, para serem poucos lotes.

const LADO := 356.0
const DE_PE := 512.0
const APAGADO := Color(0.55, 0.56, 0.58)
const SUGERE := 3

var heroi: Heroi
## Fora da luta: apaga-se, troca-se e prova-se.
var pode_refazer := false
## Habilidade do ramo aberto, `Arvore.ESPECIAL`, ou "" = a árvore toda.
var _ramo := ""
var _escolhido := ""
var _nos: Dictionary = {}
var _galhos := GalhosDaArvore.new()
var _veu := Control.new()
var _desenho := Control.new()
var _voltar := FichaDoHeroi.botao("Árvore toda", 24, Vector2(190, 62))
var _raiz := BotaoToque.new("")
var _linha := Control.new()
var _sub := Estilo.rotulo("", 22, Estilo.TEXTO_FRACO)
var _titulo := Estilo.nome("", 34)
var _da_barra := Estilo.nome("Na sua barra", 27)
## O que o texto passa do lugar rola: o lacre fica sempre à vista.
var _rolo := Rolo.new(8)
var _sugestoes: Array[BotaoToque] = []
var _tres: Array[Dictionary] = []
var _escrever := FichaDoHeroi.botao("Usar 1 ponto", 40, Vector2(336, 104), true)
var _provar := FichaDoHeroi.botao("Provar", 25, Vector2(336, 66))
var _builds := MinhasBuilds.new()
var _janela := JanelaDaBuild.new()
var _raspar := FichaDoHeroi.botao("Apagar tudo", 23, Vector2(150, 54))
var _certeza := false
var _espacos: Array[BotaoToque] = []
var _area := Rect2()
## Quanto a pintura estica em cada direção, e quanto os aros crescem.
var _k := Vector2.ONE
var _m := 1.0
var _canto := Vector2.ZERO


func _init() -> void:
	name = "Árvore"


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var breu := ColorRect.new()
	breu.color = Color("05070a")
	for c: Control in [breu, _galhos, _veu, _desenho]:
		c.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(c)
		c.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_veu.draw.connect(_desenhar_o_veu)
	_desenho.draw.connect(_desenhar)
	for id: String in Arvore.itens():
		var n := NoDaArvore.novo(id)
		n.tocado.connect(tocar_no.bind(id))
		_nos[id] = n
		add_child(n)
	_raiz.name = "Especializações"
	_raiz.tocado.connect(_abrir_ramo.bind(Arvore.ESPECIAL))
	_voltar.name = "Árvore toda"
	_voltar.alignment = HORIZONTAL_ALIGNMENT_LEFT
	_voltar.add_theme_font_override("font", Estilo.texto())
	_voltar.tocado.connect(_abrir_ramo.bind(""))
	_voltar.draw.connect(func() -> void:
		var p := PackedVector2Array([Vector2(26, _voltar.size.y / 2.0 - 11.0), Vector2(15, _voltar.size.y / 2.0), Vector2(26, _voltar.size.y / 2.0 + 11.0)])
		_voltar.draw_polyline(p, Color(0, 0, 0, 0.7), 8.0)
		_voltar.draw_polyline(p, Estilo.TEXTO, 4.0))
	for b: BotaoToque in [_raiz, _voltar]:
		for e: String in ["normal", "hover", "pressed", "hover_pressed"]:
			var vazia := StyleBoxEmpty.new()
			vazia.content_margin_left = 40.0
			b.add_theme_stylebox_override(e, vazia)
		add_child(b)
	_linha.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_linha.draw.connect(_desenhar_os_pontos)
	add_child(_linha)
	_titulo.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_titulo.add_theme_constant_override("line_spacing", -6)
	_titulo.minimum_size_changed.connect(func() -> void: _arrumar.call_deferred())  # a altura só se mede depois de saber a largura
	_rolo.toca_e_vira = true
	for c: Control in [_sub, _titulo, _da_barra, _rolo]:
		add_child(c)
	for i in SUGERE:
		var b := BotaoToque.new("")
		b.name = "Sugestão %d" % (i + 1)
		for e: String in ["normal", "hover", "pressed", "hover_pressed"]:
			b.add_theme_stylebox_override(e, StyleBoxEmpty.new())
		b.tocado.connect(_tocar_na_sugestao.bind(i))
		b.draw.connect(_desenhar_sugestao.bind(b, i))
		_sugestoes.append(b)
		add_child(b)
	_escrever.name = "Escrever"
	_escrever.tocado.connect(func() -> void:
		if not _escrever.disabled:
			_ao_escrever())
	_provar.name = "Provar"
	_provar.tocado.connect(func() -> void:
		if not _provar.disabled:
			_ao_provar())
	_provar.add_theme_font_override("font", Estilo.texto())
	for i in 4:
		var b := BotaoToque.new("")
		b.name = "Espaço %d" % (i + 1)
		for e: String in ["normal", "hover", "pressed", "hover_pressed"]:
			b.add_theme_stylebox_override(e, StyleBoxEmpty.new())
		b.tocado.connect(_ao_tocar_no_espaco.bind(i))
		b.draw.connect(_desenhar_espaco.bind(b, i))
		_espacos.append(b)
		add_child(b)
	_raspar.name = "Apagar"
	_raspar.tocado.connect(_ao_raspar)
	_raspar.add_theme_font_override("font", Estilo.texto())
	for b: BotaoToque in [_escrever, _provar, _raspar]:
		b.clip_text = true
		b.resized.connect(Estilo.caber.bind(b))
		add_child(b)
	_builds.quer_guardar.connect(func() -> void: _janela.guardar_nova(heroi))
	_builds.quer_abrir.connect(func(i: int) -> void: _janela.abrir(heroi, i, pode_refazer))
	_builds.quer_trocar.connect(func(i: int) -> void: _janela.trocar(heroi, i, pode_refazer))
	add_child(_builds)
	_janela.mudou.connect(func() -> void:
		_escolhido = ""
		atualizar(true))
	add_child(_janela)
	resized.connect(_arrumar)
	visibility_changed.connect(func() -> void:
		if not visible:
			_janela.hide()
			_galhos.largar())
	hide()


## `aba` = "" ou o nome de um grupo do livro: abre já no ramo da primeira habilidade dele.
func abrir(quem: Heroi, em_marco: bool, aba := "") -> void:
	heroi = quem
	pode_refazer = em_marco
	_certeza = false
	_ramo = ""
	_escolhido = ""
	var g := aba.to_lower()
	if g == Arvore.ESPECIAL:
		_ramo = g
	elif Arvore.abas().has(g):
		_ramo = LugaresDaArvore.habilidades().filter(func(id: String) -> bool: return Arvore.item(id)["galho"] == g)[0]
		_escolhido = _ramo
	show()
	_rolo.ao_alto()
	atualizar()


func _abrir_ramo(qual: String) -> void:
	_ramo = qual
	_escolhido = qual if qual != Arvore.ESPECIAL else ""
	_mudou()


func _mudou() -> void:
	_certeza = false
	_rolo.ao_alto()
	Som.tocar("toque", -10.0)
	atualizar()


## Só mostra o que é, e vai ao ramo dele.
func tocar_no(id: String) -> void:
	_ramo = LugaresDaArvore.ramo_de(id)
	_escolhido = id
	_mudou()


## A primeira vez marca-a na árvore; a segunda abre o ramo, para ler tudo.
func _tocar_na_sugestao(i: int) -> void:
	if i >= _tres.size():
		return
	if _escolhido == _tres[i]["id"]:
		tocar_no(_escolhido)
	else:
		_escolhido = _tres[i]["id"]
		_mudou()


func _ao_escrever() -> void:
	var valeu := _escolhido != "" and heroi.escrever(_escolhido, pode_refazer)
	Som.tocar("pronta" if valeu else "recusa", -4.0)
	if valeu and _ramo == "":
		_escolhido = ""
	atualizar(valeu)


## O segundo botão: devolve um ponto do que é dele, ou empresta o que ainda não aprendeu.
func _ao_provar() -> void:
	if heroi.tem(_escolhido):
		heroi.tirar_grau(_escolhido, pode_refazer)
		Som.tocar("trincos", -9.0)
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
		_escolhido = ""
		Som.tocar("trincos", -6.0)
	atualizar()


func _ao_tocar_no_espaco(i: int) -> void:
	if _levavel() and heroi.levar(_escolhido, i):
		Som.tocar("vestir", -4.0)
		atualizar()
	elif i < heroi.espacos.size() and heroi.espacos[i] != "" and Arvore.existe(heroi.espacos[i]):
		tocar_no(heroi.espacos[i])


## O nó tocado é uma habilidade que ele já pode levar?
func _levavel() -> bool:
	return _ramo != "" and _vai_a_barra() and heroi.aberta(_escolhido) and _escolhido not in heroi.espacos


func _vai_a_barra() -> bool:
	return _escolhido != "" and Arvore.item(_escolhido)["tipo"] == "habilidade"


func atualizar(cresce := false) -> void:
	if heroi == null:
		return
	if _ramo == "":
		_tres = Sugestoes.tres(heroi, pode_refazer)
		if not _tres.any(func(s: Dictionary) -> bool: return s["id"] == _escolhido):
			_escolhido = _tres[0]["id"] if not _tres.is_empty() else ""
	var do_ramo: Array[String] = []
	if _ramo != "":
		do_ramo.assign(LugaresDaArvore.do_ramo(_ramo))
	for id: String in _nos:
		var n: NoDaArvore = _nos[id]
		n.visible = n.forma == "habilidade" if _ramo == "" else id == _ramo or id in do_ramo
		if n.visible:
			n.por(heroi, pode_refazer, id == _escolhido)
	_galhos.mostrar("arvore" if _ramo == "" else "ramo")
	_galhos.acender(_acesos(), cresce)
	_voltar.visible = _ramo != ""
	_raiz.visible = _ramo == ""
	_dizer()
	_arrumar()


# --- o que está aceso ---

func _acesos() -> Dictionary:
	var saida := {}
	if _ramo == "":
		for id: String in LugaresDaArvore.ARVORE:
			if Arvore.existe(id) and heroi.grau(id) > 0:
				saida[id] = Estilo.luz()
		var alvo := LugaresDaArvore.ramo_de(_escolhido) if _escolhido != "" else ""
		if LugaresDaArvore.ARVORE.has(alvo) and not saida.has(alvo) and heroi.falta_para(alvo, pode_refazer) == "":
			saida[alvo] = GalhosDaArvore.PODE
		return saida
	var do_ramo := LugaresDaArvore.do_ramo(_ramo)
	if _ramo == Arvore.ESPECIAL and do_ramo.any(heroi.tem) or _ramo != Arvore.ESPECIAL and heroi.grau(_ramo) > 0:
		saida["meio"] = Estilo.luz()
	for id in do_ramo:
		var g := LugaresDaArvore.galho(id)
		var cor := Estilo.luz() if heroi.tem(id) else GalhosDaArvore.PODE
		if heroi.tem(id) or id == _escolhido and (_nos[id] as NoDaArvore).pode:
			saida[g] = cor
			var base := g.get_slice("_", 0)
			if base != "t" and saida.get(base) != Estilo.luz():
				saida[base] = cor
	return saida


# --- a leitura ---

func _dizer() -> void:
	Cartao.esvaziar(_rolo.dentro)
	var na_arvore := _ramo == ""
	_rolo.visible = not na_arvore
	_sub.visible = not na_arvore
	_raspar.visible = na_arvore and pode_refazer and heroi.gastos() > 0
	_raspar.text = "Certeza?" if _certeza else "Apagar tudo"
	Estilo.caber(_raspar)
	for i in SUGERE:
		_sugestoes[i].visible = na_arvore and i < _tres.size()
		_sugestoes[i].queue_redraw()
	_provar.hide()
	_escrever.hide()
	if na_arvore:
		_titulo.text = "Para o seu ponto" if heroi.pontos > 0 else ("A seguir" if not _tres.is_empty() else "Está tudo escrito")
	elif _escolhido == "":
		_sub.text = "Mudam uma regra, e cobram por isso"
		_titulo.text = "Especializações"
		_falar("Não gastam ponto, e trocar é grátis.", 24)
		_falar("A primeira abre no nível 5. No nível 10 cabe outra, de outra família.", 23, Estilo.TEXTO_FRACO)
	else:
		_sub.text = TextosDaArvore.que_e(heroi, _escolhido)
		_titulo.text = Arvore.item(_escolhido)["nome"]
		for par: Array in TextosDaArvore.do_no(heroi, _escolhido):
			_falar(par[0], 24 if par[1] else 22, Estilo.TEXTO if par[1] else Estilo.TEXTO_FRACO)
	_titulo.add_theme_color_override("font_color", Estilo.TEXTO if na_arvore else NoDaArvore.PODE)
	if _escolhido != "":
		_por_os_botoes()
	_builds.visible = na_arvore
	_builds.mostrar(heroi, pode_refazer)
	_da_barra.visible = not na_arvore and _vai_a_barra() and heroi.aberta(_escolhido)
	_da_barra.text = "Toque onde levar" if _levavel() else "Na sua barra"
	for i in _espacos.size():
		_espacos[i].visible = _da_barra.visible and i < Arvore.espacos(heroi.nivel)
		_espacos[i].queue_redraw()
	Estilo.crescer(_rolo)


func _por_os_botoes() -> void:
	var falta := heroi.falta_para(_escolhido, pode_refazer)
	var cheio := heroi.cheio(_escolhido)
	if _ramo != "":
		var troca := TextosDaArvore.troca(heroi, _escolhido)
		if falta != "" and not cheio:
			_rolo.dentro.add_child(Cartao.linha("cadeado", falta + ".", Cartao.BRASA, 22))
		elif troca != "":
			_rolo.dentro.add_child(Cartao.linha("troca", troca, NoDaArvore.PODE, 22))
		var par := Sugestoes.par(heroi, _escolhido)
		if not par.is_empty():
			_rolo.dentro.add_child(Cartao.linha("elo", "Combina com %s, %s." % [LugaresDaArvore.nome(par["com"]), par["porque"]], Estilo.luz_clara(), 22))
	_escrever.show()
	_escrever.disabled = cheio or falta != ""
	_escrever.text = "Já é sua" if cheio else (("Usar 1 ponto" if heroi.custo(_escolhido) > 0 else "Escolher") if falta == "" or heroi.pontos > 0 or _ramo != "" else "Sem ponto")
	Estilo.caber(_escrever)
	if _ramo == "":
		return
	var tira := heroi.tem(_escolhido)
	_provar.visible = tira or Arvore.item(_escolhido)["tipo"] == "habilidade" and heroi.grau(_escolhido) == 0 and heroi.nivel >= Arvore.nivel(_escolhido)
	_provar.disabled = not pode_refazer
	if tira:
		_provar.text = ("Tirar 1 ponto" if heroi.custo(_escolhido) > 0 else "Tirar") if pode_refazer else "Tirar: fora da luta"
	else:
		_provar.text = "Parar de provar" if heroi.provando == _escolhido else ("Provar de graça" if pode_refazer else "Provar: fora da luta")
	Estilo.caber(_provar)


func _falar(texto: String, letra: int, cor := Estilo.TEXTO) -> void:
	_rolo.dentro.add_child(Cartao.quebra(Estilo.rotulo(texto, letra, cor)))


# --- o desenho ---

## O escuro onde se lê, e por baixo das abas.
func _desenhar_o_veu() -> void:
	var noite := Color("05070a")
	if size.y > size.x:
		_degrade(Rect2(0, 0, size.x, 190), Color(noite, 0.96), Color(noite, 0.0), false)
		_degrade(Rect2(0, _area.end.y - 90.0, size.x, 90), Color(noite, 0.0), noite, false)
		_veu.draw_rect(Rect2(0, _area.end.y, size.x, size.y - _area.end.y), noite)
	else:
		var x := size.x - LADO - 42.0
		_degrade(Rect2(x - 80.0, 0, 120, size.y), Color(noite, 0.0), Color(noite, 0.86), true)
		_degrade(Rect2(x + 40.0, 0, size.x - x - 40.0, size.y), Color(noite, 0.86), Color(noite, 0.95), true)
		_degrade(Rect2(0, 0, size.x, 84), Color(noite, 0.8), Color(noite, 0.0), false)
		_degrade(Rect2(0, size.y - 70.0, x, 70), Color(noite, 0.0), Color(noite, 0.8), false)


func _degrade(r: Rect2, de: Color, ate: Color, deitado: bool) -> void:
	_veu.draw_polygon(PackedVector2Array([r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)]), PackedColorArray([de, ate, ate, de] if deitado else [de, de, ate, ate]))


## Um ponto da pintura, na tela.
func _na_tela(p: Vector2) -> Vector2:
	return _canto + p * _k


func _desenhar() -> void:
	if heroi == null or not is_visible_in_tree():
		return
	var a_vista: Array[NoDaArvore] = []
	for n: NoDaArvore in _nos.values():
		if n.visible:
			a_vista.append(n)
	if _ramo != "":
		_por_os_graus()
	for n in a_vista:  # os aros
		var peca: String = {"ajuste": "no_ajuste", "transforma": "no_transforma"}.get(n.forma, "coroa_grande" if _ramo != "" else ("coroa_suprema" if Classe.e_suprema(n.id) else "coroa"))
		_peca(peca, _meio(n), TAMANHO[peca] * _m)
	if _ramo == Arvore.ESPECIAL:
		_peca("coroa_grande", _na_tela(LugaresDaArvore.CENTRO), TAMANHO["coroa_grande"] * _m)
	for n in a_vista:  # o fundo de cada escolha: aceso, ao alcance ou escuro
		if n.forma != "habilidade" and (n.grau > 0 or n.pode):
			Folhas.no_meio(_desenho, "telas", "halo", _meio(n), 84.0 * _m, Color(Estilo.luz(), 0.75) if n.grau > 0 else Color(0.75, 0.5, 0.22, 0.6))
	for n in a_vista:  # as figuras
		_figura(n)
	if _ramo == Arvore.ESPECIAL:
		Folhas.no_meio(_desenho, "luta", "s_suprema", _na_tela(LugaresDaArvore.CENTRO), 66.0 * _m, NoDaArvore.PODE)
	if _ramo == "":
		_por_a_raiz()
	for n in a_vista:  # os cravos, as marcas e a mira
		if n.forma == "habilidade":
			_cravos(n)
		_marca(n)
	for n in a_vista:
		_mira(n)
	for por_fora: bool in [true, false]:  # os nomes: primeiro todos os contornos
		for n in a_vista:
			_nome(n, por_fora)
		_letras_soltas(por_fora)


const TAMANHO := {"coroa": 128.0, "coroa_suprema": 140.0, "coroa_grande": 196.0, "no_ajuste": 108.0, "no_transforma": 150.0, "grau_no": 42.0}


func _peca(nome: String, onde: Vector2, lado: float, cor := Color.WHITE) -> void:
	Folhas.no_meio(_desenho, "telas", nome, onde, lado, cor)


## "Tem" leva a luz da classe; as outras já trazem a sua cor.
func _da_marca(qual: String) -> Color:
	return Estilo.luz_clara() if qual == "tem" else Color.WHITE


func _meio(n: Control) -> Vector2:
	return n.position + n.size / 2.0


## Só o nó do centro de um ramo, e os da árvore, são habilidades. Os outros mostram o sinal do que mudam.
func _figura(n: NoDaArvore) -> void:
	var c := _meio(n)
	if n.forma == "habilidade":
		var tem := n.grau > 0
		var lado := (118.0 if _ramo != "" else (76.0 if Classe.e_suprema(n.id) else 62.0)) * _m
		var ic := Caras.figura(Caras.do_golpe(n.id, heroi) if n.id == "golpe" else n.id)
		Folhas.no_meio(_desenho, "luta", ic + ("" if tem else "_cinza"), c, lado, Color(1.12, 1.12, 1.12) if tem else APAGADO)
	else:
		Folhas.no_meio(_desenho, "luta", "s_" + String(Arvore.item(n.id)["simbolo"]), c, (44.0 if n.forma == "ajuste" else 50.0) * _m, Estilo.ABA_ABERTA if n.grau > 0 else (Estilo.TEXTO if n.pode else Color("7d7568")))


## Um cravo por escolha: aceso, por escolher, ou tapado.
func _cravos(n: NoDaArvore) -> void:
	var c := _meio(n)
	var raio := (72.5 if _ramo != "" else (47.5 if Classe.e_suprema(n.id) else 41.5)) * _m
	var escolhas := Arvore.escolhas(n.id)
	for i in mini(escolhas.size(), LugaresDaArvore.CRAVOS.size()):
		var a := deg_to_rad(LugaresDaArvore.CRAVOS[i])
		var p := c + Vector2(cos(a), -sin(a)) * raio
		if heroi.tem(escolhas[i]):
			_peca("cravo_tem", p, 34.0 * _m, Estilo.luz_clara())
		elif n.grau > 0 and heroi.nivel >= Arvore.nivel(escolhas[i]):
			_peca("cravo_pode", p, 13.0 * _m)
		else:
			_peca("cravo_falta", p, 11.0 * _m)


func _marca(n: NoDaArvore) -> void:
	var m := n.marca()
	if m == "" or n.forma == "habilidade" and (_ramo != "" or m == "tem"):
		return
	if n.forma == "habilidade":
		_peca("marca_" + m, _meio(n) - Vector2(0, 11.0 * _m if m == "falta" else 0.0), 30.0, _da_marca(m))
	else:
		_peca("marca_" + m, _meio(n) + Vector2.ONE * (34.0 if n.forma == "ajuste" else 40.0) * _m, 30.0, _da_marca(m))


## Quatro cantos à volta do que está escolhido; na árvore, à volta de quem o tem.
func _mira(n: NoDaArvore) -> void:
	if _escolhido == "" or n.id != (_escolhido if _ramo != "" else LugaresDaArvore.ramo_de(_escolhido)):
		return
	var lado := (Vector2(196, 196) if _ramo != "" and n.forma == "habilidade" else (Vector2(132, 132) if n.forma != "transforma" else Vector2(138, 138))) * _m
	Estilo.moldura("cantos").por(_desenho.get_canvas_item(), Rect2(_meio(n) - lado / 2.0, lado))


## Os nós de grau, na barra do meio.
func _por_os_graus() -> void:
	if _ramo == Arvore.ESPECIAL:
		return
	for i in int(Arvore.item(_ramo)["graus"]):
		var p := _na_tela(LugaresDaArvore.GRAU + Vector2(i * LugaresDaArvore.ENTRE_GRAUS, 0))
		_peca("grau_no", p, 42.0 * minf(_m, _k.x * 1.12))
		if i < heroi.grau(_ramo):
			_peca("cravo_tem", p, 50.0 * minf(_m, _k.x * 1.12), Estilo.luz_clara())


## A raiz do tronco: uma luz por Especialização.
func _por_a_raiz() -> void:
	var quais := Arvore.da_aba(Arvore.ESPECIAL, "caminho")
	for i in quais.size():
		var n: NoDaArvore = _nos[quais[i]]
		n.por(heroi, pode_refazer, false)
		var p := _na_tela(LugaresDaArvore.RAIZ) + Vector2((i - (quais.size() - 1) / 2.0) * 46.0, 0)
		_peca("grau_no", p, 40.0)
		if n.grau > 0:
			_peca("cravo_tem", p, 48.0, Estilo.luz_clara())
		elif n.pode:
			_peca("cravo_pode", p, 18.0)
		else:
			_peca("marca_falta", p, 24.0)


func _escrever_em(t: String, onde: Vector2, letra: int, cor: Color, por_fora: bool, largura := 170.0) -> void:
	var p := onde - Vector2(largura / 2.0, 0)
	if por_fora:
		_desenho.draw_string_outline(Estilo.texto(), p, t, HORIZONTAL_ALIGNMENT_CENTER, largura, letra, 7, Color(0.02, 0.02, 0.025, 0.9))
	else:
		_desenho.draw_string(Estilo.texto(), p, t, HORIZONTAL_ALIGNMENT_CENTER, largura, letra, cor)


func _nome(n: NoDaArvore, por_fora: bool) -> void:
	var c := _meio(n)
	var letra := 24 if _ramo != "" and n.forma == "habilidade" else (22 if _k.x > 0.9 else 20)
	var cor := Estilo.TEXTO if n.grau > 0 or n.escolhido else Estilo.TEXTO_FRACO
	var baixo := {"ajuste": 74.0, "transforma": 78.0}.get(n.forma, 116.0 if _ramo != "" else (80.0 if Classe.e_suprema(n.id) else 76.0)) as float
	var y := c.y + baixo * _m + (4.0 if _m < 1.0 else 0.0)
	var t := LugaresDaArvore.nome(n.id) if n.forma == "habilidade" and _ramo == "" else String(Arvore.item(n.id)["nome"])
	var cabe := 200.0 if _k.x > 0.9 else 150.0
	var linhas := _em_linhas(t, letra, cabe)
	var meia := 0.0
	for l in linhas:
		meia = maxf(meia, Estilo.texto().get_string_size(l, HORIZONTAL_ALIGNMENT_LEFT, -1, letra).x / 2.0)
	c.x = clampf(c.x, _area.position.x + 6.0 + meia, maxf(_area.end.x - 6.0 - meia, 0.0))
	for l in linhas:
		_escrever_em(l, Vector2(c.x, y), letra, cor, por_fora, 260.0)
		y += letra
	if n.forma == "habilidade" and _ramo != "":
		_escrever_em("grau %d de %d" % [n.grau, n_graus(n.id)], Vector2(c.x, y), 22, Estilo.TEXTO_FRACO, por_fora)
	elif n.falta_nivel:
		if n.forma == "habilidade":
			_escrever_em("nível %d" % Arvore.nivel(n.id), Vector2(c.x, c.y + 22.0 * _m), 20, Estilo.TEXTO, por_fora)
		elif n.forma == "ajuste":
			_escrever_em("nível %d" % Arvore.nivel(n.id), Vector2(c.x, y), 20, Estilo.TEXTO_FRACO, por_fora)


static func n_graus(id: String) -> int:
	return int(Arvore.item(id)["graus"])


static func _em_linhas(t: String, letra: int, cabe: float) -> Array[String]:
	if Estilo.texto().get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, letra).x <= cabe or not " " in t:
		return [t]
	var palavras := t.split(" ")
	var melhor: Array[String] = [t]
	var menor := INF
	for i in range(1, palavras.size()):
		var a := " ".join(palavras.slice(0, i))
		var b := " ".join(palavras.slice(i))
		var larga := maxf(Estilo.texto().get_string_size(a, HORIZONTAL_ALIGNMENT_LEFT, -1, letra).x, Estilo.texto().get_string_size(b, HORIZONTAL_ALIGNMENT_LEFT, -1, letra).x)
		if larga < menor:
			menor = larga
			melhor = [a, b]
	return melhor


func _letras_soltas(por_fora: bool) -> void:
	if _ramo == "":
		_escrever_em("Especializações", _na_tela(LugaresDaArvore.RAIZ) + Vector2(0, 38), 20, Estilo.TEXTO, por_fora)
		if size.x > size.y:
			var x := 32.0
			for par: Array in [["tem", "tem"], ["pode", "pode"], ["falta", "falta nível"]]:
				if not por_fora:
					_peca("marca_" + par[0], Vector2(x + 12.0, size.y - 25.0), 25.0, _da_marca(par[0]))
				if por_fora:
					_desenho.draw_string_outline(Estilo.texto(), Vector2(x + 30.0, size.y - 18.0), par[1], HORIZONTAL_ALIGNMENT_LEFT, -1, 20, 7, Color(0, 0, 0, 0.9))
				else:
					_desenho.draw_string(Estilo.texto(), Vector2(x + 30.0, size.y - 18.0), par[1], HORIZONTAL_ALIGNMENT_LEFT, -1, 20, Estilo.TEXTO_FRACO)
				x += 52.0 + Estilo.texto().get_string_size(par[1], HORIZONTAL_ALIGNMENT_LEFT, -1, 20).x
	elif _ramo == Arvore.ESPECIAL:
		_escrever_em("Especializações", _na_tela(LugaresDaArvore.CENTRO) + Vector2(0, 116.0 * _m), 24, Estilo.TEXTO, por_fora, 220.0)
	else:
		var t := Arvore.escolhas(_ramo, "transformacao")
		if not t.any(heroi.tem):
			var nivel := Arvore.nivel(t[0])
			var texto := "uma destas, no nível %d" % nivel if heroi.nivel < nivel else "escolha uma destas"
			var p := _na_tela(LugaresDaArvore.DO_RAMO["t_0"])
			_escrever_em(texto, Vector2(minf(p.x - 14.0, _area.end.x - 125.0), p.y - (76.0 if size.x > size.y else 132.0) * _m), 20, Estilo.TEXTO_FRACO, por_fora, 260.0)


func _desenhar_os_pontos() -> void:
	if heroi == null:
		return
	var tem := heroi.pontos > 0
	var cor := NoDaArvore.PODE if tem else Estilo.TEXTO_FRACO
	var n := str(heroi.pontos)
	var x := Estilo.numero().get_string_size(n, HORIZONTAL_ALIGNMENT_LEFT, -1, 40).x
	var t := "ponto para usar" if heroi.pontos == 1 else ("pontos para usar" if tem else "ponto: suba de nível")
	for passo: int in [0, 1]:
		for par: Array in [[Estilo.numero(), Vector2(0, 34), n, 40, cor], [Estilo.texto(), Vector2(x + 10.0, 32), t, 22, Estilo.TEXTO]]:
			if passo == 0:
				_linha.draw_string_outline(par[0], par[1], par[2], HORIZONTAL_ALIGNMENT_LEFT, -1, par[3], 7, Color(0, 0, 0, 0.85))
			else:
				_linha.draw_string(par[0], par[1], par[2], HORIZONTAL_ALIGNMENT_LEFT, -1, par[3], par[4])


func _desenhar_sugestao(b: BotaoToque, i: int) -> void:
	if i >= _tres.size() or heroi == null:
		return
	var s := _tres[i]
	var marcada: bool = s["id"] == _escolhido
	if marcada:
		Folhas.liso(b, "telas", Rect2(Vector2.ZERO, b.size), Color(1.0, 0.6, 0.27, 0.16))
		Folhas.liso(b, "telas", Rect2(0, 0, 4, b.size.y), NoDaArvore.PODE)
	var c := Vector2(44, b.size.y / 2.0)
	var h := LugaresDaArvore.ramo_de(s["id"])
	Folhas.no_meio(b, "luta", "conta", c, 66.0)
	if h == Arvore.ESPECIAL:
		Folhas.no_meio(b, "luta", "s_" + String(Arvore.item(s["id"])["simbolo"]), c, 34.0, NoDaArvore.PODE)
	else:
		Folhas.no_meio(b, "luta", Caras.figura(Caras.do_golpe(h, heroi) if h == "golpe" else h) + ("" if heroi.grau(h) > 0 or heroi.falta_para(s["id"], pode_refazer) == "" else "_cinza"), c, 56.0)
	var larg := b.size.x - 88.0 - (26.0 if marcada else 4.0)
	b.draw_string(Estilo.numero(), Vector2(86, b.size.y / 2.0 - 4.0), s["titulo"], HORIZONTAL_ALIGNMENT_LEFT, larg, Estilo.que_caiba(s["titulo"], 24, larg, Estilo.numero()), Estilo.TEXTO)
	b.draw_string(Estilo.texto(), Vector2(86, b.size.y / 2.0 + 22.0), s["motivo"], HORIZONTAL_ALIGNMENT_LEFT, larg, Estilo.que_caiba(s["motivo"], 21, larg), Estilo.TEXTO_FRACO)
	if marcada:
		Folhas.no_meio(b, "luta", "s_segue", Vector2(b.size.x - 16.0, b.size.y / 2.0), 20.0, NoDaArvore.PODE)


func _desenhar_espaco(b: BotaoToque, i: int) -> void:
	if heroi == null:
		return
	var h := heroi.espacos[i] if i < heroi.espacos.size() else ""
	if _levavel():
		Folhas.no_meio(b, "luta", "halo", b.size / 2.0, 118.0, Color(NoDaArvore.PODE, 0.7))
	if h != "":
		Caras.por(b, "%s-%s" % [h, "1" if heroi.aberta(h) else "0"], Rect2(Vector2(5, 5), b.size - Vector2(10, 10)))
	else:
		Folhas.no_meio(b, "luta", "redondo", b.size / 2.0, 74.0, Color(0.7, 0.7, 0.7))


# --- lugares na tela ---

func _arrumar() -> void:
	if size.x < 10.0 or _nos.is_empty():
		return
	var em_pe := size.y > size.x
	var topo := Livro.alto(size)
	if em_pe:
		_area = Rect2(0, topo, size.x, size.y - DE_PE - topo)
		_canto = Vector2(0, topo - 62.0)
		_k = Vector2(size.x / LugaresDaArvore.LARGO, (_area.end.y - _canto.y) / LugaresDaArvore.PINTURA.y)
		_m = 0.8
	else:
		_area = Rect2(0, topo - 24.0, size.x - LADO - 26.0, size.y - topo + 24.0)
		_canto = Vector2.ZERO
		_k = size / LugaresDaArvore.PINTURA
		_m = 1.0
	_galhos.onde = Rect2(_canto, LugaresDaArvore.PINTURA * _k)
	for c: Control in [_galhos, _veu, _desenho]:
		c.queue_redraw()
	for id: String in _nos:
		_por_o_no(_nos[id])
	_por(_raiz, Rect2(_na_tela(LugaresDaArvore.RAIZ) - Vector2(95, 30), Vector2(190, 84)))
	_raiz.position.y = minf(_raiz.position.y, _area.end.y - 84.0)
	_por(_linha, Rect2(28 if not em_pe else 16, topo + 2.0, 330, 44))
	_linha.queue_redraw()
	_por(_voltar, Rect2(20 if not em_pe else 4, topo + 48.0, 200, 60))
	_por_a_leitura(em_pe)


func _por_o_no(n: NoDaArvore) -> void:
	var p: Vector2
	var lado := 90.0
	if n.forma != "habilidade":
		p = LugaresDaArvore.DO_RAMO[LugaresDaArvore.galho(n.id)]
	elif _ramo != "":
		p = LugaresDaArvore.CENTRO
		lado = 150.0
	else:
		p = LugaresDaArvore.ARVORE.get(n.id, Vector2(442, 560))
		lado = 112.0
	lado = maxf(lado * _m, 84.0)
	var c := _na_tela(p)
	c.x = clampf(c.x, _area.position.x + 52.0, _area.end.x - 60.0 * _m)
	_por(n, Rect2(c - Vector2.ONE * lado / 2.0, Vector2(lado, lado)))


func _por(c: Control, r: Rect2) -> void:
	c.position = r.position
	c.size = r.size


func _por_a_leitura(em_pe: bool) -> void:
	var na_arvore := _ramo == ""
	var x := 18.0 if em_pe else size.x - LADO - 20.0
	var w := size.x - 36.0 if em_pe else LADO
	var y := _area.end.y + 8.0 if em_pe else Livro.alto(size) - 4.0
	var fim := size.y - 14.0
	if em_pe:
		_por(_escrever, Rect2(size.x - 14.0 - minf(372.0, size.x * 0.56), fim - 104.0, minf(372.0, size.x * 0.56), 104))
		_por(_provar, Rect2(x, fim - 90.0, _escrever.position.x - x - 12.0, 76))
	else:
		_por(_escrever, Rect2(size.x - 22.0 - 372.0, fim - 104.0, 372, 104))
		_por(_provar, Rect2(x, _escrever.position.y - 74.0, w - 8.0, 66))
	var chao := _escrever.position.y - 8.0
	if _provar.visible and not em_pe:
		chao = _provar.position.y - 8.0
	if na_arvore:  # as builds, por cima do lacre; "Apagar tudo" ao pé da legenda
		var alto := _builds.alto_que_pede(em_pe)
		_por(_builds, Rect2(x, chao - alto, w, alto))
		_por(_raspar, Rect2(_area.end.x - 190.0, size.y - 62.0, 164, 54) if not em_pe else Rect2(x, fim - 78.0, _escrever.position.x - x - 14.0, 66))
		chao -= alto + 8.0
	elif _da_barra.visible and not em_pe:  # num ramo, por baixo da habilidade: o cartão fica todo para ler
		for i in 4:
			_por(_espacos[i], Rect2(24.0 + i * 68.0, size.y - 78.0, 64, 64))
		_por(_da_barra, Rect2(26, size.y - 114.0, 260, 34))
	elif _da_barra.visible:  # os lugares da barra, por cima dos botões
		var lado := 80.0
		for i in 4:
			_por(_espacos[i], Rect2(x + i * (lado + 8.0), chao - lado, lado, lado))
		_por(_da_barra, Rect2(x, chao - lado - 40.0, w, 34))
		chao -= lado + 52.0
	_titulo.custom_minimum_size.x = w
	if na_arvore:
		_por(_titulo, Rect2(x, y, w, 40))
		var passo := minf((chao - y - 42.0) / SUGERE, 84.0)
		for i in SUGERE:
			_por(_sugestoes[i], Rect2(x - 12.0, y + 42.0 + i * passo, w + 12.0, passo - 4.0))
		return
	_por(_sub, Rect2(x, y, w, 28))
	_titulo.size = Vector2(w, 0)
	_por(_titulo, Rect2(x, y + 26.0, w, 0))
	var alto := _titulo.get_minimum_size().y if _titulo.get_line_count() <= 1 else 78.0
	_por(_rolo, Rect2(x, y + 32.0 + alto, w, maxf(chao - y - 32.0 - alto, 60.0)))


## A janela de uma build estava aberta? Então fecha-a.
func fechar_a_janela() -> bool:
	if not _janela.visible:
		return false
	_janela.hide()
	return true
