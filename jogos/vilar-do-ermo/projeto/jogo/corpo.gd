class_name Corpo
extends Node3D
## Camponês caído: por alguns segundos dá para erguer ou colher. Depois a terra o leva.

signal sumiu(corpo: Corpo)

var tipo := ""
var calor := 0
## Capataz ou chefe: erguido, vira lacaio de elite.
var elite := false
var resta := 0.0
var em_uso := false
## Já foi erguido, colhido ou afundou: não serve mais.
var gasto := false
var mirado := false
## De quem é: vazio = de quem chegar primeiro. O herói que o está usando fica com ele até largar.
var dono: Lutador
var _caido: Lutador
var _regra: Dictionary = Dados.tabela("regras")["corpo"]
var _anel: AnelDoCorpo


static func de(caido: Lutador, o_tipo: String, o_calor: int) -> Corpo:
	var c := Corpo.new()
	c.name = "Corpo"
	c._caido = caido
	c.tipo = o_tipo
	c.calor = o_calor
	c.position = caido.position
	return c


func _ready() -> void:
	resta = float(_regra["dura_s"])
	_anel = AnelDoCorpo.criar(elite or tipo == "cepo")
	add_child(_anel)


func usavel() -> bool:
	return not em_uso and not gasto


func piscando() -> bool:
	return not em_uso and resta <= float(_regra["aviso_final_s"])


func usar(por: Lutador = null) -> void:
	em_uso = true
	dono = por


func devolver() -> void:
	em_uso = false
	dono = null
	resta = maxf(resta, float(_regra["minimo_apos_interrupcao_s"]))


func afundar(segundos := -1.0) -> void:
	if gasto:
		return
	gasto = true
	em_uso = false
	_anel.visible = false
	sumiu.emit(self)
	var dura := float(_regra["afunda_s"]) if segundos < 0.0 else segundos
	var queda := create_tween().set_process_mode(Tween.TWEEN_PROCESS_PHYSICS)
	queda.tween_property(_caido, "position:y", -0.9, dura).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
	queda.tween_callback(_caido.queue_free)
	queda.tween_callback(queue_free)


func _physics_process(delta: float) -> void:
	if gasto:
		return
	if not em_uso:
		resta -= delta
		if resta <= 0.0:
			afundar()
			return
	_anel.mostrar(mirado, piscando(), resta)
