class_name NoDaArvore
extends BotaoToque
## Um nó da árvore. "pagina" = a habilidade na fila de cima; "ajuste" = a escolha pequena, em ficha; "transforma" = o cartão que muda a habilidade.
## Escrito: laje viva e um visto. Dá para escrever: um mais dourado. Falta algo: apagado. Por graus: um losango por grau.

const PODE := Color("ffd36a")
const ESCRITO := Estilo.VERDE

var id := ""
var forma := "ajuste"
var escolhido := false
var pode := false
var grau := 0
var graus := 1


static func novo(qual: String) -> NoDaArvore:
	var n := NoDaArvore.new("")
	n.id = qual
	n.graus = int(Arvore.item(qual)["graus"])
	n.forma = {"habilidade": "pagina", "ultimate": "pagina", "molde": "pagina", "ajuste": "ajuste"}.get(Arvore.item(qual)["tipo"], "transforma")
	n.name = "Nó " + String(Arvore.item(qual)["nome"])
	return n


func por(heroi: Heroi, pode_refazer: bool, marcado: bool, aberta := false) -> void:
	grau = heroi.grau(id)
	pode = heroi.falta_para(id, pode_refazer) == ""
	escolhido = marcado
	Estilo.vestir(self, aberta if forma == "pagina" else grau > 0)
	queue_redraw()


func _draw() -> void:
	var aceso := grau > 0 or pode
	var cor := Estilo.ABA_ABERTA if grau > 0 else (Estilo.TEXTO if pode else Estilo.APAGADO)
	var nome: String = Arvore.item(id)["nome"]
	if escolhido and forma != "pagina":
		Estilo.moldura("escolhida").por(get_canvas_item(), Rect2(Vector2.ZERO, size).grow(5.0))
	match forma:
		"pagina":
			var lado := minf(size.y - 6.0, 68.0)
			Caras.por(self, "%s-%d" % [id, 1 if grau > 0 else 0], Rect2(6, (size.y - lado) / 2.0, lado, lado))
			_escrever(nome, Rect2(lado + 12.0, 0, size.x - lado - 22.0, size.y), 24, cor, false)
		"ajuste":
			Folhas.no_meio(self, "luta", "s_" + PaginasDaArvore.sinal(id), Vector2(33, size.y / 2.0), 32.0, Estilo.VERDE if grau > 0 else cor)
			# em ficha baixa só cabe o nome; o cartão ao lado diz o que faz
			var cabe := size.y >= Estilo.degrau(23) + 38.0
			_escrever(nome, Rect2(60, 5 if cabe else 0, size.x - (92.0 if pode else 68.0), size.y * (0.55 if cabe else 1.0)), 23, cor, false)
			var sub := PaginasDaArvore.palavra(id) if cabe else ""
			if cabe:
				draw_string(Estilo.texto(), Vector2(60, size.y - 13.0), sub, HORIZONTAL_ALIGNMENT_LEFT, -1, 20, Estilo.TEXTO_FRACO if aceso else Estilo.APAGADO)
				var x := 72.0 + Estilo.texto().get_string_size(sub, HORIZONTAL_ALIGNMENT_LEFT, -1, 20).x
				_graus(Vector2(x, size.y - 20.0))
		_:
			var lado := clampf(size.y - 72.0, 40.0, 84.0)
			var meio := Vector2(size.x / 2.0, 8.0 + lado / 2.0)
			Folhas.no_meio(self, "luta", "suprema", meio, lado * 1.1, Color.WHITE if aceso else Color(0.6, 0.6, 0.6))
			Folhas.no_meio(self, "luta", "s_" + PaginasDaArvore.sinal(id), meio, lado * 0.46, Estilo.VERDE if grau > 0 else cor)
			_escrever(nome, Rect2(8, lado + 8.0, size.x - 16.0, 32), 24, cor, true)
			var sub := PaginasDaArvore.palavra(id)
			draw_string(Estilo.texto(), Vector2(0, lado + 61.0), sub, HORIZONTAL_ALIGNMENT_CENTER, size.x, 20, Estilo.TEXTO_FRACO if aceso else Estilo.APAGADO)
	if grau >= graus and forma != "pagina":
		Folhas.no_meio(self, "luta", "s_certo", Vector2(size.x - 22.0, size.y - 20.0), 24.0, Estilo.VERDE)
	elif pode:
		var p := Vector2(size.x - 17.0, 17.0)
		Folhas.no_meio(self, "luta", "conta", p, 30.0, PODE)
		Folhas.no_meio(self, "luta", "s_mais", p, 18.0, PODE)


func _graus(onde: Vector2) -> void:
	if graus < 2:
		return
	for i in graus:
		Folhas.no_meio(self, "luta", "s_losango", onde + Vector2(i * 17.0, 0), 16.0, ESCRITO if i < grau else Color("565c60"))


func _escrever(t: String, r: Rect2, tam: int, cor: Color, meio: bool) -> void:
	var letra := Estilo.degrau(tam)
	while letra > 20 and Estilo.titulo().get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, letra).x > r.size.x:
		letra = Estilo.menor_que(letra)
	var linhas: Array[String] = [t]
	if Estilo.titulo().get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, letra).x > r.size.x and r.size.y > 50.0 and " " in t:
		var corte := t.rfind(" ")
		linhas = [t.left(corte), t.substr(corte + 1)]
	for i in linhas.size():
		var y := r.get_center().y + letra * 0.34 + (i - (linhas.size() - 1) / 2.0) * letra * 1.05
		for passo: Array in [[Vector2(0, 2), Color(0, 0, 0, 0.7)], [Vector2.ZERO, cor]]:
			draw_string(Estilo.titulo(), Vector2(r.position.x, y) + (passo[0] as Vector2), linhas[i], HORIZONTAL_ALIGNMENT_CENTER if meio else HORIZONTAL_ALIGNMENT_LEFT, r.size.x, letra, passo[1])
