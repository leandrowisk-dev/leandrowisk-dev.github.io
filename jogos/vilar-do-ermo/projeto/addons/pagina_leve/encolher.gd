@tool
extends EditorExportPlugin
## Página mais leve: a cor sai inteira (512) e relevo, brilho e metal saem com 256 pixels. A 14 m de câmera não se nota.
## As imagens vão em Basis Universal (ETC1S): pesam no pacote o mesmo que a foto (webp) e, ao abrir, viram o formato comprimido que o
## aparelho tiver (BC7 no computador, ASTC ou ETC2 no celular), sem se abrirem. 512 de cor são 0,33 MB de vídeo, contra 1,33 em webp.
## Quem comprime é o `basisu` (`estudio-jogos/setup.py`): o da Godot só faz a outra qualidade, que pesa quatro vezes mais na página.
## Só no pacote exportado: `elenco/` e `elenco.json` ficam como estão.
## Mudou algo aqui, apague `.godot/exported`: a Godot guarda a cena já encolhida.

const Poses := preload("res://addons/pagina_leve/poses.gd")
const PASTA := "res://elenco/"
const LADO_DA_COR := 512
const LADO := 256
const LADO_MIUDO := 128
const MIUDAS: Array[String] = ["pes", "bracos", "pernas"]
## Qualidade do `basisu`, de 1 a 255. O relevo pede mais: a perda nele vira mancha de luz.
const FICA := 160
const FICA_DO_RELEVO := 192
## Imagens da gente em multidão. A transparência delas é a máscara da tinta.
const MULTIDAO := "res://multidao/"
## Os formatos de `image_compress_basisu.h` da Godot, com a marca de KTX2.
const RELEVO := 0 | 1 << 31
const COR := 1 | 1 << 31
const COR_E_MASCARA := 2 | 1 << 31
const SAO_COR: Array[StringName] = [&"albedo_texture", &"emission_texture"]
const MAPAS: Array[StringName] = [&"albedo_texture", &"normal_texture", &"orm_texture", &"metallic_texture", &"roughness_texture",
	&"ao_texture", &"emission_texture"]

var _feitas: Dictionary = {}
var _so_em_multidao: Array[String] = []


func _get_name() -> String:
	return "pagina_leve"


func _get_customization_configuration_hash() -> int:
	return hash([LADO_DA_COR, LADO, LADO_MIUDO, FICA, FICA_DO_RELEVO, 22, _so_em_multidao])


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


func _begin_customize_resources(_plataforma: EditorExportPlatform, _recursos: PackedStringArray) -> bool:
	return true


func _customize_resource(recurso: Resource, caminho: String) -> Resource:
	if not (caminho.begins_with(MULTIDAO) and caminho.ends_with("_cor.res")):
		return null
	var img := (recurso as Texture2D).get_image()
	img.clear_mipmaps()
	return _apertar(img, COR_E_MASCARA, FICA)


func _customize_scene(cena: Node, caminho: String) -> Node:
	if not caminho.begins_with(PASTA):
		return null
	_feitas.clear()
	Poses.aligeirar(cena)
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
	var nova := _apertar(img, RELEVO if normal else COR, FICA_DO_RELEVO if normal else FICA)
	_feitas[t] = nova
	return nova


## A imagem em ETC1S, com os degraus, dentro da textura portátil da Godot.
func _apertar(img: Image, tipo: int, qualidade: int) -> Texture2D:
	img.convert(Image.FORMAT_RGBA8)
	var dados := _basis(img, tipo, qualidade)
	if dados.is_empty():
		push_error("página leve: o basisu não comprimiu uma imagem")
		return null
	var cabeca := PackedByteArray()
	cabeca.resize(24)
	cabeca.encode_u16(0, PortableCompressedTexture2D.COMPRESSION_MODE_BASIS_UNIVERSAL)
	cabeca.encode_u16(2, 4)
	cabeca.encode_u32(4, Image.FORMAT_RGBA8)
	cabeca.encode_u32(8, Image.create_empty(img.get_width(), img.get_height(), true, Image.FORMAT_L8).get_mipmap_count() + 1)
	cabeca.encode_u32(12, img.get_width())
	cabeca.encode_u32(16, img.get_height())
	cabeca.encode_u32(20, tipo)
	var nova := PortableCompressedTexture2D.new()
	nova.keep_compressed_buffer = true
	nova._set_data(cabeca + dados)
	return nova


func _basis(img: Image, tipo: int, qualidade: int) -> PackedByteArray:
	var nome := OS.get_environment("APERTADAS") + ("/%s-%d-%d-%d" % [img.get_data().hex_encode().md5_text(), img.get_width(), tipo & 7, qualidade])
	if FileAccess.file_exists(nome + ".ktx2"):
		return FileAccess.get_file_as_bytes(nome + ".ktx2")
	img.save_png(nome + ".png")
	# os degraus fazem-se nos números tal como estão, como a Godot faz: é o aspeto que o jogo já tinha
	var pede := ["-ktx2", "-mipmap", "-mip_linear", "-q", str(qualidade), "-comp_level", "3"]
	match tipo:
		COR: pede.append("-no_alpha")
		COR_E_MASCARA: pede.append("-force_alpha")
		# vermelho numa folha e verde na outra: juntos, um estragava o outro. O azul, refá-lo o sombreador
		RELEVO: pede.append_array(["-normal_map", "-separate_rg_to_color_alpha"])
	var parcial := nome + "-%d.ktx2" % OS.get_process_id()  # um corte a meio não deixa meia imagem guardada
	pede.append_array([nome + ".png", "-output_file", parcial])
	var saida: Array = []
	if OS.execute(OS.get_environment("BASISU"), pede, saida, true) != 0:
		push_error("página leve: basisu falhou: %s" % "".join(saida).right(600))
	else:
		DirAccess.rename_absolute(parcial, nome + ".ktx2")
	DirAccess.remove_absolute(nome + ".png")
	return FileAccess.get_file_as_bytes(nome + ".ktx2")

