class_name NoDaArvore
extends BotaoToque
## Um nó da árvore: habilidade redonda com o desenho do botão, variação e passiva em ficha, Caminho em ficha com faixa.
## Verde = escrito, âmbar = dá para escrever agora, cinza = falta alguma coisa. Embaixo, uma marca por grau.

const ESCRITO := Estilo.VERDE
const PODE := Color(1.0, 0.72, 0.28)
const LETRA := 22
const FECHADO := Color(0.44, 0.42, 0.42)

var id := ""
var tipo := ""
## Habilidade e Ultimate: o desenho do botão, em vez da ficha com o nome.
var redondo := false
var escolhido := false
var pode := false
var falta := ""
var grau := 0
var graus := 1


static func novo(qual: String) -> NoDaArvore:
	var n := NoDaArvore.new("")
	n.id = qual
	n.tipo = Arvore.item(qual)["tipo"]
	n.graus = int(Arvore.item(qual)["graus"])
	n.redondo = n.tipo in ["habilidade", "ultimate"]
	n.name = "Nó " + String(Arvore.item(qual)["nome"])
	for e: String in ["normal", "hover", "pressed", "hover_pressed"]:
		n.add_theme_stylebox_override(e, StyleBoxEmpty.new())
	n.size = Vector2(104, 104) if n.redondo else Vector2(156, 84)
	return n


func por(heroi: Heroi, pode_refazer: bool, marcado: bool) -> void:
	grau = heroi.grau(id)
	falta = heroi.falta_para(id, pode_refazer)
	pode = falta == ""
	escolhido = marcado
	queue_redraw()


func cor() -> Color:
	return ESCRITO if grau > 0 else (PODE if pode else FECHADO)


## Primeiro todos os retângulos, depois as letras: assim cada nó sai em dois ou três desenhos, e não em dez.
func _draw() -> void:
	var r := Rect2(Vector2.ZERO, size).grow(-4)
	var tom := cor()
	var fonte := ThemeDB.fallback_font
	if redondo:
		Caras.por(self, "%s-%d" % [id, 1 if grau > 0 else 0], r)
		draw_arc(size / 2.0, size.x / 2.0 - 5.0, 0, TAU, 48, Estilo.TEXTO if escolhido else tom, 7.0 if escolhido else 4.0, true)
	else:
		draw_rect(r, Color(tom.darkened(0.78), 0.96) if grau > 0 or pode else Color(0.11, 0.105, 0.11, 0.96))
		if tipo == "caminho":
			draw_rect(Rect2(r.position, Vector2(r.size.x, 9)), tom)
		draw_rect(r, Estilo.TEXTO if escolhido else tom, false, 6.0 if escolhido else 3.0)
	if graus > 1:
		for i in graus:
			var c := Vector2(size.x / 2.0 + (i - (graus - 1) / 2.0) * 20.0, size.y - (14.0 if not redondo else 4.0))
			draw_rect(Rect2(c - Vector2(8, 6), Vector2(16, 12)), Color(0.04, 0.04, 0.05))
			draw_rect(Rect2(c - Vector2(6, 4), Vector2(12, 8)), ESCRITO if i < grau else Color(0.36, 0.34, 0.33))
	if pode:  # sinal de mais: também se lê sem cor
		var p := Vector2(size.x - 14, 14)
		draw_rect(Rect2(p - Vector2(13, 13), Vector2(26, 26)), PODE)
		draw_rect(Rect2(p - Vector2(8, 2), Vector2(16, 4)), Color(0.1, 0.07, 0.03))
		draw_rect(Rect2(p - Vector2(2, 8), Vector2(4, 16)), Color(0.1, 0.07, 0.03))
	if not redondo:
		var linhas := _em_linhas(String(Arvore.item(id)["nome"]), fonte)
		var letra := Estilo.TEXTO if grau > 0 or pode else Color(0.72, 0.69, 0.66)
		for i in linhas.size():
			draw_string(fonte, Vector2(4, (size.y + 8.0) / 2.0 + (i - (linhas.size() - 1) / 2.0) * 25.0 - (5.0 if graus > 1 else 0.0)), linhas[i], HORIZONTAL_ALIGNMENT_CENTER, size.x - 8.0, LETRA, letra)


## O nome em uma ou duas linhas.
func _em_linhas(texto: String, fonte: Font) -> Array[String]:
	if fonte.get_string_size(texto, HORIZONTAL_ALIGNMENT_LEFT, -1, LETRA).x <= size.x - 26.0 or not " " in texto:
		return [texto]
	var palavras := texto.split(" ")
	var melhor: Array[String] = [texto]
	var menor := INF
	for i in range(1, palavras.size()):
		var a := " ".join(palavras.slice(0, i))
		var b := " ".join(palavras.slice(i))
		var larg := maxf(fonte.get_string_size(a, HORIZONTAL_ALIGNMENT_LEFT, -1, LETRA).x, fonte.get_string_size(b, HORIZONTAL_ALIGNMENT_LEFT, -1, LETRA).x)
		if larg < menor:
			menor = larg
			melhor = [a, b]
	return melhor
