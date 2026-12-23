class_name SonsDoJogo
extends Node
## Qual aviso toca qual som. Trocar o som não mexe em regra nenhuma.

const PASSO_A_CADA := 0.95

var frade: Lutador
var _andou := 0.0
var _onde := Vector3.ZERO


func _ready() -> void:
	Eventos.golpe_no_ar.connect(func(_q: Node3D) -> void: Som.tocar("golpe_ar", -7.0))
	Eventos.golpe_acertou.connect(func(_q: Node3D, alvo: Node3D, _d: int) -> void: Som.tocar("golpe_acerto", 0.0 if alvo == frade else -3.0))
	Eventos.golpe_na_lamina_presa.connect(func(_o: Vector3) -> void: Som.tocar("golpe_grave", 1.0))
	Eventos.lamina_presa.connect(func(_o: Vector3) -> void: Som.tocar("machado_preso", -4.0))
	Eventos.personagem_morreu.connect(_queda)
	Eventos.tocou_campainha.connect(func(_o: Vector3) -> void: Som.tocar("campainha", -3.0, 0.0))
	Eventos.lacaio_erguido.connect(func(_o: Vector3) -> void:
		Som.tocar("erguer", -2.0)
		Som.tocar("espanto", -5.0))
	Eventos.calor_colhido.connect(func(_o: Vector3, _q: int) -> void: Som.tocar("colher", -3.0))
	Eventos.recusou.connect(func(_a: String) -> void: Som.tocar("recusa", -4.0))
	Eventos.grupo_percebeu.connect(func(_id: String) -> void: Som.tocar("alerta", -7.0))
	Eventos.tranqueira_abriu.connect(func(_id: String) -> void: Som.tocar("lenha", -2.0))
	Eventos.venceu.connect(func(_r: Dictionary) -> void: Som.tocar("vitoria", -3.0, 0.0))
	Eventos.perdeu.connect(func(_q: String) -> void: Som.tocar("derrota", -3.0, 0.0))


func _queda(quem: Node3D) -> void:
	Som.tocar("ossos" if quem is Lacaio else "queda_corpo", -4.0)


func _physics_process(_delta: float) -> void:
	if not is_instance_valid(frade):
		return
	_andou += minf(frade.position.distance_to(_onde), 0.2)
	_onde = frade.position
	if _andou > PASSO_A_CADA:
		_andou = 0.0
		Som.tocar("passo", -17.0, 0.15)
