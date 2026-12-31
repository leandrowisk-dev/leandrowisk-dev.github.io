class_name Mesa
extends RefCounted
## A mesa da cripta por baixo do mapa, das missões e das Ondas: onde a pintura cai em cada tela. Deitada, enche a largura. Em pé, a largura
## é a das folhas, elas esticam para usar a altura, e a madeira continua até ao fim da tela.

## As três folhas compridas em `missoes.jpg`, nas medidas da tela de 1280 x 592.
const TIRA := Vector2(826, 156)
const PASSO := 168.0
const PRIMEIRA := Vector2(34, 76)
const TRES := Vector2(826, 492)
## Em pé, as folhas ocupam esta parte da altura; o pergaminho aguenta até este tanto mais alto que largo.
const DA_ALTURA := 0.47
const ESTICA_ATE := 1.7
## A faixa de baixo da pintura, só madeira: repete-se virada, para as juntas baterem certo.
const MADEIRA_DE := 0.945

## Pontos da tela por ponto da pintura, e onde cai o canto dela.
var e := Vector2.ONE
var canto := Vector2.ZERO


## `alto` = onde começa a primeira folha com a tela em pé.
static func das_folhas(tela: Vector2, alto: float) -> Mesa:
	var m := Mesa.new()
	if tela.y > tela.x:
		var x := tela.x / (TIRA.x + 24.0)
		m.e = Vector2(x, clampf(tela.y * DA_ALTURA / TRES.y, x, x * ESTICA_ATE))
		m.canto = Vector2(12.0 * x, alto) - PRIMEIRA * m.e
	else:
		m._deitar(tela)
	return m


## O mesmo com medida certa nos dois sentidos: o pedaço `que` da pintura enche a largura, a partir de `alto`.
static func do_pedaco(tela: Vector2, que: Rect2, alto: float) -> Mesa:
	var m := Mesa.new()
	if tela.y > tela.x:
		m.e = Vector2.ONE * tela.x / que.size.x
		alto = minf(alto, (que.position.y - FolhaDoMapa.PINTURA.position.y) * m.e.y)  # a pintura chega sempre ao alto da tela
		m.canto = Vector2(0, alto) - que.position * m.e
	else:
		m._deitar(tela)
	return m


func _deitar(tela: Vector2) -> void:
	var p := FolhaDoMapa.PINTURA
	var x := maxf(tela.x / p.size.x, tela.y / p.size.y)
	e = Vector2(x, x)
	canto = Vector2(0, clampf((tela.y - 592.0 * x) / 2.0, tela.y - p.end.y * x, -p.position.y * x))


func pintura() -> Rect2:
	return na_tela(FolhaDoMapa.PINTURA)


func na_tela(r: Rect2) -> Rect2:
	return Rect2(canto + r.position * e, r.size * e)


func tira(i: int) -> Rect2:
	return na_tela(Rect2(PRIMEIRA + Vector2(0, PASSO * i), TIRA))


func folhas() -> Rect2:
	return na_tela(Rect2(PRIMEIRA, TRES))


## Quanto crescem o anel e a letra de uma folha.
func da_letra() -> float:
	return clampf(minf(e.y, e.x * 1.15), 0.72, 1.3)


static func pintar(em: CanvasItem, imagem: String, onde: Rect2, tela: Vector2) -> void:
	var t := Folhas.imagem(imagem)
	em.draw_texture_rect(t, onde, false)
	var de := Rect2(0, t.get_height() * MADEIRA_DE, t.get_width(), t.get_height() * (1.0 - MADEIRA_DE))
	var falta := tela.x - onde.end.x
	if falta > 0.5:  # a mesa continua para a direita: o fim das tábuas, virado
		var parte := falta / onde.size.x * t.get_width()
		em.draw_texture_rect_region(t, Rect2(onde.end.x, onde.position.y, falta, onde.size.y), Rect2(t.get_width(), 0, -parte, t.get_height()))
	var alto := onde.size.y * (1.0 - MADEIRA_DE)
	var y := onde.end.y
	var virada := true
	while y < tela.y and alto > 1.0:
		var r := Rect2(onde.position.x, y, maxf(onde.size.x, tela.x - onde.position.x), alto)
		em.draw_texture_rect_region(t, r, Rect2(de.position.x, de.end.y, de.size.x, -de.size.y) if virada else de)
		y += alto
		virada = not virada
