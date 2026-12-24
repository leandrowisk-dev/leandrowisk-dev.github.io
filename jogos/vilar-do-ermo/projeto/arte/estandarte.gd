class_name Estandarte
extends Node3D
## Pendão vermelho com lanterna que vai com a coluna: alto e aceso, vê-se antes da gente e diz que aquilo não é uma ronda.
## Só mostra. Vai às costas de quem manda; caiu quem o levava, passa a outro.

const PANO := Color(0.86, 0.13, 0.08)

var coluna: Coluna


func _ready() -> void:
	var p := Pedreiro.new(23)
	var pau := Color(0.34, 0.25, 0.17)
	p.tronco("madeira", Vector3.ZERO, Vector3(0, 2.75, 0), 0.06, 0.045, pau, 6)
	p.tronco("madeira", Vector3(-0.1, 2.6, 0), Vector3(1.15, 2.6, 0), 0.035, 0.03, pau * 1.1, 5)
	for i in 4:  # o pano cai em quatro tiras de comprimento desigual
		var alto: float = [1.1, 0.95, 1.0, 0.8][i]
		p.caixa("luz", Transform3D(Basis.IDENTITY, Vector3(0.2 + 0.26 * i, 2.55 - alto / 2.0, 0.015 * (i % 2))), Vector3(0.27, alto, 0.03), PANO * (1.0 - 0.1 * (i % 2)))
	p.caixa("madeira", Transform3D(Basis.IDENTITY, Vector3(-0.2, 2.41, 0)), Vector3(0.24, 0.06, 0.24), pau)
	p.caixa("luz", Transform3D(Basis.IDENTITY, Vector3(-0.2, 2.23, 0)), Vector3(0.19, 0.3, 0.19), Color(1.0, 0.72, 0.34))
	p.caixa("luz", Transform3D(Basis.IDENTITY, Vector3(0, 0.03, 0)), Vector3(0.7, 0.02, 0.7), PANO * 0.7)
	p.entregar(self)
	visible = coluna == null


func _process(delta: float) -> void:
	if coluna == null:
		return
	visible = coluna.ativa() and not coluna.bando.vivos.is_empty()
	if not visible:
		return
	var guia := coluna.bando.voz if is_instance_valid(coluna.bando.voz) else coluna.bando.vivos[0]
	var onde := guia.position - guia.global_basis.z * 0.55
	position = onde if position.distance_to(onde) > 6.0 else position.lerp(onde, minf(delta * 6.0, 1.0))
	rotation.y = deg_to_rad(45.0)  # sempre de frente para a câmera
