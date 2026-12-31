class_name Cartao
extends RefCounted
## As linhas de que se fazem os cartões do mapa, das missões e das lojas: crânios de perigo, prêmio com o seu sinal.

const BRASA := Color("ff8a4a")
const VELA := Color("ffd98a")


## Sinal e texto numa linha. `peca` = símbolo da folha da luta.
static func linha(peca: String, texto: String, cor := Estilo.TEXTO, letra := 24, cor_do_texto := Estilo.TEXTO) -> HBoxContainer:
	var h := HBoxContainer.new()
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	h.add_theme_constant_override("separation", 11)
	h.add_child(sinal(peca, cor, letra + 6.0))
	var l := Estilo.rotulo(texto, letra, cor_do_texto)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(l)
	return h


static func sinal(peca: String, cor: Color, lado: float) -> Control:
	var s := Control.new()
	s.custom_minimum_size = Vector2(lado, lado)
	s.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	s.mouse_filter = Control.MOUSE_FILTER_IGNORE
	s.draw.connect(func() -> void: Folhas.no_meio(s, "luta", "s_" + peca, s.size / 2.0, lado, cor))
	return s


## O perigo, de 1 a 5 lâminas cruzadas.
static func perigo(quantos: int) -> Control:
	var c := _livre(32.0)
	c.name = "Perigo %d" % quantos
	c.draw.connect(func() -> void:
		c.draw_string(Estilo.texto(), Vector2(0, 24), "Perigo", HORIZONTAL_ALIGNMENT_LEFT, -1, 24, Estilo.TEXTO_FRACO)
		var passo := minf(36.0, (c.size.x - 90.0) / 5.0)
		for i in 5:
			Folhas.no_meio(c, "luta", "s_laminas", Vector2(c.size.x - passo * (4.5 - i), 16), 30.0, BRASA if i < quantos else Color("4a4f52")))
	return c


static func meio(l: Label) -> Label:
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	return quebra(l)


## A largura mínima evita que o texto se meça letra a letra antes de ter lugar.
static func quebra(l: Label) -> Label:
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size.x = 200.0
	return l


static func esvaziar(c: Node) -> void:
	for f in c.get_children():
		c.remove_child(f)
		f.queue_free()


## Tinta na folha. `lado`: -1 começa ali, 0 ao meio, 1 acaba ali. Encolhe até caber, nunca abaixo da letra menor. Devolve a largura.
static func tinta(em: CanvasItem, texto: String, onde: Vector2, lado: int, tam: int, fonte: Font, cor: Color, cabe: float) -> float:
	tam = mini(Estilo.corpo(tam), 36)
	while tam > Estilo.MENOR and fonte.get_string_size(texto, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x > cabe:
		tam -= 1
	var larg := fonte.get_string_size(texto, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x
	em.draw_string(fonte, onde - Vector2(larg * (0.0 if lado < 0 else (0.5 if lado == 0 else 1.0)), 0), texto, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, cor)
	return larg


static func _livre(alto: float) -> Control:
	var c := Control.new()
	c.custom_minimum_size.y = alto
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return c
