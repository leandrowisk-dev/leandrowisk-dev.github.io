class_name Escolha
extends Control
## Cartões lado a lado: a peça do prêmio (uma de três) e o destino da cidade (tributo ou nomes). O jogo espera parado.

signal escolheu(qual: int)

var _titulo := Estilo.rotulo("", 40, Estilo.VERDE)
var _sub := Estilo.rotulo("", 25, Estilo.TEXTO_FRACO)
var _fila := GridContainer.new()
var _coluna := VBoxContainer.new()
var _aberto_em := 0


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
	hide()


func abrir_pecas(lugar: String, itens: Array, heroi: Heroi, cartao := "") -> void:
	if itens.all(func(i: Dictionary) -> bool: return i.has("elemento")) and itens.size() == 2:
		_abrir("Brasa ou geada?", "Fique com um cajado. O outro se perde")
	else:
		_abrir("Você tomou %s" % lugar, "Fique com uma peça" if cartao == "" else "%s.\nFique com uma peça" % cartao)
	for i in itens.size():
		var item: Dictionary = itens[i]
		var linhas := Itens.linhas(item)
		var no_alto := Ficha.mudancas(heroi, item).filter(func(m: Dictionary) -> bool: return Ficha.DE_ONDE.has(m["id"]))
		if not no_alto.is_empty():
			linhas.append("Se vestir: " + ", ".join(no_alto.map(func(m: Dictionary) -> String: return Ficha.mudanca_escrita(m))))
		_cartao(i, Itens.nome(item), Itens.grau(item), Itens.cor(item), linhas, item)


## Os nomes que deu pagam uma peça: ele diz para onde. A do corpo aparece ao lado, para comparar.
func abrir_encaixe(heroi: Heroi, raridade: String) -> void:
	var nome: String = Dados.tabela("pecas")["raridades"][raridade]["nome"]
	_abrir("Os nomes deram uma peça", "%s. Escolha para onde" % nome)
	_fila.columns = 2 if size.y > size.x else 3
	for i in Itens.ENCAIXES.size():
		var e := Itens.ENCAIXES[i]
		var tem: Variant = heroi.equipado.get(e)
		_cartao(i, TextosDosEventos.ENCAIXES[e], "No corpo: Poder %d" % int(tem["poder"]) if tem else "Nada no corpo", Color(String(Dados.tabela("pecas")["raridades"][raridade]["cor"])), [] as Array[String], {}, true)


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


## O que fazer neste Santuário. A última carta fecha sem fazer nada.
func abrir_santuario(opcoes: Array[String]) -> void:
	_abrir("Santuário", "O que fazer aqui?")
	for i in opcoes.size():
		var c: Array = TextosDoSantuario.CARTAO[opcoes[i]]
		_cartao(i, c[0], c[1], Estilo.VERDE, [] as Array[String], {}, true)
	_cartao(opcoes.size(), "Nada", "Voltar ao jogo", Estilo.BORDA, [] as Array[String], {}, true)


func _abrir(titulo: String, sub: String) -> void:
	_titulo.text = titulo
	_sub.text = sub
	for f in _fila.get_children():
		_fila.remove_child(f)
		f.queue_free()
	_fila.columns = 1 if size.y > size.x else 3
	_aberto_em = Time.get_ticks_msec()
	show()


func _cartao(i: int, titulo: String, tipo: String, cor: Color, linhas: Array[String], item := {}, baixo := false) -> void:
	var em_pe := size.y > size.x
	var b := FichaDoHeroi.botao("", 20, Vector2(600, 340 if not item.is_empty() else 250) if em_pe else Vector2(350 if not item.is_empty() else 450, 360))
	if linhas.size() >= 4:  # nome em duas linhas e quatro de texto
		b.custom_minimum_size.y += 56.0
	if baixo:
		b.custom_minimum_size = Vector2(300 if em_pe else 350, 190)
	b.name = "Opção %d" % (i + 1)
	for e: String in ["normal", "hover", "pressed", "hover_pressed"]:
		b.add_theme_stylebox_override(e, Estilo.caixa(Color(0.1, 0.09, 0.095, 0.97), cor, 14, 4, 6))
	var c := VBoxContainer.new()
	c.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 14)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.alignment = BoxContainer.ALIGNMENT_CENTER
	c.add_theme_constant_override("separation", 4)
	b.add_child(c)
	if not item.is_empty():
		var icone := CelaDeItem.new("icone", 88)
		icone.mouse_filter = Control.MOUSE_FILTER_IGNORE
		icone.set_process_input(false)
		icone.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		icone.por(item)
		c.add_child(icone)
	for par: Array in [[titulo, 30, cor.lightened(0.2)], [tipo, 22, Estilo.TEXTO_FRACO]] + linhas.map(func(l: String) -> Array: return [l, 24, Estilo.TEXTO]):
		var l := Estilo.rotulo(par[0], par[1], par[2])
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		c.add_child(l)
	b.tocado.connect(_tocou.bind(i))
	_fila.add_child(b)


## Meio segundo de espera: o dedo que ainda batia não escolhe sem querer.
func _tocou(i: int) -> void:
	if Time.get_ticks_msec() - _aberto_em < 500 and not Robo.is_processing():
		return
	Som.tocar("vestir", -4.0)
	hide()
	escolheu.emit(i)
