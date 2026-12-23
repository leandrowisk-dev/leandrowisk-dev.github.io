class_name Lutador
extends CharacterBody3D
## Personagem que anda, ataca e apanha. Serve para o herói e para os inimigos:
## quem comanda só preenche `direcao` e chama `atacar()`.

signal vida_mudou(atual: int, maxima: int)

@export var velocidade := 2.6
@export var vida_maxima := 3
@export var dano := 1
@export var alcance := 1.7
@export var giro := 12.0

var direcao := Vector3.ZERO
var vida := 0
var ator := Ator.new()


static func criar(slug: String, onde: Vector3) -> Lutador:
	var novo := Lutador.new()
	novo.name = slug
	novo.position = onde
	novo.ator.slug = slug
	return novo


func _ready() -> void:
	add_to_group("lutadores")
	var forma := CollisionShape3D.new()
	var capsula := CapsuleShape3D.new()
	capsula.radius = 0.3
	capsula.height = 1.7
	forma.shape = capsula
	forma.position.y = 0.85
	add_child(forma)
	add_child(ator)
	ator.impacto.connect(_ao_impacto)
	trocar_corpo(ator.slug)


func trocar_corpo(slug: String) -> void:
	ator.carregar(slug)
	vida = vida_maxima
	vida_mudou.emit(vida, vida_maxima)


func vivo() -> bool:
	return vida > 0


func atacar() -> bool:
	if not vivo() or ator.ocupado():
		return false
	var alvo := alvo_a_frente(alcance * 1.5, -0.2)
	if alvo:
		olhar_para(alvo.global_position)
	Som.tocar("golpe_ar", -6.0)
	return ator.agir("attack")


func apanhar(quanto: int, de: Lutador) -> void:
	if not vivo():
		return
	vida = maxi(vida - quanto, 0)
	vida_mudou.emit(vida, vida_maxima)
	Som.tocar("golpe_acerto")
	Eventos.golpe_acertou.emit(de, self)
	if vida > 0:
		ator.agir("hit")
		return
	ator.agir("death")
	collision_layer = 0
	Eventos.personagem_morreu.emit(self)


func olhar_para(ponto: Vector3) -> void:
	var d := ponto - global_position
	if Vector2(d.x, d.z).length() > 0.01:
		rotation.y = atan2(d.x, d.z)


## O vivo mais perto dentro do alcance e do cone de frente (abertura: 1 = só à frente, -1 = volta toda).
func alvo_a_frente(raio: float, abertura := 0.4) -> Lutador:
	var melhor: Lutador = null
	var menor := raio
	for outro: Lutador in get_tree().get_nodes_in_group("lutadores"):
		if outro == self or not outro.vivo():
			continue
		var d := outro.global_position - global_position
		d.y = 0.0
		if d.length() < menor and d.normalized().dot(global_basis.z) >= abertura:
			menor = d.length()
			melhor = outro
	return melhor


func _physics_process(delta: float) -> void:
	var v := Vector3.ZERO
	if vivo() and not ator.ocupado():
		v = direcao.limit_length(1.0) * velocidade
	velocity = Vector3(v.x, velocity.y + get_gravity().y * delta, v.z)
	move_and_slide()
	if v.length() > 0.1:
		rotation.y = lerp_angle(rotation.y, atan2(v.x, v.z), 1.0 - exp(-giro * delta))
	if vivo():
		ator.locomover(v.length())


func _ao_impacto(acao: String) -> void:
	if acao != "attack":
		return
	var alvo := alvo_a_frente(alcance)
	if alvo:
		alvo.apanhar(dano, self)
