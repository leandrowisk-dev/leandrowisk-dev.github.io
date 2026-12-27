class_name Boneco
extends Node3D
## Um inimigo com esqueleto de verdade. `inteiro` = o modelo leve de hoje, com o material dele; senão, a malha reduzida e a luz da multidão.
## Quem manda na ação e na hora é a `Multidao`; aqui só se toca.

static var _sombreador: Shader = preload("res://horda/boneco.gdshader")
static var _tintas: Dictionary = {}

var tocador: AnimationPlayer
var malha: MeshInstance3D
var _clipe := -1
var _seg := 0.0
var _devido := 0.0


func _init(a: Assado, inteiro: bool) -> void:
	var cena: Node3D = Dados.cena("res://elenco/%s/%s_leve.glb" % [a.slug, a.slug]).instantiate()
	add_child(cena)
	tocador = cena.find_children("*", "AnimationPlayer", true, false)[0]
	tocador.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	malha = cena.find_children("*", "MeshInstance3D", true, false)[0]
	malha.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if not inteiro:
		malha.mesh = a.pele
		malha.material_override = tinta(a)


static func tinta(a: Assado) -> ShaderMaterial:
	var chave := "%s_%d" % [a.slug, a.alvo]
	if not _tintas.has(chave):
		var m := ShaderMaterial.new()
		m.shader = _sombreador
		m.set_shader_parameter("cor", a.cor)
		_tintas[chave] = m
	return _tintas[chave]


## Copia o que a multidão diz deste. `de_quanto` = só mexe nos ossos a cada tantos passos.
func seguir(m: Multidao, i: int, d: float, de_quanto: int, q: int) -> void:
	position = Vector3(m.lugar[i].x, -0.5 * m.fundo[i], m.lugar[i].y)
	rotation.y = m.giro[i]
	scale = Vector3.ONE * m.altura[i]
	_devido += d
	var troca := m.clipe[i] != _clipe or m.seg[i] < _seg - 0.3
	_seg = m.seg[i]
	if troca:
		_clipe = m.clipe[i]
		var nome: String = Multidao.CLIPES[_clipe]
		if not tocador.has_animation(nome):
			nome = "idle"
		tocador.play(nome, 0.12, m.ritmo[i])
		tocador.seek(_seg)
	elif (q + i) % de_quanto != 0 or m.estado[i] >= Multidao.E.CORPO:
		return
	tocador.speed_scale = 1.0
	tocador.advance(_devido)
	_devido = 0.0
