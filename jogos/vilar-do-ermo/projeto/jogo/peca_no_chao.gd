class_name PecaNoChao
extends Node3D
## Uma peça caída: a foto dela em pé e, conforme a raridade, a luz. Comum: nada. Mágica: um feixe baixo. Rara: um feixe alto.
## Lendária: a coluna de miolo branco e o aro duplo que gira. Lê-se sem cor: a altura do feixe conta a raridade.

## [largura e altura do feixe em metros, raio do halo, raio do aro]
const LUZ := {"magico": [0.34, 1.3, 0.62, 0.0], "raro": [0.5, 3.2, 0.95, 0.0], "lendario": [0.85, 6.2, 1.6, 1.0]}
const FOLHA := Vector2(512, 512)
const FEIXE := Rect2(2, 0, 60, 512)
const ARO := Rect2(80, 0, 344, 168)
const HALO := Rect2(80, 200, 128, 128)

static var _malhas: Dictionary = {}
static var _tinta: StandardMaterial3D

## A queda: a peça salta e assenta, e só então a luz sobe. Quanto dura, em segundos.
const SALTO_S := 0.45
const LUZ_S := 0.35

var _luz: MeshInstance3D
var _foto := Sprite3D.new()
var _t := 0.0
var _ensaio := false


## `item` vazio: só a luz (o ensaio do carregamento).
func _init(raridade: String, item := {}) -> void:
	if LUZ.has(raridade):
		_luz = MeshInstance3D.new()
		_luz.mesh = _malha(raridade)
		_luz.material_override = tinta()
		_luz.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_luz.position.y = -0.42
		add_child(_luz)
	_ensaio = item.is_empty()
	var foto := _foto
	foto.texture = Folhas.imagem("itens")
	foto.region_enabled = true
	foto.region_rect = Folhas.regiao("itens", FolhaDeCelas.figura(item) if not item.is_empty() else "arma_t0")
	foto.pixel_size = 0.95 / maxf(foto.region_rect.size.x, foto.region_rect.size.y)
	foto.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	foto.modulate = Color(1.25, 1.25, 1.25)
	foto.render_priority = 1  # por cima da sua própria luz
	foto.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(foto)


func _process(delta: float) -> void:
	_t += delta
	var f := clampf(_t / SALTO_S, 0.0, 1.0)
	_foto.position.y = 1.3 * 4.0 * f * (1.0 - f) if not _ensaio else 0.0
	if _luz:
		_luz.rotation.y += delta * 0.9
		var sobe := clampf((_t - SALTO_S * 0.7) / LUZ_S, 0.0, 1.0) if not _ensaio else 1.0
		var largo := 1.0 + 0.8 * sin(sobe * PI)  # um clarão ao abrir, e assenta
		_luz.scale = Vector3(largo, maxf(1.0 - pow(1.0 - sobe, 3.0), 0.01), largo)


static func tinta() -> StandardMaterial3D:
	if _tinta == null:
		_tinta = StandardMaterial3D.new()
		_tinta.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		_tinta.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		_tinta.cull_mode = BaseMaterial3D.CULL_DISABLED
		_tinta.vertex_color_use_as_albedo = true
		_tinta.vertex_color_is_srgb = true  # sem isto as cores saíam lavadas
		_tinta.disable_fog = true
		_tinta.albedo_texture = load(Folhas.PASTA + "queda.png")
		_tinta.disable_receive_shadows = true
	return _tinta


## Tudo numa malha só: dois feixes cruzados (veem-se de qualquer lado), o halo e o aro deitados no chão.
static func _malha(raridade: String) -> Mesh:
	if _malhas.has(raridade):
		return _malhas[raridade]
	var m: Array = LUZ[raridade]
	var cor := (Estilo.RARIDADES[raridade] as Color)
	cor.s = minf(cor.s * 1.25, 1.0)  # ao sol a cor perde força
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	for lado: Vector3 in [Vector3.RIGHT, Vector3.BACK]:
		_quadro(s, lado * float(m[0]) / 2.0, Vector3.UP * float(m[1]) / 2.0, Vector3.UP * float(m[1]) / 2.0, FEIXE, Color(cor, 1.0))
		if raridade == "lendario":  # o miolo branco
			_quadro(s, lado * float(m[0]) * 0.27, Vector3.UP * float(m[1]) * 0.47, Vector3.UP * float(m[1]) * 0.47, FEIXE, Color(1, 0.96, 0.88, 1.0))
	_quadro(s, Vector3.RIGHT * float(m[2]), Vector3.FORWARD * float(m[2]), Vector3.UP * 0.02, HALO, Color(cor, 1.0))
	if m[3] > 0.0:
		_quadro(s, Vector3.RIGHT * float(m[3]), Vector3.FORWARD * float(m[3]), Vector3.UP * 0.04, ARO, cor.lightened(0.2))
	_malhas[raridade] = s.commit()
	return _malhas[raridade]


static func _quadro(s: SurfaceTool, x: Vector3, y: Vector3, centro: Vector3, r: Rect2, cor: Color) -> void:
	for q: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, -1), Vector2(1, 1), Vector2(-1, 1)]:
		s.set_color(cor)
		s.set_uv((r.position + Vector2(q.x * 0.5 + 0.5, 0.5 - q.y * 0.5) * r.size) / FOLHA)
		s.add_vertex(centro + x * q.x + y * q.y)
