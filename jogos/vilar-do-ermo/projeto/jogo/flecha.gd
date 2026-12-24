class_name Flecha
extends Node3D
## Uma flecha no ar. Voa reto, devagar o bastante para se ver e sair da frente, e para no primeiro em que toca, na parede ou no fim do alcance.
## Quem se põe no caminho leva no lugar do outro: é assim que os mortos cortam a linha.

const ALTURA := 1.3
## Meia grossura de quem está no caminho; somada à da flecha dá o risco pintado no chão.
const CORPO := 0.3

var de: Lutador
## Quem atirou pode cair antes de a flecha chegar; a derrota ainda diz de quem foi.
var de_quem := ""
var rumo := Vector3.FORWARD
var velocidade := 14.0
var resta := 10.0
var meia := 0.15
var dano := 10
var dano_em_lacaio := 20
var _palco: Palco


static func nova(palco: Palco, quem: Lutador, regra: Dictionary) -> Flecha:
	var f := Flecha.new()
	f._palco = palco
	f.de = quem
	f.de_quem = quem.nome
	f.rumo = quem.global_basis.z
	f.velocidade = float(regra["velocidade"])
	f.resta = float(regra["ate"])
	f.meia = float(regra["meia_largura"])
	f.position = quem.position + f.rumo * float(regra["sai_a_m"]) + Vector3(0, ALTURA, 0)
	f.rotation.y = quem.rotation.y
	f.add_child(desenho(quem.ator.ficha["soltos"]["flecha"]))
	return f


## O modelo aponta para cima (+Y); a flecha voa para a frente (+Z). Um pouco maior que a de verdade: a câmera está a 14 m.
static func desenho(caminho: String) -> Node3D:
	var no := Dados.cena(caminho).instantiate() as Node3D
	no.rotation.x = PI / 2.0
	no.scale = Vector3.ONE * 1.7
	for m: MeshInstance3D in no.find_children("*", "MeshInstance3D", true, false):
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return no


func _physics_process(delta: float) -> void:
	var passo := minf(velocidade * delta, resta)
	var daqui := Vector3(position.x, 0, position.z)
	var ate := daqui + rumo * passo
	var quem := _no_caminho(daqui, passo)
	if quem:
		var dono: Lutador = de if is_instance_valid(de) else null
		if quem == _palco.frade:
			(quem as Frade).ultimo_agressor = de_quem
		quem.apanhar(dano if quem == _palco.frade else dano_em_lacaio, dono)
		queue_free()
		return
	resta -= passo
	position += rumo * passo
	if resta <= 0.0 or _palco.terreno and _palco.terreno.limitar(daqui, ate, 0.05).distance_to(ate) > 0.02:
		queue_free()


## O primeiro do lado dele que a flecha toca neste passo.
func _no_caminho(daqui: Vector3, passo: float) -> Lutador:
	var melhor: Lutador = null
	var menor := passo + CORPO
	for l: Lutador in _palco.lacaios + ([_palco.frade] as Array[Lutador]):
		if not l.vivo() or not l.is_in_group(Lutador.GRUPO):
			continue
		var v := l.position - daqui
		v.y = 0.0
		var frente := v.dot(rumo)
		if frente > -CORPO and frente < menor and (v - rumo * frente).length() <= meia + CORPO:
			menor = frente
			melhor = l
	return melhor
