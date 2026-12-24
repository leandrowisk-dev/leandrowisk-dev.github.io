class_name Rastro
extends MeshInstance3D
## A luz que a ponta da arma deixa no golpe: uma fita presa a um ponto do osso, que some do rabo para a ponta.
## Com `ate_alcance`, a fita vai até onde o golpe fere: o jogador vê o alcance de verdade, e não onde o cajado acaba.

## Pedaços entre um quadro e outro: a curva sai redonda mesmo com o corpo desenhado quadro sim, quadro não.
const FATIAS := 4

static var _guardado: WeakRef

var _regra: Dictionary = {}
var _quem: WeakRef
var _golpe := 0.0
var _cor := Color.WHITE
## No espaço de quem golpeia: a fita acompanha o corpo que anda e vira. Cada um: [borda de fora, borda de dentro, idade].
var _pontos: Array[Array] = []
var _fita := ImmediateMesh.new()


func _ready() -> void:
	var m: StandardMaterial3D = _guardado.get_ref() if _guardado else null
	if m == null:
		m = StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		m.vertex_color_use_as_albedo = true
		_guardado = weakref(m)
	mesh = _fita
	material_override = m
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	process_priority = 11  # depois do `RitmoDeAnimacao`: a pose deste quadro já está pronta
	hide()


## O golpe acabou de sair.
func seguir(quem: Lutador, regra: Dictionary) -> void:
	_quem = weakref(quem)
	_regra = regra
	_cor = Color(String(regra["cor"]))
	_golpe = INF
	_pontos.clear()
	hide()


## Uma fita qualquer, parada (tela de carregamento).
func ensaiar(onde: Vector3) -> void:
	_quem = null
	_regra = {"some_s": 1.0}
	_pontos.assign([[onde, onde + Vector3.DOWN * 0.3, 0.0], [onde + Vector3.RIGHT, onde + Vector3(1, -0.3, 0), 0.0]])
	global_transform = Transform3D.IDENTITY
	_desenhar()
	show()


func parar() -> void:
	_regra = {}
	_pontos.clear()
	hide()


func _process(delta: float) -> void:
	if _regra.is_empty():
		return
	var some := float(_regra["some_s"])
	for q in _pontos:
		q[2] += delta / some
	while not _pontos.is_empty() and float(_pontos[0][2]) >= 1.0 and _pontos.size() != 1:
		_pontos.pop_front()
	var ainda := _colher()
	if not ainda and (_pontos.size() < 2 or float(_pontos[-1][2]) >= 1.0):
		parar()
		return
	visible = _pontos.size() >= 2
	if visible:
		_desenhar()


## Junta a ponta deste quadro. Devolve se o golpe ainda está na hora de deixar rastro.
func _colher() -> bool:
	var quem: Lutador = _quem.get_ref() if _quem else null
	if quem == null or not quem.is_inside_tree():
		return false
	global_transform = Transform3D(quem.global_basis.orthonormalized(), quem.global_position)
	if quem.ator.acao != "attack":
		return false
	var falta := quem.ator.falta_para_o_impacto()
	if falta > _golpe:  # já é outro golpe
		return false
	_golpe = falta
	if falta > float(_regra["antes_s"]):
		return true
	if falta < -float(_regra["depois_s"]):
		return false
	var fora := to_local(quem.ator.ponto(_regra["ponta"]))
	var rumo := Vector3(fora.x, 0, fora.z)
	if _regra["ate_alcance"] and rumo.length() > 0.3:
		fora = rumo.normalized() * maxf(quem.alcance, rumo.length()) + Vector3(0, fora.y, 0)
	var dentro := fora - rumo.normalized() * float(_regra["largura_m"])
	if not _pontos.is_empty() and fora.distance_to(_pontos[-1][0]) < 0.02:
		return true  # o corpo não mexeu neste quadro
	_pontos.append([fora, dentro, 0.0])
	return true


func _desenhar() -> void:
	_fita.clear_surfaces()
	_fita.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
	for i in _pontos.size() - 1:
		var antes := _pontos[maxi(i - 1, 0)]
		var a := _pontos[i]
		var b := _pontos[i + 1]
		var depois := _pontos[mini(i + 2, _pontos.size() - 1)]
		for f in FATIAS + (1 if i == _pontos.size() - 2 else 0):
			var t := float(f) / FATIAS
			# some para trás ao longo da fita e com a idade: o rabo nunca acaba num corte reto
			var forca := clampf(1.0 - lerpf(a[2], b[2], t), 0.0, 1.0) * pow((i + t) / (_pontos.size() - 1), 1.5)
			_fita.surface_set_color(Color(_cor, forca * 0.7))
			_fita.surface_add_vertex((a[0] as Vector3).cubic_interpolate(b[0], antes[0], depois[0], t))
			_fita.surface_set_color(Color(_cor, 0.0))
			_fita.surface_add_vertex((a[1] as Vector3).cubic_interpolate(b[1], antes[1], depois[1], t))
	_fita.surface_end()
