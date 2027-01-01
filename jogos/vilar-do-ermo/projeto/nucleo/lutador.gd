class_name Lutador
extends Node3D
## Personagem que anda, ataca e apanha: base do Venâncio, do lacaio e dos camponeses.
## Quem comanda só preenche `direcao` e chama `atacar()`.
## O chão é plano e os limites vêm de `terreno`, então não há corpo de física.

signal vida_mudou(atual: int, maxima: int)

const GRUPO := &"lutadores"

@export var velocidade := 2.6
@export var vida_maxima := 3
@export var dano := 1
@export var alcance := 1.7
@export var cone := 0.4
@export var ritmo_ataque := 1.0
@export var giro := 12.0
## A queda também pode ser mais ligeira: numa luta cheia, esperar o corpo cair é tempo morto.
@export var ritmo_queda := 1.0

## Golpe só acerta a outra equipe. Vazio = sem equipe, acerta qualquer um.
var equipe := ""
var direcao := Vector3.ZERO
## Anda para trás com os olhos no outro (quem decide, decide a cada passo).
var recua_de_frente := false
var vida := 0
var ator := Ator.new()
var terreno: Terreno
## Posição da animação a partir da qual já pode andar ou agir de novo.
var livre_em := INF
var raio := 0.3
## Nome para a tela ("o Cepo").
var nome := ""
## Quantos inimigos podem investir contra este ao mesmo tempo.
var max_atacantes := 1
## O golpe dele avisa no chão: poucos destes por vez (`Vez.grandes`).
var golpe_grande := false
## Segundos que ainda fica preso no lugar por um golpe (pode bater, não anda).
var agarrado := 0.0
## De quem ele é: o lacaio é de quem o ergueu. Vazio = de ninguém (os heróis e a vila).
var dono: Lutador
## Quem deu o último golpe que valeu.
var ultimo_golpe_de: Lutador
## O que trazia o último golpe: o elemento (vazio = osso) e de onde veio ("golpe", o nome da habilidade, "lacaio"...).
var ultimo_elemento := ""
var ultimo_com := ""
var _imune_tropeco := 0.0
var _empurrao := Vector3.ZERO

const FREIO_DO_EMPURRAO := 12.0
## Mais do que isto num passo só não é andar: é mudar de lugar, e não se desenha o caminho.
const SALTO_M := 1.5
var _estava := Vector3.INF


## Entre dois passos da regra, o desenho vai pelo meio. Só o corpo: o que ele traz consigo já se mexe a cada quadro.
func _init() -> void:
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_ON
	child_entered_tree.connect(func(filho: Node) -> void:
		if filho.physics_interpolation_mode == Node.PHYSICS_INTERPOLATION_MODE_INHERIT:
			filho.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF)


static func criar(slug: String, onde: Vector3) -> Lutador:
	var novo := Lutador.new()
	novo.name = slug
	novo.position = onde
	novo.ator.slug = slug
	return novo


func _ready() -> void:
	add_to_group(GRUPO)
	add_child(ator)
	ator.impacto.connect(_ao_impacto)
	ator.marco.connect(_ao_marco)
	ator.terminou.connect(_ao_terminar)
	ator.carregar(ator.slug)
	vida = vida_maxima


func vivo() -> bool:
	return vida > 0


## Já percebeu o inimigo? Quem dorme ou ainda entra em cena não conta.
func na_luta() -> bool:
	return vivo()


## Está no meio de uma ação que ainda não pode ser largada?
func preso() -> bool:
	return ator.ocupado() and ator.tempo < livre_em


func agir(acao: String, ritmo := 1.0, livre := INF, marcos := {}, como := {}) -> bool:
	if not ator.agir(acao, ritmo, marcos, Ator.MISTURA, como):
		return false
	livre_em = livre
	return true


func atacar() -> bool:
	if not vivo() or preso():
		return false
	return agir("attack", ritmo_ataque)


## Tira vida. Devolve se o golpe valeu. Quem tem regra própria muda `_medir` e `_deve_tropecar`.
func apanhar(quanto: int, de: Lutador, elemento := "", com := "") -> bool:
	if not vivo():
		return false
	ultimo_elemento = elemento
	ultimo_com = com
	var valor := _medir(quanto, de)
	if valor <= 0:
		return false
	ultimo_golpe_de = de
	vida = maxi(vida - valor, 0)
	vida_mudou.emit(vida, vida_maxima)
	Eventos.golpe_acertou.emit(de, self, valor)
	if vida == 0:
		morrer()
	elif _deve_tropecar():
		tropecar()
	return true


func tropecar() -> void:
	agir("hit")


func morrer() -> void:
	vida = 0
	direcao = Vector3.ZERO
	remove_from_group(GRUPO)
	agir("death", ritmo_queda)
	Eventos.personagem_morreu.emit(self)


## Joga o corpo para trás: `passo` é a direção e quantos metros ele desliza até parar.
func empurrar(passo: Vector3) -> void:
	_empurrao = Vector3(passo.x, 0, passo.z) * FREIO_DO_EMPURRAO


## Fica preso no lugar por um tempo.
func agarrar(segundos: float) -> void:
	agarrado = maxf(agarrado, segundos)


func olhar_para(ponto: Vector3) -> void:
	var d := ponto - global_position
	if Vector2(d.x, d.z).length() < 0.01:
		return
	# as regras viram na hora; o desenho vira em alguns quadros
	var antes := rotation.y
	rotation.y = atan2(d.x, d.z)
	ator.rotation.y = wrapf(ator.rotation.y + antes - rotation.y, -PI, PI)


func distancia(outro: Node3D) -> float:
	return Vector2(outro.global_position.x - global_position.x, outro.global_position.z - global_position.z).length()


## Quanto a mais leva de tudo, agora, em pontos percentuais (Vulnerável).
func leva_mais_pct() -> float:
	return 0.0


## Quanto a mais leva dos lacaios, por uma marca de quem os ergueu.
func marca_pct() -> float:
	return 0.0


func rival(outro: Lutador) -> bool:
	return outro != self and outro.vivo() and (equipe == "" or outro.equipe != equipe)


## Todos os rivais dentro do alcance e do cone, do mais perto ao mais longe.
func alvos_a_frente(ate: float, abertura: float) -> Array[Lutador]:
	var todos: Array[Lutador] = []
	for outro: Lutador in get_tree().get_nodes_in_group(GRUPO):
		if rival(outro) and distancia(outro) <= ate and no_cone(outro, abertura):
			todos.append(outro)
	todos.sort_custom(func(a: Lutador, b: Lutador) -> bool: return distancia(a) < distancia(b))
	return todos


## O rival vivo mais perto dentro do alcance e do cone de frente (abertura: 1 = só à frente, -1 = volta toda).
func alvo_a_frente(ate: float, abertura := 0.4) -> Lutador:
	var melhor: Lutador = null
	var menor := ate
	for outro: Lutador in get_tree().get_nodes_in_group(GRUPO):
		if rival(outro) and distancia(outro) <= menor and no_cone(outro, abertura):
			menor = distancia(outro)
			melhor = outro
	return melhor


func no_cone(outro: Node3D, abertura: float) -> bool:
	var d := outro.global_position - global_position
	d.y = 0.0
	return d.length() < 0.05 or d.normalized().dot(global_basis.z) >= abertura


func _physics_process(delta: float) -> void:
	if not _estava.is_finite() or _estava.distance_to(position) > SALTO_M:
		reset_physics_interpolation()
	_estava = position
	_imune_tropeco = maxf(_imune_tropeco - delta, 0.0)
	agarrado = maxf(agarrado - delta, 0.0)
	if _empurrao.length() > 0.05:  # vale também para quem acabou de cair
		mover(_empurrao * delta)
		_empurrao *= exp(-FREIO_DO_EMPURRAO * delta)
	if vivo():
		_pensar(delta)
	if not vivo():
		return
	var v := Vector3.ZERO
	if not preso() and agarrado <= 0.0 and direcao.length() > 0.02:
		ator.soltar()
		v = direcao.limit_length(1.0) * velocidade
		mover(v * delta)
		if not recua_de_frente:
			rotation.y = lerp_angle(rotation.y, atan2(v.x, v.z), 1.0 - exp(-giro * delta))
	elif preso() and agarrado <= 0.0 and direcao.length() > 0.02 and anda_preso() > 0.0:  # o gesto manda no rosto; os pés seguem
		v = direcao.limit_length(1.0) * velocidade * anda_preso()
		mover(v * delta)
		ator.pes = wrapf(atan2(v.x, v.z) - rotation.y, -PI, PI)
	ator.locomover(v.length(), recua_de_frente)


func _process(delta: float) -> void:
	ator.rotation.y *= exp(-18.0 * delta)


func mover(passo: Vector3) -> void:
	position = terreno.limitar(position, position + passo, raio) if terreno else position + passo


## Decide o que fazer neste passo (preenche `direcao`, chama ações).
func _pensar(_delta: float) -> void:
	pass


## A meio de um gesto, que parte da velocidade ainda tem. 0 = plantado.
func anda_preso() -> float:
	return 0.0


func _medir(quanto: int, _de: Lutador) -> int:
	return quanto


func _deve_tropecar() -> bool:
	return true


func _ao_impacto(acao: String) -> void:
	if acao == "attack":
		_golpe_no_ponto()


func _golpe_no_ponto() -> void:
	var alvo := alvo_a_frente(alcance, cone)
	if alvo:
		alvo.apanhar(dano, self)


func _ao_marco(_nome: String) -> void:
	pass


func _ao_terminar(_acao: String) -> void:
	pass
