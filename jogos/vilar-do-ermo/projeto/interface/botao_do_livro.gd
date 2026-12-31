class_name BotaoDoLivro
extends BotaoToque
## A bolsa de couro: abre o Livro, onde está tudo o que não é lutar. O lacre conta o que há por ver: peças novas e pontos por gastar.

var por_ver := 0:
	set(v):
		if v != por_ver:
			por_ver = v
			queue_redraw()


func _init() -> void:
	super("")
	name = "Bolsa"
	size = Vector2(84, 100)
	for e: String in ["normal", "hover", "pressed", "hover_pressed"]:
		add_theme_stylebox_override(e, StyleBoxEmpty.new())


func _draw() -> void:
	Folhas.no_meio(self, "luta", "ic_bolsa", size / 2.0 + Vector2(0, 2), 104.0)
	aviso(self, Vector2(size.x - 6.0, 14.0), por_ver, 32.0)


## O número do que há por ver, num lacre de cera. Zero não aparece.
static func aviso(em: CanvasItem, c: Vector2, n: int, lado := 28.0) -> void:
	if n <= 0:
		return
	Folhas.no_meio(em, "luta", "aviso", c, lado)
	var letra := Estilo.degrau(lado * (0.68 if n < 10 else 0.56))
	em.draw_string(Estilo.numero(), Vector2(c.x - 30.0, c.y + letra * 0.34), str(n), HORIZONTAL_ALIGNMENT_CENTER, 60.0, letra, Color.WHITE)
