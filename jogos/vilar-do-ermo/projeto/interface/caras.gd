class_name Caras
extends SubViewport
## Folha com as caras dos botões, contas e molduras, desenhada uma vez ao abrir o jogo.
## Círculo, arco e texto custam um desenho cada um na placa de vídeo; tirados todos da mesma folha,
## os botões e o terço inteiros saem num desenho só.

const CELULA := 200.0
const COLUNAS := 6
const PECAS: Array[String] = ["atacar-1", "atacar-0", "corpo-11", "corpo-10", "corpo-01", "corpo-00",
	"avancar-1", "avancar-0", "estalar-1", "estalar-0", "cortejo-1", "cortejo-0",
	"conta-1", "conta-0", "chama-1", "chama-0", "avancar-t", "estalar-t", "cortejo-t"]
const NOMES := {"atacar": "Atacar", "corpo": "Corpo", "avancar": "Avançar", "estalar": "Estalar", "cortejo": "Cortejo"}
const CORES := {"atacar": Color(0.96, 0.84, 0.62), "corpo": Estilo.VERDE, "avancar": Color(0.62, 0.8, 1.0),
	"estalar": Color(0.62, 0.8, 1.0), "cortejo": Color(0.62, 0.8, 1.0)}
const FURO := Color(0.12, 0.11, 0.12)

static var atual: Caras


func _init() -> void:
	size = Vector2i(roundi(CELULA) * COLUNAS, roundi(CELULA) * ceili(PECAS.size() / float(COLUNAS)))
	transparent_bg = true
	disable_3d = true
	render_target_update_mode = SubViewport.UPDATE_ONCE
	var mesa := Node2D.new()
	mesa.draw.connect(_desenhar.bind(mesa))
	add_child(mesa)


func _enter_tree() -> void:
	atual = self


func _exit_tree() -> void:
	if atual == self:
		atual = null


## Põe a peça no lugar pedido. Quem chama está no próprio `_draw`.
static func por(em: CanvasItem, peca: String, onde: Rect2, cor := Color.WHITE) -> void:
	if atual == null:
		return
	var i := PECAS.find(peca)
	em.draw_texture_rect_region(atual.get_texture(), onde, Rect2(Vector2(i % COLUNAS, floori(float(i) / COLUNAS)) * CELULA, Vector2(CELULA, CELULA)), cor)


func _desenhar(em: Node2D) -> void:
	for i in PECAS.size():
		var canto := Vector2(i % COLUNAS, floori(float(i) / COLUNAS)) * CELULA
		var partes := PECAS[i].split("-")
		var meio := canto + Vector2(CELULA, CELULA) / 2.0
		match partes[0]:
			"conta":
				em.draw_circle(meio, 92.0, Color(0.05, 0.05, 0.06, 0.9), true, -1.0, true)
				if partes[1] == "1":
					em.draw_circle(meio, 74.0, Estilo.VERDE, true, -1.0, true)
					em.draw_circle(meio + Vector2(-25, -25), 25.0, Color(1, 1, 1, 0.65), true, -1.0, true)
				else:
					em.draw_arc(meio, 66.0, 0, TAU, 48, Color(0.6, 0.55, 0.47), 17.0, true)
			"chama":
				var viva := partes[1] == "1"
				em.draw_circle(meio, 94.0, Estilo.FUNDO, true, -1.0, true)
				em.draw_arc(meio, 90.0, 0, TAU, 64, Estilo.BORDA if viva else Estilo.CALOR_BAIXO, 9.0, true)
				em.draw_colored_polygon(Estilo.chama(meio + Vector2(0, 3), 62.0), Estilo.CALOR if viva else Estilo.CALOR_BAIXO)
			_:
				_botao(em, canto, partes[0], partes[1])


func _botao(em: Node2D, canto: Vector2, acao: String, estado: String) -> void:
	var aceso := "1" in estado
	var tom: Color = CORES[acao] if aceso else Estilo.APAGADO
	var meio := canto + Vector2(CELULA, CELULA) / 2.0
	em.draw_circle(meio, 97.0, Color(Estilo.FUNDO_CLARO, 0.9) if aceso else Color(0.1, 0.1, 0.11, 0.62), true, -1.0, true)
	em.draw_arc(meio, 95.0, 0, TAU, 72, CORES[acao] if aceso else Color(0.4, 0.39, 0.38, 0.6), 7.0 if aceso else 4.0, true)
	if estado == "t":  # ainda não aprendeu: só o nível em que abre
		var letras := ThemeDB.fallback_font
		em.draw_string(letras, canto + Vector2(0, CELULA * 0.52), "Nv %d" % int(Dados.tabela("rpg")["habilidades"][acao]["nivel"]), HORIZONTAL_ALIGNMENT_CENTER, CELULA, 52, Estilo.TEXTO_FRACO)
		em.draw_string(letras, canto + Vector2(0, CELULA * 0.74), NOMES[acao], HORIZONTAL_ALIGNMENT_CENTER, CELULA, 32, Estilo.APAGADO)
		return
	var u := CELULA / 100.0
	var c := canto + Vector2(CELULA / 2.0, CELULA * 0.38)
	match acao:
		"atacar":  # báculo descendo e o arco do golpe
			em.draw_line(c + Vector2(-17, 15) * u, c + Vector2(11, -11) * u, tom, 5.0 * u, true)
			em.draw_circle(c + Vector2(14, -14) * u, 7.0 * u, tom, true, -1.0, true)
			em.draw_arc(c + Vector2(-8, 8) * u, 31.0 * u, -0.35, 0.75, 14, tom, 3.5 * u, true)
		"corpo":  # caveira subindo (toque) e chama (segurar): cada uma acende se servir
			_caveira(em, c + Vector2(-13, 0) * u, u * 0.95, Estilo.VERDE if estado[0] == "1" else Estilo.APAGADO)
			em.draw_colored_polygon(Estilo.chama(c + Vector2(20, 0) * u, 14.0 * u), Estilo.CALOR if estado[1] == "1" else Estilo.APAGADO)
			em.draw_colored_polygon(Estilo.chama(c + Vector2(20, 5) * u, 6.5 * u), Color(FURO, 0.85))
		"avancar":  # três pontas para a frente
			for x: float in [-16.0, 0.0, 16.0]:
				em.draw_polyline([c + Vector2(x - 6, -13) * u, c + Vector2(x + 7, 0) * u, c + Vector2(x - 6, 13) * u], tom, 5.0 * u, true)
		"estalar":  # caveira em pedaços
			_caveira(em, c, u * 0.8, tom)
			for i in 8:
				var d := Vector2.RIGHT.rotated(TAU * i / 8.0 + 0.2)
				em.draw_line(c + d * 17.0 * u, c + d * (25.0 if i % 2 else 21.0) * u, tom, 3.5 * u, true)
		"cortejo":  # três caveiras
			_caveira(em, c + Vector2(-19, 4) * u, u * 0.62, tom)
			_caveira(em, c + Vector2(19, 4) * u, u * 0.62, tom)
			_caveira(em, c + Vector2(0, -3) * u, u * 0.85, tom)
	var fonte := ThemeDB.fallback_font
	var letra := 36 if acao in ["atacar", "corpo"] else 38
	var onde := canto + Vector2(0, CELULA * 0.78)
	em.draw_string_outline(fonte, onde, NOMES[acao], HORIZONTAL_ALIGNMENT_CENTER, CELULA, letra, 10, Color(0.03, 0.03, 0.04, 0.8))
	em.draw_string(fonte, onde, NOMES[acao], HORIZONTAL_ALIGNMENT_CENTER, CELULA, letra, Estilo.TEXTO if aceso else Estilo.APAGADO)


func _caveira(em: Node2D, c: Vector2, u: float, tom: Color) -> void:
	em.draw_circle(c + Vector2(0, -4) * u, 13.0 * u, tom, true, -1.0, true)
	em.draw_rect(Rect2(c + Vector2(-7, 4) * u, Vector2(14, 9) * u), tom)
	for x: float in [-5.0, 5.0]:
		em.draw_circle(c + Vector2(x, -3) * u, 3.6 * u, FURO, true, -1.0, true)
	em.draw_line(c + Vector2(0, 8) * u, c + Vector2(0, 13) * u, FURO, 1.8 * u)
