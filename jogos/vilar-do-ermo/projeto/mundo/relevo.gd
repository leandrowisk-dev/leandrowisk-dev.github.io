class_name Relevo
extends RefCounted
## As imagens do cenário novo: oito superfícies com relevo numa imagem só de camadas, e o ruído que as mistura.
## Saem de `arte_relevo.py`. Vermelho e azul = inclinação, verde = claro e escuro.

const PASTA := "res://mundo/relevo/"
const CAMADAS: Array[String] = ["terra", "erva", "folhas", "seixo", "rocha", "alvenaria", "madeira", "casca"]
const LADO := 384

static var _camadas: WeakRef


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


## O lugar (dos que têm `imagem` em locais.json) a que este ponto pertence, com folga, ou vazio. É aqui que o cenário novo começa e acaba:
## para o vale inteiro, basta devolver sempre um.
static func lugar_de(regiao: Regiao, c: Vector2, folga := 0.0) -> Dictionary:
	for l in regiao.locais.lista:
		var regra: Dictionary = l["regra"]
		if regra.has("imagem") and c.distance_to(l["c"]) < float(regra["imagem"]["raio"]) + float(regra["imagem"]["borda"]) + folga:
			return l
	return {}
