class_name RiscoDaAba
extends StyleBox
## A aba aberta: o nome em luz e um risco de ouro por baixo, que se apaga para a direita. As paradas não levam nada.

const PEDACOS := 8


func _init() -> void:
	set_content_margin_all(4.0)


func _draw(onde: RID, r: Rect2) -> void:
	var t := Folhas.regiao("luta", "branco")
	var larg := r.size.x - 16.0
	for i in PEDACOS:
		RenderingServer.canvas_item_add_texture_rect_region(onde, Rect2(r.position + Vector2(8.0 + larg * i / PEDACOS, r.size.y - 13.0), Vector2(larg / PEDACOS, 3)),
			Folhas.imagem("luta").get_rid(), Rect2(t.position + t.size * 0.3, t.size * 0.4), Color(Estilo.DESTAQUE, 1.0 - 0.8 * i / (PEDACOS - 1.0)))
