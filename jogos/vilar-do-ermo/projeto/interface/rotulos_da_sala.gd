class_name RotulosDaSala
extends Control
## O sinal e o nome por cima do que a sala da masmorra dá a escolher (os três currais do Celeiro). Só mostra o que `Masmorra.rotulos()` diz.

const CORPO := 28
## De mais longe do que isto só se vê o sinal.
const NOME_A_M := 11.0

var masmorra: Masmorra
## Há um texto grande na tela? Os nomes esperam que ele saia; o sinal fica.
var calados := Callable()
var _tinha := false


func _init() -> void:
	name = "Rótulos da sala"
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _process(_delta: float) -> void:
	var ha := masmorra != null and not masmorra.rotulos().is_empty()
	if ha or _tinha:
		_tinha = ha
		queue_redraw()


func com_nome(onde: Vector3) -> bool:
	return not (calados.is_valid() and calados.call()) and masmorra.luta.heroi_perto(onde).position.distance_to(onde) <= NOME_A_M


func _draw() -> void:
	var camera := get_viewport().get_camera_3d()
	if camera == null or masmorra == null:
		return
	var tam := Estilo.corpo(CORPO)
	for r in masmorra.rotulos():
		var alto := (r["c"] as Vector3) + Vector3(0, 1.9, 0)
		if camera.is_position_behind(alto):
			continue
		var c := camera.unproject_position(alto)
		if not Rect2(Vector2.ZERO, size).grow(-10).has_point(c):
			continue
		Folhas.no_meio(self, "luta", "halo", c, 92.0, Color(0, 0, 0, 0.95))
		Folhas.no_meio(self, "luta", r["sinal"], c, 46.0, Atividade.CONVITE)
		if not com_nome(r["c"]):
			continue
		var larg := Estilo.titulo().get_string_size(r["nome"], HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x
		var o := Vector2(clampf(c.x - larg / 2.0, 8.0, size.x - larg - 8.0), c.y + 24.0 + tam)
		Folhas.por(self, "luta", "halo", Rect2(o + Vector2(-26.0, -tam * 1.35), Vector2(larg + 52.0, tam * 2.1)), Color(0, 0, 0, 0.95))
		draw_string(Estilo.titulo(), o + Vector2(0, 2), r["nome"], HORIZONTAL_ALIGNMENT_LEFT, -1, tam, Color(0, 0, 0, 0.9))
		draw_string(Estilo.titulo(), o, r["nome"], HORIZONTAL_ALIGNMENT_LEFT, -1, tam, Color(0.96, 0.9, 0.78))
