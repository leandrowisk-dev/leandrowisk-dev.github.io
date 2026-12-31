class_name AvisoNoChao
extends MeshInstance3D
## Fatia vermelha no chão: onde o golpe vai cair. Enche do centro para fora e acerta quando chega à borda.
## O desenho é exatamente a área da regra (alcance e cone); uma malha e um desenho.

const COR := Color(1.0, 0.27, 0.12)
const LADOS := 24

## O aviso chega-se um palmo à câmara, sem mudar de lugar na tela: passa por cima de cova, seixo e erva baixa, e não de gente.
## Um sombreador só para todos os avisos: cada `Shader` novo é montado de novo pela placa, e isso trava o quadro.
static var _sombreador: WeakRef
static var _codigo := "shader_type spatial; render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled; uniform vec4 cor : source_color; uniform float cheio = 0.0; uniform float forca = 1.0; varying vec2 p; void vertex() { p = UV; vec3 v = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz; POSITION = PROJECTION_MATRIX * vec4(v * (1.0 - 0.24 / length(v)), 1.0); } void fragment() { float borda = max(smoothstep(0.90, 0.96, p.x), smoothstep(0.86, 0.95, abs(p.y))); float dentro = p.x < cheio ? 0.5 : 0.16; ALBEDO = cor.rgb; ALPHA = max(dentro, borda * 0.95) * forca * smoothstep(0.0, 0.12, p.x); }"

var _dono: Lutador
var _t := 0.0
var _dura := 1.0
var _some := 0.0
## Golpe em linha: até aqui a mira ainda segue o alvo, e o risco não enche.
var _trava := 0.0


func _ready() -> void:
	material_override = tinta()
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	hide()


## Tinta nova, com o sombreador de todos.
static func tinta() -> ShaderMaterial:
	var s: Shader = _sombreador.get_ref() if _sombreador else null
	if s == null:
		s = Shader.new()
		s.code = _codigo
		_sombreador = weakref(s)
	var m := ShaderMaterial.new()
	m.shader = s
	m.set_shader_parameter("cor", COR)
	m.render_priority = 4  # o aviso manda: pinta-se por cima do fogo, da névoa e da geada dele
	return m


func anunciar(dono: Lutador, alcance: float, cone: float, segundos: float) -> void:
	_dono = dono
	_t = 0.0
	_dura = segundos
	_some = 0.0
	_trava = 0.0
	mesh = _fatia(alcance, acos(cone))
	_seguir()
	show()


## Risco reto, de `de` a `ate` metros à frente. Fraco enquanto a mira segue; travou, começa a encher e não se mexe mais.
func riscar(dono: Lutador, de: float, ate: float, meia: float, trava: float, segundos: float) -> void:
	anunciar(dono, ate, 0.5, segundos)
	_trava = trava
	mesh = _tira(de, ate, meia)


func _seguir() -> void:
	position = _dono.global_position + Vector3(0, 0.045, 0)
	rotation.y = _dono.rotation.y


func _process(delta: float) -> void:
	if not visible or is_inside_tree() and get_tree().paused:
		return
	_t += delta
	var vale := is_instance_valid(_dono) and _dono.vivo() and _dono.ator.acao == "attack"
	if vale and _t < _dura:
		_seguir()
	else:
		_some += delta * (6.0 if _t >= _dura else 12.0)
		if _some >= 1.0:
			hide()
			return
	var m := material_override as ShaderMaterial
	m.set_shader_parameter("cheio", clampf((_t - _trava) / maxf(_dura - _trava, 0.01), 0.0, 1.0))
	m.set_shader_parameter("forca", (1.0 - _some) * minf(_t * 10.0, 1.0) * (0.6 if _t < _trava else 1.0))


static func _tira(de: float, ate: float, meia: float) -> Mesh:
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	for v: Vector2 in [Vector2(0, -1), Vector2(1, -1), Vector2(1, 1), Vector2(0, -1), Vector2(1, 1), Vector2(0, 1)]:
		s.set_uv(Vector2(0.1 + 0.9 * v.x, v.y))
		s.add_vertex(Vector3(meia * v.y, 0, lerpf(de, ate, v.x)))
	return s.commit()


static func _fatia(raio: float, meia: float) -> Mesh:
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in LADOS:
		var a := -1.0 + 2.0 * i / LADOS
		var b := -1.0 + 2.0 * (i + 1) / LADOS
		# o meio tem o lado zero, senão as beiradas virariam um leque de riscos
		for v: Array in [[0.0, (a + b) / 2.0], [1.0, a], [1.0, b]]:
			s.set_uv(Vector2(v[0], v[1]))
			s.add_vertex(Vector3(sin(meia * v[1]), 0, cos(meia * v[1])) * raio * v[0])
	return s.commit()
