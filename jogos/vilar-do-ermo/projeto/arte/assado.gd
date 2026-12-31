class_name Assado
extends RefCounted
## O que `estudio-jogos/multidao.py` deixou pronto de um personagem: malha, ossos em imagem, cor e onde começa cada ação.

static var _lidas: Array[WeakRef] = []

var slug := ""
## Nome da ação -> {linha, dura, ciclo, em}. `em` = os segundos de cada quadro guardado, a partir de `linha`: não são todos à mesma distância.
var clipes: Dictionary = {}
## Osso -> onde está em cada linha: [giro x, y, z, w, lugar x, y, z].
var pontos: Dictionary = {}
var malha: ArrayMesh
var tinta := ShaderMaterial.new()
## As mesmas ações só com a duração: quem conta o tempo é um `AnimationPlayer` como o dos outros, sem ossos para mexer.
var acoes := AnimationLibrary.new()


static func ha(o_slug: String) -> bool:
	return Dados.ficha(o_slug).get("opcoes", {}).has("multidao")


## Este só aparece em multidão: o modelo de corpo inteiro não vai na página.
static func so_em_multidao(o_slug: String) -> bool:
	return Dados.ficha(o_slug).get("opcoes", {}).get("multidao", {}).get("so", false)


## As tintas da gente que já foi lida, para lhes dizer a luz de agora.
static func tintas() -> Array[ShaderMaterial]:
	var saida: Array[ShaderMaterial] = []
	for w in _lidas:
		var t: ShaderMaterial = w.get_ref()
		if t:
			saida.append(t)
	return saida


static func de(o_slug: String) -> Assado:
	return Dados.uma_vez("multidao/" + o_slug, _ler.bind(o_slug))


static func _ler(o_slug: String) -> Assado:
	var a := Assado.new()
	var onde := "res://multidao/" + o_slug
	var ficha: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(onde + ".json"))
	a.slug = o_slug
	a.clipes = ficha["clipes"]
	a.pontos = ficha["pontos"]
	a.malha = load(onde + ".res")
	a.tinta.shader = load("res://arte/multidao%s.gdshader" % ("_duas_faces" if ficha["duas_faces"] else ""))
	_lidas = _lidas.filter(func(w: WeakRef) -> bool: return w.get_ref() != null)
	_lidas.append(weakref(a.tinta))
	a.tinta.set_shader_parameter("ossos", load(onde + "_ossos.res"))
	a.tinta.set_shader_parameter("cor", load(onde + "_cor.res"))
	for nome: String in a.clipes:
		a.clipes[nome]["em"] = PackedFloat32Array(a.clipes[nome]["em"])
		var anim := Animation.new()
		anim.length = float(a.clipes[nome]["dura"])
		anim.loop_mode = Animation.LOOP_LINEAR if a.clipes[nome]["ciclo"] else Animation.LOOP_NONE
		a.acoes.add_animation(nome, anim)
	return a
