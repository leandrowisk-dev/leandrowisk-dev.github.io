class_name SombraSimples
extends MeshInstance3D
## Sombra barata: uma forma simples que ninguém vê projeta no lugar da malha do personagem.

static var _forma: WeakRef
var _dono: Lutador


static func vestir(dono: Lutador) -> void:
	for m in dono.ator.malhas:
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		# em tela pequena a malha simplificada pela Godot deixa o forro do capuz furar o pano
		m.lod_bias = 16.0
	var s := SombraSimples.new()
	s._dono = dono
	dono.add_child(s)


func _ready() -> void:
	if _forma == null or _forma.get_ref() == null:
		var c := CylinderMesh.new()
		c.top_radius = 0.16
		c.bottom_radius = 0.36
		c.height = 1.7
		c.radial_segments = 8
		c.rings = 1
		mesh = c
		_forma = weakref(c)
	else:
		mesh = _forma.get_ref()
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY


func _process(delta: float) -> void:
	var alto := 1.0
	var largo := 1.0
	if _dono.ator.acao == "death":
		alto = 0.22
		largo = 1.6
	elif _dono.ator.acao == "spawn":
		alto = clampf((_dono.ator.tempo - 1.3) / 0.8, 0.02, 1.0)
	scale.y = move_toward(scale.y, alto, delta * 1.2)
	scale.x = move_toward(scale.x, largo, delta * 0.8)
	scale.z = scale.x
	position.y = 0.85 * scale.y
