class_name FaixaNoChao
extends MeshInstance3D
## O chão aceso do golpe junto: um pedaço de arco na frente de cada um da linha. Enche até a hora do acerto.
## O desenho é exatamente a área que acerta (`Linha`); vaga vazia não acende.

const LADOS := 6

var _t := 0.0
var _dura := 1.0
var _some := 0.0


func _ready() -> void:
	material_override = AvisoNoChao.tinta()
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	hide()


func acender(faixa: Dictionary, segundos: float) -> void:
	_t = 0.0
	_dura = segundos
	_some = 0.0
	position = (faixa["centro"] as Vector3) + Vector3(0, 0.05, 0)
	var de: float = faixa["de"]
	var ate: float = faixa["ate"]
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	for p: Vector2 in faixa["pedacos"]:
		for i in LADOS:
			var a := lerpf(p.x, p.y, float(i) / LADOS)
			var b := lerpf(p.x, p.y, float(i + 1) / LADOS)
			var va := -1.0 + 2.0 * i / LADOS
			var vb := -1.0 + 2.0 * (i + 1) / LADOS
			for v: Array in [[de, a, va], [ate, a, va], [ate, b, vb], [de, a, va], [ate, b, vb], [de, b, vb]]:
				s.set_uv2(Vector2((ate - de) / 0.86, (p.y - p.x) * 0.5 * float(v[0])))
				s.set_uv(Vector2(0.14 + 0.86 * inverse_lerp(de, ate, v[0]), v[2]))
				s.add_vertex(Vector3(sin(v[1]), 0, -cos(v[1])) * float(v[0]))
	mesh = s.commit()
	show()


func apagar() -> void:
	_dura = minf(_dura, _t)


func _process(delta: float) -> void:
	if not visible:
		return
	_t += delta
	if _t >= _dura:
		_some += delta * 5.0
		if _some >= 1.0:
			hide()
			return
	var m := material_override as ShaderMaterial
	m.set_shader_parameter("cheio", clampf(_t / _dura, 0.0, 1.0))
	m.set_shader_parameter("forca", (1.0 - _some) * minf(_t * 10.0, 1.0))
