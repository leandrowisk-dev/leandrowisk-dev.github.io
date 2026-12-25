class_name SinaisDoEvento
extends Node3D
## Os objetos do evento de agora: as covas do Transbordo, a batida no nevoeiro, a luz à porta de cada janela acesa.
## Tudo numa malha por material, e as marcas de luz noutra: até 4 desenhos. Só mostra.

const VERDE := Color(0.3, 1.0, 0.72)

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
	_marcas.material_override = SinaisDosLugares.tinta()
	_marcas.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_marcas)
	if regente == null:
		covas(_covas, [{"c": Vector2.ZERO, "custo": 60, "usada": false}])


## As cinco numa malha só. Quanto custam lê-se nas luzes da lápide: uma, duas ou três.
static func covas(pai: Node3D, quais: Array) -> void:
	var p := Pedreiro.new(77)
	for q: Dictionary in quais:
		var o := Regiao.em3(q["c"])
		var terra := Color(0.23, 0.21, 0.2)
		if q["usada"]:
			p.caixa("terra", Transform3D(Basis(Vector3.UP, 0.1), o + Vector3(0, 0.12, 0)), Vector3(1.3, 0.28, 2.1), terra)
		else:
			p.caixa("luz", Transform3D(Basis.IDENTITY, o + Vector3(0, 0.03, 0)), Vector3(1.25, 0.03, 2.1), Color(0.02, 0.05, 0.045))
			p.caixa("luz", Transform3D(Basis.IDENTITY, o + Vector3(0, 0.04, 0)), Vector3(0.75, 0.03, 1.5), Color(0.06, 0.34, 0.25))
			for lado: float in [-1.0, 1.0]:
				p.caixa("terra", Transform3D(Basis(Vector3.BACK, lado * 0.5), o + Vector3(lado * 0.85, 0.1, 0)), Vector3(0.55, 0.3, 2.4), terra * (1.0 + 0.1 * lado))
			p.caixa("terra", Transform3D(Basis(Vector3.RIGHT, 0.5), o + Vector3(0, 0.08, 1.25)), Vector3(1.5, 0.26, 0.5), terra)
		var luzes := maxi(int(q["custo"]) / 20, 1)
		var alto := 1.0 + 0.35 * luzes
		p.caixa("muro", Transform3D(Basis(Vector3.RIGHT, -0.06), o + Vector3(0, alto / 2.0, -1.4)), Vector3(1.0, alto, 0.22), Color(0.42, 0.43, 0.44))
		if not q["usada"]:
			for i in luzes:
				p.caixa("luz", Transform3D(Basis(Vector3.BACK, PI / 4.0), o + Vector3(0, 0.62 + 0.38 * i, -1.24)), Vector3(0.22, 0.22, 0.06), VERDE)
	p.entregar(pai)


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
