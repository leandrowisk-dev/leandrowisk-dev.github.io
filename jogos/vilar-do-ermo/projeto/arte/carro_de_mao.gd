class_name CarroDeMao
extends Node3D
## Carro de mão encostado na ponta de uma rua. Na emboscada cai atravessado e fecha a passagem; quebrado, some para o lado.

var larg := 3.6
var _anda: Tween
var _corpo: Node3D


func _init(largura := 3.6) -> void:
	larg = largura


func _ready() -> void:
	_corpo = Node3D.new()
	add_child(_corpo)
	var p := Pedreiro.new(17)
	var cor := Color(0.36, 0.26, 0.18)
	var meia := larg / 2.0
	# caixa do carro atravessada, deitada de lado: as tábuas viram parede
	for i in 4:
		p.caixa("madeira", Transform3D(Basis(Vector3.RIGHT, 0.12), Vector3(0, 0.2 + i * 0.3, 0.12)), Vector3(larg * 0.8, 0.26, 0.09), p.variar(cor, 0.16))
	for x: float in [-meia * 0.72, 0.0, meia * 0.72]:
		p.caixa("madeira", Transform3D(Basis(Vector3.RIGHT, 0.12), Vector3(x, 0.66, 0.2)), Vector3(0.12, 1.3, 0.08), cor * 0.7)
	for x: float in [-meia * 0.5, meia * 0.5]:  # rodas para cima
		p.tronco("madeira", Vector3(x, 0.85, -0.12), Vector3(x, 0.8, -0.24), 0.52, 0.52, cor * 0.75, 12, cor * 1.3)
		p.tronco("madeira", Vector3(x, 0.85, -0.08), Vector3(x, 0.78, -0.32), 0.1, 0.1, cor * 0.5, 6, cor)
	for s: float in [-1.0, 1.0]:  # varais espetados no chão
		p.tronco("madeira", Vector3(s * meia * 0.62, 1.1, 0.1), Vector3(s * meia * 0.98, 0.05, 0.5), 0.06, 0.05, cor * 1.15, 5)
	p.entregar(_corpo)


## De pé contra a parede, de lado: a rua está livre, mas dá para ver que ele fecha.
func encostar() -> void:
	_parar()
	show()
	_corpo.transform = Transform3D(Basis(Vector3.UP, PI / 2.0) * Basis(Vector3.RIGHT, -0.18), Vector3(larg / 2.0 - 0.12, 0.0, 0))
	_corpo.scale = Vector3(minf(2.0 / larg, 1.0), 1.0, 0.8)


func caido() -> void:
	_parar()
	show()
	_corpo.transform = Transform3D.IDENTITY


func cair(segundos: float) -> void:
	var de := _corpo.transform
	_parar()
	_anda = create_tween()
	_anda.tween_method(func(f: float) -> void:
		_corpo.transform = de.interpolate_with(Transform3D.IDENTITY, f)
		_corpo.position.y = sin(f * PI) * 0.5, 0.0, 1.0, segundos).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)


func quebrar() -> void:
	_parar()
	_anda = create_tween().set_parallel()
	_anda.tween_property(_corpo, "position:y", -1.6, 0.6).set_ease(Tween.EASE_IN)
	_anda.tween_property(_corpo, "rotation:z", 0.5, 0.6)
	_anda.chain().tween_callback(hide)


func _parar() -> void:
	if _anda:
		_anda.kill()
