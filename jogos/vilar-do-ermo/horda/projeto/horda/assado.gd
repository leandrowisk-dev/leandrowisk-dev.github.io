class_name Assado
extends RefCounted
## O que `assar.gd` deixou pronto de um modelo: malha, ossos em imagem, cor e onde começa cada ação.

static var _indice: Dictionary = {}

var slug := ""
var alvo := 1500
var clipes: Dictionary = {}
## Malha feita à mão, com panos sem forro.
var duas_faces := false
var malha: ArrayMesh
var pele: ArrayMesh
var ossos: Texture2D
var cor: Texture2D


static func de(o_slug: String, o_alvo := 1500) -> Assado:
	if _indice.is_empty():
		_indice = JSON.parse_string(FileAccess.get_file_as_string("res://assado/assado.json"))
	var a := Assado.new()
	a.slug = o_slug
	a.alvo = o_alvo
	a.clipes = _indice[o_slug]["clipes"]
	a.duas_faces = o_alvo == 1500 and _indice[o_slug].get("duas_faces", false)
	a.malha = load("res://assado/%s_%d.res" % [o_slug, o_alvo])
	a.pele = load("res://assado/%s_%d_pele.res" % [o_slug, o_alvo])
	a.ossos = load("res://assado/%s_ossos.res" % o_slug)
	a.cor = load("res://assado/%s_%d_cor.res" % [o_slug, o_alvo])
	return a
