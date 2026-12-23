class_name AnelDoCorpo
extends MeshInstance3D
## Anel verde-água em volta do corpo que ainda serve. Mais largo no Cepo, mais forte no corpo da mira.

const COR := Color(0.2, 0.95, 0.68)

var _material := StandardMaterial3D.new()
var _forca := 0.0
var _relogio := 0.0


static func criar(largo: bool) -> AnelDoCorpo:
	var a := AnelDoCorpo.new()
	a.mesh = _malha(0.82 if not largo else 1.02, 0.09 if not largo else 0.17)
	return a


func _ready() -> void:
	position.y = 0.035
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_material.vertex_color_use_as_albedo = true
	_material.albedo_color = Color(COR, 0.0)  # senão nasce branco por um quadro
	material_override = _material


func mostrar(mirado: bool, piscando: bool, resta: float) -> void:
	_forca = 1.0 if mirado else 0.38
	if piscando:
		_forca *= 0.25 + 0.75 * float(fmod(resta, 0.5) > 0.22)


func _process(delta: float) -> void:
	_relogio += delta
	var pulso := 0.9 + 0.1 * sin(_relogio * 4.0)
	_material.albedo_color = Color(COR, _forca * pulso)
	scale = Vector3.ONE * (1.0 + 0.03 * sin(_relogio * 4.0))


## Coroa chata de bordas esfumadas (uma malha só, um desenho).
static func _malha(raio: float, grossura: float) -> Mesh:
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	var raios := [raio - grossura * 2.2, raio - grossura * 0.5, raio + grossura * 0.5, raio + grossura * 1.6]
	var forcas := [0.0, 1.0, 1.0, 0.0]
	const LADOS := 40
	for i in LADOS:
		for f in 3:
			for par: Array in [[i, f], [i + 1, f], [i + 1, f + 1], [i, f], [i + 1, f + 1], [i, f + 1]]:
				var ang: float = TAU * par[0] / LADOS
				s.set_color(Color(1, 1, 1, forcas[par[1]]))
				s.add_vertex(Vector3(sin(ang), 0, cos(ang)) * float(raios[par[1]]))
	return s.commit()
