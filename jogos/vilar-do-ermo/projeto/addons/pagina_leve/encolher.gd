@tool
extends EditorExportPlugin
## Página mais leve: a cor sai inteira (512) e relevo, brilho e metal saem com 256 pixels. A 14 m de câmera não se nota.
## As imagens vão como foto (webp com perda): 512 de cor pesam uns 40 KB, menos da metade do que 256 pesavam no formato
## da placa de vídeo. Em troca ocupam mais memória de vídeo depois de abertas.
## Só no pacote exportado: `elenco/` e `elenco.json` ficam como estão.
## Mudou algo aqui, apague `.godot/exported`: a Godot guarda a cena já encolhida.

const PASTA := "res://elenco/"
const LADO_DA_COR := 512
const LADO := 256
## Quanto da foto fica, de 0 a 1. O relevo pede mais: a perda nele vira mancha de luz.
const FICA := 0.8
const FICA_DO_RELEVO := 0.9
const SAO_COR: Array[StringName] = [&"albedo_texture", &"emission_texture"]
const MAPAS: Array[StringName] = [&"albedo_texture", &"normal_texture", &"orm_texture", &"metallic_texture", &"roughness_texture",
	&"ao_texture", &"emission_texture"]

var _feitas: Dictionary = {}


func _get_name() -> String:
	return "pagina_leve"


func _get_customization_configuration_hash() -> int:
	return hash([LADO_DA_COR, LADO, FICA, FICA_DO_RELEVO, 8])


func _begin_customize_scenes(_plataforma: EditorExportPlatform, _recursos: PackedStringArray) -> bool:
	return true


func _customize_scene(cena: Node, caminho: String) -> Node:
	if not caminho.begins_with(PASTA):
		return null
	_feitas.clear()
	for malha: MeshInstance3D in cena.find_children("*", "MeshInstance3D", true, false):
		for i in malha.mesh.get_surface_count():
			var m := malha.mesh.surface_get_material(i) as BaseMaterial3D
			if m == null:
				continue
			for mapa in MAPAS:
				var t := m.get(mapa) as Texture2D
				if t:
					m.set(mapa, _menor(t, mapa == &"normal_texture", LADO_DA_COR if mapa in SAO_COR else LADO))
	return cena


func _menor(t: Texture2D, normal: bool, lado: int) -> Texture2D:
	if _feitas.has(t):
		return _feitas[t]
	if t in _feitas.values():
		return t
	var img := t.get_image()
	if img == null or img.is_empty():
		push_error("página leve: não li uma textura de %s" % PASTA)
		return t
	if img.is_compressed():
		img.decompress()
	img.clear_mipmaps()
	var f := minf(1.0, float(lado) / maxi(img.get_width(), img.get_height()))
	img.resize(maxi(4, roundi(img.get_width() * f)), maxi(4, roundi(img.get_height() * f)), Image.INTERPOLATE_LANCZOS)
	if normal:
		_refazer_azul(img)
	img.generate_mipmaps(normal)
	var nova := PortableCompressedTexture2D.new()
	nova.keep_compressed_buffer = true
	nova.create_from_image(img, PortableCompressedTexture2D.COMPRESSION_MODE_LOSSY, normal, FICA_DO_RELEVO if normal else FICA)
	_feitas[t] = nova
	return nova


## O mapa de relevo guarda só vermelho e verde. Sem o azul, os mipmaps saem tortos e o pano fica manchado.
func _refazer_azul(img: Image) -> void:
	img.convert(Image.FORMAT_RGB8)
	for y in img.get_height():
		for x in img.get_width():
			var c := img.get_pixel(x, y)
			var n := Vector2(c.r, c.g) * 2.0 - Vector2.ONE
			c.b = sqrt(maxf(0.0, 1.0 - n.length_squared())) * 0.5 + 0.5
			img.set_pixel(x, y, c)
