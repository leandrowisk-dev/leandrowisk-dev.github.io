class_name Escolha
extends Control
## Cartões lado a lado: a peça do prêmio (uma de três) e o destino da cidade (tributo ou nomes). O jogo espera parado.

signal escolheu(qual: int)

## Beira de dentro de cada cartão, e o lado do ícone da peça.
const FOLGA := 14.0
const ICONE := 88.0
const ICONE_APERTADO := 64.0
const DO_FICAR := 84.0
const VER := "Ver tudo"
## O que sai do cartão, por esta ordem, quando a letra já não cabe: fica no "Ver tudo".
const SAI: Array[String] = ["linhas", "se_vestir"]
## Até onde a letra de um cartão de peça desce antes de alguma coisa sair dele.
const DA_PECA := 0.92
const SERVE := "Serve à sua barra"
## O primeiro prêmio ensina: o que ele recusa não se perde.
const ENSINA := " Os outros dois poderes ficam no Livro. O Rui os grava numa Rara."

var _titulo := Estilo.rotulo("", 40, Estilo.VERDE)
var _sub := Estilo.rotulo("", 25, Estilo.TEXTO_FRACO)
var _fila := GridContainer.new()
var _coluna := VBoxContainer.new()
var _aberto_em := 0
## Peças: tocar marca o cartão, e é o botão "Ficar" que escolhe. -1 = nenhum.
var _ficar := FichaDoHeroi.botao("Toque numa peça", 30, Vector2(420, DO_FICAR - 12.0), true)
var _marcado := -1
## Abre a peça marcada inteira, quando o cartão não a mostra toda.
var _ver := FichaDoHeroi.botao(VER, 26, Vector2(220, DO_FICAR - 12.0))
## A peça inteira, no lugar dos cartões: rola se for preciso.
var _folha := VBoxContainer.new()
var _da_folha := Rolo.new(10)
var _nome_da_folha := Estilo.rotulo("", 32)
var _itens: Array = []
var _heroi: Heroi


func _init() -> void:
	name = "Escolha"


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var veu := ColorRect.new()
	veu.color = Color(0.03, 0.03, 0.05, 0.62)
	veu.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(veu)
	var meio := CenterContainer.new()
	meio.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(meio)
	meio.add_child(_coluna)
	_coluna.add_theme_constant_override("separation", 12)
	for l: Label in [_titulo, _sub]:
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		_coluna.add_child(l)
	_fila.add_theme_constant_override("h_separation", 20)
	_fila.add_theme_constant_override("v_separation", 14)
	_fila.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_coluna.add_child(_fila)
	_ficar.name = "Ficar"
	_ficar.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_ficar.tocado.connect(func() -> void:
		if _marcado >= 0:
			_escolher(_marcado))
	var fila := HBoxContainer.new()
	fila.alignment = BoxContainer.ALIGNMENT_CENTER
	fila.add_theme_constant_override("separation", 20)
	_ver.name = VER
	_ver.tocado.connect(_abrir_a_folha)
	fila.add_child(_ver)
	fila.add_child(_ficar)
	_coluna.add_child(fila)
	_montar_a_folha()
	hide()


func _montar_a_folha() -> void:
	_folha.add_theme_constant_override("separation", 10)
	var quadro := PanelContainer.new()
	quadro.name = "Folha"
	quadro.add_theme_stylebox_override("panel", Estilo.caixa(Color(Estilo.FUNDO, 0.98), Estilo.BORDA, 14, 3, 20))
	quadro.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	quadro.add_child(_folha)
	add_child(quadro)
	_nome_da_folha.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_folha.add_child(_nome_da_folha)
	_folha.add_child(_da_folha)
	var volta := FichaDoHeroi.botao("Voltar", 28, Vector2(260, 76))
	volta.name = "Voltar"
	volta.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	volta.tocado.connect(_fechar_a_folha)
	_folha.add_child(volta)
	quadro.hide()


func _abrir_a_folha() -> void:
	if _ver.disabled or _marcado < 0:
		return
	var item: Dictionary = _itens[_marcado]
	for c in _da_folha.dentro.get_children():
		_da_folha.dentro.remove_child(c)
		c.queue_free()
	TextoDaPeca.por_nome(_nome_da_folha, item)
	var poder := TextoDaPeca.do_poder(_heroi, item)
	var muda := TextoDaPeca.novo_muda()
	for par: Array in [[poder[0], 26, poder[1]], ["\n".join(Itens.linhas(item)), 26, Estilo.TEXTO], [TextoDaPeca.do_conjunto(_heroi, item), 25, Estilo.TEXTO_FRACO]]:
		if par[0] != "":
			var l := Estilo.rotulo(par[0], par[1], par[2])
			l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			_da_folha.dentro.add_child(l)
	Estilo.por_letra(muda, 25, "normal_font_size")
	TextoDaPeca.mudancas(muda, _heroi, item)
	_da_folha.dentro.add_child(muda)
	var quadro := _folha.get_parent() as Control
	var beira := Vector2(maxf((size.x - 1100.0) / 2.0, 24.0), 24.0)
	_da_folha.ao_alto()
	(_coluna.get_parent() as Control).hide()
	quadro.show()
	Som.tocar("toque", -10.0)
	for i in 3:  # texto que quebra linha só sabe a altura depois de medido
		quadro.position = beira
		quadro.size = size - beira * 2.0
		await get_tree().process_frame


func _fechar_a_folha() -> void:
	(_folha.get_parent() as Control).hide()
	(_coluna.get_parent() as Control).show()


## `devida`: a cidade já era dele antes de haver Lendárias, e o prêmio esperou no mosteiro. `ensina`: os poderes das recusadas vão para o Livro.
func abrir_pecas(lugar: String, itens: Array, heroi: Heroi, cartao := "", ouro := 0, devida := false, ensina := false) -> void:
	if devida:
		_abrir("O prêmio de %s" % lugar, "Fique com uma" + ("." + ENSINA if ensina else ""))
	elif itens.all(func(i: Dictionary) -> bool: return i.has("elemento")) and itens.size() == 2:
		_abrir("Brasa ou geada?", "Fique com um cajado. O outro se perde")
	else:
		_abrir("Você tomou %s" % lugar, ("" if cartao == "" else "%s.\n" % cartao) + ("" if ouro == 0 else "+%d de ouro. " % ouro) + "Fique com uma peça" + ("." + ENSINA if ensina else ""))
	_itens = itens
	_heroi = heroi
	for i in itens.size():
		var item: Dictionary = itens[i]
		var linhas: Array[String] = [TextoDaPeca.das_linhas(item)]  # num parágrafo só: a letra fica maior
		var no_alto := Ficha.mudancas(heroi, item).filter(func(m: Dictionary) -> bool: return Ficha.DE_ONDE.has(m["id"]))
		if not no_alto.is_empty():
			linhas.append("Se vestir: " + ", ".join(no_alto.map(func(m: Dictionary) -> String: return Ficha.mudanca_escrita(m))))
		var do_poder: Array = []
		if Poderes.da_peca(item) != "":
			var serve := heroi.serve_o_poder(Poderes.da_peca(item))
			do_poder = [[TextoDaPeca.do_poder(heroi, item, false)[0], 25, TextoDaPeca.DO_PODER if serve else TextoDaPeca.DORME]]
			if serve:
				do_poder.append([SERVE, 23, Estilo.VERDE])
		_cartao(i, Itens.nome(item), Itens.grau(item), Itens.cor(item), linhas, item, false, do_poder)
	_ficar.show()
	_ver.show()
	_ajustar()


## Os nomes que deu pagam uma peça: ele diz para onde. A do corpo aparece ao lado, para comparar.
func abrir_encaixe(heroi: Heroi, raridade: String) -> void:
	var nome: String = Dados.tabela("pecas")["raridades"][raridade]["nome"]
	_abrir("Os nomes deram uma peça", "%s. Escolha para onde" % nome)
	_fila.columns = 2 if size.y > size.x else 3
	for i in Itens.ENCAIXES.size():
		var e := Itens.ENCAIXES[i]
		var tem: Variant = heroi.equipado.get(e)
		_cartao(i, TextosDosEventos.ENCAIXES[e], "No corpo: Poder %d" % int(tem["poder"]) if tem else "Nada no corpo", Color(String(Dados.tabela("pecas")["raridades"][raridade]["cor"])), [] as Array[String], {}, true)
	_ajustar()


func abrir_destino(lugar: String, regra: Dictionary, de_novo := false) -> void:
	_abrir("O que fazer com %s?" % lugar, "Só muda se a perder" if not de_novo else "É sua outra vez")
	var t: Dictionary = regra["tributo"]
	var a: Dictionary = regra["arrancar_nomes"]
	_cartao(0, "Tributo", "A gente fica e paga", Estilo.VERDE, ["1 lacaio de guarda a cada %d s, até %d" % [int(t["lacaio_a_cada_s"]), int(Dados.tabela("resistencia")["guarda"]["tributo_ate"])],
		"1 peça a cada %d min, guarda %d" % [int(t["item_a_cada_s"]) / 60, int(t["itens_guardados"])], "Podem tentar retomá-la"] as Array[String])
	var dos_nomes: Array[String] = ["Já não há o que lhes tirar"]
	if not de_novo:
		dos_nomes = ["+%d de vida máxima" % int(a["vida_maxima"]), "+%d ponto agora" % int(a["pontos"])]
	dos_nomes.append_array(["Ninguém a retoma", "O resto do mundo fica mais forte"])
	_cartao(1, "Arrancar os nomes", "O lugar fica vazio", Estilo.CALOR.lightened(0.2), dos_nomes)
	_ajustar()


## O que fazer neste Santuário. A última carta fecha sem fazer nada.
func abrir_santuario(opcoes: Array[String]) -> void:
	_abrir("Santuário", "O que fazer aqui?")
	for i in opcoes.size():
		var c: Array = TextosDoSantuario.CARTAO[opcoes[i]]
		_cartao(i, c[0], c[1], Estilo.VERDE, [] as Array[String], {}, true)
	_cartao(opcoes.size(), "Nada", "Voltar ao jogo", Estilo.BORDA, [] as Array[String], {}, true)
	_ajustar()


func _abrir(titulo: String, sub: String) -> void:
	_titulo.text = titulo
	_sub.text = sub
	for f in _fila.get_children():
		_fila.remove_child(f)
		f.queue_free()
	_fila.columns = 1 if size.y > size.x else 3
	_aberto_em = Time.get_ticks_msec()
	_marcado = -1
	_ficar.hide()
	_ficar.text = "Toque numa peça"
	_ficar.disabled = true
	_ver.hide()
	_ver.disabled = true
	_fechar_a_folha()
	show()


func _cartao(i: int, titulo: String, tipo: String, cor: Color, linhas: Array[String], item := {}, baixo := false, do_poder := []) -> void:
	var em_pe := size.y > size.x
	var b := FichaDoHeroi.botao("", 20, Vector2(600, 340 if not item.is_empty() else 250) if em_pe else Vector2(clampf((size.x - 100.0) / 3.0, 350.0, 460.0) if not item.is_empty() else 450.0, 360))
	if baixo:
		b.custom_minimum_size = Vector2(300 if em_pe else 350, 190)
	b.name = "Opção %d" % (i + 1)
	b.set_meta("cor", cor)
	_pintar(b, false)
	var c := VBoxContainer.new()
	c.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, int(FOLGA))
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.alignment = BoxContainer.ALIGNMENT_CENTER
	c.add_theme_constant_override("separation", 4)
	b.add_child(c)
	if not item.is_empty():
		var icone := CelaDeItem.new("icone", ICONE)
		icone.mouse_filter = Control.MOUSE_FILTER_IGNORE
		icone.set_process_input(false)
		icone.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		icone.por(item)
		c.add_child(icone)
	for par: Array in [[titulo, 30, cor.lightened(0.2)], [tipo, 22, Estilo.TEXTO_FRACO]] + do_poder + linhas.map(func(l: String) -> Array: return [l, 24, Estilo.TEXTO]):
		var l := Estilo.rotulo(par[0], par[1], par[2])
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		c.add_child(l)
	if not item.is_empty():  # os últimos são o parágrafo das linhas e o "Se vestir"
		for n in linhas.size():
			c.get_child(c.get_child_count() - linhas.size() + n).set_meta("sai", SAI[n])
	b.tocado.connect(_tocou.bind(i))
	_fila.add_child(b)


## Todos os cartões com a altura do mais cheio. Se não cabem na tela, a letra e o ícone descem um pouco; nas peças, o que não
## couber assim sai do cartão, o mesmo em todos, e lê-se em "Ver tudo". Nada fica abaixo de `Estilo.MENOR`.
func _ajustar() -> void:
	if size.y < 10.0:
		return
	var cartoes := _fila.get_children()
	var filas := ceili(float(cartoes.size()) / _fila.columns)
	var cabe := (size.y - 24.0 - _altura(_titulo, Estilo.letra) - _altura(_sub, Estilo.letra) - 24.0 - (DO_FICAR if _ficar.visible else 0.0) - 14.0 * (filas - 1)) / filas
	var vezes := Estilo.letra
	var alto := _mais_alto(vezes)
	var saem: Array[String] = []
	if _ficar.visible:
		saem.assign(SAI)
	while alto > cabe and vezes > 0.7:
		if vezes - 0.05 < DA_PECA and not saem.is_empty():
			var fora: String = saem.pop_front()
			for b: Control in cartoes:
				for c: Control in b.get_child(0).get_children():
					c.visible = c.visible and c.get_meta("sai", "") != fora
			vezes = Estilo.letra
		else:
			vezes -= 0.05
		alto = _mais_alto(vezes)
	for b: Control in cartoes:
		b.custom_minimum_size.y = maxf(alto, minf(b.custom_minimum_size.y, cabe))
		for c: Control in b.get_child(0).get_children():
			if not c is Label and vezes < 1.0:
				c.custom_minimum_size = Vector2.ONE * ICONE_APERTADO
	Estilo.crescer(_fila, vezes)


func _mais_alto(vezes: float) -> float:
	var alto := 0.0
	for b: Control in _fila.get_children():
		var dentro := FOLGA * 2.0
		for c: Control in b.get_child(0).get_children():
			if c.visible:
				dentro += 4.0 + (_altura(c as Label, vezes) if c is Label else (ICONE if vezes >= 1.0 else ICONE_APERTADO))
		alto = maxf(alto, dentro)
	return alto


func _altura(l: Label, vezes: float) -> float:
	var cartao := l.get_parent().get_parent() as Control
	var larg := cartao.custom_minimum_size.x - FOLGA * 2.0 if cartao is Button else size.x * 0.8
	return l.get_theme_font("font").get_multiline_string_size(l.text, HORIZONTAL_ALIGNMENT_CENTER, larg, Estilo.letra_de(int(l.get_meta("letra_base")[1]), vezes)).y + 3.0


## Meio segundo de espera: o dedo que ainda batia não escolhe sem querer.
func _tocou(i: int) -> void:
	if Time.get_ticks_msec() - _aberto_em < 500 and not Robo.is_processing():
		return
	if _ficar.visible:
		_marcado = i
		for n in _fila.get_child_count():
			_pintar(_fila.get_child(n) as Button, n == i)
		_ficar.disabled = false
		_ver.disabled = false
		_ficar.text = "Ficar"
		Som.tocar("toque", -10.0)
		return
	_escolher(i)


func _pintar(b: Button, marcado: bool) -> void:
	var cor: Color = b.get_meta("cor")
	var s := Estilo.caixa(Color(0.2, 0.15, 0.1, 0.98) if marcado else Color(0.1, 0.09, 0.095, 0.97), Estilo.TEXTO if marcado else cor, 14, 8 if marcado else 4, 6)
	for e: String in ["normal", "hover", "pressed", "hover_pressed"]:
		b.add_theme_stylebox_override(e, s)


func _escolher(i: int) -> void:
	Som.tocar("vestir", -4.0)
	hide()
	escolheu.emit(i)
