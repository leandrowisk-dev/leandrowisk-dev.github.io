class_name MedidorDoEvento
extends Control
## No alto da tela, na zona de um evento: o nome, quanto falta e, no Transbordo, os nomes na mão e o Espanto que sobe.
## Dá o lugar à barra do chefe.

const VERDE := Color(0.33, 0.95, 0.72)

var jornada: Jornada
var ensaio := false
var _salto := 0.0


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	hide()


func _ready() -> void:
	Eventos.nomes_soltos.connect(func(_o: Vector3, _n: int) -> void: _salto = 1.0)


## O HUD chama mesmo escondido. `ocupado` = a barra do chefe está no lugar dele.
func passo(delta: float, ocupado: bool) -> void:
	var ev := jornada.regente.agora if is_instance_valid(jornada) else null
	visible = ensaio or not ocupado and ev != null and ev.correndo() and ev.dentro(jornada.frade.position)
	_salto = move_toward(_salto, 0.0, delta * 3.0)
	if visible:
		queue_redraw()


func _draw() -> void:
	var ev := jornada.regente.agora if is_instance_valid(jornada) else null
	if ev == null:
		_escrever("A Maré dos mortos: 0123456789 nomes", 24, 28, VERDE)
		return
	var t := ev as Transbordo
	_escrever("%s  %s" % [ev.nome(), TextosDosEventos.relogio(ev.falta)], 24, 28, Estilo.TEXTO)
	if t == null:
		return
	var b := Rect2(0, 34, size.x * 0.56, 18)
	draw_rect(b.grow(4), Estilo.BORDA)
	draw_rect(b.grow(1), Color(0.075, 0.07, 0.085))
	draw_rect(Rect2(b.position, Vector2(b.size.x * (1.0 if t.cacada_em_cena() else t.quanto_espanto()), b.size.y)), Estilo.VIDA_BAIXA if t.cacada_em_cena() else Estilo.CALOR)
	for em: float in ev.regra["espanto"]["onda_em"]:  # onde vem uma onda
		draw_rect(Rect2(b.position.x + b.size.x * em - 1.5, b.position.y - 3, 3, b.size.y + 6), Estilo.TEXTO)
	var fonte := get_theme_default_font()
	var texto := "%d nomes" % t.nomes
	var onde := Vector2(b.size.x + 18.0, 54)
	draw_string_outline(fonte, onde, texto, HORIZONTAL_ALIGNMENT_LEFT, -1, Estilo.corpo(30), 8, Color(0.03, 0.03, 0.04, 0.9))
	draw_string(fonte, onde, texto, HORIZONTAL_ALIGNMENT_LEFT, -1, Estilo.corpo(30), VERDE.lerp(Color.WHITE, _salto))


func _escrever(texto: String, y: float, letra: int, cor: Color) -> void:
	var fonte := get_theme_default_font()
	letra = Estilo.que_caiba(texto, letra, size.x)
	draw_string_outline(fonte, Vector2(0, y), texto, HORIZONTAL_ALIGNMENT_CENTER, size.x, letra, 8, Color(0.03, 0.03, 0.04, 0.9))
	draw_string(fonte, Vector2(0, y), texto, HORIZONTAL_ALIGNMENT_CENTER, size.x, letra, cor)
