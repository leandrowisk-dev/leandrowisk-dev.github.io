class_name CaixaRelicario
extends StyleBox
## Moldura em nove partes que aceita textura maior do que o desenho.
## O StyleBoxTexture desenha o canto do tamanho que ele tem no arquivo; as peças têm o dobro, e o canto sairia dobrado.

var textura: Texture2D
var corte := Vector2(60, 60)      ## píxeis do arquivo: aos lados, em cima e embaixo
var escala := 0.5                 ## 0,5 = peça com o dobro da medida
var passa := 0.0                  ## quanto a moldura sai para fora do quadro
var chapa: Texture2D              ## fundo opcional, esticado dentro do quadro


static func nova(t: Texture2D, c: Vector2, e := 0.5, p := 0.0, fundo: Texture2D = null) -> CaixaRelicario:
	var b := CaixaRelicario.new()
	b.textura = t
	b.corte = c
	b.escala = e
	b.passa = p
	b.chapa = fundo
	return b


func _draw(onde: RID, r: Rect2) -> void:
	if chapa:
		RenderingServer.canvas_item_add_texture_rect(onde, r, chapa.get_rid())
	var f := r.grow(passa)
	RenderingServer.canvas_item_add_set_transform(onde, Transform2D(0.0, Vector2(escala, escala), 0.0, f.position))
	RenderingServer.canvas_item_add_nine_patch(onde, Rect2(Vector2.ZERO, f.size / escala), Rect2(Vector2.ZERO, textura.get_size()), textura.get_rid(), corte, corte)
	RenderingServer.canvas_item_add_set_transform(onde, Transform2D.IDENTITY)
