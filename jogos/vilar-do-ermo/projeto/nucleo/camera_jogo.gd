class_name CameraJogo
extends Camera3D
## Câmera isométrica que segue um alvo com suavidade e treme nos golpes.

@export var alvo: Node3D
@export var distancia := 8.0
@export var inclinacao := 42.0
@export var volta := 45.0
@export var suavidade := 6.0

## Quanto o alvo fica fora do centro da tela, em metros (x para a esquerda, y para cima).
var desvio := Vector2.ZERO
var _desviado := Vector2.ZERO
var _foco := Vector3.ZERO
var _tremor := 0.0


func _ready() -> void:
	fov = 32.0
	if alvo:
		_foco = alvo.global_position


## Distância e ângulos de regras.json.
func enquadrar_pelas_regras() -> void:
	var c: Dictionary = Dados.tabela("regras")["camera"]
	distancia = float(c["distancia"])
	inclinacao = float(c["inclinacao"])
	volta = float(c["volta"])


## Corta direto para o alvo (começo de partida).
func saltar() -> void:
	if alvo:
		_foco = alvo.global_position
		_desviado = desvio


func tremer(forca: float) -> void:
	_tremor = maxf(_tremor, forca)


## Direção do controle (x, y na tela) virada para o chão visto por esta câmera.
func no_chao(controle: Vector2) -> Vector3:
	return Vector3(controle.x, 0, controle.y).rotated(Vector3.UP, deg_to_rad(volta))


func _process(delta: float) -> void:
	if alvo:
		_foco = _foco.lerp(alvo.global_position, 1.0 - exp(-suavidade * delta))
	_tremor = move_toward(_tremor, 0.0, delta * 0.4)
	var centro := _foco + Vector3.UP * 0.9
	var giro := Basis.from_euler(Vector3(deg_to_rad(-inclinacao), deg_to_rad(volta), 0))
	# tela em pé enxerga menos para os lados: afasta para compensar
	var tela := get_viewport().get_visible_rect().size
	var recuo := distancia * clampf(1.15 * tela.y / maxf(tela.x, 1.0), 1.0, 1.6)
	global_transform = Transform3D(giro, centro + giro.z * recuo)
	_desviado = _desviado.lerp(desvio, 1.0 - exp(-suavidade * 0.7 * delta))
	h_offset = _desviado.x + randf_range(-_tremor, _tremor)
	v_offset = -_desviado.y + randf_range(-_tremor, _tremor)
