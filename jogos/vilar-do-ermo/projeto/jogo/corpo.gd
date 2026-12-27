class_name Corpo
extends Node3D
## Camponês caído: por alguns segundos dá para erguer ou colher. Depois a terra o leva.

signal sumiu(corpo: Corpo)

## O tipo do corpo que não foi gente da vila.
const ANTIGO := "ossada"

var tipo := ""
## Capataz ou chefe: erguido, vira lacaio de elite.
var elite := false
## Dá lacaio? O do lobo não: serve para estourar e para a mana.
var ergue := true
## Saiu da Cova antiga (e não da pá).
var da_cova := false
## Quem se ergue daqui vem com mais isto de vida e de dano (grau da Cova).
var forca_pct := 0.0
var resta := 0.0
## Osso limpo: fica mais tempo.
var dura_mais := 0.0
var em_uso := false
## Já foi erguido, colhido ou afundou: não serve mais.
var gasto := false
var mirado := false
## De quem é: vazio = de quem chegar primeiro. O herói que o está usando fica com ele até largar.
var dono: Lutador
var _caido: Node3D
var _regra: Dictionary = Dados.tabela("regras")["corpo"]
var _anel: AnelDoCorpo


static func de(caido: Lutador, o_tipo: String) -> Corpo:
	var c := Corpo.new()
	c.name = "Corpo"
	c._caido = caido
	c.tipo = o_tipo
	c.ergue = Dados.tabela("rpg")["inimigos"].get(o_tipo, {}).get("ergue", true)
	c.position = caido.position
	return c


## Um corpo antigo, que ninguém derrubou: ossos que a terra devolve. Sobe do chão, já deitado.
static func da_terra(palco: Node3D, onde: Vector3) -> Corpo:
	var a := Ator.new()
	a.slug = Dados.tabela("regras")["lacaio"]["slug"]
	palco.add_child(a)
	a.carregar(a.slug)
	a.so_malha((Dados.tabela("regras")["lacaio"]["malhas"] as Array)[0])
	a.deitar()
	for m in a.malhas:  # deitada, a sombra não se vê; e com ela pedia um programa novo no meio da luta
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var c := Corpo.new()
	c.name = "Corpo"
	c._caido = a
	c.tipo = ANTIGO
	c.position = Vector3(onde.x, 0, onde.z)
	a.position = c.position + Vector3(0, -0.5, 0)
	a.rotation.y = onde.x * 7.0
	a.create_tween().set_process_mode(Tween.TWEEN_PROCESS_PHYSICS).tween_property(a, "position:y", 0.0, 0.35)
	return c


func _ready() -> void:
	resta = float(_regra["dura_s"]) + dura_mais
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
