class_name AnelDoCorpo
extends Node3D
## Anel verde-água em volta do corpo que ainda serve. Mais largo no Cepo, mais forte no corpo da mira. Todos num desenho só (`Juntos`).

const COR := Color(0.2, 0.95, 0.68)

static var _tinta: StandardMaterial3D
static var _quantos := 0
var _largo := false
var _forca := 0.0
var _relogio := 0.0


static func criar(largo: bool) -> AnelDoCorpo:
	var a := AnelDoCorpo.new()
	a._largo = largo
	return a


func _enter_tree() -> void:
	_quantos += 1


func _exit_tree() -> void:
	_quantos -= 1


func _ready() -> void:
	position.y = 0.035
	if _tinta == null:
		_tinta = StandardMaterial3D.new()
		_tinta.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		_tinta.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		_tinta.vertex_color_use_as_albedo = true
		_tinta.albedo_color = COR
	Juntos.por(get_parent().get_parent(), "AneisLargos" if _largo else "Aneis", self, _malha.bind(1.02, 0.17) if _largo else _malha.bind(0.82, 0.09), _tinta,
		GeometryInstance3D.SHADOW_CASTING_SETTING_OFF, _cor)


static func _cor(a: AnelDoCorpo) -> Color:
	return Color(1, 1, 1, a._forca * (0.9 + 0.1 * sin(a._relogio * 4.0)))


## Com o chão cheio só o da mira se destaca: os outros baixam, para não virar um tapete de rodas.
func mostrar(mirado: bool, piscando: bool, resta: float) -> void:
	_forca = 1.0 if mirado else clampf(0.38 * 6.0 / maxi(_quantos, 1), 0.15, 0.38)
	if piscando:
		_forca *= 0.25 + 0.75 * float(fmod(resta, 0.5) > 0.22)


func _process(delta: float) -> void:
	_relogio += delta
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
