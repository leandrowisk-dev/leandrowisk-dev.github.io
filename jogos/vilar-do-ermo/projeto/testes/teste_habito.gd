extends CasoDeTeste
## As cidades aprendem o jeito dele (defesas.md, seção 3): conta do dano, resposta e frase.

const CASAL := "casal_do_souto"
const VILAR := "vilar_do_ermo"
const FEIRA := "pedralva"

static var _regiao: Regiao
var j: Jornada


func _abrir(com := {}) -> void:
	if _regiao == null:
		_regiao = Regiao.criar()
	var opcoes := {"semente": 5, "cenario": false, "regiao": _regiao}
	opcoes.merge(com, true)
	j = Jornada.nova(opcoes)
	add_child(j)
	if j._primeiro:
		j._primeiro.dormir_de_novo()
		j._primeiro = null
	j.comecou = true
	j.encontros.clear()
	await _passos(2)


func _fechar() -> void:
	j.queue_free()
	await _passos(2)
	await get_tree().process_frame


func _passos(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func _tomar(id: String, golpes: Dictionary) -> void:
	var c: Conquista = j.conquistas[id]
	c.etapa = Conquista.Etapa.TOMADA
	c.golpes = golpes
	c.dobre_completo.emit(c)
	j.despojos.pendente = {}


## De cada quarteirão: quantos são deste tipo.
## Os que vieram responder, em cada quarteirão.
func _quantos(id: String, tipo: String) -> Array:
	return (j.conquistas[id] as Conquista).quarteiroes.map(func(q: Array) -> int:
		return q.reduce(func(s: int, b: Bando) -> int: return s + b.membros.filter(func(m: Dictionary) -> bool: return m["tipo"] == tipo and m.has("responde")).size(), 0))


func teste_vale_a_fonte_que_mais_passa_do_seu_limite() -> void:
	igual(Habito.de({}), "", "sem dano")
	igual(Habito.de({"estalar": 29, "lacaios": 44, "golpe": 27}), "", "ninguém no limite")
	igual(Habito.de({"estalar": 30, "lacaios": 35, "golpe": 35}), "estalar", "30% de estouro")
	igual(Habito.de({"estalar": 5, "lacaios": 50, "golpe": 45}), "lacaios", "os dois passam: vale o que passa mais")
	igual(Habito.de({"estalar": 38, "lacaios": 15, "golpe": 47}), "estalar", "estouro passa 8, golpe passa 2")
	igual(Habito.de({"golpe": 60, "lacaios": 40}), "golpe", "golpe dele")


func teste_a_conta_separa_golpe_lacaio_e_estouro() -> void:
	await _abrir()
	var c: Conquista = j.conquistas[CASAL]
	for b in c.todos():
		b.dar_por_vencido()
	c.etapa = Conquista.Etapa.DOBRE
	j.levar_para(c.praca())
	j.nascer_do_marco(j.frade.position + Vector3(1.5, 0, 0))
	for i in 240:
		if (j.lacaios[0] as Lacaio).pronto:
			break
		await get_tree().physics_frame
	var alvo := Campones.novo(j, "cepo", j.lacaios[0].position + Vector3(1.0, 0, 0))
	j.receber_campones(alvo)
	alvo.lutar()
	alvo.parado = true
	alvo.apanhar(7, j.frade)
	alvo.apanhar(5, j.lacaios[0])
	igual(c.golpes, {"golpe": 7, "lacaios": 5}, "dano por fonte")
	j._corpo_antigo(alvo.position, j.meu)
	j.estalar_corpo({"raio": 3.0, "corpo_a_ate_m": 99.0, "empurra_m": 0.0, "dano": 20, "elemento": ""})
	igual(int(c.golpes["estalar"]), 20, "dano do estouro")
	igual(int(c.golpes["lacaios"]), 5, "o estouro não conta como lâmina")
	alvo.apanhar(9999, j.frade)
	igual(int(c.golpes["golpe"]), 7 + 28, "o que passa da vida não conta")
	var d: Dictionary = JSON.parse_string(JSON.stringify(j.to_dict()))
	igual(int(d["conquistas"][CASAL]["golpes"]["estalar"]), 20, "a conta vai para o save")
	await _fechar()


func teste_a_resposta_bate_com_a_frase() -> void:
	for caso: Array in [["lacaios", "miliciano", "Vêm aos ossos primeiro"], ["golpe", "corredeira", "Vêm atrás do frade"]]:
		await _abrir()
		_tomar(CASAL, {})
		igual(j.mundo.habito, "", "sem dano, sem hábito")
		var antes := {VILAR: _quantos(VILAR, caso[1]), FEIRA: _quantos(FEIRA, caso[1])}
		var gente: int = (j.conquistas[FEIRA] as Conquista).contar()["total"]
		confere(not j.noticias.no_mapa(FEIRA).any(func(t: String) -> bool: return t.contains(caso[2])), "frase sem hábito")
		j.mundo.habito = caso[0]
		j._o_mundo_mudou()
		for id: String in [VILAR, FEIRA]:
			var depois := _quantos(id, caso[1])
			for q in depois.size():
				igual(depois[q], int(antes[id][q]) + 1, "%s no quarteirão %d de %s" % [caso[1], q + 1, id])
			confere(j.noticias.no_mapa(id).any(func(t: String) -> bool: return t.contains(caso[2])), "o mapa de %s não diz a frase" % id)
			igual(j.noticias.como_respondem(id), caso[2], "frase ao entrar")
			igual(j.noticias.como_respondem(id), "", "frase dita de novo")
		igual((j.conquistas[FEIRA] as Conquista).contar()["total"], gente, "gente em Pedralva: troca, não soma")
		igual(j.noticias.como_respondem(CASAL), "", "frase em cidade dele")
		await _fechar()


func teste_a_ultima_conquista_e_que_ensina_e_o_save_guarda() -> void:
	await _abrir()
	_tomar(CASAL, {"lacaios": 80, "golpe": 20})
	igual(j.mundo.habito, "lacaios", "depois do Casal")
	_tomar(VILAR, {"lacaios": 40, "golpe": 30, "estalar": 30})
	igual(j.mundo.habito, "estalar", "depois de Vilar")
	var d: Dictionary = JSON.parse_string(JSON.stringify(j.to_dict()))
	await _fechar()
	await _abrir({"salvo": d})
	igual(j.mundo.habito, "estalar", "depois de abrir de novo")
	igual((j.conquistas[FEIRA] as Conquista).quarteiroes[0][0].espalha, Vector2(0.8, 1.5), "quem mora em Pedralva sabe")
	await _fechar()


func teste_quem_conhece_o_estouro_cerca_mais_longe_e_espalhado() -> void:
	var medidas: Array = []
	for sabe: bool in [false, true]:
		await _abrir()
		for id: String in j.conquistas:
			for b: Bando in (j.conquistas[id] as Conquista).todos():
				b.dar_por_vencido()
		j.frade.vida_maxima = 99999
		j.frade.vida = 99999
		j.frade.max_atacantes = 0
		var gente: Array[Campones] = []
		for i in 6:
			var c := Campones.novo(j, "ajudante", j.frade.position + Vector3(4.0, 0, 0.5 * i - 1.5))
			if sabe:
				c.espalhar(0.8, 1.5)
			j.receber_campones(c)
			c.lutar()
			gente.append(c)
		var perto := 0.0
		var longe := 0.0
		for i in 60 * 6:
			await get_tree().physics_frame
			for c in gente:
				c._pausa = 9.0  # só cercam
		for c in gente:
			longe += c.distancia(j.frade) / 6.0
			var vizinho := INF
			for o in gente:
				if o != c:
					vizinho = minf(vizinho, o.distancia(c))
			perto += vizinho / 6.0
		medidas.append([perto, longe])
		await _fechar()
	confere(medidas[1][0] > 1.4 and medidas[1][0] > medidas[0][0] + 0.4, "entre vizinhos: %.2f sem saber, %.2f sabendo" % [medidas[0][0], medidas[1][0]])
	confere(medidas[1][1] > medidas[0][1] + 0.4, "do frade: %.2f sem saber, %.2f sabendo" % [medidas[0][1], medidas[1][1]])


func teste_interruptores_do_habito() -> void:
	var h: Dictionary = Dados.tabela("defesas")["habito"]
	h["ligada"] = false
	igual(Habito.de({"golpe": 100}), "", "tudo desligado")
	h["ligada"] = true
	h["golpe"]["ligada"] = false
	igual(Habito.de({"golpe": 54, "lacaios": 46}), "lacaios", "sem o golpe, vale o seguinte")
	h["golpe"]["ligada"] = true
