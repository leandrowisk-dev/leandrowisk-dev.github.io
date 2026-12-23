class_name SetaDoCaminho
extends MeshInstance3D
## Seta no chão que mostra para onde seguir quando não há inimigo à vista.

const VISTA := 10.0

var partida: Partida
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


func _process(delta: float) -> void:
	_relogio += delta
	var destino := Vector3.INF
	if is_instance_valid(partida) and not partida.acabou() and not partida.inimigo_perto(VISTA):
		destino = partida.proximo_destino()
	_forca = move_toward(_forca, 0.0 if destino == Vector3.INF else 1.0, delta * 3.0)
	visible = _forca > 0.01
	if destino != Vector3.INF:
		var d := destino - partida.frade.position
		d.y = 0.0
		if d.length() > 0.3:
			position = partida.frade.position + d.normalized() * (1.5 + 0.12 * sin(_relogio * 5.0)) + Vector3(0, 0.05, 0)
			rotation.y = atan2(d.x, d.z)
	_material.albedo_color = Color(0.98, 0.86, 0.55, _forca * (0.62 + 0.25 * sin(_relogio * 5.0)))
