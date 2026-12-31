class_name SombraSimples
extends Node3D
## Sombra barata: uma forma simples que ninguém vê projeta no lugar da malha do personagem. Todas num desenho só (`Juntos`).

static var _tinta := StandardMaterial3D.new()
var _dono: Lutador
## Quantas vezes maior do que a de um homem.
var _vezes := 1.0


static func vestir(dono: Lutador, vezes := 1.0) -> void:
	var s := _por(dono, dono.ator.malhas)
	s._vezes = vezes
	s.scale *= vezes
	s._dono = dono


## Para quem nunca se deita: a forma fica sempre igual.
static func vestir_parado(dono: Ator) -> void:
	_por(dono, dono.malhas).set_process(false)


static func _por(no: Node3D, malhas: Array[MeshInstance3D]) -> SombraSimples:
	for m in malhas:
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		# em tela pequena a malha simplificada pela Godot deixa o forro do capuz furar o pano
		m.lod_bias = 16.0
	var s := SombraSimples.new()
	s.position.y = 0.85
	no.add_child(s)
	return s


func _ready() -> void:
	Juntos.por(get_parent().get_parent(), "Sombras", self, _forma, _tinta, GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY)


static func _forma() -> Mesh:
	var c := CylinderMesh.new()
	c.top_radius = 0.16
	c.bottom_radius = 0.36
	c.height = 1.7
	c.radial_segments = 8
	c.rings = 1
	return c


func _process(delta: float) -> void:
	var alto := 1.0
	var largo := 1.0
	if _dono.ator.acao == "death":
		alto = 0.22
		largo = 1.6
	elif _dono.ator.acao == "spawn":
		alto = clampf((_dono.ator.tempo - 1.3) / 0.8, 0.02, 1.0)
	scale.y = move_toward(scale.y, alto * _vezes, delta * 1.2 * _vezes)
	scale.x = move_toward(scale.x, largo * _vezes, delta * 0.8 * _vezes)
	scale.z = scale.x
	position.y = 0.85 * scale.y
