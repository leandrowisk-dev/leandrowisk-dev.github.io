@tool
extends EditorExportPlugin
## O Venâncio cheio tem dezenas de texturas e sozinho estoura o teto de 50 MB da página.
## Aqui elas saem com 256 pixels (brilho, metal e sombra, 128: na tela não se nota), só no pacote exportado: `elenco/` e `elenco.json` ficam como estão.
## Nos outros a cor fica inteira e só relevo e brilho saem com 256: a 14 m de câmera não se nota.
## Quando chegar a versão leve dele, apague esta pasta e a linha [editor_plugins] do project.godot.

const PASTA := "res://elenco/venancio-cardo/"
const DOS_OUTROS := "res://elenco/"
const LADO := 256
const LADO_DO_BRILHO := 128
const DE_COR: Array[StringName] = [&"albedo_texture", &"normal_texture", &"emission_texture"]
const MAPAS: Array[StringName] = [&"albedo_texture", &"normal_texture", &"orm_texture", &"metallic_texture", &"roughness_texture",
	&"ao_texture", &"emission_texture"]

var _feitas: Dictionary = {}


func _get_name() -> String:
	return "pagina_leve"


func _get_customization_configuration_hash() -> int:
	return hash([LADO, LADO_DO_BRILHO, 4])


func _begin_customize_scenes(_plataforma: EditorExportPlatform, _recursos: PackedStringArray) -> bool:
	return true


func _customize_scene(cena: Node, caminho: String) -> Node:
	if not caminho.begins_with(DOS_OUTROS):
		return null
	_feitas.clear()
	var dele := caminho.begins_with(PASTA)
	for malha: MeshInstance3D in cena.find_children("*", "MeshInstance3D", true, false):
		for i in malha.mesh.get_surface_count():
			var m := malha.mesh.surface_get_material(i) as BaseMaterial3D
			if m == null:
				continue
			for mapa in MAPAS:
				var t := m.get(mapa) as Texture2D
				if t and not dele:
					if mapa not in [&"albedo_texture", &"emission_texture"]:
						m.set(mapa, _menor(t, mapa == &"normal_texture", LADO))
				elif t:
					m.set(mapa, _menor(t, mapa == &"normal_texture", LADO if mapa in DE_COR else LADO_DO_BRILHO))
	return cena


func _menor(t: Texture2D, normal: bool, lado: int) -> Texture2D:
	if _feitas.has(t):
		return _feitas[t]
	if t in _feitas.values() or maxi(t.get_width(), t.get_height()) <= lado:
		return t
	var img := t.get_image()
	if img == null or img.is_empty():
		push_error("página leve: não li uma textura de %s" % PASTA)
		return t
	if img.is_compressed():
		img.decompress()
	img.clear_mipmaps()
	var f := float(lado) / maxi(img.get_width(), img.get_height())
	img.resize(maxi(4, roundi(img.get_width() * f)), maxi(4, roundi(img.get_height() * f)), Image.INTERPOLATE_LANCZOS)
	if normal:
		_refazer_azul(img)
	img.generate_mipmaps(normal)
	var nova := PortableCompressedTexture2D.new()
	nova.keep_compressed_buffer = true
	nova.create_from_image(img, PortableCompressedTexture2D.COMPRESSION_MODE_BASIS_UNIVERSAL, normal)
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
