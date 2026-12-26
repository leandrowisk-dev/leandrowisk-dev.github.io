class_name TrevasAVista
extends Node
## As sete velas do Ofício de trevas: andam com ele, apagam-se uma a uma, e a luz no chão diz até onde ferem. Não desenha: diz ao
## `ElementosAVista` o que pôr no desenho dele, para a hora grande não custar mais um à placa.

const VELA := 2.0
const CHAO := 3.0
## A roda das velas: raio, altura do pé, lado e altura de cada uma.
const RODA_M := 1.35
const PE_M := 0.25
const TAMANHO := Vector2(0.85, 1.45)
const GIRA_POR_S := 0.55
## Quanto levam a acender, em fila, e quanto dura a luz do estrondo.
const ACENDE_S := 0.35
const ESTRONDO_S := 0.55
const FUMO_S := 0.25

var _quem: Lutador
var _quantas := 0
var _acesas := 0
var _t := 0.0
var _raio := 0.0
var _raio_da_ultima := 0.0
var _pulso := 0.0
## Cresce de 0 a 1 enquanto só arde a última: a luz do chão abre até onde ela vai chegar.
var _abre := 0.0
var _calado := 0.0
var _clarao := 0.0
var _onde := Vector3.ZERO


func _ready() -> void:
	Eventos.trevas_acenderam.connect(func(quem: Node3D, velas: int) -> void:
		_quem = quem as Lutador
		_quantas = velas
		_acesas = velas
		_t = 0.0
		_pulso = 1.0
		_abre = 0.0
		_calado = 0.0
		var regra: Dictionary = (quem as Frade).da_ultimate()
		_raio = float(regra["raio_m"])
		_raio_da_ultima = float(regra["ultima"]["raio_m"]))
	Eventos.vela_apagou.connect(func(_o: Vector3, restam: int, _r: float) -> void:
		_acesas = restam
		_pulso = 1.0)
	Eventos.trevas_calaram.connect(func(_s: float) -> void: _calado = 0.01)
	Eventos.trevas_estrondo.connect(func(onde: Vector3, raio: float) -> void:
		_onde = onde
		_raio_da_ultima = raio
		_clarao = 1.0)
	Eventos.trevas_acabaram.connect(func(_fim: bool) -> void: _quantas = 0)
	Eventos.partida_comecou.connect(func(_c: int, _m: int) -> void: calar())


func calar() -> void:
	_quantas = 0
	_clarao = 0.0


## Para a tela de carregamento e as fotos.
func mostra() -> bool:
	return _quantas > 0 or _clarao > 0.0


func passo(delta: float) -> void:
	_t += delta
	_pulso = maxf(_pulso - delta * 2.6, 0.0)
	_clarao = maxf(_clarao - delta / ESTRONDO_S, 0.0)
	if _quantas > 0 and _acesas == 1:
		_abre = minf(_abre + delta * 1.8, 1.0)
	if _calado > 0.0:
		_calado = minf(_calado + delta * 6.0, 1.0)


## [onde, tamanho, forma, fase, força] de cada peça, as do chão primeiro.
func pecas() -> Array[Array]:
	var saida: Array[Array] = []
	if _clarao > 0.0:
		var abriu := 1.0 - _clarao * _clarao
		saida.append([_onde + Vector3(0, 0.09, 0), Vector2.ONE * 2.0 * _raio_da_ultima * lerpf(0.35, 1.0, abriu), CHAO, 0.0, 1.0 + 1.6 * _clarao])
	if _quantas <= 0 or not is_instance_valid(_quem) or not _quem.is_inside_tree():
		return saida
	var c := _quem.global_position
	var raio := lerpf(_raio, _raio_da_ultima, smoothstep(0.0, 1.0, _abre))
	saida.append([c + Vector3(0, 0.08, 0), Vector2.ONE * 2.0 * raio, CHAO, 0.0, (0.55 + 0.6 * _pulso) * (1.0 - 0.75 * _calado)])
	for i in _quantas:
		var nasce := smoothstep(0.0, 1.0, clampf((_t - ACENDE_S * i / _quantas) / 0.15, 0.0, 1.0))
		var angulo := TAU * i / _quantas + _t * GIRA_POR_S
		var acesa := 1.0 if i < _acesas else 0.0
		if i == _acesas:  # a que acabou de se apagar ainda fumega
			acesa = maxf(_pulso - (1.0 - FUMO_S * 2.6), 0.0)
		saida.append([c + Vector3(sin(angulo) * RODA_M, PE_M, cos(angulo) * RODA_M), TAMANHO * nasce, VELA, i * 1.7, acesa * (1.0 - 0.45 * _calado)])
	return saida
