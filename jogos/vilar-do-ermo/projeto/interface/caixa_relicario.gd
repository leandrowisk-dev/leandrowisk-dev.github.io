class_name CaixaRelicario
extends StyleBox
## Uma moldura do Relicário em nove partes, tirada da folha. As peças têm o dobro da medida: por isso não é um StyleBoxTexture,
## que poria o canto do tamanho que tem no arquivo. A imagem só se lê ao desenhar.

@export var peca := "laje_normal"
@export var folha := "telas"
## Píxeis do arquivo que não esticam: aos lados, em cima e embaixo.
@export var corte := Vector2(60, 60)
@export var escala := 0.5
## Quanto a moldura sai para fora do quadro.
@export var passa := 0.0
## Fundo esticado dentro do quadro ("" = nenhum).
@export var fundo := ""
@export var tinta := Color.WHITE


static func nova(qual: String, o_corte: Vector2, folga := 0.0, quanto_passa := 0.0, o_fundo := "", a_folha := "telas") -> CaixaRelicario:
	var b := CaixaRelicario.new()
	b.peca = qual
	b.corte = o_corte
	b.passa = quanto_passa
	b.fundo = o_fundo
	b.folha = a_folha
	b.set_content_margin_all(folga)
	return b


func _draw(onde: RID, r: Rect2) -> void:
	por(onde, r)


## `luz` tinge esta vez só.
func por(onde: RID, r: Rect2, luz := Color.WHITE) -> void:
	if r.size.x < 1.0 or r.size.y < 1.0:
		return
	if fundo != "":
		RenderingServer.canvas_item_add_texture_rect(onde, r, Folhas.imagem(fundo).get_rid(), false, tinta * luz)
	var f := r.grow(passa)
	var e := minf(escala, minf(f.size.x / (corte.x * 2.0 + 2.0), f.size.y / (corte.y * 2.0 + 2.0)))  # num quadro baixo o canto encolhe
	RenderingServer.canvas_item_add_set_transform(onde, Transform2D(0.0, Vector2(e, e), 0.0, f.position))
	RenderingServer.canvas_item_add_nine_patch(onde, Rect2(Vector2.ZERO, f.size / e), Folhas.regiao(folha, peca), Folhas.imagem(folha).get_rid(), corte, corte,
		RenderingServer.NINE_PATCH_STRETCH, RenderingServer.NINE_PATCH_STRETCH, true, tinta * luz)
	RenderingServer.canvas_item_add_set_transform(onde, Transform2D.IDENTITY)
