class_name Tranqueira
extends Node3D
## Pilha de lenha que fecha a ponte. Aberta, as duas metades rolam para fora do parapeito.

var _metades: Array[Node3D] = []
var _anda: Tween


func _ready() -> void:
	add_to_group("tranqueiras")
	for lado: float in [-1.0, 1.0]:
		var metade := Node3D.new()
		add_child(metade)
		_metades.append(metade)
		var p := Pedreiro.new(60 + int(lado))
		for fila in 4:
			for i in 5 - fila:
				var z := (i - (4 - fila) / 2.0) * 0.25
				var y := 0.13 + fila * 0.215
				var sobra := p.sorte.randf_range(-0.18, 0.1)
				p.tronco("madeira", Vector3(lado * (0.02 - minf(sobra, 0.0) * 0.3), y, z), Vector3(lado * (2.42 + sobra * 0.4), y + p.sorte.randf_range(-0.03, 0.03), z),
					0.125, 0.115, p.variar(Color(0.34, 0.25, 0.18), 0.18), 7, Color(0.62, 0.49, 0.33))
		# estacas que seguram a pilha
		for z: float in [-0.66, 0.66]:
			p.tronco("madeira", Vector3(lado * 1.2, -0.1, z), Vector3(lado * 1.2, 1.05, z * 0.92), 0.06, 0.05, Color(0.22, 0.17, 0.13), 5)
		p.entregar(metade)


## Partida nova: a lenha volta para o lugar.
func fechar() -> void:
	if _anda:
		_anda.kill()
	for metade in _metades:
		metade.transform = Transform3D.IDENTITY
		metade.show()


func abrir() -> void:
	var dura := float(Dados.tabela("regras")["bairros"]["ponte"]["tranqueira_abre_s"])
	var t := create_tween().set_parallel()
	_anda = t
	for i in 2:
		var lado := -1.0 if i == 0 else 1.0
		t.tween_property(_metades[i], "position:x", lado * 3.3, dura).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		t.tween_property(_metades[i], "position:y", -2.2, dura * 0.7).set_delay(dura * 0.45).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
		t.tween_property(_metades[i], "rotation:z", -lado * 0.9, dura).set_delay(dura * 0.25)
		t.tween_callback(_metades[i].hide).set_delay(dura * 1.3)
