class_name LuzDaGaleria
extends RefCounted
## A claridade pintada de uma galeria: uma imagem pequena, com a sala vista de cima, que chão, rocha e madeira leem uma vez por ponto
## (`galeria` em `comum.gdshaderinc`). Nenhuma luz do motor, nenhum desenho a mais. r, g, b = raiz da luz; a = onde a água deixa musgo.
## Só escurece e aquece o cenário: a gente, os avisos e os efeitos têm a luz deles, e por isso saltam do escuro.

const PONTO_M := 0.5
## O claro a que o 255 da imagem corresponde.
const CHEIO := 3.0

var textura: ImageTexture
## canto (x, avanço) e tamanho, como a `mancha`.
var janela := Vector4.ZERO
var _largo := 0
var _fundo := 0
var _luz := PackedVector3Array()
var _musgo := PackedFloat32Array()


static func de(g: Galeria) -> LuzDaGaleria:
	var l := LuzDaGaleria.new()
	l._pintar(g)
	return l


func _pintar(g: Galeria) -> void:
	janela = Vector4(g.origem.x, -g.origem.y, g.tamanho.x, g.tamanho.y)
	_largo = ceili(g.tamanho.x / PONTO_M)
	_fundo = ceili(g.tamanho.y / PONTO_M)
	_luz.resize(_largo * _fundo)
	_musgo.resize(_largo * _fundo)
	for r in g.aberturas:
		_encher(g, r, TracoDaGaleria.fundo_de(g, r.get_center()))
	for l in g.lumes:
		_acender(g, l)
	var bytes := PackedByteArray()
	bytes.resize(_largo * _fundo * 4)
	for i in _luz.size():
		var v := _luz[i] / CHEIO
		bytes[i * 4] = int(255.0 * sqrt(clampf(v.x, 0.0, 1.0)))
		bytes[i * 4 + 1] = int(255.0 * sqrt(clampf(v.y, 0.0, 1.0)))
		bytes[i * 4 + 2] = int(255.0 * sqrt(clampf(v.z, 0.0, 1.0)))
		bytes[i * 4 + 3] = int(255.0 * clampf(_musgo[i], 0.0, 1.0))
	textura = ImageTexture.create_from_image(Image.create_from_data(_largo, _fundo, false, Image.FORMAT_RGBA8, bytes))


## Os pontos desta área: (x de, x até, y de, y até).
func _pontos(g: Galeria, r: Rect2) -> Vector4i:
	return Vector4i(maxi(floori((r.position.x - g.origem.x) / PONTO_M), 0), mini(ceili((r.end.x - g.origem.x) / PONTO_M), _largo - 1),
		maxi(floori((g.origem.y - r.end.y) / PONTO_M), 0), mini(ceili((g.origem.y - r.position.y) / PONTO_M), _fundo - 1))


func _onde(g: Galeria, x: int, y: int) -> Vector2:
	return Vector2(g.origem.x + (x + 0.5) * PONTO_M, g.origem.y - (y + 0.5) * PONTO_M)


## A penumbra de um espaço cavado: morre nas beiras, e um passo para dentro da rocha já é noite.
func _encher(g: Galeria, r: Rect2, fundo: Dictionary) -> void:
	var q := _pontos(g, r.grow(2.0))
	var cor: Vector3 = fundo["luz"]
	var meio := r.get_center()
	for y in range(q.z, q.w + 1):
		for x in range(q.x, q.y + 1):
			var c := _onde(g, x, y)
			var fora := c.distance_to(c.clamp(r.position, r.end))
			if fora > 2.0:
				continue
			var d := (c - meio) / (r.size * 0.5)
			var beira := maxf(absf(d.x), absf(d.y))
			var i := y * _largo + x
			_luz[i] = _luz[i].max(cor * (1.0 - smoothstep(0.5, 2.0, fora)) * lerpf(1.0, 0.68, smoothstep(0.5, 1.0, beira)))
			_musgo[i] = maxf(_musgo[i], float(fundo["musgo"]) * (1.0 - smoothstep(0.8, 2.0, fora)))


## Uma poça de luz: não passa a rocha para lá da sala dela.
func _acender(g: Galeria, l: Dictionary) -> void:
	var c: Vector2 = l["c"]
	var raio: float = l["raio"]
	var cor: Vector3 = l["luz"]
	var sala: Rect2 = l["caixa"]
	var q := _pontos(g, Rect2(c, Vector2.ZERO).grow(raio).intersection(sala.grow(2.0)))
	for y in range(q.z, q.w + 1):
		for x in range(q.x, q.y + 1):
			var p := _onde(g, x, y)
			var d := p.distance_squared_to(c) / (raio * raio)
			if d >= 1.0:
				continue
			var f := (1.0 - d) * (1.0 - d) / (1.0 + 5.0 * d)
			_luz[y * _largo + x] += cor * f * (1.0 - smoothstep(0.5, 2.0, p.distance_to(p.clamp(sala.position, sala.end))))
