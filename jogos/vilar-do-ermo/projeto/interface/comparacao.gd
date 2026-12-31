class_name Comparacao
extends Control
## O antes e o depois lado a lado: o nome e o número de agora, uma seta, o número novo e quanto muda.

var _titulos := ["", ""]
## [nome, antes, depois, diferença (com o sinal em número), escrita da diferença]
var _linhas: Array[Array] = []
var _alto := 50.0
const DO_TITULO := 34.0
var _vao := 6.0


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	size_flags_horizontal = Control.SIZE_EXPAND_FILL


func por(antes: String, depois: String, linhas: Array[Array], baixa := false) -> void:
	_titulos = [antes, depois]
	_linhas = linhas
	_alto = 34.0 if baixa else 50.0
	_vao = 4.0 if baixa else 6.0
	visible = not linhas.is_empty()
	custom_minimum_size.y = DO_TITULO + _linhas.size() * (_alto + _vao)
	queue_redraw()


func cortes() -> Array[Vector2]:
	var saida: Array[Vector2] = [Vector2(0, DO_TITULO)]
	for i in _linhas.size():
		saida.append(Vector2(DO_TITULO + i * (_alto + _vao), DO_TITULO + (i + 1) * (_alto + _vao)))
	return saida


func _draw() -> void:
	var num := Estilo.numero()
	var fonte := Estilo.texto()
	var a := Rect2(0, 0, size.x * 0.54, _alto)
	var b := Rect2(size.x * 0.54 + 40.0, 0, size.x * 0.46 - 40.0, _alto)
	draw_string(Estilo.titulo(), Vector2(a.position.x, 24), _titulos[0], HORIZONTAL_ALIGNMENT_CENTER, a.size.x, 24, Estilo.TEXTO_FRACO)
	draw_string(Estilo.titulo(), Vector2(b.position.x, 24), _titulos[1], HORIZONTAL_ALIGNMENT_CENTER, b.size.x, 24, Estilo.DESTAQUE)
	for i in _linhas.size():
		for r: Rect2 in [a, b]:
			Folhas.liso(self, "telas", Rect2(r.position + Vector2(0, DO_TITULO + i * (_alto + _vao)), r.size), Color(0, 0, 0, 0.5))
	var meio := DO_TITULO + _linhas.size() * (_alto + _vao) / 2.0 - 3.0
	draw_colored_polygon(PackedVector2Array([Vector2(a.end.x + 12.0, meio - 16.0), Vector2(a.end.x + 29.0, meio), Vector2(a.end.x + 12.0, meio + 16.0)]), Estilo.DESTAQUE)
	var letra := 27 if _alto > 40.0 else 24
	for i in _linhas.size():
		var l := _linhas[i]
		var y := DO_TITULO + i * (_alto + _vao) + _alto / 2.0 + letra * 0.35
		var largo := num.get_string_size(l[1], HORIZONTAL_ALIGNMENT_LEFT, -1, letra).x
		var cabe := a.size.x - largo - 34.0
		draw_string(fonte, Vector2(12, y), l[0], HORIZONTAL_ALIGNMENT_LEFT, cabe, Estilo.que_caiba(l[0], 22, cabe), Estilo.TEXTO_FRACO)
		draw_string(num, Vector2(a.end.x - largo - 11.0, y), l[1], HORIZONTAL_ALIGNMENT_LEFT, -1, letra, Estilo.TEXTO)
		var cor := Estilo.TEXTO_FRACO if l[3] == 0.0 else Estilo.MELHOR if l[3] > 0.0 else Estilo.PIOR
		var dif: String = "=" if l[3] == 0.0 else l[4]
		var da_dif := num.get_string_size(dif, HORIZONTAL_ALIGNMENT_LEFT, -1, 22).x
		draw_string(num, Vector2(b.end.x - da_dif - 11.0, y - 1.0), dif, HORIZONTAL_ALIGNMENT_LEFT, -1, 22, cor)
		if l[3] != 0.0:
			var m := Vector2(b.end.x - da_dif - 24.0, y - letra * 0.33)
			Folhas.por(self, "telas", "sobe", Rect2(m.x - 8.0, m.y - 8.0, 16, 16) if l[3] > 0.0 else Rect2(m.x - 8.0, m.y + 8.0, 16, -16), cor)
		var cabe_b := b.size.x - da_dif - 48.0
		draw_string(num, Vector2(b.position.x + 10.0, y), l[2], HORIZONTAL_ALIGNMENT_LEFT, -1, Estilo.que_caiba(l[2], letra, cabe_b, num), Estilo.TEXTO)


## O que muda na ficha dele com a peça, para `por`: até `quantas` linhas; o resto vem em palavras.
static func da_ficha(h: Heroi, item: Dictionary, quantas := 4) -> Array:
	var dele: Dictionary = h.equipado.get(item["encaixe"], {})
	var linhas: Array[Array] = [linha("Poder", float(dele.get("poder", 0)), float(item["poder"]), str(int(dele.get("poder", 0))), str(int(item["poder"])))]
	var resto: Array[String] = []
	for m in Ficha.mudancas(h, item):
		if linhas.size() < quantas:
			linhas.append(linha("Dano a mais" if m["id"] == "dano_pct" else Ficha.nome(m["id"]), m["era"], m["fica"], Ficha.escrito(m["id"], m["era"]), Ficha.escrito(m["id"], m["fica"])))
		elif not dele.is_empty() or not (item["fixa"].has(m["id"]) or item["extras"].has(m["id"])):  # senão já vai nas linhas dela
			resto.append(Ficha.mudanca_escrita(m))
	return [linhas, resto]


static func linha(nome: String, era: float, fica: float, era_escrito: String, fica_escrito: String) -> Array:
	var d := snappedf(fica - era, 0.1)
	return [nome, era_escrito, fica_escrito, d, Itens.numero(absf(d))]
