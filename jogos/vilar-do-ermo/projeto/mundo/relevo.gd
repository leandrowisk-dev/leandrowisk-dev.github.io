class_name Relevo
extends RefCounted
## As imagens do cenário: as superfícies com relevo numa imagem só de camadas, e o ruído que as mistura.
## Saem de `arte_relevo.py`. Vermelho e azul = inclinação, verde = claro e escuro.

const PASTA := "res://mundo/relevo/"
const CAMADAS: Array[String] = ["terra", "erva", "folhas", "seixo", "rocha", "alvenaria", "madeira", "casca",
	"calcada", "laje", "cantaria", "sulcos", "telha", "lousa", "colmo", "cal", "pano"]

static var _camadas: WeakRef
static var _ruido: Image


static func camadas() -> Texture2DArray:
	if _camadas != null and _camadas.get_ref() != null:
		return _camadas.get_ref()
	var fotos: Array[Image] = []
	for c in CAMADAS:
		var img := (load(PASTA + c + ".png") as Texture2D).get_image()
		img.clear_mipmaps()
		img.convert(Image.FORMAT_RGB8)
		img.generate_mipmaps()
		fotos.append(img)
	var t := Texture2DArray.new()
	t.create_from_images(fotos)
	_camadas = weakref(t)
	return t


## O mesmo ruído que o sombreador do chão lê neste ponto: diz onde ele pinta erva e onde faz poça.
static func ruido_em(c: Vector2) -> Color:
	if _ruido == null:
		_ruido = (load(PASTA + "misturas.png") as Texture2D).get_image()
		_ruido.clear_mipmaps()
	var n := _ruido.get_width()
	return _ruido.get_pixel(posmod(floori(c.x / 17.0 * n), n), posmod(floori(c.y / 17.0 * n), n))
