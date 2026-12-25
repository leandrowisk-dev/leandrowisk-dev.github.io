class_name Acampamento
extends Node3D
## O lume dos que tramam: lenha acesa, duas tendas de manta e um fio de fumo alto, que se vê antes da gente.
## Só mostra. Segue o `FogoDeReuniao`: aparece quando ele acende e some quando apaga.

const MANTA := Color(0.5, 0.41, 0.3)
const FUMO := Color(0.24, 0.22, 0.24)

var fogo: FogoDeReuniao
var _lume := Node3D.new()
var _brasa := Node3D.new()
var _tendas: Array[Node3D] = []
var _de := ""
var _t := 0.0


func _init(do_fogo: FogoDeReuniao = null) -> void:
	name = "Acampamento"
	fogo = do_fogo


func _ready() -> void:
	add_child(_lume)
	add_child(_brasa)
	var p := Pedreiro.new(41)
	var pau := Color(0.33, 0.23, 0.15)
	for i in 5:
		var a := TAU * i / 5.0
		p.tronco("madeira", Vector3(cos(a) * 0.62, 0.05, sin(a) * 0.62), Vector3(-cos(a) * 0.1, 0.34, -sin(a) * 0.1), 0.085, 0.06, pau * (0.85 + 0.07 * i), 5)
	for i in 9:  # a roda de pedras
		var a := TAU * i / 9.0
		p.caixa("madeira", Transform3D(Basis(Vector3.UP, a), Vector3(cos(a) * 0.85, 0.09, sin(a) * 0.85)), Vector3(0.24, 0.2, 0.3), Color(0.4, 0.39, 0.38) * (0.85 + 0.05 * (i % 3)))
	p.entregar(_lume)
	var c := Pedreiro.new(43)
	for i in 3:
		var alto: float = [1.25, 0.95, 0.8][i]
		c.caixa("luz", Transform3D(Basis(Vector3.UP, 0.9 * i).rotated(Vector3.BACK, 0.14 * (i - 1)), Vector3(0.12 * (i - 1), alto / 2.0, 0.08 * (i % 2))), Vector3(0.34 - 0.06 * i, alto, 0.34 - 0.06 * i), [Color(1.0, 0.42, 0.1), Color(1.0, 0.62, 0.2), Color(1.0, 0.85, 0.5)][i])
	c.caixa("luz", Transform3D(Basis.IDENTITY, Vector3(0, 0.03, 0)), Vector3(1.3, 0.02, 1.3), Color(0.75, 0.24, 0.07))
	for i in 7:  # o fumo sobe torto
		c.caixa("luz", Transform3D(Basis(Vector3.UP, 0.5 * i), Vector3(0.16 * i, 1.7 + 0.72 * i, -0.12 * i)), Vector3.ONE * (0.24 + 0.07 * i), FUMO * (1.0 - 0.06 * i))
	c.entregar(_brasa)
	for i in 2:
		_tendas.append(_tenda(71 + i))
		add_child(_tendas[i])
	visible = fogo == null
	if fogo == null:
		for i in 2:
			_tendas[i].position = Vector3(3.0 * (i * 2 - 1), 0, -1.0)


func _tenda(semente: int) -> Node3D:
	var no := Node3D.new()
	var p := Pedreiro.new(semente)
	var pau := Color(0.36, 0.27, 0.18)
	for lado: float in [-1.0, 1.0]:  # duas abas de manta encostadas em cima
		p.caixa("madeira", Transform3D(Basis(Vector3.BACK, lado * 0.62), Vector3(lado * 0.62, 0.86, 0)), Vector3(0.07, 2.1, 2.9), MANTA * (1.0 if lado > 0 else 0.86))
	p.tronco("madeira", Vector3(0, 1.72, -1.6), Vector3(0, 1.72, 1.6), 0.045, 0.045, pau, 5)
	for z: float in [-1.5, 1.5]:
		p.tronco("madeira", Vector3(0, 0, z), Vector3(0, 1.8, z), 0.05, 0.04, pau, 5)
	p.entregar(no)
	return no


func _process(delta: float) -> void:
	if fogo == null:
		return
	visible = fogo.aceso()
	if not visible:
		_de = ""
		return
	if _de != fogo.id:
		_de = fogo.id
		_lume.position = fogo.centro
		_brasa.position = fogo.centro
		for i in _tendas.size():
			_tendas[i].visible = i < fogo.tendas.size()
			if i < fogo.tendas.size():
				_tendas[i].position = Regiao.em3(fogo.tendas[i]["c"])
				_tendas[i].rotation.y = fogo.tendas[i]["giro"]
	_t += delta
	_brasa.scale = Vector3(1.0 + 0.05 * sin(_t * 9.0), 1.0 + 0.08 * sin(_t * 13.0), 1.0 + 0.05 * sin(_t * 11.0))
