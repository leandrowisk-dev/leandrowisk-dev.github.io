extends "res://testes/piloto.gd"
## O mesmo piloto, no mundo aberto: vai à cidade da vez, espera os lacaios na tranqueira, volta ao marco quando o
## exército acaba, toca o dobre e fica na praça, veste o que é melhor, gasta os pontos e escolhe o prêmio.

## Ordem das cidades. Vazia = a sugestão do jogo.
var ordem: Array = []
## Pega peça, sobe de nível e escolhe sozinho. O robô desliga e faz isso com o dedo.
var cuida_de_si := true
## Só colhe e também não usa os mortos de graça do ossário.
var sem_ossario := false
var j: Jornada
## Chance de ir cortar a coluna. Uma decisão por coluna.
var corta := 0.5
var _vai_cortar := false
var _buscando := false
var _parado_s := 0.0
var _onde := Vector3.ZERO
var _desvio_s := 0.0
## Chão aceso da linha: {centro, de, ate}, há quanto tempo, e se vai sair dele.
var _faixa: Dictionary = {}
var _faixa_s := 0.0
var _faixa_dura := 0.0
var _sai := false
## Trecho -> decidiu mandar os mortos na frente? Uma decisão por visita, metade das vezes; quem aprende nunca.
var _na_frente: Dictionary = {}
var _espera_trecho := 0.0


func _ready() -> void:
	Eventos.faixa_acesa.connect(func(f: Dictionary, s: float) -> void:
		_faixa = f
		_faixa_s = 0.0
		_faixa_dura = s
		_sai = _sorte.randf() < esquiva)
	Eventos.coluna_saiu.connect(func(_d: String, _p: String, _n: int) -> void: _vai_cortar = _sorte.randf() < corta)
	Eventos.coluna_chegou.connect(func(_p: String, _n: int) -> void: _vai_cortar = false)
	Eventos.faixa_apagou.connect(func() -> void: _faixa = {})
	Eventos.voltou.connect(func() -> void: _na_frente.clear())


func preparar(qual: Luta, como: String, semente: int, habilidade := 0.65, demora := 1.0) -> void:
	super(qual, como, semente, habilidade, demora)
	j = qual as Jornada


func _physics_process(delta: float) -> void:
	if j == null or not is_instance_valid(j) or j.acabou():
		return
	if sem_ossario:
		for l in j.lacaios.duplicate():
			j.perder_lacaio(l)
			l.queue_free()
	if cuida_de_si:
		_cuidar()
	_faixa_s += delta
	_espera_trecho -= delta
	if _faixa_s > _faixa_dura:
		_faixa = {}
	super(delta)
	# encalhou andando: tenta por outro lado um instante
	if _direcao != Vector3.ZERO and not j.frade.preso() and j.frade.position.distance_to(_onde) < 0.6:
		_parado_s += delta
	else:
		_parado_s = 0.0
		_onde = j.frade.position
	if _parado_s > 2.5 and j.tranqueira_perto(j.frade.position, 3.0).is_empty():
		_parado_s = 0.0
		_desvio_s = 0.8
	_desvio_s -= delta
	if _desvio_s > 0.0:
		mover.call(_direcao.rotated(Vector3.UP, 1.9))


func _cuidar() -> void:
	var h := j.heroi
	if j.despojos.pendente.has("itens"):
		var melhor := 0
		for i in 3:
			if h.ganho_ao_vestir(j.despojos.pendente["itens"][i]) > h.ganho_ao_vestir(j.despojos.pendente["itens"][melhor]):
				melhor = i
		j.despojos.ficar_com(melhor)
	elif not j.despojos.pendente.is_empty():
		j.decidir(false)
	for i in range(h.bolsa.size() - 1, -1, -1):
		if h.ganho_ao_vestir(h.bolsa[i]) > 0.0:
			h.vestir(i)
		elif h.bolsa.size() > 9:
			h.desfazer(i)
			return
	while h.pontos > 0:
		var antes := h.pontos
		for em: String in ["fio_novo", "ossos_fortes", "mao_pesada"] if h.nivel % 2 == 0 else ["avancar", "ossos_fortes", "estalar", "fio_novo"]:
			if h.por_ponto(em):
				break
		if h.pontos == antes:
			return


func _alvo_da_ordem() -> String:
	for id: String in ordem:
		if not j.mundo.tomado(id):
			return id
	return ""


func _seguir() -> Vector3:
	if _pensa_caminho > 0.0:
		return Vector3.ZERO
	var f := j.frade
	# exército: sem ele não se abre lenha nem se dobra; volta ao marco mais perto e espera o ossário
	var quer := 0 if sem_ossario or not j.comecou else mini(3, j.contas_maximas)
	if j.lacaios.size() >= quer:
		_buscando = false
	elif j.lacaios.size() < mini(2, quer) or _buscando:
		_buscando = true
		var m := _marco_mais_perto()
		return _ate(m) if f.position.distance_to(m) > 3.0 else Vector3.ZERO
	for n in j.despojos.no_chao:
		if (n["onde"] as Vector3).distance_to(f.position) < 12.0 and j.heroi.cabe_na_bolsa():
			return _ate(n["onde"])
	j.destino = _alvo_da_ordem()
	var c := j.conquista_aqui()
	if _vai_cortar and j.coluna.marcha() and (c == null or c.etapa not in [Conquista.Etapa.DOBRE, Conquista.Etapa.DOBRANDO]):
		j.destino = Coluna.ID
		var la := j.proximo_destino()
		return _ate(la) if la.distance_to(f.position) > 1.0 else Vector3.ZERO
	if c and c.etapa in [Conquista.Etapa.DOBRE, Conquista.Etapa.DOBRANDO]:
		if j.uso_aqui() == "Dobre" and _apertou <= 0.0:
			_apertou = 1.5
			apertar.call("usar")
		return _ate(c.praca()) if f.position.distance_to(c.praca()) > 1.5 else Vector3.ZERO
	var alvo := j.proximo_destino()
	return _ate(alvo) if alvo != Vector3.INF and f.position.distance_to(alvo) > 1.0 else Vector3.ZERO


## Marcos que ele tem, o do quarteirão mais perto primeiro.
func _marco_mais_perto() -> Vector3:
	var melhor := Regiao.em3(j.regiao.inicio + Vector2(3.6, -4.2))
	for l in j.regiao.lugares:
		for i in l.quarteiroes.size():
			var p := Regiao.em3(l.quarteiroes[i]["c"])
			if j.mundo.quarteiroes[l.id][i] and p.distance_to(j.frade.position) < melhor.distance_to(j.frade.position):
				melhor = p
	return melhor


## Os emprestados dão lugar enquanto faltam mortos dele para o dobre.
func _cabe() -> bool:
	return super() or j.tem_emprestado() and j.lacaios.filter(func(l: Lacaio) -> bool: return not l.emprestado).size() < 3


## Sai do chão aceso (se viu a tempo), corre atrás da mensageira, manda os mortos no trecho apagado.
func _responder() -> Vector3:
	var f := j.frade as Frade
	if not _faixa.is_empty() and _sai and _faixa_s >= REACAO:
		var d := (_faixa["centro"] as Vector3) - f.position
		d.y = 0.0
		if d.length() > float(_faixa["de"]) - 0.2 and d.length() < float(_faixa["ate"]) + 0.5:
			contagem["desvios"] += 1
			return d.normalized()
		return Vector3.ZERO
	var c := j.conquista_aqui()
	if c == null:
		return Vector3.INF
	if c.defesa is DefesaDoCasal:
		var m := (c.defesa as DefesaDoCasal).mensageira
		if is_instance_valid(m) and m.vivo():
			if f.pode_usar("avancar") and j.contas() >= 1 and _pensa_habilidade <= 0.0:
				_pensa_habilidade = 1.0
				apertar.call("avancar")
				return Vector3.ZERO
			if f.distancia(m) <= 1.5 and f.no_cone(m, -0.2):
				_batendo = true
				return Vector3.ZERO
			return _ate(m.position)
	if c.defesa is DefesaDaFeira and c.etapa == Conquista.Etapa.QUARTEIROES and j.sem_luta > 0.5:
		return _ver_trecho(c.defesa as DefesaDaFeira)
	return Vector3.INF


func _ver_trecho(d: DefesaDaFeira) -> Vector3:
	var f := j.frade as Frade
	for s in d.sinais():
		var t: Dictionary = s["t"]
		var c := Regiao.em3(t["c"])
		var longe := d.fora_do_trecho(t, f.position)
		if not s["armado"] or f.position.distance_to(c) > 11.0 or longe < 3.1:
			continue
		if not _na_frente.has(t["id"]):
			_na_frente[t["id"]] = vagar < 1.5 and j.contas() >= 2 and _sorte.randf() < 0.5
			_espera_trecho = 9.0
		if not _na_frente[t["id"]] or _espera_trecho <= 0.0:
			continue
		if j.mira_da_ordem(null, Vector3.INF)["ponto"] == Vector3.INF:  # ainda não está de frente
			return (c - f.position).normalized() * 0.3
		if f.pode_usar("avancar") and not j.avancando():
			apertar.call("avancar")
		return Vector3.ZERO
	return Vector3.INF


## Quem dorme longe fica para quando ele chegar lá: não corre atrás de quem ainda não o viu.
func _serve(c: Campones) -> bool:
	return c.acordado() or j.frade.distancia(c) < 11.0


func _ate(ponto: Vector3) -> Vector3:
	if ponto.distance_to(j.frade.position) > 30.0:  # viagem longa: segue o caminho da seta
		var t := j.terreno as TerrenoMundo
		if _rota.is_empty() or _rota[-1].distance_to(ponto) > 2.0 or _rota[0].distance_to(j.frade.position) > 9.0:
			_rota = t.caminho(j.frade.position, ponto)
		while _rota.size() > 1 and _rota[0].distance_to(j.frade.position) < 3.0:
			_rota.remove_at(0)
		if not _rota.is_empty():
			return super(_rota[0])
	return super(ponto)


var _rota := PackedVector3Array()
