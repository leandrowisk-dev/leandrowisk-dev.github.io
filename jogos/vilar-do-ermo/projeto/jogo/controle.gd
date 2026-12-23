class_name Controle
extends Node
## Liga o jogador ao Venâncio: teclado, controle e polegar viram direção; botões viram pedidos.

const ACOES: Array[String] = ["atacar", "erguer", "colher"]

var frade: Frade
var camera: CameraJogo


func _ready() -> void:
	Eventos.botao_apertado.connect(_pedir)


func _physics_process(_delta: float) -> void:
	if frade == null or not is_instance_valid(frade):
		return
	frade.direcao = camera.no_chao(Input.get_vector("esquerda", "direita", "cima", "baixo", 0.0))
	for acao in ACOES:
		if Input.is_action_just_pressed(acao):
			_pedir(acao)


func _pedir(acao: String) -> void:
	if frade and is_instance_valid(frade) and acao in ACOES and is_inside_tree() and not get_tree().paused:
		frade.pedir(acao)
