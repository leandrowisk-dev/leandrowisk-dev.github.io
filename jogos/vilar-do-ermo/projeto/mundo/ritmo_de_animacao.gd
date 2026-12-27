class_name RitmoDeAnimacao
extends Node
## Gasta menos com os ossos: cada figura é atualizada no ritmo que a distância pede.
## As regras não mudam: o tempo do golpe é contado no `Ator`, na física, e não no desenho.
##
## Pendure um destes na cena e pronto: ele acha sozinho os `Ator` que entram.
## `sempre` são os que atualizam em todo quadro (o Venâncio).

## Distância até o foco (metros) e de quantos em quantos quadros a figura se mexe.
const FAIXAS := [[4.5, 1], [13.0, 2], [INF, 4]]

var foco: Node3D
var sempre: Array[Ator] = []
## Desligado, tudo volta a atualizar em todo quadro (para medir).
var ligado := true
var _figuras: Array[Ator] = []
var _devido: Array[float] = []
var _parado: Array[bool] = []
var _quadro := 0


func _ready() -> void:
	process_priority = 10  # depois de quem anda
	get_tree().node_added.connect(_chegou)


func adotar(ator: Ator) -> void:
	if ator in _figuras:
		return
	_figuras.append(ator)
	_devido.append(0.0)
	_parado.append(false)
	ator.tree_exiting.connect(_saiu.bind(ator), CONNECT_ONE_SHOT)


func _chegou(no: Node) -> void:
	if no is Ator:
		adotar(no)


func _saiu(ator: Ator) -> void:
	var i := _figuras.find(ator)
	if i >= 0:
		_figuras.remove_at(i)
		_devido.remove_at(i)
		_parado.remove_at(i)


func _process(delta: float) -> void:
	_quadro += 1
	var camera := get_viewport().get_camera_3d()
	for i in _figuras.size():
		var a := _figuras[i]
		if a.tocador == null or not a.can_process():
			continue
		if a.tocador.callback_mode_process != AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL:
			a.tocador.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
		_devido[i] += delta
		if ligado and a not in sempre and not _na_vez(a, i, camera):
			continue
		# morto no chão: a pose final já está lá
		if a.acao == "death" and a.tempo >= a.duracao:
			if _parado[i]:
				_devido[i] = 0.0
				continue
			_parado[i] = true
		else:
			_parado[i] = false
		a.tocador.advance(_devido[i])
		_devido[i] = 0.0


func _na_vez(a: Ator, i: int, camera: Camera3D) -> bool:
	var onde := a.global_position
	if a is AtorDeLote:  # não tem ossos para mexer: custa quase nada
		return true
	# golpe acabando de começar não espera: a resposta ao toque é o que se sente
	if a.ocupado() and a.tempo < 0.08:
		return true
	var passo := 4
	if camera == null or camera.is_position_in_frustum(onde + Vector3.UP) or camera.is_position_in_frustum(onde):
		var d := onde.distance_to(foco.global_position) if foco else 0.0
		for f: Array in FAIXAS:
			if d <= float(f[0]):
				passo = f[1]
				break
	return (_quadro + i) % passo == 0
