class_name TelaDaArvore
extends Control
## A árvore: abas à esquerda, os nós no meio, o que se tocou à direita. Tocar só mostra; quem gasta o ponto é o botão Escrever.

signal fechou
signal pediu_bolsa

const M := 14.0
## Onde fica cada passiva na sua aba: [coluna, linha].
const LUGAR := {
	"mao_pesada": [0, 0], "olho_certo": [1, 0], "cinza_fina": [2, 0], "pano_grosso": [3, 0], "mao_certa": [0, 1], "passo_leve": [1, 1], "mao_aberta": [2, 1], "ultimo_calor": [3, 1],
	"vigilia_longa": [0, 2], "brasa_guardada": [1, 2],
	"fio_novo": [0, 0], "ossos_fortes": [2, 0], "livro_cheio": [3, 0], "dizimo_maior": [0, 1], "ossos_teimosos": [1, 1], "passo_junto": [2, 1],
	"rocadoura_larga": [3, 1], "osso_limpo": [0, 0], "cova_que_paga": [1, 0], "lasca_fina": [0, 0], "osso_duro": [1, 0],
	"lume_que_dura": [0, 0], "mao_no_lume": [1, 0], "gelo_grosso": [0, 0], "frio_na_mao": [1, 0]}

var heroi: Heroi
## Só no marco se apaga, se troca e se prova.
var pode_refazer := false
## A página ficou em branco porque o jogo mudou: diz isso na primeira vez.
var em_branco := false
var _aba := "tronco"
var _escolhido := ""
var _build := ""
var _nos: Dictionary = {}
var _abas: Dictionary = {}
var _outros: Array[BotaoToque] = []
var _meio := Control.new()
var _ligas := Control.new()
var _titulos: Array[Label] = []
var _cartoes: Dictionary = {}
var _painel := PanelContainer.new()
## O que o texto passa do lugar rola: o botão de escrever fica sempre à vista.
var _rolo := Rolo.new(7)
var _textos := _rolo.dentro
var _escrever := FichaDoHeroi.botao("Escrever", 28, Vector2(300, 80), true)
var _provar := FichaDoHeroi.botao("Provar", 25, Vector2(300, 72))
var _raspar := FichaDoHeroi.botao("Apagar tudo", 23, Vector2(176, 80))
var _certeza := false
var _espacos: Array[BotaoToque] = []
var _linha := Estilo.rotulo("", 25)
var _baixo := Control.new()
var _area := Rect2()


func _init() -> void:
	name = "Árvore"


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var fundo := ColorRect.new()
	fundo.color = Color(0.065, 0.06, 0.07)
	fundo.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(fundo)
	for a: String in Arvore.abas():
		_abas[a] = _da_esquerda("Aba " + String(Arvore.abas()[a]["nome"]).get_slice(" ", 0), _trocar.bind(a))
	_abas["builds"] = _da_esquerda("Aba Builds", _trocar.bind("builds"))
	_outros.append(_da_esquerda("Aba Bolsa", func() -> void: pediu_bolsa.emit()))
	_outros.append(_da_esquerda("Fechar", func() -> void: fechou.emit()))
	add_child(_meio)
	_ligas.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_ligas.draw.connect(_ligar_os_nos)
	_meio.add_child(_ligas)
	for id: String in Arvore.itens():
		var n := NoDaArvore.novo(id)
		n.tocado.connect(tocar_no.bind(id))
		_nos[id] = n
		_meio.add_child(n)
	for i in 3:
		var t := Estilo.rotulo("", 22, Estilo.TEXTO_FRACO)
		_titulos.append(t)
		_meio.add_child(t)
	for b: String in Arvore.builds():
		_cartoes[b] = _cartao(b)
	add_child(_painel)
	_painel.set_meta("letra_teto", 1.12)  # na tela mais baixa o botão de escrever saía por baixo
	_painel.add_theme_stylebox_override("panel", Estilo.caixa(Color(0.11, 0.1, 0.105), Estilo.BORDA, 12, 3, 12))
	var coluna := VBoxContainer.new()
	coluna.add_theme_constant_override("separation", 8)
	_painel.add_child(coluna)
	coluna.add_child(_rolo)
	coluna.add_child(_provar)
	coluna.add_child(_escrever)
	_escrever.name = "Escrever"
	_provar.name = "Provar"
	_escrever.tocado.connect(_ao_escrever)
	_provar.tocado.connect(_ao_provar)
	add_child(_baixo)
	_baixo.add_child(_linha)
	for i in 4:
		var b := BotaoToque.new("")
		b.name = "Espaço %d" % (i + 1)
		b.size = Vector2(88, 88)
		for e: String in ["normal", "hover", "pressed", "hover_pressed"]:
			b.add_theme_stylebox_override(e, StyleBoxEmpty.new())
		b.tocado.connect(_ao_tocar_no_espaco.bind(i))
		b.draw.connect(_desenhar_espaco.bind(b, i))
		_espacos.append(b)
		_baixo.add_child(b)
	_raspar.name = "Apagar"
	_raspar.tocado.connect(_ao_raspar)
	_baixo.add_child(_raspar)
	resized.connect(_arrumar)
	hide()


func _da_esquerda(nome: String, faz: Callable) -> BotaoToque:
	var b := FichaDoHeroi.botao(nome.trim_prefix("Aba "), 27, Vector2(10, 10))
	b.name = nome
	b.tocado.connect(faz)
	add_child(b)
	return b


func abrir(quem: Heroi, em_marco: bool, aba := "") -> void:
	heroi = quem
	pode_refazer = em_marco
	_certeza = false
	_escolhido = ""
	_build = ""
	if aba != "":
		_aba = aba.to_lower()
	show()
	_arrumar()
	atualizar()


func _trocar(aba: String) -> void:
	_aba = aba
	_por_os_nos()
	_escolhido = ""
	_build = ""
	_certeza = false
	_rolo.ao_alto()
	em_branco = false
	Som.tocar("toque", -8.0)
	atualizar()


## Só mostra o que é.
func tocar_no(id: String) -> void:
	_escolhido = id
	_certeza = false
	_rolo.ao_alto()
	em_branco = false
	Som.tocar("toque", -10.0)
	atualizar()


func _tocar_na_build(b: String) -> void:
	_build = b
	_certeza = false
	_rolo.ao_alto()
	em_branco = false
	Som.tocar("toque", -10.0)
	atualizar()


func _ao_escrever() -> void:
	var valeu := false
	if _build != "":
		if pode_refazer and not _so_dela(_build):
			heroi.raspar()
			valeu = true
		valeu = heroi.escrever_build(_build, pode_refazer) > 0 or valeu
	elif _escolhido != "":
		valeu = heroi.escrever(_escolhido, pode_refazer)
	Som.tocar("pronta" if valeu else "recusa", -4.0)
	atualizar()


## Tudo o que está escrito faz parte desta build?
func _so_dela(b: String) -> bool:
	return heroi.nos.keys().all(func(id: String) -> bool: return id in Arvore.builds()[b]["arvore"])


func _ao_provar() -> void:
	heroi.provar("" if heroi.provando == _escolhido else _escolhido)
	Som.tocar("vestir", -4.0)
	atualizar()


## Dois toques: é de graça, mas ninguém quer apagar sem querer.
func _ao_raspar() -> void:
	if not pode_refazer or heroi.gastos() == 0:
		Som.tocar("recusa", -6.0)
		return
	if not _certeza:
		_certeza = true
		Som.tocar("toque", -8.0)
	else:
		_certeza = false
		heroi.raspar()
		Som.tocar("ossos", -4.0)
	atualizar()


func _ao_tocar_no_espaco(i: int) -> void:
	if _levavel() and heroi.levar(_escolhido, i):
		Som.tocar("vestir", -4.0)
		atualizar()
	elif i < heroi.espacos.size() and heroi.espacos[i] != "" and Arvore.existe(heroi.espacos[i]):
		_aba = Arvore.item(heroi.espacos[i])["galho"]
		_por_os_nos()
		tocar_no(heroi.espacos[i])


## O nó tocado é uma habilidade que ele já pode levar?
func _levavel() -> bool:
	return _escolhido != "" and Arvore.item(_escolhido)["tipo"] == "habilidade" and heroi.aberta(_escolhido)


func atualizar() -> void:
	if heroi == null:
		return
	for a: String in _abas:
		FichaDoHeroi.pintar(_abas[a], a == _aba)
	for id: String in _nos:
		var n: NoDaArvore = _nos[id]
		n.visible = Arvore.item(id)["galho"] == _aba
		n.por(heroi, pode_refazer, id == _escolhido)
	for b: String in _cartoes:
		(_cartoes[b] as Control).visible = _aba == "builds"
		_pintar_cartao(b)
	for t in _titulos.size():
		_titulos[t].text = _nome_da_faixa(t)
	_linha.text = "Nível %d   %s\nVida %d   Dano %d   Lacaios %d" % [heroi.nivel, "tem " + TextosDaArvore.pontos(heroi.pontos) if heroi.pontos > 0 else "sem ponto", heroi.vida_maxima(), heroi.dano(), heroi.contas()]
	_linha.add_theme_color_override("font_color", Estilo.VERDE if heroi.pontos > 0 else Estilo.TEXTO)
	_raspar.text = "Apagar?\nToque outra vez" if _certeza else ("Apagar tudo" if pode_refazer else "Apagar tudo:\nsó fora da luta")
	_raspar.add_theme_font_size_override("font_size", 23 if "\n" not in _raspar.text else 20)
	_raspar.modulate.a = 1.0 if pode_refazer and heroi.gastos() > 0 else 0.55
	for i in _espacos.size():
		_espacos[i].visible = i < Arvore.espacos(heroi.nivel)
		_espacos[i].queue_redraw()
	_ligas.queue_redraw()
	_dizer()


func _nome_da_faixa(i: int) -> String:
	if _aba == "tronco":
		return ["Especializações: escolha uma", "Passivas", ""][i]
	if _aba == "builds":
		return ["Builds prontas: toque numa para ver", "", ""][i]
	var dela := Arvore.da_aba(_aba, "habilidade").is_empty()
	return ["A Ultimate e as variações" if dela else "Habilidades e variações", "Passivas" if not Arvore.da_aba(_aba, "passiva").is_empty() else "", ""][i]


func _dizer() -> void:
	for f in _textos.get_children():
		_textos.remove_child(f)
		f.queue_free()
	_provar.hide()
	_escrever.hide()
	if _build != "":
		_dizer_a_build()
	elif _escolhido != "":
		_dizer_o_no()
	elif em_branco:
		_falar("A página está em branco: %s" % TextosDaArvore.pontos(heroi.pontos), 28, Estilo.VERDE)
		_falar("O jogo mudou e tudo o que você gastou voltou. Escolha de novo, ou feche e jogue assim mesmo.", 24)
		_falar("Quer um começo pronto? Toque numa build ao lado.", 24)
	else:
		_falar(Arvore.abas()[_aba]["o_que_e"] if Arvore.abas().has(_aba) else "Jeitos de jogar", 27)
		_falar("Toque para ler. Só o botão Escrever gasta o ponto.", 24, Estilo.TEXTO_FRACO)
		_falar("Verde: escrito.\nÂmbar com +: dá para escrever.\nCinza: ainda falta algo.", 23, Estilo.TEXTO_FRACO)
		if not pode_refazer:
			_falar("Fora da luta você apaga, troca e experimenta de graça.", 23, Estilo.TEXTO_FRACO)


func _dizer_o_no() -> void:
	var i := Arvore.item(_escolhido)
	var g := heroi.grau(_escolhido)
	_falar(i["nome"], 31, NoDaArvore.ESCRITO if g > 0 else Estilo.TEXTO)
	_falar("%s%s" % [TextosDaArvore.TIPOS[i["tipo"]], "   grau %d de %d" % [g, int(i["graus"])] if int(i["graus"]) > 1 else ("   escrito" if g > 0 else "")], 21, Estilo.TEXTO_FRACO)
	for par in TextosDaArvore.do_no(heroi, _escolhido):
		_falar(par[0], 23, Estilo.TEXTO if par[1] else Estilo.TEXTO_FRACO)
	var falta := heroi.falta_para(_escolhido, pode_refazer)
	var troca := TextosDaArvore.troca(heroi, _escolhido)
	if falta != "" and not heroi.cheio(_escolhido):
		_falar(falta + ".", 24, NoDaArvore.PODE)
	elif troca != "":
		_falar(troca, 23, NoDaArvore.PODE)
	if _levavel() and _escolhido not in heroi.espacos:
		_falar("Toque num espaço da barra para levá-la.", 23, Estilo.VERDE)
	_escrever.visible = not heroi.cheio(_escolhido)
	_escrever.disabled = falta != ""
	_escrever.text = "Escrever (1 ponto)" if falta == "" else "Escrever"
	_provar.visible = i["tipo"] == "habilidade" and g == 0 and heroi.nivel >= Arvore.nivel(_escolhido)
	_provar.disabled = not pode_refazer
	_provar.text = "Parar de provar" if heroi.provando == _escolhido else ("Provar de graça" if pode_refazer else "Provar: fora da luta")


func _dizer_a_build() -> void:
	var b: Dictionary = Arvore.builds()[_build]
	_falar(b["nome"], 31, Estilo.TEXTO)
	_falar("Caminho: %s. Escritos %d de %d." % [Arvore.item(b["caminho"])["nome"], _ja_escritos(b), (b["arvore"] as Array).size()], 21, Estilo.TEXTO_FRACO)
	for i in (b["passos"] as Array).size():
		_falar("%d. %s." % [i + 1, b["passos"][i]], 23)
	_falar("Forte: %s" % b["forte"], 21, Estilo.TEXTO_FRACO)
	_falar("Fraco: %s" % b["fraco"], 21, Estilo.TEXTO_FRACO)
	_falar("Arma: %s." % _arma_da_build(b["arma"]), 21, Estilo.TEXTO_FRACO)
	var refaz := pode_refazer and not _so_dela(_build)
	var da := refaz or heroi.pontos > 0 and heroi.proximo_da_build(_build, pode_refazer) != ""
	_escrever.show()
	_escrever.disabled = not da
	_escrever.text = "Apagar e escrever esta" if refaz else ("Escrever (%s)" % TextosDaArvore.pontos(heroi.pontos) if da else ("Sem ponto para gastar" if heroi.pontos == 0 else "Falta subir de nível"))


static func _arma_da_build(a: Dictionary) -> String:
	var nome: String = {"pa_de_cova": "a pá", "castical_de_trevas": "o Tenebrário"}.get(a["familia"], "um cajado")
	return nome + (" " + String(Dados.tabela("elementos")["arma"]["nome"][a["elemento"]]) if a.has("elemento") else "")


func _falar(texto: String, letra: int, cor := Estilo.TEXTO) -> void:
	var l := Estilo.rotulo(texto, letra, cor)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size.x = 100
	l.add_theme_constant_override("line_spacing", -2)
	_textos.add_child(l)
	Estilo.crescer(l, minf(Estilo.letra, float(_painel.get_meta("letra_teto"))))


# --- builds prontas ---

func _cartao(b: String) -> BotaoToque:
	var c := FichaDoHeroi.botao("", 20, Vector2(100, 150))
	c.set_meta("letra_teto", 1.0)  # quatro linhas num cartão que não cresce
	c.name = "Build " + String(Arvore.builds()[b]["nome"])
	var v := VBoxContainer.new()
	v.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 12)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_theme_constant_override("separation", 0)
	c.add_child(v)
	for letra: int in [30, 21]:  # o Caminho e a conta dos nós lêem-se ao lado, ao tocar
		var l := Estilo.rotulo("", letra, Estilo.TEXTO)
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.add_theme_constant_override("line_spacing", -3)
		v.add_child(l)
	c.tocado.connect(_tocar_na_build.bind(b))
	_meio.add_child(c)
	return c


func _pintar_cartao(b: String) -> void:
	var d: Dictionary = Arvore.builds()[b]
	var c: BotaoToque = _cartoes[b]
	FichaDoHeroi.pintar(c, b == _build)
	var ls := c.get_child(0).get_children()
	(ls[0] as Label).text = d["nome"]
	(ls[1] as Label).text = d["resumo"]


## Quantos nós desta build já estão escritos.
func _ja_escritos(d: Dictionary) -> int:
	var tem := 0
	var quer := {}
	for id: String in d["arvore"]:
		quer[id] = int(quer.get(id, Arvore.de_graca(id))) + 1
		tem += int(heroi.grau(id) >= int(quer[id]))
	return tem


# --- lugares na tela ---

func _arrumar() -> void:
	if size.x < 10.0 or _nos.is_empty():
		return
	var em_pe := size.y > size.x
	var empilha := em_pe  # os números por cima da barra, quando não cabem ao lado
	var botoes: Array = _abas.values() + _outros
	if em_pe:
		var larg := (size.x - M * 2.0 - 32.0) / 5.0
		for i in botoes.size():
			_por(botoes[i], Rect2(M + (i % 5) * (larg + 8.0), M + floorf(i / 5.0) * 94.0, larg, 86))
		_area = Rect2(M, 214, size.x - M * 2.0, 580)
		_por(_baixo, Rect2(M, 802, size.x - M * 2.0, 164))
		_por(_painel, Rect2(M, 974, size.x - M * 2.0, size.y - 974 - M))
	else:
		var alto := (size.y - M * 2.0 - 8.0 * (botoes.size() - 1)) / botoes.size()
		for i in botoes.size():
			_por(botoes[i], Rect2(M, M + i * (alto + 8.0), 162, alto))
		var painel := clampf(size.x * 0.27, 330.0, 420.0)
		_por(_painel, Rect2(size.x - painel - M, M, painel, size.y - M * 2.0))
		_area = Rect2(M + 176, M, size.x - painel - 176 - M * 3.0, size.y - M * 2.0 - 108.0)
		empilha = _area.size.x < 940.0
		var baixo := 168.0 if empilha else 96.0
		_area.size.y = size.y - M * 2.0 - baixo - 12.0
		_por(_baixo, Rect2(_area.position.x, size.y - M - baixo, _area.size.x, baixo))
	_por(_meio, _area)
	_ligas.size = _area.size
	_por_os_nos()
	var n := _area.size.x
	var barra := 3 if heroi == null else Arvore.espacos(heroi.nivel)
	var y := 74.0 if empilha else 0.0
	_por(_raspar, Rect2(n - 176, y + 8.0, 176, 80))
	for i in 4:
		_espacos[i].position = Vector2(n - 190 - (barra - i) * 94.0, y + 4.0)
	_linha.position = Vector2(4, 2.0 if empilha else 14.0)


func _por(c: Control, r: Rect2) -> void:
	c.custom_minimum_size = Vector2.ZERO if c is BotaoToque else c.custom_minimum_size
	c.position = r.position
	c.size = r.size


func _por_os_nos() -> void:
	var col := _area.size.x / 4.0
	var no := Vector2(minf(col - 12.0, 200.0), 84)
	_titulos[0].position = Vector2(4, 0)
	var de_cima := 34.0
	for aba: String in Arvore.abas():
		var y := de_cima
		var caminhos := Arvore.da_aba(aba, "caminho")
		for i in caminhos.size():
			var n: NoDaArvore = _nos[caminhos[i]]
			n.size = Vector2(_area.size.x / 3.0 - 14.0, 92)
			n.position = Vector2(i * _area.size.x / 3.0 + 4.0, y)
		if not caminhos.is_empty():
			y += 112.0
		for h: String in Arvore.da_aba(aba, "habilidade") + Arvore.da_aba(aba, "ultimate"):
			(_nos[h] as Control).position = Vector2(col / 2.0 - 52.0, y)
			var vs := Arvore.variacoes(h)
			for i in vs.size():
				(_nos[vs[i]] as Control).size = no
				(_nos[vs[i]] as Control).position = Vector2((i + 1.5) * col - no.x / 2.0, y + 10.0)
			y += 124.0
		var passivas := y + 34.0
		if aba == _aba:
			_titulos[1].position = Vector2(4, y)
		for id in Arvore.da_aba(aba, "passiva"):
			(_nos[id] as Control).size = no
			(_nos[id] as Control).position = Vector2((float(LUGAR[id][0]) + 0.5) * col - no.x / 2.0, passivas + float(LUGAR[id][1]) * 104.0)
	var alto := minf((_area.size.y - 60.0) / ceilf(_cartoes.size() / 2.0), 190.0)
	var i_cartao := 0
	for b: String in _cartoes:  # duas colunas
		_por(_cartoes[b], Rect2(4 + (i_cartao % 2) * _area.size.x / 2.0, 36.0 + floorf(i_cartao / 2.0) * (alto + 10.0), _area.size.x / 2.0 - 8.0, alto))
		i_cartao += 1


## Um traço de cada nó ao que ele pede, na mesma aba: verde quando já está escrito.
func _ligar_os_nos() -> void:
	if _aba == "builds" or heroi == null:
		return
	for id: String in _nos:
		var i := Arvore.item(id)
		if i["galho"] != _aba:
			continue
		for de: String in i["pede"]:
			if Arvore.item(de)["galho"] != _aba or i["tipo"] == "caminho" or de == "cortejo" and i["tipo"] == "passiva":
				continue
			var a := (_nos[de] as Control).position + (_nos[de] as Control).size / 2.0
			var b := (_nos[id] as Control).position + (_nos[id] as Control).size / 2.0
			var cor := Color(NoDaArvore.ESCRITO, 0.8) if heroi.grau(de) >= int(i["pede"][de]) else Color(0.4, 0.38, 0.37)
			if i["tipo"] == "variacao":
				b.y = a.y
			if absf(a.y - b.y) < 24.0 or absf(a.x - b.x) < 4.0:
				_ligas.draw_line(a, b, cor, 5.0)
			else:
				var meio := (a.y + b.y) / 2.0
				_ligas.draw_polyline([a, Vector2(a.x, meio), Vector2(b.x, meio), b], cor, 5.0)


func _desenhar_espaco(b: BotaoToque, i: int) -> void:
	if heroi == null or i >= heroi.espacos.size():
		return
	var h := heroi.espacos[i]
	if h != "":
		Caras.por(b, "%s-%s" % [h, "1" if heroi.aberta(h) else "t"], Rect2(Vector2.ZERO, b.size))
	var chama := _levavel() and _escolhido not in heroi.espacos
	b.draw_arc(b.size / 2.0, b.size.x / 2.0 - 3.0, 0, TAU, 40, NoDaArvore.PODE if chama else Color(0.4, 0.38, 0.36), 6.0 if chama else 3.0, true)
