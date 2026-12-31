class_name Estilo
extends RefCounted
## O Relicário num lugar só: cores, letras, molduras e estados. Medidas e porquês em `../../interface/guia.md`.

const FUNDO := Color(0.03, 0.036, 0.038, 0.86)
const FUNDO_CLARO := Color(0.12, 0.13, 0.13, 0.92)
const BORDA := Color("a9b0ad")
const TEXTO := Color("f0e6d0")
const TEXTO_FRACO := Color("c2b7a2")
const ABA_PARADA := Color("b9ad97")
const ABA_ABERTA := Color("fff4dc")
## Sobre o lacre de cera.
const DO_LACRE := Color("f7ead2")
const CALOR := Color("ff9a5a")
const VIDA := Color("c4201c")
const VIDA_BAIXA := Color("ff7a62")
const PIOR := Color("ff9c86")
const MANA := Color("2360d8")
const ESCUDO := Color(0.88, 0.9, 0.96)
## O que está escolhido, aberto, aceso ou acontece: ouro velho, igual para todas as classes.
const DESTAQUE := Color("e2b866")
## A quina de vela nos cantos do que está escolhido.
const QUINA := Color("ffd9a0")
## Melhor do que o que ele tem, feito, certo. Sempre com a seta ou o certo ao lado.
const MELHOR := Color("c2de5c")
const OURO := Color("ffcf5a")
const AVISO := Color("ffd36a")
const FERRO := Color("c4d2d8")
const APAGADO := Color("968c7c")
const RARIDADES := {"comum": Color.WHITE, "magico": Color("6fa8ff"), "raro": Color("ffd84a"), "lendario": Color("ff8a2a")}
## Lendário em texto corrido.
const LENDARIO_ESCRITO := Color("ff9d45")

## O tamanho mínimo da casa: nenhum texto de `rotulo`, botão ou peça fica abaixo disto (os nomes no mapa e nos botões
## da luta são desenho, e ainda não). Num celular de 740 pontos de largura são 9,5 pontos.
## O que não cabe arruma-se: `Rolo`, "Ver tudo", outra linha. Não se encolhe.
const MENOR := 20

## Os tamanhos de letra que existem. Cada um ocupa na placa uma folha inteira por fonte e por contorno, por poucas letras que mostre:
## com um tamanho para cada caso eram 55 folhas e 14 MB. O que se pede vai ao mais perto.
const DEGRAUS: Array[int] = [20, 22, 24, 27, 30, 34, 40, 46]

static var _caixas: Dictionary = {}


## A luz da classe de quem joga. Só no que é dele: o caminho comprado, a Suprema pronta, o aro no chão, a seta do minimapa.
## Nunca num botão comum, num texto comum ou numa raridade.
static func luz() -> Color:
	return Color(String(Classe.atual()["cara"]["luz"]))


## A mesma, clara: a que se usa em letra e em traço fino.
static func luz_clara() -> Color:
	return Color(String(Classe.atual()["cara"]["clara"]))


## Letra maior (opção): tudo o que nasce de `rotulo`, `por_letra` e `corpo` cresce com isto.
static var letra := 1.0


static func corpo(tamanho: int) -> int:
	return letra_de(tamanho, letra)


static func letra_de(base: int, vezes: float) -> int:
	return degrau(base * vezes)


## O tamanho que existe mais perto deste; a meio, o maior.
static func degrau(quer: float) -> int:
	var melhor := DEGRAUS[0]
	for d in DEGRAUS:
		if absf(d - quer) <= absf(melhor - quer):
			melhor = d
	return melhor


## O degrau abaixo deste, ou o mais pequeno que há.
static func menor_que(letra_de_agora: int) -> int:
	var saida := DEGRAUS[0]
	for d in DEGRAUS:
		if d < letra_de_agora:
			saida = d
	return saida


## Dá a um rótulo ou botão a letra de base `tamanho`, e lembra-a para `crescer`.
static func por_letra(c: Control, tamanho: int, qual := "font_size") -> void:
	c.set_meta("letra_base", [qual, tamanho])
	c.add_theme_font_size_override(qual, corpo(tamanho))


## A letra de um texto desenhado à mão: a de agora, ou a maior que cabe em `largura`.
static func que_caiba(o_texto: String, tamanho: int, largura: float, fonte := texto()) -> int:
	var saida := corpo(tamanho)
	while saida > MENOR and fonte.get_string_size(o_texto, HORIZONTAL_ALIGNMENT_LEFT, -1, saida).x > largura:
		saida = menor_que(saida)
	return saida


## Refaz as letras de tudo o que está debaixo de `no`. `vezes` = quanto, quando a tela não aguenta a letra inteira.
## Meta `letra_teto` num nó: dali para baixo a letra não cresce mais do que isso.
static func crescer(no: Node, vezes := letra) -> void:
	vezes = minf(vezes, no.get_meta("letra_teto", vezes))
	if no is LinhasDaPeca:
		(no as LinhasDaPeca)._medir()
	if no.has_meta("letra_base"):
		var base: Array = no.get_meta("letra_base")
		(no as Control).add_theme_font_size_override(base[0], letra_de(int(base[1]), vezes))
		if no is Button and (no as Button).autowrap_mode == TextServer.AUTOWRAP_OFF:
			caber(no as Button, vezes)
	for filho in no.get_children():
		crescer(filho, vezes)


## Encolhe a letra de um botão de largura certa até o texto caber (nunca corta).
static func caber(b: Button, vezes := letra) -> void:
	if not b.has_meta("letra_base") or b.size.x < 20.0:
		return
	var margem := b.get_theme_stylebox("normal").get_minimum_size().x + 4.0
	var tamanho := letra_de(int(b.get_meta("letra_base")[1]), vezes)
	var fonte := b.get_theme_font("font")
	while tamanho > MENOR and fonte.get_multiline_string_size(b.text, HORIZONTAL_ALIGNMENT_LEFT, -1, tamanho).x > b.size.x - margem:
		tamanho = menor_que(tamanho)
	if b.get_theme_font_size("font_size") != tamanho:
		b.add_theme_font_size_override("font_size", tamanho)


static var _letras: Dictionary = {}


## IM Fell: nomes, abas e botões. O ficheiro vem sem algarismos: os números saem em Alegreya Sans, sozinhos.
static func titulo() -> Font:
	return _letra("relicario-titulo", "AlegreyaSans-800")


## Alegreya Sans 800: todo número que se compara.
static func numero() -> Font:
	return _letra("AlegreyaSans-800")


static func texto() -> Font:
	return _letra("AlegreyaSans-700")


static func _letra(ficheiro: String, reserva := "") -> Font:
	if not _letras.has(ficheiro):
		var f := FontVariation.new()
		f.base_font = load("res://interface/letras/%s.ttf" % ficheiro)
		f.opentype_features = {TextServerManager.get_primary_interface().name_to_tag("lnum"): 1}  # algarismos todos da mesma altura
		f.spacing_space = 1  # o espaço destas letras é curto: em tela pequena as palavras encostavam
		if reserva != "":
			f.fallbacks = [_letra(reserva)] as Array[Font]
		_letras[ficheiro] = f
	return _letras[ficheiro]


## O tema do jogo inteiro. Muda o de fábrica: vale também dentro de cada `CanvasLayer`, sem ninguém ter de o pendurar.
static func vestir_o_jogo() -> void:
	var t := ThemeDB.get_default_theme()
	t.default_font = texto()
	t.default_font_size = 22
	ThemeDB.fallback_font = texto()
	for par: Array in [["Titulo", titulo()], ["Numero", numero()]]:
		t.set_type_variation(par[0], "Label")
		t.set_font("font", par[0], par[1])
	t.set_font("font", "Button", titulo())
	t.set_font_size("font_size", "Button", 27)
	t.set_stylebox("focus", "Button", StyleBoxEmpty.new())
	var estados := {"normal": "normal", "hover": "normal", "pressed": "tocada", "hover_pressed": "tocada", "disabled": "fechada"}
	for e: String in estados:
		t.set_stylebox(e, "Button", moldura(estados[e], 6.0))
	for e: String in ["font_color", "font_hover_color", "font_pressed_color", "font_hover_pressed_color"]:
		t.set_color(e, "Button", TEXTO)
	t.set_color("font_disabled_color", "Button", APAGADO)
	t.set_color("font_color", "Label", TEXTO)


## As molduras, pelo nome: "grossa" (o cartão em foco), "fina", "fio", e as lajes "normal", "tocada", "fechada", "viva", "escolhida".
static func moldura(qual: String, folga := 0.0) -> CaixaRelicario:
	var chave := "%s %s" % [qual, folga]
	if not _caixas.has(chave):
		match qual:
			"grossa":
				_caixas[chave] = CaixaRelicario.nova("moldura_grossa", Vector2(80, 80), folga, 6.0, "chapa.jpg")
			"fina":
				_caixas[chave] = CaixaRelicario.nova("moldura_fina", Vector2(56, 56), folga, 4.0, "chapa.jpg")
			"fio":
				_caixas[chave] = CaixaRelicario.nova("moldura_fio", Vector2(28, 28), folga, 3.0, "chapa.jpg")
			"fio_vazio":
				_caixas[chave] = CaixaRelicario.nova("moldura_fio", Vector2(28, 28), folga, 3.0)
			"fina_vazia":
				_caixas[chave] = CaixaRelicario.nova("moldura_fina", Vector2(56, 56), folga, 4.0)
			"cantos":
				_caixas[chave] = CaixaRelicario.nova("cantos", Vector2(90, 90), folga, 10.0)
			_:
				_caixas[chave] = CaixaRelicario.nova("laje_" + qual, Vector2(46, 46), folga)
	return _caixas[chave]


## Veste um botão. `osso` = a ação da tela, um por tela, num lacre de cera; `viva` = escolha ligada.
static func vestir(b: Button, viva := false, osso := false) -> void:
	var nomes := {"normal": "viva" if viva else "normal", "pressed": "tocada", "disabled": "fechada"}
	for e: String in ["normal", "hover", "pressed", "hover_pressed", "disabled"]:
		var n: String = nomes.get(e, nomes["normal" if e == "hover" else "pressed"])
		b.add_theme_stylebox_override(e, _de_osso(n) if osso else moldura(n, 6.0))
	var cor := DO_LACRE if osso else (ABA_ABERTA if viva else TEXTO)
	for e: String in ["font_color", "font_hover_color", "font_pressed_color", "font_hover_pressed_color"]:
		b.add_theme_color_override(e, cor)
	b.add_theme_color_override("font_disabled_color", APAGADO)


## Botão pequeno que não é a ação da tela: o ferro, o sinal e o nome na letra de ler.
static func de_oficio(b: Button, sinal: String) -> void:
	b.add_theme_font_override("font", texto())
	b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	for e: String in ["normal", "hover", "pressed", "hover_pressed", "disabled"]:
		var c := b.get_theme_stylebox(e).duplicate() as StyleBox
		c.content_margin_left = 44.0
		c.content_margin_right = 8.0
		b.add_theme_stylebox_override(e, c)
	b.draw.connect(func() -> void: Folhas.no_meio(b, "luta", "s_" + sinal, Vector2(28, b.size.y / 2.0), 25.0, TEXTO if not b.disabled else APAGADO))


## Aba do alto: só o nome, na letra dos títulos; a aberta leva o risco de ouro. Não é um botão de ferro: não decide nada.
static func vestir_aba(b: Button, aberta: bool) -> void:
	if not _caixas.has("aba"):
		_caixas["aba"] = RiscoDaAba.new()
		_caixas["aba parada"] = StyleBoxEmpty.new()
		(_caixas["aba parada"] as StyleBox).set_content_margin_all(4.0)
	for e: String in ["normal", "hover", "pressed", "hover_pressed", "disabled"]:
		b.add_theme_stylebox_override(e, _caixas["aba" if aberta else "aba parada"])
	for e: String in ["font_color", "font_hover_color", "font_pressed_color", "font_hover_pressed_color"]:
		b.add_theme_color_override(e, ABA_ABERTA if aberta else ABA_PARADA)
	b.add_theme_constant_override("outline_size", 6)
	b.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.75))


static func _de_osso(qual: String) -> CaixaRelicario:
	if not _caixas.has("osso " + qual):
		var c := CaixaRelicario.nova("osso_" + qual, Vector2(150, 70), 0.0)
		c.content_margin_left = 52.0  # os sinetes das pontas
		c.content_margin_right = 52.0
		_caixas["osso " + qual] = c
	return _caixas["osso " + qual]


## A parede da cripta atrás de toda tela cheia.
static func veludo() -> Control:
	var v := Control.new()
	v.name = "Veludo"
	v.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.draw.connect(func() -> void:
		var t := Folhas.imagem("veludo.jpg")
		var e := maxf(v.size.x / t.get_width(), v.size.y / t.get_height())
		var lado := v.size / e
		v.draw_texture_rect_region(t, Rect2(Vector2.ZERO, v.size), Rect2((t.get_size() - lado) / 2.0, lado)))
	return v


static func rotulo(o_texto: String, tamanho: int, cor := TEXTO) -> Label:
	var l := Label.new()
	l.text = o_texto
	por_letra(l, tamanho)
	l.add_theme_color_override("font_color", cor)
	l.add_theme_color_override("font_outline_color", Color(0.02, 0.02, 0.025, 0.92))
	l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.9))
	l.add_theme_constant_override("shadow_offset_x", 0)
	l.add_theme_constant_override("shadow_outline_size", 0)  # com contorno a sombra pedia outra folha de letras: um desenho a mais por rótulo
	l.add_theme_constant_override("shadow_offset_y", 2)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l


## O mesmo, na letra dos títulos.
static func nome(o_texto: String, tamanho: int, cor := TEXTO) -> Label:
	var l := rotulo(o_texto, tamanho, cor)
	l.theme_type_variation = &"Titulo"
	return l


## Um frasco de gargalo curto: o corpo redondo, visto de frente.
static func frasco(c: Vector2, r: float) -> PackedVector2Array:
	var p := PackedVector2Array()
	for i in 25:  # da beira direita do gargalo, por baixo, até a esquerda
		p.append(c + Vector2.UP.rotated(0.42 + (TAU - 0.84) * i / 24.0) * r * 0.78 + Vector2(0, r * 0.22))
	p.append(c + Vector2(-0.3, -1.0) * r)
	p.append(c + Vector2(0.3, -1.0) * r)
	return p


## Contorno de uma chama.
static func chama(c: Vector2, r: float) -> PackedVector2Array:
	var p := PackedVector2Array()
	for v: Vector2 in [Vector2(0.05, -1.15), Vector2(0.4, -0.55), Vector2(0.75, -0.05), Vector2(0.78, 0.4), Vector2(0.45, 0.8), Vector2(0, 0.92),
			Vector2(-0.45, 0.8), Vector2(-0.78, 0.4), Vector2(-0.7, -0.05), Vector2(-0.42, -0.3), Vector2(-0.22, -0.7)]:
		p.append(c + v * r)
	return p
