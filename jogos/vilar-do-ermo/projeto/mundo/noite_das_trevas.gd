class_name NoiteDasTrevas
extends Node
## Durante o Ofício de trevas o dia fecha: cada vela que se apaga escurece mais, o silêncio é quase noite. O estrondo é um clarão curto,
## e a noite ainda fica um instante: é contra ela que o fogo se vê. Depois o dia abre.
## Só muda o céu (`Ceu.trevas`): não custa desenho nenhum. Quem conta o tempo é a regra; aqui só se escuta.

const PRIMEIRA := 0.45
const ULTIMA := 0.85
const SILENCIO := 1.0
const FECHA_POR_S := 2.2
const ABRE_POR_S := 1.5
const CLARAO_S := 0.2
## Quanto da noite sobra debaixo do fogo, e por quanto tempo.
const DO_FOGO := 0.7
const DO_FOGO_S := 0.7

var ceu: Ceu
var _quer := 0.0
var _escuro := 0.0
var _clarao := 0.0
var _segura := 0.0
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
		_segura = DO_FOGO_S)
	Eventos.trevas_acabaram.connect(func(fim: bool) -> void:
		_quer = 0.0
		if not fim:
			_segura = 0.0)


func _process(delta: float) -> void:
	if _quer == 0.0 and _escuro == 0.0 and _clarao == 0.0:
		return
	_segura = maxf(_segura - delta, 0.0)
	var quer := maxf(_quer, DO_FOGO) if _segura > 0.0 else _quer
	_escuro = move_toward(_escuro, quer, delta * (FECHA_POR_S if quer > _escuro else ABRE_POR_S))
	_clarao = maxf(_clarao - delta / CLARAO_S, 0.0)
	ceu.trevas(_escuro, _clarao)
