class_name TrevasAVista
extends Node
## As sete velas do Ofício de trevas: andam com ele, apagam-se uma a uma, e a luz no chão diz até onde ferem. Não desenha: diz ao
## `ElementosAVista` o que pôr no desenho dele, para a hora grande não custar mais um à placa.

const VELA := 2.0
const CHAO := 3.0
const QUEIMADO := 4.0
const ONDA := 5.0
const COLUNA := 6.0
const FAGULHA := 7.0
## A roda das velas: raio, altura do pé, lado e altura de cada uma.
const RODA_M := 1.35
const PE_M := 0.25
const TAMANHO := Vector2(0.85, 1.45)
const GIRA_POR_S := 0.55
## Quanto levam a acender, em fila, e quanto dura a luz do estrondo.
const ACENDE_S := 0.35

## O estrondo, em segundos desde a última vela: as sete colunas, a coroa que corre até onde a última fere, as brasas, e o chão que esfria.
const COLUNA_S := 0.95
const COLUNA_M := Vector2(1.9, 4.6)
## Nenhuma do tamanho da outra: uma sobe muito acima das mais.
const ALTURAS: Array[float] = [1.5, 0.6, 1.05, 0.45, 1.25, 0.75, 0.5]
## Quanto escurece o mundo no silêncio, antes do estrondo.
const ESCURO := 0.5
## `mais` da coluna: lume negro. O Ofício apaga, e o que dele rebenta é escuro, com a beira a arder.
const NEGRO := 2.0
## As da frente, entre a câmera e ele, são mais baixas: não o tapam, nem a quem lhe bate.
const A_DA_FRENTE := 0.42
const COROA_S := 0.34
const COROA_APAGA_S := 0.24
const LINGUAS := 26
const LINGUA_M := 2.0
const PEGA_S := 0.45
const FAGULHAS := 56
const QUEIMADO_S := 3.4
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
## Segundos desde o estrondo. -1 = nada dele à vista.
var _fim := -1.0
var _giro := 0.0
## Quem a última vela feriu: [onde, a que distância].
var _pegos: Array[Array] = []
var _quadro := -1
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
		_giro = _t * GIRA_POR_S
		_fim = 0.0
		_pegos.clear()
		_quadro = Engine.get_physics_frames())
	Eventos.golpe_acertou.connect(func(_quem_bate: Node3D, alvo: Node3D, _d: int) -> void:
		if _fim == 0.0 and _quadro == Engine.get_physics_frames() and _pegos.size() < 12:  # os da última: ela fere no mesmo passo
			_pegos.append([alvo.global_position, alvo.global_position.distance_to(_onde)]))
	Eventos.trevas_acabaram.connect(func(_fim: bool) -> void: _quantas = 0)
	Eventos.partida_comecou.connect(func(_c: int, _m: int) -> void: calar())


func calar() -> void:
	_quantas = 0
	_fim = -1.0
	_pegos.clear()


## Para a tela de carregamento e as fotos.
func mostra() -> bool:
	return _quantas > 0 or _fim >= 0.0


func passo(delta: float) -> void:
	_t += delta
	_pulso = maxf(_pulso - delta * 2.6, 0.0)
	if _fim >= 0.0:
		_fim += delta
		if _fim > QUEIMADO_S:
			_fim = -1.0
	if _quantas > 0 and _acesas == 1:
		_abre = minf(_abre + delta * 1.8, 1.0)
	if _calado > 0.0:
		_calado = minf(_calado + delta * 6.0, 1.0)


## [onde, tamanho, forma, fase, força, mais] de cada peça, as do chão primeiro.
func pecas() -> Array[Array]:
	var saida: Array[Array] = []
	if _fim >= 0.0:
		_do_estrondo(saida)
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
		if _calado > 0.0 and _fim < 0.0:  # o lume que havia em volta recolhe-se para ele
			var g := fposmod(_t * 2.6 + i * 0.37, 1.0)
			saida.append([c + Vector3(sin(angulo * 2.0), 0, cos(angulo * 2.0)) * 4.5 * (1.0 - g * g) + Vector3(0, 0.3 + 1.0 * g, 0), Vector2.ONE * 0.2, FAGULHA, 0.0, g, 0.0])
		saida.append([c + Vector3(sin(angulo) * RODA_M, PE_M, cos(angulo) * RODA_M), TAMANHO * nasce, VELA, i * 1.7, acesa * (1.0 - 0.45 * _calado)])
	return saida


## Quanto o mundo está às escuras, e onde: cresce no silêncio e rebenta com o estrondo.
func escuro() -> Array:
	if _quantas <= 0 or _calado <= 0.0 or _fim >= 0.0 or not is_instance_valid(_quem) or not _quem.is_inside_tree():
		return []
	return [_quem.global_position, 17.0, ESCURO * smoothstep(0.0, 1.0, _calado)]


## O que as velas e o estrondo deitam de luz em volta: [onde, raio, cor, força].
func luzes(agora: float) -> Array[Array]:
	var saida: Array[Array] = []
	if _fim >= 0.0 and _fim < COLUNA_S:
		saida.append([_onde + Vector3(0, 1.0, 0), _raio_da_ultima * 1.5, PancadasAVista.LUZ[0.0], 1.9 * pow(1.0 - _fim / COLUNA_S, 1.4)])
	if _quantas > 0 and is_instance_valid(_quem) and _quem.is_inside_tree():
		saida.append([_quem.global_position + Vector3(0, 0.9, 0), 4.2, PancadasAVista.LUZ[0.0], (0.35 + 0.09 * _acesas + 0.5 * _pulso) * (1.0 - 0.8 * _calado) * ElementosAVista.treme(agora, 0.0)])
	return saida


## Até onde a coroa já correu.
func _correu(t: float) -> float:
	return _raio_da_ultima * (1.0 - pow(1.0 - clampf(t / COROA_S, 0.0, 1.0), 2.0))


## A hora grande. Tudo sai de `_fim`: nada se guarda de um quadro para o outro.
func _do_estrondo(saida: Array[Array]) -> void:
	var t := _fim
	var correu := _correu(t)
	saida.append([_onde + Vector3(0, 0.05, 0), Vector2.ONE * 2.1 * correu, QUEIMADO, 0.0, pow(1.0 - t / QUEIMADO_S, 2.6), minf((QUEIMADO_S - t) / 1.4, 1.0)])
	# a luz no chão é de `luzes()`: mais uma folha do tamanho da tela era o que mais pesava aqui
	var apaga := 1.0 - clampf((t - COROA_S) / COROA_APAGA_S, 0.0, 1.0)
	if apaga > 0.0:
		saida.append([_onde + Vector3(0, 0.1, 0), Vector2.ONE * 2.1 * correu, ElementosAVista.ANEL, _giro, apaga, PancadasAVista.FOGO])
	var altas: Array[Array] = []
	if apaga > 0.0:
		for i in LINGUAS:
			var a := TAU * (i + 0.35 * sin(i * 2.4)) / LINGUAS
			var quanto := 0.4 + 1.1 * pow(fposmod(sin(i * 12.99) * 43758.5, 1.0), 2.0)
			altas.append([_onde + Vector3(sin(a), 0, cos(a)) * correu * (0.94 + 0.06 * sin(i * 5.0)), Vector2(0.9 + 0.5 * quanto, LINGUA_M * quanto * clampf(t / 0.08, 0.3, 1.0)), COLUNA, i * 3.1, apaga, NEGRO])
	var camera := get_viewport().get_camera_3d()
	var para_a_camera := camera.global_basis.z if camera else Vector3.BACK
	for p in _pegos:  # a coroa chega e a pessoa arde de alto a baixo
		var desde := t - _quando_chega(p[1])
		if desde >= 0.0 and desde < PEGA_S:
			altas.append([(p[0] as Vector3) - para_a_camera * 0.5, Vector2(1.3, 1.7) * (0.7 + 0.3 * minf(desde / 0.08, 1.0)), COLUNA, float(p[1]) * 5.0, 1.0 - desde / PEGA_S, NEGRO])
	if t < COLUNA_S:
		var sobe := 1.0 - pow(1.0 - minf(t / 0.13, 1.0), 2.0)
		for i in 7:
			var a := TAU * i / 7.0 + _giro
			var lado := Vector3(sin(a), 0, cos(a))
			var frente := smoothstep(-0.2, 0.5, lado.dot(para_a_camera))
			altas.append([_onde + lado * (RODA_M + 0.9 * t), Vector2(COLUNA_M.x * (0.6 + 0.4 * ALTURAS[i]), COLUNA_M.y * ALTURAS[i] * lerpf(1.0, A_DA_FRENTE, frente) * (0.25 + 0.75 * sobe) * (1.0 + 0.25 * t)), COLUNA, i * 5.3, 1.0 - pow(t / COLUNA_S, 1.7), NEGRO])
	altas.sort_custom(func(x: Array, y: Array) -> bool: return (x[0] as Vector3).dot(para_a_camera) < (y[0] as Vector3).dot(para_a_camera))
	saida.append_array(altas)
	for i in FAGULHAS:
		var s := fposmod(sin(i * 12.99) * 43758.5, 1.0)
		var s2 := fposmod(sin(i * 78.23) * 12543.7, 1.0)
		var vive := 0.8 + 0.9 * s
		if t > vive:
			continue
		var cera := i % 4 == 0
		var a := TAU * (i % 7) / 7.0 + _giro + (s2 - 0.5) * 0.9
		var sai := Vector3(sin(a), 0, cos(a))
		var em := _onde + sai * (RODA_M + (0.8 + 3.0 * s2) * t) + Vector3(0, 0.6 + (4.5 + 4.5 * s) * t - (4.6 if cera else 3.0) * t * t, 0)
		if em.y > 0.05:
			var lado := 0.13 + 0.13 * s2
			saida.append([em, Vector2(lado, lado * (1.7 if cera else 1.0)), FAGULHA, 0.0, minf((vive - t) * 3.0, 1.0), 1.0 if cera else 0.0])


func _quando_chega(longe: float) -> float:
	return COROA_S * (1.0 - sqrt(maxf(1.0 - longe / maxf(_raio_da_ultima, 0.1), 0.0)))
