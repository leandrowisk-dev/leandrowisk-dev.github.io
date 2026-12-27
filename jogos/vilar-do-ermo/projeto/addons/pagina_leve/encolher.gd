@tool
extends EditorExportPlugin
## Página mais leve: a cor sai inteira (512) e relevo, brilho e metal saem com 256 pixels. A 14 m de câmera não se nota.
## As imagens vão como foto (webp com perda): 512 de cor pesam uns 40 KB, menos da metade do que 256 pesavam no formato
## da placa de vídeo. Em troca, abertas, ficam sem compressão: 512 de cor são 1 MB de vídeo. Por isso a peça de kit, pequena na
## tela, tem a cor em 256 e brilho em 128, e bota, luva e calça o relevo em 128: com tudo em 512 o jogo pedia 175 MB.
## Só no pacote exportado: `elenco/` e `elenco.json` ficam como estão.
## Mudou algo aqui, apague `.godot/exported`: a Godot guarda a cena já encolhida.

const PASTA := "res://elenco/"
const LADO_DA_COR := 512
const LADO := 256
const LADO_MIUDO := 128
const MIUDAS: Array[String] = ["pes", "bracos", "pernas"]
## Quanto da foto fica, de 0 a 1. O relevo pede mais: a perda nele vira mancha de luz.
const FICA := 0.8
const FICA_DO_RELEVO := 0.9
const SAO_COR: Array[StringName] = [&"albedo_texture", &"emission_texture"]
const MAPAS: Array[StringName] = [&"albedo_texture", &"normal_texture", &"orm_texture", &"metallic_texture", &"roughness_texture",
	&"ao_texture", &"emission_texture"]

var _feitas: Dictionary = {}
var _so_em_multidao: Array[String] = []


func _get_name() -> String:
	return "pagina_leve"


func _get_customization_configuration_hash() -> int:
	return hash([LADO_DA_COR, LADO, LADO_MIUDO, FICA, FICA_DO_RELEVO, 9, _so_em_multidao])


## Quem só aparece em multidão já vai em `multidao/`: o corpo inteiro fica fora da página.
func _export_file(caminho: String, _tipo: String, _marcas: PackedStringArray) -> void:
	if caminho in _so_em_multidao:
		skip()


func _export_begin(_marcas: PackedStringArray, _debug: bool, _caminho: String, _opcoes: int) -> void:
	_so_em_multidao.clear()
	var elenco: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://dados/elenco.json"))
	for slug: String in elenco:
		if elenco[slug]["opcoes"].get("multidao", {}).get("so", false):
			_so_em_multidao.append(elenco[slug]["cena"])


func _begin_customize_scenes(_plataforma: EditorExportPlatform, _recursos: PackedStringArray) -> bool:
	return true


func _customize_scene(cena: Node, caminho: String) -> Node:
	if not caminho.begins_with(PASTA):
		return null
	_feitas.clear()
	var peca := caminho.get_file().contains("_t")
	var miuda := peca and caminho.get_file().get_slice("_", 0) in MIUDAS
	for malha: MeshInstance3D in cena.find_children("*", "MeshInstance3D", true, false):
		for i in malha.mesh.get_surface_count():
			var m := malha.mesh.surface_get_material(i) as BaseMaterial3D
			if m == null:
				continue
			for mapa in MAPAS:
				var t := m.get(mapa) as Texture2D
				if t == null:
					continue
				var normal := mapa == &"normal_texture"
				var lado := LADO_DA_COR if mapa in SAO_COR else LADO
				if peca:
					lado = LADO if mapa in SAO_COR or normal and not miuda else LADO_MIUDO
				m.set(mapa, _menor(t, normal, lado))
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
