extends Node
## Joga sozinho para medir o equilíbrio e para o robô chegar ao fim. Só existe nos testes.
##
## Decide como uma pessoa mediana: pensa a cada 0,1 s com o que viu 0,25 s antes, desvia de parte
## dos machados, bate no mais perto (de preferência o Cepo com a lâmina presa) e só usa corpo
## quando não há ninguém prestes a golpear.
## Tem o vagar de gente: entre um golpe e o próximo passam 0,25 a 0,7 s a mais que o mínimo, leva
## 0,3 a 0,8 s para decidir o que fazer com um corpo e 0,6 a 1,6 s para seguir caminho.
## Os comandos saem por `mover` (Vector3 no chão) e `apertar` (ação).

const REACAO := 0.25
const PENSA := 0.1
const VAGAR_GOLPE: Array[float] = [0.25, 0.7]
const VAGAR_CORPO: Array[float] = [0.3, 0.8]
const VAGAR_CAMINHO: Array[float] = [0.6, 1.6]

var partida: Partida
var estrategia := "misturar"  # misturar | colher | erguer | parado
var esquiva := 0.65
## 1 = vagar de pessoa mediana; 0 = máquina; 2 = quem está aprendendo.
var vagar := 1.0
var mover: Callable
var apertar: Callable
var contagem := {"ataques": 0, "erguidos": 0, "colhidos": 0, "desvios": 0, "dano": 0}
var _sorte := RandomNumberGenerator.new()
var _t := 0.0
var _direcao := Vector3.ZERO
var _vistos: Dictionary = {}  # inimigo golpeando -> [há quanto tempo, vai desviar?]
var _apertou := 0.0
var _querido: Corpo
var _pensa_corpo := 0.0
var _pensa_caminho := 0.0


func preparar(qual: Partida, como: String, semente: int, habilidade := 0.65, demora := 1.0) -> void:
	partida = qual
	estrategia = como
	esquiva = habilidade
	vagar = demora
	_sorte.seed = semente
	_vistos.clear()
	_direcao = Vector3.ZERO
	if not mover.is_valid():
		mover = func(d: Vector3) -> void: partida.frade.direcao = d
	if not apertar.is_valid():
		apertar = func(a: String) -> void: partida.frade.pedir(a)


func _physics_process(delta: float) -> void:
	if partida == null or not is_instance_valid(partida) or partida.acabou():
		return
	_apertou -= delta
	_pensa_corpo -= delta
	if partida.camponeses.any(func(c: Lutador) -> bool: return (c as Campones).acordado()):
		_pensa_caminho = vagar * _sorte.randf_range(VAGAR_CAMINHO[0], VAGAR_CAMINHO[1])
	else:
		_pensa_caminho -= delta
	_observar(delta)
	_t -= delta
	if _t <= 0.0:
		_t = PENSA
		_direcao = _pensar()
	mover.call(_direcao)


func _observar(delta: float) -> void:
	for c: Campones in partida.camponeses:
		if c.golpeando():
			if not _vistos.has(c):
				_vistos[c] = [0.0, _sorte.randf() < esquiva]
			_vistos[c][0] += delta
		else:
			_vistos.erase(c)
	for c: Variant in _vistos.keys():
		if not is_instance_valid(c) or c not in partida.camponeses:
			_vistos.erase(c)


func _pensar() -> Vector3:
	var frade := partida.frade as Frade
	if estrategia == "parado":
		var perto := _mais_perto()
		return _ate(perto.position) if perto and frade.distancia(perto) > 1.5 else (Vector3.ZERO if perto else _seguir())
	var perigo := _perigo()
	if perigo:
		contagem["desvios"] += 1
		# sai do cone pelo lado e para trás
		var d := frade.position - perigo.position
		d.y = 0.0
		var lado := d.normalized().rotated(Vector3.UP, 0.9)
		if absf(frade.position.x + lado.x) > 2.0 and partida.zona() == "ponte":
			lado = d.normalized().rotated(Vector3.UP, -0.9)
		return lado
	if frade.preso():
		return Vector3.ZERO
	var uso := _querer_corpo()
	if uso[0] != null and not _aperto():
		var corpo: Corpo = uso[0]
		if corpo != _querido:
			_querido = corpo
			_pensa_corpo = vagar * _sorte.randf_range(VAGAR_CORPO[0], VAGAR_CORPO[1])
		if _pensa_corpo > 0.0:
			return Vector3.ZERO
		if frade.corpo_mirado == corpo and frade.position.distance_to(corpo.position) < 2.2:
			_apertar(uso[1])
			return Vector3.ZERO
		return _ate(corpo.position)
	var alvo := _melhor_alvo()
	if alvo == null:
		return _seguir()
	if frade.distancia(alvo) <= 1.55:
		if frade.no_cone(alvo, -0.2) or frade.distancia(alvo) < 0.9:
			_apertar("atacar")
			return Vector3.ZERO
	return _ate(alvo.position)


func _apertar(acao: String) -> void:
	if _apertou > 0.0:
		return
	_apertou = 0.6 + vagar * _sorte.randf_range(VAGAR_GOLPE[0], VAGAR_GOLPE[1]) if acao == "atacar" else 0.2
	contagem[{"atacar": "ataques", "erguer": "erguidos", "colher": "colhidos"}[acao]] += 1
	apertar.call(acao)


## Golpe visto há tempo de reagir, vindo para cima do Venâncio, que ainda não acertou.
func _perigo() -> Campones:
	for c: Campones in _vistos:
		var visto: Array = _vistos[c]
		if visto[1] and visto[0] >= REACAO and c.vivo() and partida.frade.distancia(c) < c.alcance + 0.4 \
				and c.ator.tempo < float(c.ator.ficha["impactos"]["attack"]) and c.no_cone(partida.frade, 0.3):
			return c
	return null


## Alguém pode atingi-lo durante uma ação longa?
func _aperto() -> bool:
	var perto := 0
	for c: Campones in partida.camponeses:
		if c.acordado() and partida.frade.distancia(c) < 2.6 and partida.vez.alvo_de(c) == partida.frade:
			perto += 1
	return perto > 0


func _melhor_alvo() -> Campones:
	var melhor: Campones = null
	var nota := INF
	for c: Campones in partida.camponeses:
		if c.estado == Campones.Estado.ENTRA:
			continue
		var n := partida.frade.distancia(c) - (2.0 if c.descoberto() else 0.0) - (0.8 if c.vida < c.vida_maxima else 0.0)
		# machado no alto vindo para cá: não entra na frente
		if c.tipo == "cepo" and c.golpeando() and not c.descoberto() and c.ator.tempo < 0.6:
			n += 2.0
		if n < nota:
			nota = n
			melhor = c
	return melhor


func _mais_perto() -> Campones:
	var melhor: Campones = null
	for c: Campones in partida.camponeses:
		if melhor == null or partida.frade.distancia(c) < partida.frade.distancia(melhor):
			melhor = c
	return melhor


## [corpo, "erguer"|"colher"] ou [null, ""].
func _querer_corpo() -> Array:
	var f := partida.frade as Frade
	var falta := f.vida_maxima - f.vida
	var cabe := partida.contas() < int(partida.regras["limites"]["lacaios_vivos"])
	var custo := int(partida.regras["erguer"]["custo_calor"])
	var melhor: Corpo = null
	for c in partida.corpos:
		if c.usavel() and f.position.distance_to(c.position) < 9.0 and (melhor == null \
				or f.position.distance_to(c.position) < f.position.distance_to(melhor.position)):
			melhor = c
	if melhor == null:
		return [null, ""]
	match estrategia:
		"erguer":
			return [melhor, "erguer"] if cabe and f.vida > custo + 1 else [null, ""]
		"colher":
			return [melhor, "colher"] if falta >= mini(melhor.calor, 15) else [null, ""]
	# misturar: chama enquanto tem calor de sobra, colhe quando falta
	var sobra := f.vida - custo
	if cabe and (sobra >= 55 or (sobra >= 35 and melhor.tipo == "restolha")):
		return [melhor, "erguer"]
	if falta >= melhor.calor * 0.7:
		return [melhor, "colher"]
	return [null, ""]


func _seguir() -> Vector3:
	if _pensa_caminho > 0.0:
		return Vector3.ZERO
	var alvo := partida.proximo_destino()
	return _ate(alvo) if alvo != Vector3.INF else Vector3.ZERO


func _ate(ponto: Vector3) -> Vector3:
	var d := partida.terreno.rumo(partida.frade.position, ponto) - partida.frade.position
	d.y = 0.0
	return d.normalized() if d.length() > 0.2 else Vector3.ZERO
