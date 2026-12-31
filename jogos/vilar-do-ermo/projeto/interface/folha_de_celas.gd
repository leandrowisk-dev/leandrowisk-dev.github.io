class_name FolhaDeCelas
extends Control
## Desenha muitas casas de peça por camadas (fundos, figuras, aros e marcas, letras). Cada camada é um desenho só para a placa,
## em vez de cinco por peça: com a bolsa e o baú cheios passava dos 150.

const SOMBRA := Color(0, 0, 0, 0.95)

var celas: Array[CelaDeItem] = []


## Uma folha para todas estas celas. Fica pendurada na primeira, que está sempre à vista, e segue as outras.
static func juntar(quais: Array[CelaDeItem]) -> void:
	var f := FolhaDeCelas.new()
	f.name = "Folha"
	f.mouse_filter = Control.MOUSE_FILTER_IGNORE
	f.celas = quais
	for c in quais:
		c.folha = f
		c.item_rect_changed.connect(f.queue_redraw)
	quais[0].add_child(f)


func _draw() -> void:
	var daqui := get_global_transform().affine_inverse()
	var onde: Array[Rect2] = []
	var celas := celas.filter(func(c: CelaDeItem) -> bool: return c.visible)
	for c: CelaDeItem in celas:
		onde.append(Rect2(daqui * c.global_position, c.size))
	for i in celas.size():
		_fundo(celas[i], onde[i])
	for i in celas.size():
		_figura(celas[i], onde[i])
	for i in celas.size():
		_aro(celas[i], onde[i])
	for i in celas.size():
		if celas[i].item.has("elemento"):
			var e: Dictionary = Dados.tabela("elementos")["elementos"][celas[i].item["elemento"]]
			var lado := onde[i].size.x * 0.27
			var p := onde[i].position + Vector2(onde[i].size.x * (0.8 if not Itens.trancada(celas[i].item) and not Itens.e_sucata(celas[i].item) else 0.52), onde[i].size.y * 0.24)
			for borda: bool in [true, false]:
				Folhas.no_meio(self, "luta", "s_fogo" if celas[i].item["elemento"] == "fogo" else "s_gelo", p, lado + (5.0 if borda else 0.0), Color.BLACK if borda else Color(String(e["borda"])).lightened(0.25))
	for contorno: bool in [true, false]:
		for i in celas.size():
			if not celas[i].item.is_empty():
				_letras(celas[i], onde[i].position, contorno)


static func cor(c: CelaDeItem) -> Color:
	return Itens.cor(c.item) if not c.item.is_empty() and not c.apagada else Color(0.5, 0.5, 0.5)


func _fundo(c: CelaDeItem, r: Rect2) -> void:
	if not c.solta:
		Folhas.por(self, "telas", "casa_fundo", r, Color.WHITE if not c.item.is_empty() or c.encaixe != "" else Color(1, 1, 1, 0.55))
	if not c.item.is_empty() and not c.apagada:
		Folhas.por(self, "telas", "halo", r.grow(-r.size.x * 0.05), Color(cor(c), 0.25 if c.item["raridade"] == "comum" else 0.5))


## A foto do modelo que ele veste. Vazia, uma sombra do que falta ali.
func _figura(c: CelaDeItem, r: Rect2) -> void:
	if c.item.is_empty():
		if c.encaixe != "":
			Folhas.no_meio(self, "itens", c.encaixe + ("_t0" if c.encaixe == "arma" else "_t1"), r.get_center(), r.size.x * 0.8, Color(0.6, 0.64, 0.64, 0.5))
		return
	Folhas.no_meio(self, "itens", figura(c.item), r.get_center(), r.size.x * 0.95, Color(1.25, 1.25, 1.25) if not c.apagada and not Itens.e_sucata(c.item) else Color(0.42, 0.42, 0.42))


## O nome da foto de uma peça: o do ficheiro do modelo dela.
static func figura(item: Dictionary) -> String:
	var kits: Dictionary = Dados.ficha(Classe.atual()["slug"])["kits"][item["encaixe"]]
	var qual := String(kits.get(Itens.modelo(item), "")).get_file().get_basename()
	return qual if Folhas.tem("itens", qual) else String(item["encaixe"]) + "_t1"


## Aro, losangos (a raridade lê-se sem cor), cadeado, seta de melhor e os cantos da escolhida.
func _aro(c: CelaDeItem, r: Rect2) -> void:
	var l := r.size.x
	if not c.item.is_empty():
		if not c.solta:
			Folhas.por(self, "telas", "casa_" + String(c.item["raridade"]), r, Color.WHITE if not c.apagada else Color(1, 1, 1, 0.4))
		var q := maxf(l * 0.15, 11.0)
		for i in Itens.pontos(c.item):
			var p := r.position + Vector2(l * 0.17 + i * (q + 1.5), l * 0.18)
			Folhas.no_meio(self, "telas", "losango", p, q + 4.0, Color(0.05, 0.03, 0.02))
			Folhas.no_meio(self, "telas", "losango", p, q, cor(c))
		if Itens.trancada(c.item):
			var p := r.position + Vector2(l * 0.82, l * 0.22)
			Folhas.no_meio(self, "telas", "cadeado", p, l * 0.3 + 5.0, Color.BLACK)
			Folhas.no_meio(self, "telas", "cadeado", p, l * 0.3, Estilo.TEXTO)
		if Itens.e_sucata(c.item):
			var p := r.position + Vector2(l * 0.82, l * 0.22)
			Folhas.no_meio(self, "luta", "s_martelo", p, l * 0.34 + 5.0, Color.BLACK)
			Folhas.no_meio(self, "luta", "s_martelo", p, l * 0.34, Estilo.AVISO)
		if c.melhor:
			var p := r.position + Vector2(l * 0.21, l * 0.78)
			Folhas.no_meio(self, "telas", "sobe", p, l * 0.26 + 4.0, Color("04150f"))
			Folhas.no_meio(self, "telas", "sobe", p, l * 0.26, Color("6ff0bd"))
	if c.escolhida:
		Folhas.no_meio(self, "telas", "cantos" if c.com_cantos else "casa_escolhida", r.get_center(), l * 1.17)


func _letras(c: CelaDeItem, o: Vector2, contorno: bool) -> void:
	var fonte := Estilo.numero()
	var letra := Estilo.degrau(minf(c.size.x * 0.27, 27.0))
	var poder := str(int(c.item["poder"]))
	var largo := func(t: String) -> float: return fonte.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, letra).x
	while letra > Estilo.MENOR and c.nota != "" and largo.call(poder + c.nota) > c.size.x - 25.0:
		letra = Estilo.menor_que(letra)
	if c.nota != "" and largo.call(poder + c.nota) > c.size.x - 16.0:
		poder = ""  # os dois não cabem: fica o preço, e o Poder lê-se ao tocar na peça
	var baixo := o.y + c.size.y * 0.88
	var fim: float = o.x + c.size.x * 0.89
	var textos: Array[Array] = [[poder, fim - largo.call(poder), Color.WHITE if not c.apagada else Color(0.6, 0.6, 0.6)]]
	if c.nota != "":
		textos = [[poder, o.x + c.size.x * 0.11, textos[0][2]], [c.nota, fim - largo.call(c.nota), c.cor_da_nota]]
	for t in textos:
		if t[0] == "":
			continue
		if contorno:
			draw_string_outline(fonte, Vector2(t[1], baixo), t[0], HORIZONTAL_ALIGNMENT_LEFT, -1, letra, 8, SOMBRA)
		else:
			draw_string(fonte, Vector2(t[1], baixo), t[0], HORIZONTAL_ALIGNMENT_LEFT, -1, letra, t[2])
