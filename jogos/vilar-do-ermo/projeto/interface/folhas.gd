class_name Folhas
extends RefCounted
## As folhas de peças do Relicário (feitas por `interface/fonte/folhas.py`). `luta` e `itens` (as peças caídas) ficam na memória; `telas` e as
## imagens de tela inteira só enquanto há uma tela aberta: lê-as o primeiro desenho, e `soltar` larga-as quando o jogo volta.

const PASTA := "res://interface/pecas/"

static var _onde: Dictionary = {}
static var _lidas: Dictionary = {}


## Uma das imagens: "luta", "telas", "itens", "veludo.jpg"...
static func imagem(nome: String) -> Texture2D:
	if not _lidas.has(nome):
		_lidas[nome] = load(PASTA + (nome if "." in nome else nome + ".png"))
	return _lidas[nome]


static func regiao(folha: String, peca: String) -> Rect2:
	if _onde.is_empty():
		var lidas: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(PASTA + "folhas.json"))
		for f: String in lidas:
			_onde[f] = {}
			for p: String in lidas[f]:
				var n: Array = lidas[f][p]
				_onde[f][p] = Rect2(n[0], n[1], n[2], n[3])
	return _onde[folha][peca]


static func tem(folha: String, peca: String) -> bool:
	regiao("luta", "branco")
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


## Fica só a da luta.
static func soltar() -> void:
	for nome: String in _lidas.keys():
		if nome != "luta":
			_lidas.erase(nome)


## Volta-se ao jogo: a da luta, e a das peças, que podem cair a qualquer momento.
static func para_jogar() -> void:
	var pecas := imagem("itens")
	soltar()
	_lidas["itens"] = pecas


static func lidas() -> Array:
	return _lidas.keys()
