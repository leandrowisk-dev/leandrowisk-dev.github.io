class_name SinaisDoEvento
extends Node3D
## Os objetos do evento de agora: as covas do Transbordo, a batida no nevoeiro.
## Tudo numa malha por material, e as marcas de luz noutra: até 4 desenhos. Só mostra.

const ACESO := Estilo.DESTAQUE

var regente: Regente
var foco: Node3D
var _covas := Node3D.new()
var _marcas := MeshInstance3D.new()
var _de := ""
var _ultimas := ""


func _init(do_regente: Regente = null) -> void:
	name = "SinaisDoEvento"
	regente = do_regente


func _ready() -> void:
	add_child(_covas)
	_marcas.material_override = Claridade.tinta()
	_marcas.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_marcas)
	if regente == null:
		covas(_covas, [{"c": Vector2.ZERO, "custo": 60, "usada": false}])


## As cinco numa malha só. Quanto custam lê-se nas luzes da lápide: uma, duas ou três.
static func covas(pai: Node3D, quais: Array) -> void:
	var p := Pedreiro.new(77)
	var luz := Claridade.new()
	for q: Dictionary in quais:
		var o := Regiao.em3(q["c"])
		var terra := Color(0.23, 0.2, 0.175)
		if q["usada"]:
			for i in 14:  # tapada: um monte de torrões
				var a := i * 2.4
				var r := sqrt(i / 14.0)
				_torrao(p, o + Vector3(cos(a) * r * 0.55, 0.16 - 0.1 * r, sin(a) * r * 0.95), 0.62, terra)
		else:
			luz.placa(Claridade.COVA, o + Vector3(0, 0.045, 0), Vector3(0.78, 0, 0), Vector3(0, 0, 1.22), ACESO)
			for i in 22:  # a terra tirada, amontoada à beira
				var a := TAU * i / 22.0
				var fora := Vector3(signf(cos(a)) * pow(absf(cos(a)), 0.6) * 0.88, 0, signf(sin(a)) * pow(absf(sin(a)), 0.6) * 1.3)
				if fora.z > -1.15:
					_torrao(p, o + fora * p.sorte.randf_range(0.97, 1.16), p.sorte.randf_range(0.28, 0.5), terra)
		var luzes := maxi(int(q["custo"]) / 20, 1)
		var alto := 1.0 + 0.35 * luzes
		var t := Transform3D(Basis(Vector3.RIGHT, -0.06), o + Vector3(0, alto / 2.0, -1.4))
		p.caixa("muro", t, Vector3(1.0, alto, 0.22), Color(0.42, 0.43, 0.44))
		p.caixa("muro", t * Transform3D(Basis.IDENTITY, Vector3(0, alto / 2.0 + 0.07, 0)), Vector3(0.72, 0.16, 0.2), Color(0.4, 0.41, 0.42))
		if not q["usada"]:
			for i in luzes:  # talhos na pedra, com lume dentro: um, dois ou três
				var y := 0.62 + 0.36 * i - alto / 2.0
				luz.veio(t * Vector3(-0.36, y - 0.06, 0.13), t * Vector3(0.36, y + 0.06, 0.13), 0.12, t.basis.z, ACESO)
	p.entregar(pai)
	if luz.malha():
		pai.add_child(luz.entregar())


static func _torrao(p: Pedreiro, onde: Vector3, tam: float, cor: Color) -> void:
	var s := p.sorte
	p.caixa("terra", Transform3D(Basis.from_euler(Vector3(s.randf_range(-0.5, 0.5), s.randf() * TAU, s.randf_range(-0.5, 0.5))), onde + Vector3(0, tam * 0.12, 0)), Vector3(tam, tam * 0.5, tam * 0.75), p.variar(cor, 0.22))


func _process(_delta: float) -> void:
	if regente == null:
		return
	var ev := regente.agora
	visible = ev != null and foco != null and ev.distancia(foco.global_position) < 40.0
	if not visible:
		return
	var agora := "%s %d %d" % [ev.id, ev.get_instance_id(), ev.versao]
	if agora != _de:
		_de = agora
		for no in _covas.get_children():
			_covas.remove_child(no)
			no.queue_free()
		if ev is Transbordo:
			covas(_covas, (ev as Transbordo).covas)
	var marcas := ev.marcas()
	if str(marcas) != _ultimas:
		_ultimas = str(marcas)
		_marcas.mesh = SinaisDosLugares.malha(marcas) if not marcas.is_empty() else null
	_marcas.visible = _marcas.mesh != null
