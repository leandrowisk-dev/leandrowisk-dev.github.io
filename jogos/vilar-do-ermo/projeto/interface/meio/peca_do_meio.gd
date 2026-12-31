class_name PecaDoMeio
extends Control
## O nicho entre os dois globos: é da classe, e cada uma põe lá o que a sua luta pede. A cena vem de `cara.peca_do_meio`, na ficha dela.
## Mede o nicho (`ESPACO`), desenha com a folha da classe e escuta `Eventos` sozinha. O resto do HUD não sabe o que ela mostra.

## O lado de dentro da moldura de ferro.
const ESPACO := Vector2(216, 54)


## A peça da classe de quem joga.
static func nova() -> PecaDoMeio:
	return (load(Classe.atual()["cara"]["peca_do_meio"]) as PackedScene).instantiate() as PecaDoMeio


func _init() -> void:
	name = "Meio"
	size = ESPACO
	mouse_filter = Control.MOUSE_FILTER_IGNORE


## Um número com contorno, centrado em `onde`.
func numero(t: String, onde: Vector2, letra: int, cor := Color.WHITE) -> void:
	draw_string_outline(Estilo.numero(), onde - Vector2(90, 0), t, HORIZONTAL_ALIGNMENT_CENTER, 180.0, letra, 8, Color(0, 0, 0, 0.7))
	draw_string(Estilo.numero(), onde - Vector2(90, 0), t, HORIZONTAL_ALIGNMENT_CENTER, 180.0, letra, cor)
