class_name Controle
extends Node
## Liga o jogador ao Venâncio: teclado, controle e polegar viram direção; botões viram pedidos.
## Cada espaço da barra tem a tecla que a classe diz; a ação leva o nome da habilidade que está nele.
## Atacar vale enquanto estiver apertado; os outros valem no toque.

const FIXAS: Array[String] = ["atacar", "erguer", "colher", "usar", "beber", "esquivar"]

var frade: Frade
var camera: CameraJogo
var _dedo_no_ataque := false
var _acoes := FIXAS + Classe.do_jogo(Classe.atual())


func _ready() -> void:
	_ligar("usar", KEY_F)
	_ligar("beber", KEY_Q)
	_ligar("esquivar", KEY_SHIFT)
	var espacos: Array = Classe.atual()["espacos"]
	for i in espacos.size():
		_ligar("espaco_%d" % i, OS.find_keycode_from_string(espacos[i]["tecla"]))
	var dela: Dictionary = Classe.atual()["ultimate"]
	_ligar("ultimate", OS.find_keycode_from_string(dela["tecla"]))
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
	for i in frade.comando.heroi.espacos.size():
		if Input.is_action_just_pressed("espaco_%d" % i) and frade.comando.heroi.no_espaco(i) != "":
			_pedir(frade.comando.heroi.no_espaco(i))
	if Input.is_action_just_pressed("ultimate") and frade.comando.heroi.ultimate() != "":
		_pedir(frade.ultimate())
	for acao in FIXAS:
		if Input.is_action_just_pressed(acao):
			_pedir(acao)


func _pedir(acao: String) -> void:
	if frade and is_instance_valid(frade) and acao in _acoes and is_inside_tree() and not get_tree().paused:
		frade.pedir(acao)


func _ligar(acao: String, codigo: Key) -> void:
	if InputMap.has_action(acao):
		return
	InputMap.add_action(acao)
	var tecla := InputEventKey.new()
	tecla.physical_keycode = codigo
	InputMap.action_add_event(acao, tecla)
