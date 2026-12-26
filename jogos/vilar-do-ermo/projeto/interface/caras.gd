class_name Caras
extends SubViewport
## Folha com as caras dos botões, contas e molduras, desenhada uma vez ao abrir o jogo.
## Círculo, arco e texto custam um desenho cada um na placa de vídeo; tirados todos da mesma folha,
## os botões e o terço inteiros saem num desenho só.

const CELULA := 200.0
const COLUNAS := 6
const FIXAS: Array[String] = ["atacar-1", "atacar-0", "corpo-11", "corpo-10", "corpo-01", "corpo-00", "conta-1", "conta-0", "vida-1", "vida-0", "esquivar-1", "esquivar-0", "beber-1", "beber-0"]
const NOMES := {"atacar": "Atacar", "corpo": "Corpo", "esquivar": "Esquiva", "beber": "Poção"}
const CORES := {"atacar": Color(0.96, 0.84, 0.62), "corpo": Estilo.VERDE, "esquivar": Color(0.8, 0.86, 0.9), "beber": Color(1.0, 0.45, 0.4)}
const COR_DA_ULTIMATE := Color(1.0, 0.66, 0.26)
const COR_DE_HABILIDADE := Color(0.62, 0.8, 1.0)
const FURO := Color(0.12, 0.11, 0.12)

static var atual: Caras
## As fixas e, de cada habilidade da classe, a acesa, a apagada e a trancada.
static var pecas: Array[String] = []


func _init() -> void:
	Dados.imagem(Classe.atual()["beber"]["icone"])  # lida já, e não no primeiro quadro do jogo
	pecas = FIXAS.duplicate()
	for e: String in Dados.tabela("elementos")["estados"]:
		pecas.append("estado-" + e)
	for h in Classe.do_jogo(Classe.atual()):
		pecas.append_array(["%s-1" % h, "%s-0" % h, "%s-t" % h])
	size = Vector2i(roundi(CELULA) * COLUNAS, roundi(CELULA) * ceili(pecas.size() / float(COLUNAS)))
	transparent_bg = true
	disable_3d = true
	render_target_update_mode = SubViewport.UPDATE_ONCE
	var mesa := Node2D.new()
	mesa.draw.connect(_desenhar.bind(mesa))
	add_child(mesa)


static func nome(acao: String) -> String:
	return NOMES[acao] if NOMES.has(acao) else Classe.atual()["habilidades"][acao]["curto"]


static func cor(acao: String) -> Color:
	return COR_DA_ULTIMATE if acao == Classe.atual()["ultimate"]["habilidade"] else CORES.get(acao, COR_DE_HABILIDADE)


func _enter_tree() -> void:
	atual = self


func _exit_tree() -> void:
	if atual == self:
		atual = null


## Põe a peça no lugar pedido. Quem chama está no próprio `_draw`.
static func por(em: CanvasItem, peca: String, onde: Rect2, cor := Color.WHITE) -> void:
	if atual == null:
		return
	var i := pecas.find(peca)
	em.draw_texture_rect_region(atual.get_texture(), onde, Rect2(Vector2(i % COLUNAS, floori(float(i) / COLUNAS)) * CELULA, Vector2(CELULA, CELULA)), cor)


func _desenhar(em: Node2D) -> void:
	for i in pecas.size():
		var canto := Vector2(i % COLUNAS, floori(float(i) / COLUNAS)) * CELULA
		var partes := pecas[i].split("-")
		var meio := canto + Vector2(CELULA, CELULA) / 2.0
		match partes[0]:
			"conta":
				em.draw_circle(meio, 92.0, Color(0.05, 0.05, 0.06, 0.9), true, -1.0, true)
				if partes[1] == "1":
					em.draw_circle(meio, 74.0, Estilo.VERDE, true, -1.0, true)
					em.draw_circle(meio + Vector2(-25, -25), 25.0, Color(1, 1, 1, 0.65), true, -1.0, true)
				else:
					em.draw_arc(meio, 66.0, 0, TAU, 48, Color(0.6, 0.55, 0.47), 17.0, true)
			"estado":
				_estado(em, meio, partes[1])
			"vida":
				var viva := partes[1] == "1"
				em.draw_circle(meio, 94.0, Estilo.FUNDO, true, -1.0, true)
				em.draw_arc(meio, 90.0, 0, TAU, 64, Estilo.BORDA if viva else Estilo.VIDA_BAIXA, 9.0, true)
				_coracao(em, meio, 58.0, Estilo.VIDA.lightened(0.1) if viva else Estilo.VIDA_BAIXA)
			_:
				_botao(em, canto, partes[0], partes[1])


const DOS_ESTADOS := {"queimadura": Color(1.0, 0.6, 0.2), "lentidao": Color(0.62, 0.82, 1.0), "atordoamento": Color(1.0, 0.9, 0.5), "vulneravel": Color(1.0, 0.5, 0.45),
	"sangramento": Color(0.97, 0.95, 0.88), "congelamento": Color(0.86, 0.95, 1.0)}


## Chama, floco de seis pontas, espiral e escudo partido: cada estado tem a sua forma.
func _estado(em: Node2D, c: Vector2, qual: String) -> void:
	var cor: Color = DOS_ESTADOS[qual]
	em.draw_circle(c, 94.0, Color(0.05, 0.05, 0.06, 0.88), true, -1.0, true)
	match qual:
		"queimadura":
			em.draw_colored_polygon(Estilo.chama(c + Vector2(0, 8), 68.0), cor)
		"lentidao":
			for i in 6:
				var d := Vector2.UP.rotated(TAU * i / 6.0)
				em.draw_line(c, c + d * 72.0, cor, 13.0, true)
				for lado: float in [-0.7, 0.7]:
					em.draw_line(c + d * 42.0, c + d * 42.0 + d.rotated(lado) * 26.0, cor, 11.0, true)
		"congelamento":  # o floco fechado num bloco
			em.draw_rect(Rect2(c - Vector2(58, 58), Vector2(116, 116)), Color(cor, 0.28))
			em.draw_rect(Rect2(c - Vector2(58, 58), Vector2(116, 116)), cor, false, 13.0)
			for i in 6:
				var d := Vector2.UP.rotated(TAU * i / 6.0)
				em.draw_line(c, c + d * 42.0, cor, 12.0, true)
		"sangramento":  # gota clara com um corte; os pontos de quantas feridas põe-nos quem a mostra
			em.draw_colored_polygon(Estilo.chama(c + Vector2(0, -2), 62.0), cor)
			em.draw_line(c + Vector2(-46, 34), c + Vector2(46, -24), Color(0.05, 0.05, 0.06), 15.0, true)
		"atordoamento":
			var p := PackedVector2Array()
			for i in 40:
				p.append(c + Vector2.RIGHT.rotated(i * 0.36) * (6.0 + i * 1.6))
			em.draw_polyline(p, cor, 14.0, true)
		"vulneravel":
			for lado: float in [-1.0, 1.0]:
				em.draw_colored_polygon(PackedVector2Array([c + Vector2(6 * lado, -56), c + Vector2(56 * lado, -48), c + Vector2(50 * lado, 12), c + Vector2(6 * lado, 66), c + Vector2(20 * lado, 20), c + Vector2(2 * lado, -10)]), cor)


func _botao(em: Node2D, canto: Vector2, acao: String, estado: String) -> void:
	var aceso := "1" in estado
	var tom: Color = cor(acao) if aceso else Estilo.APAGADO
	var meio := canto + Vector2(CELULA, CELULA) / 2.0
	em.draw_circle(meio, 97.0, Color(Estilo.FUNDO_CLARO, 0.9) if aceso else Color(0.1, 0.1, 0.11, 0.62), true, -1.0, true)
	em.draw_arc(meio, 95.0, 0, TAU, 72, cor(acao) if aceso else Color(0.4, 0.39, 0.38, 0.6), 7.0 if aceso else 4.0, true)
	if estado == "t":  # ainda não aprendeu: só o nível em que abre
		var letras := ThemeDB.fallback_font
		em.draw_string(letras, canto + Vector2(0, CELULA * 0.52), "Nv %d" % int(Classe.atual()["habilidades"][acao]["nivel"]), HORIZONTAL_ALIGNMENT_CENTER, CELULA, 52, Estilo.TEXTO_FRACO)
		em.draw_string(letras, canto + Vector2(0, CELULA * 0.74), nome(acao), HORIZONTAL_ALIGNMENT_CENTER, CELULA, 32, Estilo.APAGADO)
		return
	var u := CELULA / 100.0
	var c := canto + Vector2(CELULA / 2.0, CELULA * 0.38)
	match acao:
		"atacar":  # cajado descendo e o arco do golpe
			em.draw_line(c + Vector2(-17, 15) * u, c + Vector2(11, -11) * u, tom, 5.0 * u, true)
			em.draw_circle(c + Vector2(14, -14) * u, 7.0 * u, tom, true, -1.0, true)
			em.draw_arc(c + Vector2(-8, 8) * u, 31.0 * u, -0.35, 0.75, 14, tom, 3.5 * u, true)
		"esquivar":  # um vulto que sai de lado, e o rasto dele
			em.draw_circle(c + Vector2(13, -17) * u, 7.5 * u, tom, true, -1.0, true)
			em.draw_colored_polygon(PackedVector2Array([c + Vector2(8, -9) * u, c + Vector2(20, -7) * u, c + Vector2(12, 17) * u, c + Vector2(-9, 17) * u]), tom)
			for i in 3:
				em.draw_line(c + Vector2(-31, -10 + i * 11) * u, c + Vector2(-12 + i * -2, -10 + i * 11) * u, tom, 4.5 * u, true)
		"beber":  # um pouco à direita: o número de goles fica à esquerda, longe do gargalo
			var lado := 68.0 * u
			em.draw_texture_rect(Dados.imagem(Classe.atual()["beber"]["icone"]), Rect2(c - Vector2(lado, lado) / 2.0 - Vector2(-8.0 * u, -2.0 * u), Vector2(lado, lado)), false, Color.WHITE if aceso else Color(0.5, 0.48, 0.48, 0.75))
		"estilhaco":  # lasca comprida, para cima e para a direita, com o rasto
			em.draw_colored_polygon(PackedVector2Array([c + Vector2(27, -23) * u, c + Vector2(9, 5) * u, c + Vector2(-5, -9) * u]), tom)
			em.draw_colored_polygon(PackedVector2Array([c + Vector2(-5, -9) * u, c + Vector2(9, 5) * u, c + Vector2(-12, 12) * u]), Color(tom, 0.75))
			for d: Vector2 in [Vector2(-9, -2), Vector2(2, 9), Vector2(-4, 4)]:
				em.draw_line(c + (d + Vector2(-6, 6)) * u, c + (d + Vector2(-20, 20)) * u, Color(tom, 0.7), 3.5 * u, true)
		"corpo":  # caveira subindo (toque) e a mana (segurar): cada uma acende se servir
			_caveira(em, c + Vector2(-13, 0) * u, u * 0.95, Estilo.VERDE if estado[0] == "1" else Estilo.APAGADO)
			em.draw_colored_polygon(Estilo.chama(c + Vector2(20, 0) * u, 14.0 * u), Estilo.MANA.lightened(0.2) if estado[1] == "1" else Estilo.APAGADO)
			em.draw_colored_polygon(Estilo.chama(c + Vector2(20, 5) * u, 6.5 * u), Color(FURO, 0.85))
		"avancar":  # três pontas para a frente
			for x: float in [-16.0, 0.0, 16.0]:
				em.draw_polyline([c + Vector2(x - 6, -13) * u, c + Vector2(x + 7, 0) * u, c + Vector2(x - 6, 13) * u], tom, 5.0 * u, true)
		"estalar":  # caveira em pedaços
			_caveira(em, c, u * 0.8, tom)
			for i in 8:
				var d := Vector2.RIGHT.rotated(TAU * i / 8.0 + 0.2)
				em.draw_line(c + d * 17.0 * u, c + d * (25.0 if i % 2 else 21.0) * u, tom, 3.5 * u, true)
		"cova_antiga":  # terra aberta e um osso que sai
			em.draw_arc(c + Vector2(0, 16) * u, 27.0 * u, PI, TAU, 24, tom, 5.0 * u, true)
			em.draw_line(c + Vector2(-32, 16) * u, c + Vector2(32, 16) * u, tom, 5.0 * u, true)
			_caveira(em, c + Vector2(0, 0) * u, u * 0.72, tom)
			em.draw_line(c + Vector2(0, -31) * u, c + Vector2(0, -18) * u, tom, 4.0 * u, true)
		"sopro":  # um leque de riscos que abre da mão, com um floco
			for i in 5:
				var d := Vector2.RIGHT.rotated((i - 2) * 0.32)
				em.draw_line(c + Vector2(-28, 2) * u + d * 13.0 * u, c + Vector2(-28, 2) * u + d * (58.0 if i % 2 == 0 else 46.0) * u, tom, 5.0 * u, true)
			em.draw_circle(c + Vector2(-28, 2) * u, 6.0 * u, tom, true, -1.0, true)
			for d: Vector2 in [Vector2(20, -21), Vector2(24, 23)]:
				for i in 3:
					var r := Vector2.UP.rotated(PI * i / 3.0) * 8.0 * u
					em.draw_line(c + d * u - r, c + d * u + r, tom, 3.0 * u, true)
		"vela_posta":  # uma vela grossa cravada na terra, e a chama que ela atira
			em.draw_rect(Rect2(c + Vector2(-16, -4) * u, Vector2(15, 25) * u), Color(tom, 0.75))
			em.draw_colored_polygon(Estilo.chama(c + Vector2(-8.5, -14) * u, 13.0 * u), tom)
			em.draw_line(c + Vector2(-30, 21) * u, c + Vector2(14, 21) * u, tom, 5.0 * u, true)
			em.draw_colored_polygon(Estilo.chama(c + Vector2(25, 4) * u, 8.5 * u), tom)
			em.draw_line(c + Vector2(6, -2) * u, c + Vector2(15, 2) * u, tom, 3.5 * u, true)
		"apagar":  # a chama riscada e o fumo
			em.draw_colored_polygon(Estilo.chama(c + Vector2(0, 2) * u, 23.0 * u), tom)
			em.draw_colored_polygon(Estilo.chama(c + Vector2(0, 9) * u, 11.0 * u), Color(FURO, 0.85))
			em.draw_line(c + Vector2(-25, 21) * u, c + Vector2(25, -21) * u, FURO, 11.0 * u, true)
			em.draw_line(c + Vector2(-25, 21) * u, c + Vector2(25, -21) * u, tom, 5.0 * u, true)
		"oficio_de_trevas":  # sete velas num arco, a do meio mais alta
			for i in 7:
				var d := i - 3
				var pe := c + Vector2(d * 9.5, 21.0) * u
				var alto := (25.0 - absf(d) * 5.0) * u
				em.draw_line(pe, pe - Vector2(0, alto), Color(tom, 0.6), 4.0 * u, true)
				em.draw_colored_polygon(Estilo.chama(pe - Vector2(0, alto + 7.0 * u), (8.5 if d == 0 else 6.0) * u), tom)
			em.draw_line(c + Vector2(-33, 21) * u, c + Vector2(33, 21) * u, tom, 4.0 * u, true)
		"cortejo":  # três caveiras
			_caveira(em, c + Vector2(-19, 4) * u, u * 0.62, tom)
			_caveira(em, c + Vector2(19, 4) * u, u * 0.62, tom)
			_caveira(em, c + Vector2(0, -3) * u, u * 0.85, tom)
	var fonte := ThemeDB.fallback_font
	var letra := 36 if acao in ["atacar", "corpo"] else 38
	var onde := canto + Vector2(0, CELULA * 0.78)
	letra = mini(letra, floori(letra * CELULA * 0.68 / fonte.get_string_size(nome(acao), HORIZONTAL_ALIGNMENT_LEFT, -1, letra).x))  # nome comprido não encosta no aro
	em.draw_string_outline(fonte, onde, nome(acao), HORIZONTAL_ALIGNMENT_CENTER, CELULA, letra, 10, Color(0.03, 0.03, 0.04, 0.8))
	em.draw_string(fonte, onde, nome(acao), HORIZONTAL_ALIGNMENT_CENTER, CELULA, letra, Estilo.TEXTO if aceso else Estilo.APAGADO)


func _coracao(em: Node2D, c: Vector2, r: float, tom: Color) -> void:
	for lado: float in [-1.0, 1.0]:
		em.draw_circle(c + Vector2(0.42 * lado, -0.28) * r, 0.5 * r, tom, true, -1.0, true)
	em.draw_colored_polygon(PackedVector2Array([c + Vector2(-0.87, -0.06) * r, c + Vector2(0, -0.35) * r, c + Vector2(0.87, -0.06) * r, c + Vector2(0, 0.95) * r]), tom)


func _caveira(em: Node2D, c: Vector2, u: float, tom: Color) -> void:
	em.draw_circle(c + Vector2(0, -4) * u, 13.0 * u, tom, true, -1.0, true)
	em.draw_rect(Rect2(c + Vector2(-7, 4) * u, Vector2(14, 9) * u), tom)
	for x: float in [-5.0, 5.0]:
		em.draw_circle(c + Vector2(x, -3) * u, 3.6 * u, FURO, true, -1.0, true)
	em.draw_line(c + Vector2(0, 8) * u, c + Vector2(0, 13) * u, FURO, 1.8 * u)
