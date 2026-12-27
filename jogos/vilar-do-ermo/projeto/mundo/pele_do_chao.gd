class_name PeleDoChao
extends RefCounted
## A pele de cada bloco de chão: uma imagem de 96 x 96 pontos (21 cm cada) que o sombreador do chão lê uma vez.
## r = luz que chega (o pé das coisas escurece), g = terra pisada ou remexida, b = água, a = folha caída.
## Uma camada por bloco montado, sempre as mesmas: montar e largar blocos não gasta memória nova.

const LADO := 96
const QUANTAS := 12
const LIVRE := Color8(255, 0, 0, 90)

var textura := Texture2DArray.new()
var _livres: Array[int] = []
var _bytes := PackedByteArray()
var _canto := Vector2.ZERO


func _init() -> void:
	var lisa := Image.create(LADO, LADO, false, Image.FORMAT_RGBA8)
	lisa.fill(LIVRE)
	var todas: Array[Image] = []
	for i in QUANTAS:
		todas.append(lisa)
		_livres.append(i)
	textura.create_from_images(todas)


func pedir() -> int:
	return _livres.pop_back() if not _livres.is_empty() else -1


func largar(camada: int) -> void:
	_livres.append(camada)


## `canto` como em `Chao`: menor x, maior z.
func comecar(canto: Vector2) -> void:
	_canto = canto
	var lisa := Image.create(LADO, LADO, false, Image.FORMAT_RGBA8)
	lisa.fill(LIVRE)
	_bytes = lisa.get_data()


func entregar(camada: int) -> void:
	textura.update_layer(Image.create_from_data(LADO, LADO, false, Image.FORMAT_RGBA8, _bytes), camada)


## Tinge à volta de uma caixa girada (ou de um círculo, com `redondo`): inteiro lá dentro, a zero `alem` metros para fora.
## Canal 0 escurece; os outros ficam com o maior.
func tingir(canal: int, c: Vector2, meia: Vector2, giro: float, alem: float, forca: float, redondo := false) -> void:
	var passo := float(Chao.LADO) / (LADO - 1)
	var fora := meia.length() + alem
	var x0 := maxi(ceili((c.x - fora - _canto.x) / passo), 0)
	var x1 := mini(floori((c.x + fora - _canto.x) / passo), LADO - 1)
	var y0 := maxi(ceili((_canto.y - c.y - fora) / passo), 0)
	var y1 := mini(floori((_canto.y - c.y + fora) / passo), LADO - 1)
	var cg := cos(giro)
	var sg := sin(giro)
	for y in range(y0, y1 + 1):
		var dy := _canto.y - y * passo - c.y
		for x in range(x0, x1 + 1):
			var dx := _canto.x + x * passo - c.x
			var qx := absf(dx * cg - dy * sg)
			var qy := absf(dx * sg + dy * cg)
			var d := 0.0
			if redondo:
				d = (sqrt(qx * qx / (meia.x * meia.x) + qy * qy / (meia.y * meia.y)) - 1.0) * minf(meia.x, meia.y)
			else:
				qx = maxf(qx - meia.x, 0.0)
				qy = maxf(qy - meia.y, 0.0)
				d = sqrt(qx * qx + qy * qy)
			if d >= alem:
				continue
			var f := 1.0 - clampf(d / alem, 0.0, 1.0)
			f = f * f * (3.0 - 2.0 * f) * forca
			var i := (y * LADO + x) * 4 + canal
			_bytes[i] = int(_bytes[i] * (1.0 - f)) if canal == 0 else maxi(_bytes[i], int(255.0 * f))


## O que já está tingido aqui, de 0 a 1 (só enquanto o bloco se monta).
func ler(canal: int, c: Vector2) -> float:
	var x := clampi(roundi((c.x - _canto.x) / Chao.LADO * (LADO - 1)), 0, LADO - 1)
	var y := clampi(roundi((_canto.y - c.y) / Chao.LADO * (LADO - 1)), 0, LADO - 1)
	return _bytes[(y * LADO + x) * 4 + canal] / 255.0


func risco(canal: int, de: Vector2, ate: Vector2, meia: float, alem: float, forca: float) -> void:
	var v := ate - de
	tingir(canal, (de + ate) / 2.0, Vector2(v.length() / 2.0, meia), atan2(-v.y, v.x), alem, forca)
