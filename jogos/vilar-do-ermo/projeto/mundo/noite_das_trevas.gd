class_name NoiteDasTrevas
extends Node
## Durante o Ofício de trevas o dia fecha: cada vela que se apaga escurece mais, o silêncio é quase noite, e o estrondo acende tudo de uma vez.
## Só muda o céu (`Ceu.trevas`): não custa desenho nenhum. Quem conta o tempo é a regra; aqui só se escuta.

const PRIMEIRA := 0.45
const ULTIMA := 0.85
const SILENCIO := 1.0
const FECHA_POR_S := 2.2
const ABRE_POR_S := 1.5
const CLARAO_S := 0.45

var ceu: Ceu
var _quer := 0.0
var _escuro := 0.0
var _clarao := 0.0
var _de := 7


func _init(o_ceu: Ceu) -> void:
	name = "NoiteDasTrevas"
	ceu = o_ceu


func _ready() -> void:
	Eventos.trevas_acenderam.connect(func(_q: Node3D, velas: int) -> void:
		_de = velas
		_quer = PRIMEIRA)
	Eventos.vela_apagou.connect(func(_o: Vector3, restam: int, _r: float) -> void: _quer = lerpf(ULTIMA, PRIMEIRA, float(restam - 1) / maxf(_de - 1, 1.0)))
	Eventos.trevas_calaram.connect(func(_s: float) -> void: _quer = SILENCIO)
	Eventos.trevas_estrondo.connect(func(_o: Vector3, _r: float) -> void:
		_clarao = 1.0
		_escuro = 0.0)
	Eventos.trevas_acabaram.connect(func(_fim: bool) -> void: _quer = 0.0)


func _process(delta: float) -> void:
	if _quer == 0.0 and _escuro == 0.0 and _clarao == 0.0:
		return
	_escuro = move_toward(_escuro, _quer, delta * (FECHA_POR_S if _quer > _escuro else ABRE_POR_S))
	_clarao = maxf(_clarao - delta / CLARAO_S, 0.0)
	ceu.trevas(_escuro, _clarao)
