class_name FaixaDaColuna
extends Control
## O recado grande da coluna, no lugar dos outros textos: enquanto está na tela, conselho, notícia e anúncio esperam.
## Não segura o jogo: se começa uma luta ele sai da frente, e volta quando ela acaba para completar o tempo que faltava.

const ENTRA_S := 0.35
## Só com este sossego ela aparece.
const CALMA_S := 1.0
const ALTO := 112.0

var jornada: Jornada
var _titulo := ""
var _linha := ""
var _cor := PontaDaColuna.VERMELHO
var _resta := 0.0
var _a := 0.0
## Só no ensaio da tela de carregamento.
var ensaio := false
## Há outro texto na tela, ou de mais urgência: ela espera.
var cede := false


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	hide()


func mostrar(titulo: String, linha: String, cor: Color, segundos: float) -> void:
	_titulo = titulo
	_linha = linha
	_cor = cor
	_resta = segundos
	queue_redraw()


func calar() -> void:
	_resta = 0.0
	_a = 0.0
	modulate.a = 0.0
	cede = false
	hide()


## Está na tela ou à espera do sossego?
func ocupada() -> bool:
	return _resta > 0.0


## Está por cima dos outros textos, ou entra no próximo quadro?
func na_tela() -> bool:
	return _a > 0.05 or quer() and not cede


## Tem o que dizer, e não se luta?
func quer() -> bool:
	return _resta > 0.0 and _calmo()


func _calmo() -> bool:
	return ensaio or is_instance_valid(jornada) and jornada.sem_luta >= CALMA_S and not jornada.acabou()


func texto() -> String:
	return "%s %s" % [_titulo, _linha] if na_tela() else ""


## O HUD chama mesmo com ela escondida.
func passo(delta: float) -> void:
	var mostra := quer() and (not cede or ensaio)
	if mostra:
		_resta -= delta
	_a = move_toward(_a, 1.0 if mostra else 0.0, delta / ENTRA_S)
	visible = _a > 0.0
	modulate.a = _a
	if visible:
		queue_redraw()


func _draw() -> void:
	var r := Rect2(Vector2.ZERO, size)
	draw_rect(r, Color(0.12, 0.03, 0.03, 0.9))
	draw_rect(Rect2(0, 0, size.x, 5), _cor)
	draw_rect(Rect2(0, size.y - 5, size.x, 5), _cor)
	_gente(Vector2(58, size.y / 2.0 + 4.0))
	var fonte := get_theme_default_font()
	var larg := size.x - 122.0
	_escrever(fonte, _titulo, 48.0 + 4.0 * (Estilo.letra - 1.0), larg, 37, Color(1.0, 0.86, 0.76))
	_escrever(fonte, _linha, 88.0 + 30.0 * (Estilo.letra - 1.0), larg, 27, Estilo.TEXTO)


## A letra diminui até caber: nome de lugar varia.
func _escrever(fonte: Font, t: String, y: float, larg: float, letra: int, cor: Color) -> void:
	letra = Estilo.corpo(letra)
	while letra > 16 and fonte.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, letra).x > larg:
		letra -= 1
	draw_string(fonte, Vector2(108, y), t, HORIZONTAL_ALIGNMENT_LEFT, larg, letra, cor)


## Três de pé, com um pendão: o mesmo sinal do mapa.
func _gente(c: Vector2) -> void:
	draw_line(c + Vector2(26, 30), c + Vector2(26, -42), _cor.lightened(0.3), 4.0)
	draw_colored_polygon(PackedVector2Array([c + Vector2(26, -42), c + Vector2(2, -34), c + Vector2(26, -24)]), _cor)
	for x: float in [-26.0, -4.0, 14.0]:
		draw_circle(c + Vector2(x, -10), 8.0, _cor.lightened(0.35))
		draw_rect(Rect2(c + Vector2(x - 8, 0), Vector2(16, 28)), _cor.lightened(0.35))
