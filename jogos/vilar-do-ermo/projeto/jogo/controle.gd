class_name Controle
extends Node
## Liga o jogador ao Venâncio: teclado, controle e polegar viram direção; botões viram pedidos.
## Atacar vale enquanto estiver apertado; os outros valem no toque.

const ACOES: Array[String] = ["atacar", "erguer", "colher", "avancar", "estalar", "cortejo", "usar"]
const TECLAS := {"avancar": KEY_1, "estalar": KEY_2, "cortejo": KEY_3, "usar": KEY_F}

var frade: Frade
var camera: CameraJogo
var _dedo_no_ataque := false


func _ready() -> void:
	for acao: String in TECLAS:
		if not InputMap.has_action(acao):
			InputMap.add_action(acao)
			var tecla := InputEventKey.new()
			tecla.physical_keycode = TECLAS[acao]
			InputMap.action_add_event(acao, tecla)
	Eventos.botao_apertado.connect(func(acao: String) -> void:
		if acao == "atacar":
			_dedo_no_ataque = true
		_pedir(acao))
	Eventos.botao_solto.connect(func(acao: String) -> void:
		if acao == "atacar":
			_dedo_no_ataque = false)


func _physics_process(_delta: float) -> void:
	if frade == null or not is_instance_valid(frade):
		return
	frade.direcao = camera.no_chao(Input.get_vector("esquerda", "direita", "cima", "baixo", 0.0))
	frade.segurando = _dedo_no_ataque or Input.is_action_pressed("atacar")
	for acao in ACOES:
		if Input.is_action_just_pressed(acao):
			_pedir(acao)


func _pedir(acao: String) -> void:
	if frade and is_instance_valid(frade) and acao in ACOES and is_inside_tree() and not get_tree().paused:
		frade.pedir(acao)
