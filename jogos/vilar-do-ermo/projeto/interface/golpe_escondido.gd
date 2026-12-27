class_name GolpeEscondido
extends Control
## Alguém prepara um golpe por trás de um botão, onde o dedo o tapa: uma seta vermelha na beira livre diz de que lado vem.

const MOSTRA_S := 2.0
const LADO := 46.0

## O que tapa: botões, esferas, minimapa. Quem os conhece é o HUD.
var tapam: Array[Control] = []
var frade: Node3D
## Quem prepara: {id: [WeakRef, segundos que faltam]}
var _quem: Dictionary = {}


func _init() -> void:
	name = "GolpeEscondido"
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	Eventos.golpe_anunciado.connect(func(q: Node3D, _a: float, _c: float, s: float) -> void: preparar(q, s))
	Eventos.risco_anunciado.connect(func(q: Node3D, _de: float, _ate: float, _m: float, _t: float, s: float) -> void: preparar(q, s))
	Eventos.investida_anunciada.connect(func(q: Node3D) -> void: preparar(q, MOSTRA_S))


func preparar(q: Node3D, segundos: float) -> void:
	_quem[q.get_instance_id()] = [weakref(q), maxf(segundos, 0.3)]


func _process(delta: float) -> void:
	if _quem.is_empty():
		return
	if not get_tree().paused:
		for id: int in _quem.keys():
			_quem[id][1] -= delta
			if _quem[id][1] <= 0.0:
				_quem.erase(id)
	queue_redraw()


func _tapado(p: Vector2, folga := 0.0) -> bool:
	return tapam.any(func(c: Control) -> bool:
		if not c.is_visible_in_tree():
			return false
		if c is BotaoAcao or c is Minimapa:
			return p.distance_to(c.position + c.size / 2.0) < c.size.x / 2.0 + folga
		return Rect2(c.position, c.size).grow(folga).has_point(p))


## [onde se põe a seta, para onde aponta] de cada golpe que não se vê.
func setas() -> Array[Array]:
	var saida: Array[Array] = []
	var camera := get_viewport().get_camera_3d()
	if camera == null or not is_instance_valid(frade):
		return saida
	var dele := camera.unproject_position(frade.global_position + Vector3(0, 0.9, 0))
	for par: Array in _quem.values():
		var q: Lutador = (par[0] as WeakRef).get_ref()
		if q == null or not q.vivo() or not q.is_inside_tree():
			continue
		var p := camera.unproject_position(q.global_position + Vector3(0, 1.0, 0))
		if not _tapado(p):
			continue
		var para := (dele - p).normalized()
		var onde := p
		while _tapado(onde, LADO * 0.62) and onde.distance_to(dele) > LADO * 1.5:
			onde += para * 6.0
		saida.append([onde, -para])
	return saida


func _draw() -> void:
	var pulso := 1.0 + 0.14 * sin(Time.get_ticks_msec() * 0.018)
	for s in setas():
		draw_set_transform(s[0], (s[1] as Vector2).angle() + PI / 2.0, Vector2.ONE * pulso)
		Folhas.no_meio(self, "luta", "seta", Vector2.ZERO, LADO, Color(0.1, 0.01, 0.01))
		Folhas.no_meio(self, "luta", "seta", Vector2(0, 1), LADO * 0.72, AvisoNoChao.COR)
	draw_set_transform(Vector2.ZERO)
