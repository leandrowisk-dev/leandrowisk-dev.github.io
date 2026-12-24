class_name SetaDoCaminho
extends MeshInstance3D
## O desenho da seta do chão. Para onde ela aponta é com quem herda.

var _material := StandardMaterial3D.new()
var _forca := 0.0
var _relogio := 0.0


func _ready() -> void:
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	for v: Vector3 in [Vector3(-0.42, 0, 0.0), Vector3(0, 0, 0.55), Vector3(0, 0, 0.22), Vector3(0, 0, 0.22), Vector3(0, 0, 0.55), Vector3(0.42, 0, 0.0),
			Vector3(-0.42, 0, -0.45), Vector3(0, 0, 0.1), Vector3(0, 0, -0.23), Vector3(0, 0, -0.23), Vector3(0, 0, 0.1), Vector3(0.42, 0, -0.45)]:
		s.set_normal(Vector3.UP)
		s.add_vertex(v)
	mesh = s.commit()
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_material.cull_mode = BaseMaterial3D.CULL_DISABLED
	material_override = _material
	visible = false

