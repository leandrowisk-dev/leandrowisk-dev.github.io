class_name Folhas
extends RefCounted
## As folhas de peças do Relicário (feitas por `interface/fonte/folhas.py`). `luta`, a da classe de quem joga e `itens` (as peças caídas) ficam na memória; `telas` e as
## imagens de tela inteira só enquanto há uma tela aberta: lê-as o primeiro desenho, e `soltar` larga-as quando o jogo volta.

const PASTA := "res://interface/pecas/"

static var _onde: Dictionary = {}
static var _lidas: Dictionary = {}
## Folhas de classe que moram noutra pasta: {"classe_cavaleiro": "res://testes/..."}. Só a prova de classe nova usa isto.
static var de_fora: Dictionary = {}


## Uma das imagens: "luta", "telas", "itens", "veludo.jpg"...
static func imagem(nome: String) -> Texture2D:
	if not _lidas.has(nome):
		_lidas[nome] = load(_pasta(nome) + (nome if "." in nome else nome + ".png"))
	return _lidas[nome]


static func _pasta(nome: String) -> String:
	return de_fora.get(nome.get_basename(), PASTA)


## A folha da classe de quem joga: a ponta do ferro, a coroa da Suprema, o emblema e as contas do meio.
static func da_classe(classe := Classe.atual()) -> String:
	return "classe_" + String(classe["cara"]["folha"])


static func regiao(folha: String, peca: String) -> Rect2:
	_ler(folha)
	return _onde[folha][peca]


static func _ler(folha: String) -> void:
	if _onde.has(folha):
		return
	if folha.begins_with("classe_"):
		_guardar(folha, JSON.parse_string(FileAccess.get_file_as_string("%s%s.json" % [_pasta(folha), folha])))
	else:
		var lidas: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(PASTA + "folhas.json"))
		for f: String in lidas:
			_guardar(f, lidas[f])


static func _guardar(folha: String, pecas: Dictionary) -> void:
	_onde[folha] = {}
	for p: String in pecas:
		var n: Array = pecas[p]
		_onde[folha][p] = Rect2(n[0], n[1], n[2], n[3])


static func tem(folha: String, peca: String) -> bool:
	_ler(folha)
	return _onde[folha].has(peca)


## Desenha a peça no lugar pedido. Quem chama está no próprio `_draw`. `parte` = que fração dela, de 0 a 1 (o líquido da esfera).
static func por(em: CanvasItem, folha: String, peca: String, onde: Rect2, cor := Color.WHITE, parte := Rect2(0, 0, 1, 1)) -> void:
	var r := regiao(folha, peca)
	em.draw_texture_rect_region(imagem(folha), onde, Rect2(r.position + parte.position * r.size, parte.size * r.size), cor)


## O mesmo, com o centro e o lado maior.
static func no_meio(em: CanvasItem, folha: String, peca: String, centro: Vector2, lado: float, cor := Color.WHITE) -> void:
	var r := regiao(folha, peca).size
	r *= lado / maxf(r.x, r.y)
	por(em, folha, peca, Rect2(centro - r / 2.0, r), cor)


## Liso, da mesma folha: não parte o lote.
static func liso(em: CanvasItem, folha: String, onde: Rect2, cor: Color) -> void:
	por(em, folha, "branco", onde, cor, Rect2(0.3, 0.3, 0.4, 0.4))


## Ficam a da luta e a da classe de quem joga.
static func soltar() -> void:
	for nome: String in _lidas.keys():
		if nome not in ["luta", da_classe()]:
			_lidas.erase(nome)


## De uma página do Livro para outra: a pintura da que se fecha sai, a folha das telas e a das peças ficam.
static func virar() -> void:
	for nome: String in _lidas.keys():
		if nome not in ["luta", "telas", "itens", da_classe()]:
			_lidas.erase(nome)


## Volta-se ao jogo: a da luta, e a das peças, que podem cair a qualquer momento.
static func para_jogar() -> void:
	var pecas := imagem("itens")
	soltar()
	_lidas["itens"] = pecas


static func lidas() -> Array:
	return _lidas.keys()
