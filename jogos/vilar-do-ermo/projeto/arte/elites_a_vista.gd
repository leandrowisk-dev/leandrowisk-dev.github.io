class_name ElitesAVista
extends Node3D
## O que se vê dos poderes das elites: o círculo que enche e depois arde, a paliçada que sobe e o fio do laço. Vermelho-fogo, como todo
## o chão que faz mal. Só mostra; as regras são de `Elites`. Tudo nasce uma vez e volta a servir.

const FIO := Color(1.0, 0.62, 0.2)
const AREAS := 10
const MUROS := 2
const FIOS := 6
const LADOS := 40

static var _roda: Mesh

## {n, no, t, aviso, dura}
var _areas: Array[Dictionary] = []
var _muros: Array[Dictionary] = []
## {id de quem: {quem: WeakRef, com: Array}}
var _lacos := {}
var _fios: Array[MeshInstance3D] = []
var _relogio := 0.0


func _ready() -> void:
	name = "ElitesAVista"
	for i in AREAS:
		_areas.append({"no": _chapa(malha_da_roda()), "t": INF, "aviso": 1.0, "dura": 0.0, "n": -1})
	for i in MUROS:
		var no := Node3D.new()
		add_child(no)
		no.hide()
		_muros.append({"no": no, "marca": _chapa(null), "t": INF, "aviso": 1.0, "dura": 0.0, "estacas": []})
	for i in FIOS:
		var f := _chapa(AvisoNoChao._tira(0.0, 1.0, 0.5))
		var m := f.material_override as ShaderMaterial
		m.set_shader_parameter("cor", FIO)
		m.set_shader_parameter("cheio", 1.0)
		_fios.append(f)
	Eventos.area_anunciada.connect(_area)
	Eventos.area_apagou.connect(func(n: int) -> void:
		for a in _areas:
			if a["n"] == n:
				a.merge({"aviso": minf(a["t"], a["aviso"]), "dura": maxf(a["t"] - a["aviso"], 0.0)}, true))
	Eventos.areas_apagadas.connect(descansar)
	Eventos.muro_anunciado.connect(_muro)
	Eventos.elo_mudou.connect(func(quem: Node3D, com: Array) -> void:
		_lacos[quem.get_instance_id()] = {"quem": weakref(quem), "com": com.duplicate()})
	Eventos.voltou.connect(descansar)


func _chapa(malha: Mesh) -> MeshInstance3D:
	var no := MeshInstance3D.new()
	no.mesh = malha
	no.material_override = AvisoNoChao.tinta()
	no.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	no.hide()
	add_child(no)
	return no


## Um círculo de raio 1, para a tinta dos avisos.
static func malha_da_roda() -> Mesh:
	if _roda == null:
		var s := SurfaceTool.new()
		s.begin(Mesh.PRIMITIVE_TRIANGLES)
		for i in LADOS:
			for v: Vector2 in [Vector2(0, i + 0.5), Vector2(1, i), Vector2(1, i + 1)]:
				s.set_uv(Vector2(v.x, 0))
				s.set_uv2(Vector2(1, 0))
				s.add_vertex(Vector3(sin(TAU * v.y / LADOS), 0, cos(TAU * v.y / LADOS)) * v.x)
		_roda = s.commit()
	return _roda


## Uma estaca de pé, com a ponta aguçada. A origem é o chão.
static func _estaca(pai: Node3D, semente: int) -> void:
	var p := Pedreiro.new(semente)
	var cor := p.variar(Color(0.36, 0.26, 0.18), 0.2)
	for lado: float in [-0.21, 0.21]:
		var alto := 1.25 + p.sorte.randf_range(-0.12, 0.16)
		var torto := p.sorte.randf_range(-0.05, 0.05)
		p.tronco("madeira", Vector3(lado, -0.2, 0), Vector3(lado + torto, alto, 0), 0.19, 0.17, cor, 7)
		p.tronco("madeira", Vector3(lado + torto, alto, 0), Vector3(lado + torto * 1.3, alto + 0.34, 0), 0.17, 0.02, cor.lightened(0.18), 7)
	p.entregar(pai)


func _area(n: int, _que: String, onde: Vector3, raio: float, aviso: float, dura: float) -> void:
	show()
	var a: Dictionary = _areas.pop_front()
	_areas.append(a)
	a.merge({"t": 0.0, "aviso": aviso, "dura": dura, "n": n}, true)
	var no: MeshInstance3D = a["no"]
	no.position = onde + Vector3(0, 0.05, 0)
	no.scale = Vector3(raio, 1, raio)
	no.show()
	_pintar(no, 0.0, 0.0)


func _muro(_n: int, pontos: Array[Vector3], raio: float, aviso: float, dura: float) -> void:
	show()
	var m: Dictionary = _muros.pop_front()
	_muros.append(m)
	m.merge({"t": 0.0, "aviso": aviso, "dura": dura}, true)
	var no: Node3D = m["no"]
	while no.get_child_count() < pontos.size():
		var e := Node3D.new()
		no.add_child(e)
		_estaca(e, 90 + no.get_child_count())
	var de := pontos[0]
	var ate := pontos[-1]
	for i in no.get_child_count():
		var e := no.get_child(i) as Node3D
		e.visible = i < pontos.size()
		if e.visible:
			e.position = pontos[i]
			e.rotation.y = -atan2(ate.z - de.z, ate.x - de.x)
	no.show()
	no.position.y = -1.9
	var marca: MeshInstance3D = m["marca"]
	marca.mesh = AvisoNoChao._tira(0.0, 1.0, 0.5)
	marca.show()
	_esticar(marca, de + (de - ate).normalized() * raio, ate + (ate - de).normalized() * raio, raio * 2.0)


## Uma tira do chão de um ponto ao outro.
func _esticar(no: MeshInstance3D, de: Vector3, ate: Vector3, largo: float) -> void:
	var d := ate - de
	d.y = 0.0
	no.transform = Transform3D(Basis(Vector3.UP, atan2(d.x, d.z)).scaled_local(Vector3(largo, 1.0, maxf(d.length(), 0.05))), Vector3(de.x, 0.06, de.z))


static func _pintar(no: MeshInstance3D, cheio: float, forca: float) -> void:
	var m := no.material_override as ShaderMaterial
	m.set_shader_parameter("cheio", cheio)
	m.set_shader_parameter("forca", forca)


func _process(delta: float) -> void:
	_relogio += delta
	for a in _areas:
		if (a["no"] as Node3D).visible:
			a["t"] += delta
			var passou: float = a["t"] - a["aviso"]
			if passou < 0.0:
				_pintar(a["no"], a["t"] / a["aviso"], minf(a["t"] * 8.0, 1.0))
			elif passou < a["dura"]:  # arde: cheio e a respirar
				_pintar(a["no"], 1.0, 1.0 + 0.22 * sin(_relogio * 9.0))
			else:
				var some: float = 1.0 - (passou - a["dura"]) * 5.0
				_pintar(a["no"], 1.0, maxf(some, 0.0))
				(a["no"] as Node3D).visible = some > 0.0
	for m in _muros:
		var no: Node3D = m["no"]
		if no.visible:
			m["t"] += delta
			var passou: float = m["t"] - m["aviso"]
			var marca: MeshInstance3D = m["marca"]
			marca.visible = passou < 0.0
			_pintar(marca, m["t"] / m["aviso"], minf(m["t"] * 8.0, 1.0))
			# sobe num salto quando o aviso acaba; no fim afunda
			no.position.y = -1.9 if passou < 0.0 else (lerpf(-1.9, 0.0, minf(passou * 9.0, 1.0)) if passou < m["dura"] else -1.9 * (passou - m["dura"]) * 4.0)
			no.visible = passou < m["dura"] + 0.25
	_esticar_os_fios()


func _esticar_os_fios() -> void:
	var i := 0
	for id: int in _lacos.keys():
		var quem: Lutador = (_lacos[id]["quem"] as WeakRef).get_ref()
		var com: Array = _lacos[id]["com"]
		if quem == null or not quem.vivo() or com.is_empty():
			_lacos.erase(id)
			continue
		for outro: Variant in com:
			if i < _fios.size() and is_instance_valid(outro) and (outro as Lutador).vivo():
				_esticar(_fios[i], quem.global_position, (outro as Lutador).global_position, 0.2)
				_pintar(_fios[i], 1.0, 0.85 + 0.25 * sin(_relogio * 6.0 + i))
				_fios[i].show()
				i += 1
	for k in range(i, _fios.size()):
		_fios[k].hide()


func descansar() -> void:
	_lacos.clear()
	for lista: Array in [_areas, _muros]:
		for a: Dictionary in lista:
			a["t"] = INF
			(a["no"] as Node3D).hide()
	for m in _muros:
		(m["marca"] as Node3D).hide()
	for f in _fios:
		f.hide()


## Uma de cada, para o carregamento.
func ensaiar(onde: Vector3) -> void:
	_area(0, "brasa", onde, 1.0, 1.0, 1.0)
	_muro(0, [onde, onde + Vector3(0.8, 0, 0), onde + Vector3(1.6, 0, 0), onde + Vector3(2.4, 0, 0)] as Array[Vector3], 0.4, 1.0, 1.0)
	(_muros[-1]["no"] as Node3D).position.y = 0.0
