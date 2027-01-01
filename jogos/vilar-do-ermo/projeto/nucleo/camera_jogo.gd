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
## Quanto do tremor se sente, de 0 a 1 (opções).
var tremor_vezes := 1.0
var _tremor := 0.0
## Por um instante, também este ponto importa: o foco anda até `_parte` do caminho entre o alvo e ele.
var _tambem := Vector3.ZERO
var _parte := 0.0
var _tambem_s := 0.0
var _recua := 1.0
var _recuado := 1.0
## Com muita gente em volta o quadro abre: de 0 (como sempre) a 1. Quem conta a gente chama `contar_a_volta`.
var _aberta := 0.0
var _abre := false
var _horda: Dictionary = {}


func _ready() -> void:
	fov = 32.0
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF  # já anda a cada quadro desenhado
	if alvo:
		_foco = alvo.global_position


## Distância e ângulos de regras.json.
func enquadrar_pelas_regras() -> void:
	var c: Dictionary = Dados.tabela("regras")["camera"]
	distancia = float(c["distancia"])
	inclinacao = float(c["inclinacao"])
	volta = float(c["volta"])
	_horda = c.get("horda", {})


## Corta direto para o alvo (começo de partida).
func saltar() -> void:
	_tambem_s = 0.0
	_recuado = 1.0
	_aberta = 1.0 if _abre else 0.0
	if alvo:
		_foco = alvo.global_position
		_desviado = desvio
	if is_inside_tree():
		_tomar_o_lugar(0.0)  # já: as marcas da tela podem ser desenhadas antes do primeiro passo dela


## Mostra outro ponto junto com o alvo, por `segundos`. `parte` = 0,5 põe os dois à mesma distância do centro; `recua` = quanto a câmera se afasta.
func olhar_tambem(ponto: Vector3, segundos: float, parte := 0.5, recua := 1.0) -> void:
	_recua = recua
	_tambem = ponto
	_tambem_s = segundos
	_parte = parte


## `quantos` lutam à volta dele agora. Abre e fecha com folga entre os dois números, para não ir e vir.
func contar_a_volta(quantos: int) -> void:
	if not _horda.is_empty():
		_abre = quantos >= int(_horda["ate" if _abre else "com"])


func tremer(forca: float) -> void:
	_tremor = maxf(_tremor, forca * tremor_vezes)


## Direção do controle (x, y na tela) virada para o chão visto por esta câmera.
func no_chao(controle: Vector2) -> Vector3:
	return Vector3(controle.x, 0, controle.y).rotated(Vector3.UP, deg_to_rad(volta))


func _process(delta: float) -> void:
	_tambem_s -= delta
	if alvo:
		var aonde := alvo.get_global_transform_interpolated().origin if is_inside_tree() else alvo.global_position
		if _tambem_s > 0.0:
			aonde += (_tambem - aonde).limit_length(14.0) * _parte
		_foco = _foco.lerp(aonde, 1.0 - exp(-suavidade * delta))
	_tremor = move_toward(_tremor, 0.0, delta * 0.4)
	var abre := _tomar_o_lugar(delta)
	_desviado = _desviado.lerp(desvio, 1.0 - exp(-suavidade * 0.7 * delta))
	h_offset = _desviado.x + randf_range(-_tremor, _tremor)
	v_offset = -_desviado.y - abre * float(_horda.get("ele_sobe_m", 0.0)) + randf_range(-_tremor, _tremor)


## Põe a câmera olhando para `_foco`. Devolve quanto o quadro está aberto pela horda, de 0 a 1.
func _tomar_o_lugar(delta: float) -> float:
	var centro := _foco + Vector3.UP * 0.9
	var abre := 0.0
	if not _horda.is_empty():
		_aberta = move_toward(_aberta, float(_abre), delta / float(_horda["abre_s" if _abre else "fecha_s"]))
		abre = smoothstep(0.0, 1.0, _aberta)  # sai e chega sem solavanco
	var giro := Basis.from_euler(Vector3(deg_to_rad(-inclinacao - abre * float(_horda.get("sobe_graus", 0.0))), deg_to_rad(volta), 0))
	# tela em pé enxerga menos para os lados: afasta para compensar
	var tela := get_viewport().get_visible_rect().size
	var recuo := distancia * clampf(1.15 * tela.y / maxf(tela.x, 1.0), 1.0, 1.6)
	_recuado = lerpf(_recuado, _recua if _tambem_s > 0.0 else 1.0, 1.0 - exp(-suavidade * 0.7 * delta))
	recuo *= _recuado * lerpf(1.0, float(_horda.get("afasta_vezes", 1.0)), abre)
	global_transform = Transform3D(giro, centro + giro.z * recuo)
	return abre
