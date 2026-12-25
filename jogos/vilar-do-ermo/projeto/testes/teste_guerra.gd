extends CasoDeJornada
## A guerra viva (resistencia.md, 1 a 3.6 e 15; eventos.md, 3 e 8): guarda, trama, queda, reconquista, última reunião e trégua.

const CASAL := "casal_do_souto"
const VILAR := "vilar_do_ermo"
const FEIRA := "pedralva"

static var _regiao: Regiao
var g: Guerra
var _fatos: Array = []
var _r: Dictionary = Dados.tabela("resistencia")


func _vale(com := {}) -> void:
	if _regiao == null:
		_regiao = Regiao.criar()
	await _abrir({"regiao": _regiao}.merged(com))
	if j._primeiro:
		j._primeiro.dormir_de_novo()
		j._primeiro = null
	j.comecou = true
	j.encontros.clear()
	g = j.guerra
	_fatos.clear()
	if not Eventos.trama_acabou.is_connected(_acabou):
		Eventos.trama_acabou.connect(_acabou)
		Eventos.trama_comecou.connect(_comecou)
	await _passos(1)


func _sair() -> void:
	Eventos.trama_acabou.disconnect(_acabou)
	Eventos.trama_comecou.disconnect(_comecou)
	await _fechar()


func _acabou(como: String, cidade: String) -> void:
	_fatos.append([como, cidade])


func _comecou(cidade: String, n: int) -> void:
	_fatos.append(["comecou", cidade, n])


## Tempo de guerra sem esperar por ele: `s` segundos, com o Venâncio parado no mosteiro.
func _correr(s: float, preso := false) -> void:
	for i in roundi(s * 10.0):
		g.passo(0.1, 99.0, preso)


func _correr_ate(condicao: Callable, limite := 900.0) -> bool:
	for i in roundi(limite * 10.0):
		if condicao.call():
			return true
		g.passo(0.1, 99.0, false)
	return condicao.call()


func _na(fase: Guerra.Fase, limite := 900.0) -> bool:
	return _correr_ate(func() -> bool: return g.fase == fase, limite)


func _soma() -> int:
	return int(g.conta["estrada"]) + int(g.conta["fogo"]) + int(g.conta["praca"]) + int(g.conta["casa"]) + g.gente


func _derrubar_o_fogo() -> void:
	_forte()
	j.levar_para(j.terreno.limitar(g.fogo.centro, g.fogo.centro + Vector3(0, 0, 8.0), 0.4))
	for i in 1200:
		if g.fogo.restam() == 0:
			break
		if g.fogo.bando.fase in [Bando.Fase.LONGE, Bando.Fase.DORMINDO]:
			g.fogo.bando.despertar()
		for c in g.fogo.bando.vivos.duplicate():
			c.apanhar(99999, j.frade)
		await _passos(1)


func _forte() -> void:
	j.frade.vida_maxima = 99999
	j.frade.vida = 99999


# --- (a) e (b): a guarda que fica ---

func teste_o_tributo_junta_ate_tres_lacaios_e_eles_ficam() -> void:
	await _vale()
	_tomar(CASAL)
	var q := g.guarda(CASAL)
	_correr(59.0, true)
	igual(q.lacaios, 0, "antes de um minuto")
	_correr(200.0, true)
	igual([q.lacaios, q.raiz], [3, 1], "guarda e raiz depois de 4 min")
	igual([q.segura(), q.aguenta_ate()], [7, 9], "2 por lacaio mais a raiz; aguenta mais 2")
	_correr(400.0, true)
	igual([q.lacaios, q.raiz], [3, 2], "tetos do tributo e da raiz")
	_tomar(VILAR, true)
	igual(g.guarda(VILAR), null, "cidade sem nomes não tem guarda")
	await _sair()


func teste_no_santuario_leva_e_deixa_lacaio_da_guarda() -> void:
	await _vale()
	_tomar(CASAL)
	_sem_gente()
	j.definir_contas(4)
	g.guarda(CASAL).lacaios = 2
	j.nascer_do_marco(j.frade.position, false, true)
	j.nascer_do_marco(j.frade.position, false, false)
	j.levar_para(Regiao.em3(j.regiao.lugar(CASAL).quarteiroes[0]["c"]) + Vector3(0.8, 0, 1.6))
	await _passos(100)
	confere(await _ate(func() -> bool: return j._quem_fica() != null and j.no_santuario().size() == 2, 6.0), "nem levar nem deixar")
	igual(j.no_santuario(), ["levar", "deixar"] as Array[String], "o que se faz aqui")
	igual(j.uso_aqui(), "Santuário", "duas coisas: o botão abre as opções")
	var pediu := [[]]
	var ouvir := func(o: Array[String]) -> void: pediu[0] = o
	Eventos.santuario_abriu.connect(ouvir)
	confere(j.usar_aqui() and pediu[0].size() == 2, "não abriu as opções")
	Eventos.santuario_abriu.disconnect(ouvir)
	var antes := g.guarda(CASAL).lacaios
	confere(j.fazer_no_santuario("levar"), "não levou")
	igual(g.guarda(CASAL).lacaios, antes - 1, "um a menos na guarda")
	confere(await _ate(func() -> bool: return j.lacaios.any(func(l: Lacaio) -> bool: return l.pronto and not l.emprestado), 6.0), "o que veio não se levantou")
	for i in 3:  # cheio de emprestados: o próximo entra no lugar de um deles
		if j.contas() < j.contas_maximas:
			j.nascer_do_marco(j.frade.position, false, true)
	await _passos(200)
	igual(j.contas(), 4, "contas cheias")
	confere(j.fazer_no_santuario("levar"), "com emprestados, não trocou")
	igual([j.contas(), g.guarda(CASAL).lacaios], [4, antes - 2], "entra um da guarda, sai um emprestado")
	await _passos(200)
	# deixar: só quem é dele
	var dele := j.lacaios.filter(func(l: Lacaio) -> bool: return not l.emprestado).size()
	confere(j.fazer_no_santuario("deixar"), "deixar não fez nada")
	igual(j.lacaios.filter(func(l: Lacaio) -> bool: return not l.emprestado).size(), dele - 1, "ficou um dos dele")
	igual(g.guarda(CASAL).lacaios, antes - 1, "guarda depois de deixar")
	for l in j.lacaios.duplicate():
		if not (l as Lacaio).emprestado:
			j.perder_lacaio(l)
			l.queue_free()
	confere(not j.fazer_no_santuario("deixar"), "deixou um emprestado de guarda")
	g.guarda(CASAL).lacaios = 5
	igual(g.guarda(CASAL).cabe_mais(), false, "o máximo é 5")
	await _sair()


# --- (c): a trama e o recado ---

## Quem já tomou a segunda cidade antes dela: iam 10 a Vilar, acabada de tomar, e a primeira lição era perdê-la.
func teste_a_primeira_trama_e_pequena_mesmo_com_duas_cidades() -> void:
	await _vale()
	_tomar(CASAL)
	g.guarda(CASAL).lacaios = 3
	_tomar(VILAR)
	confere(_na(Guerra.Fase.JUNTAM), "não começou")
	igual([_fatos[0], g.vai_cair()], [["comecou", CASAL, 6], false], "a primeira")
	await _sair()


func teste_a_primeira_trama_vem_com_aviso_quatro_fases_e_seis_pessoas() -> void:
	await _vale()
	_correr(300.0)
	igual(g.fase, Guerra.Fase.QUIETA, "antes da primeira conquista não há guerra")
	_tomar(CASAL)
	igual([g.gente, roundi(g.falta)], [6, 240], "gente no mato e espera da primeira")
	_correr(235.0)
	igual(g.fase, Guerra.Fase.QUIETA, "antes dos 240 s")
	confere(_na(Guerra.Fase.JUNTAM, 10.0), "não começou")
	igual(_fatos, [["comecou", CASAL, 6]], "o recado")
	igual([roundi(g.falta), g.fogo.restam(), g.revelado], [90, 6, false], "juntam-se 90 s")
	confere(g.fogo.bando.membros.all(func(m: Dictionary) -> bool: return m["tipo"] in ["ajudante", "vizinha"]), "já têm ferro")
	confere(g.fogo.centro.distance_to(j.frade.position) >= 60.0, "em cima dele")
	confere(g.circulo().distance_to(g.fogo.centro) <= 40.0, "o fogo está fora do círculo do mapa")
	confere(_na(Guerra.Fase.ARMAM, 95.0), "não se armaram")
	igual(roundi(g.falta), 60, "armam-se 60 s")
	_correr(1.0)
	igual(g.fogo.bando.membros[0]["tipo"], "capataz", "quem vai à frente")
	confere(_na(Guerra.Fase.MARCHAM, 65.0), "não marcharam")
	igual([g.coluna.restam(), g.coluna.destino], [6, CASAL], "coluna")
	confere(g.coluna.falta_s() >= 25.0 and g.coluna.falta_s() <= 195.0, "marcha de %.0f s" % g.coluna.falta_s())
	confere(_na(Guerra.Fase.TOMAM, 200.0), "não chegaram")
	igual(roundi(g.falta), 60, "têm 60 s para a tomar")
	await _sair()


## Critério 1: nenhuma trama começa com chefe, dobre, atividade ou escolha por fazer; e, chegando, espera à porta.
func teste_nao_comeca_nem_cai_com_ele_preso_a_outra_luta() -> void:
	await _vale()
	_tomar(VILAR)
	_tomar(CASAL)
	_correr(400.0, true)
	igual(g.fase, Guerra.Fase.QUIETA, "começou com chefe de pé")
	g.guarda(CASAL).lacaios = 0
	g.guarda(VILAR).lacaios = 0
	confere(_na(Guerra.Fase.TOMAM), "não chegaram")
	var cidade := g.alvo
	_correr(100.0, true)
	igual([g.fase, j.mundo.tomado(cidade)], [Guerra.Fase.TOMAM, true], "caiu com chefe de pé")
	_correr(1.0)
	igual(j.mundo.tomado(cidade), false, "não caiu depois")
	await _sair()


func teste_vai_a_cidade_em_que_mais_sobra_gente_e_nao_repete() -> void:
	await _vale()
	for id in LUGARES:
		_tomar(id)
	g.guarda(CASAL).lacaios = 0
	g.guarda(VILAR).lacaios = 3
	g.guarda(FEIRA).lacaios = 5
	igual(g._escolher_alvo(), CASAL, "8 contra 0, 10 contra 6, 14 contra 10")
	g.guarda(FEIRA).lacaios = 2
	igual(g._escolher_alvo(), FEIRA, "14 contra 4")
	g.alvo_anterior = FEIRA
	igual(g._escolher_alvo(), CASAL, "a mesma duas vezes seguidas")
	_tomar_de(CASAL)
	_tomar_de(VILAR)
	igual(g._escolher_alvo(), FEIRA, "se só há essa, é essa")
	await _sair()


## A cidade cai já, pelo caminho das regras.
func _tomar_de(id: String) -> void:
	g.fogo.desfazer()
	g.alvo = id
	g.quantos = 6
	g.feitio = "lenhadores"
	g.gente = maxi(g.gente, 6)
	g.fase = Guerra.Fase.TOMAM
	g.coluna.sair(g.fogo.lugar_de("lameiro"), id, g._armada(6), 1)
	g.coluna.andou = g.coluna.total
	g.guarda(id).lacaios = 0
	g.guarda(id).raiz = 0
	g.falta = 0.0
	_correr(0.3)


func teste_sem_gente_no_mato_ela_sai_da_cidade_livre_mais_perto() -> void:
	await _vale()
	_tomar(VILAR)
	g.tramas = 1
	g.gente = 4
	var antes: Dictionary = {}
	for id: String in [CASAL, FEIRA]:
		antes[id] = (j.conquistas[id] as Conquista).contar()["total"]
	g._comecar(false)
	igual([g.quantos, g.gente], [10, 10], "vão dez")
	var faltam := 0
	for id: String in [CASAL, FEIRA]:
		var c: Conquista = j.conquistas[id]
		faltam += int(antes[id]) - int(c.contar()["total"])
		for q: Array in c.quarteiroes:
			for b: Bando in q:
				confere(b.restam() >= 1, "um grupo ficou sem ninguém e nunca cairia")
	igual(faltam, 6, "os que saíram faltam lá")
	await _sair()


## Critério 9: pausa, mapa, bolsa e jogo fechado param a guerra; ao reabrir há sempre um minuto.
func teste_o_tempo_deles_para_com_o_jogo_e_reabrir_da_um_minuto() -> void:
	await _vale()
	_tomar(CASAL)
	g.falta = 1.0
	get_tree().paused = true
	j.process_mode = Node.PROCESS_MODE_PAUSABLE
	for i in 90:
		await get_tree().process_frame
	get_tree().paused = false
	confere(g.falta > 0.9, "andou com o jogo parado: %.2f" % g.falta)
	g.guarda(CASAL).lacaios = 0
	_na(Guerra.Fase.TOMAM)
	g.falta = 3.0
	var d: Dictionary = JSON.parse_string(JSON.stringify(j.to_dict()))
	var conta := g.conta.duplicate()
	await _sair()
	await _vale({"salvo": d})
	igual([g.fase, g.alvo, g.coluna.restam(), g.conta], [Guerra.Fase.TOMAM, CASAL, 6, conta], "a trama voltou do save")
	confere(g.prazo() >= 59.0, "prazo ao reabrir: %.0f s" % g.prazo())
	_correr(50.0)
	igual(g.fase, Guerra.Fase.TOMAM, "caiu antes do minuto")
	await _sair()


func teste_cada_fase_volta_do_save() -> void:
	for fase: Guerra.Fase in [Guerra.Fase.JUNTAM, Guerra.Fase.ARMAM, Guerra.Fase.MARCHAM]:
		await _vale()
		_tomar(VILAR)
		_tomar(CASAL)
		confere(_na(fase), "não chegou à fase %d" % fase)
		_correr(2.0)
		var antes := [g.fase, g.alvo, g.vao(), g.fogo.id, g.fogo.bando.de_pe(), g.gente, g.falta > 0.0]
		var d: Dictionary = JSON.parse_string(JSON.stringify(j.to_dict()))
		await _sair()
		await _vale({"salvo": d})
		igual([g.fase, g.alvo, g.vao(), g.fogo.id, g.fogo.bando.de_pe(), g.gente, g.falta > 0.0], antes, "fase %d" % fase)
		await _sair()


func teste_desligada_nao_ha_trama() -> void:
	_r["ligada"] = false
	await _vale()
	_tomar(CASAL)
	_correr(600.0)
	igual([g.fase, g.tramas], [Guerra.Fase.QUIETA, 0], "com o interruptor desligado")
	_r["ligada"] = true
	await _sair()


# --- (d): a cidade cai, e o que o mapa diz é o que acontece ---

## Critério 2: a conta do mapa é a que decide, com a guarda que for e a raiz que for.
func teste_o_que_o_mapa_diz_e_o_que_acontece() -> void:
	for caso: Array in [[0, 0], [1, 1], [2, 0], [3, 0], [2, 2]]:
		await _vale()
		_tomar(VILAR)
		_tomar(CASAL)
		_na(Guerra.Fase.JUNTAM)
		var cidade := g.alvo
		g.guarda(cidade).lacaios = caso[0]
		g.guarda(cidade).raiz = caso[1]
		var disse := g.vai_cair()
		igual(TextosDaGuerra.conta(g).contains(": cai"), disse, "o texto do mapa")
		var frase := TextosDaGuerra.conta(g)
		confere(_correr_ate(func() -> bool: return g.fase == Guerra.Fase.QUIETA), "não acabou")
		igual(j.mundo.tomado(cidade), not disse, "guarda %s, disse '%s'" % [caso, frase])
		igual(_soma(), int(g.conta["entraram"]), "a gente não bate certo")
		if not disse:
			igual(g.guarda(cidade).lacaios, floori(caso[0] / 2.0), "metade da guarda ficou")
		await _sair()


func teste_perder_a_cidade_so_tira_a_cidade() -> void:
	await _vale()
	_tomar(VILAR)
	_tomar(CASAL)
	j.tributos[CASAL]["itens"] = 2
	var h := j.heroi
	var antes := [j.contas_maximas, h.pontos, h.vida_fixa, h.nivel, h.bolsa.size(), j.mundo.conquistas()]
	var livre := j.mundo.forca(FEIRA)
	j.ultimo_marco = "casal_do_souto/0"
	j.destino = ""
	_tomar_de(CASAL)
	igual([j.contas_maximas, h.pontos, h.vida_fixa, h.nivel, h.bolsa.size(), j.mundo.conquistas()], antes, "o que ele ganhou fica")
	igual([j.mundo.dono_de(CASAL), j.mundo.destino_de_viagem(CASAL), j.tributos.has(CASAL), g.guarda(CASAL)], ["retomada", Vector3.INF, false, null], "o que a cidade dava acaba")
	igual(int(j.tributos["mosteiro"]["itens"]), 2, "a peça guardada espera no mosteiro")
	confere(j.ultimo_marco != "casal_do_souto/0", "o marco ainda é lá")
	igual(j.mundo.forca(FEIRA), livre, "a cidade livre não muda de força")
	for t in j.regiao.lugar(CASAL).tranqueiras:
		confere((j.terreno as TerrenoMundo).fechadas.has(t["id"]), "a lenha não voltou")
	var c: Conquista = j.conquistas[CASAL]
	igual(c.etapa, Conquista.Etapa.QUARTEIROES, "etapa")
	confere(c.forca > int(j.mundo.ja_tomou[CASAL]), "não espera mais forte")
	# e tudo isto volta do save
	var d: Dictionary = JSON.parse_string(JSON.stringify(j.to_dict()))
	var forca := c.forca
	var quais: Array = c.retomada["quarteiroes"]
	await _sair()
	await _vale({"salvo": d})
	c = j.conquistas[CASAL]
	igual([j.mundo.dono_de(CASAL), c.forca, c.retomada["quarteiroes"], c.etapa, j.contas_maximas], ["retomada", forca, quais, Conquista.Etapa.QUARTEIROES, antes[0]], "depois de abrir")
	await _sair()


## Reconquistar: metade dos quarteirões, cabo no lugar do chefe, dobre curto, uma peça; conta e ponto nunca outra vez.
func teste_reconquistar_nao_paga_conta_ponto_nem_experiencia() -> void:
	await _vale()
	_tomar(CASAL)
	_tomar(VILAR)
	_tomar_de(VILAR)
	var c: Conquista = j.conquistas[VILAR]
	var com: Array = c.retomada["quarteiroes"]
	igual(com.size(), ceili(c.quarteiroes.size() / 2.0), "quarteirões com gente")
	confere(int(c._regra_dobre["ondas"]) == 1 and int(c._regra_dobre["segundos"]) == 10, "dobre curto")
	_exercito(2)
	var vazio := range(c.quarteiroes.size()).filter(func(q: int) -> bool: return q not in com)[0] as int
	var baus := [0]
	var conta_bau := func(_i: Dictionary, _o: Vector3) -> void: baus[0] += 1
	j.levar_para(Regiao.em3(c.planta.quarteiroes[vazio]["c"]))
	Eventos.item_caiu.connect(conta_bau)
	confere(await _ate(func() -> bool: return j.mundo.quarteiroes[VILAR][vazio], 2.0), "entrar no quarteirão vazio não o deu")
	igual(baus[0], 0, "baú num quarteirão vazio")
	var h := j.heroi
	var antes := [j.contas_maximas, h.pontos, h.vida_fixa, h.nivel, h.xp, j.mundo.conquistas()]
	_sem_gente()
	c.etapa = Conquista.Etapa.TOMADA
	c.dobre_completo.emit(c)
	igual(baus[0], 1, "uma peça")
	Eventos.item_caiu.disconnect(conta_bau)
	igual(j.despojos.pendente.get("lugar", ""), VILAR, "outra vez tributo ou nomes")
	j.decidir(true)
	igual([j.contas_maximas, h.pontos, h.vida_fixa, h.nivel, h.xp, j.mundo.conquistas()], antes, "pagou outra vez")
	igual([j.mundo.dono_de(VILAR), g.fora(VILAR), c.retomada.is_empty()], ["dele", true, true], "é dele, e sem nomes")
	await _sair()


func teste_reconquista_do_comeco_ao_fim_lutando() -> void:
	await _vale()
	_tomar(VILAR)
	_tomar(CASAL)
	_tomar_de(CASAL)
	var c: Conquista = j.conquistas[CASAL]
	_exercito(3)
	_forte()
	j.levar_para(c.praca())
	confere(await _ate(func() -> bool:
		_forte()
		for b in c.todos():
			if b.fase in [Bando.Fase.LONGE, Bando.Fase.DORMINDO] and b.restam() > 0:
				b.despertar()
			for q in b.vivos.duplicate():
				q.apanhar(99999, j.frade)
		return c.etapa == Conquista.Etapa.DOBRE, 40.0), "não chegou ao dobre: etapa %d" % c.etapa)
	igual(c.chefes.membros.map(func(m: Dictionary) -> bool: return Campones.ficha_de(m["tipo"]).get("chefe", false)).has(true), false, "o chefe morreu na primeira vez")
	c.comecar_dobre()
	c.dobre = 0.99
	confere(await _ate(func() -> bool:
		_forte()
		for b in c.todos():
			for q in b.vivos.duplicate():
				q.apanhar(99999, j.frade)
		return j.mundo.tomado(CASAL), 30.0), "o dobre curto não acabou")
	await _sair()


# --- (e): o tempo joga por eles ---

func teste_quanto_mais_tempo_deles_mais_forte_a_cidade() -> void:
	await _vale()
	_tomar(CASAL)
	_tomar(FEIRA)
	j.guerra.entradas[FEIRA] = j.regiao.lugar(FEIRA).tranqueiras[0]["id"]
	_tomar_de(FEIRA)
	var c: Conquista = j.conquistas[FEIRA]
	var entrada: String = g.entradas[FEIRA]
	igual(c.retomada["quarteiroes"].size(), 2, "2 de 4 logo depois")
	confere(float(c.tranqueiras[entrada]) >= 120.0, "a entrada usada: %.0f" % c.tranqueiras[entrada])
	var f := c.forca
	var lenha: float = c.tranqueiras[entrada]
	g.falta = 9999.0
	_correr(250.0)
	igual([c.retomada["quarteiroes"].size(), c.forca], [3, f], "depois de 4 min")
	confere(absf(float(c.tranqueiras[entrada]) - lenha * 1.5) < 1.0, "tranqueiras com mais metade")
	for q: int in c.retomada["quarteiroes"]:
		confere((c.quarteiroes[q] as Array).any(func(b: Bando) -> bool: return b.membros.any(func(m: Dictionary) -> bool: return m["tipo"] == "capataz")), "quarteirão %d sem capataz" % q)
	_correr(240.0)
	igual([c.retomada["quarteiroes"].size(), c.forca], [4, f + 1], "depois de 8 min")
	await _sair()


# --- (f): o fogo ---

func teste_apagar_o_fogo_acaba_com_a_trama() -> void:
	await _vale()
	_tomar(CASAL)
	_na(Guerra.Fase.JUNTAM)
	g.ferro = 2
	confere(not g.fogo.pode_apagar(g.fogo.centro), "apagou com gente à volta")
	await _derrubar_o_fogo()
	igual([g.fogo.restam(), g.conta["fogo"], _soma()], [0, 6, int(g.conta["entraram"])], "caíram os seis")
	j.frade.position = g.fogo.centro + Vector3(1.2, 0, 0)
	confere(await _ate(func() -> bool: return j.uso_aqui() == "Apagar", 4.0), "o botão não oferece apagar")
	var pecas := [0]
	var conta := func(_i: Dictionary, _o: Vector3) -> void: pecas[0] += 1
	Eventos.item_caiu.connect(conta)
	confere(j.usar_aqui(), "não apagou")
	confere(await _ate(func() -> bool: return not g.fogo.aceso(), 4.0), "o lume continua")
	Eventos.item_caiu.disconnect(conta)
	igual([pecas[0], g.ferro, g.fase, _fatos[-1]], [3, 1, Guerra.Fase.QUIETA, ["fogo", CASAL]], "peça, ferro e fim da trama")
	confere(g.falta > 290.0, "sossego de %.0f s" % g.falta)
	await _sair()


func teste_cortar_a_marcha_e_defender_a_praca() -> void:
	for onde: String in ["marcha", "defendida"]:
		await _vale()
		var caiu := [0]
		j.guerra.premiou.connect(func(que: String, _o: Vector3) -> void: caiu[0] += int(que == ("marcha" if onde == "marcha" else "praca")))
		_tomar(CASAL)
		_forte()
		confere(_na(Guerra.Fase.MARCHAM if onde == "marcha" else Guerra.Fase.TOMAM), "não chegou à fase")
		if onde == "marcha":
			g.coluna.andou = maxf(g.coluna.andou, 20.0)
		j.levar_para(g.coluna.ponto(g.coluna.andou + 12.0) if onde == "marcha" else j.lugar_do_marco("casal_do_souto/0"))
		confere(await _ate(func() -> bool:
			for b in g.bandos():
				if b.fase == Bando.Fase.DORMINDO and b == g.coluna.bando:
					b.perceber()
				for q in b.vivos.duplicate():
					q.apanhar(99999, j.frade)
			return g.fase == Guerra.Fase.QUIETA, 20.0), "não acabou")
		igual([_fatos[-1], j.mundo.tomado(CASAL)], [[onde, CASAL], true], "como acabou")
		igual(_soma(), int(g.conta["entraram"]), "a conta")
		confere(roundi(g.falta) in [239, 240], "sossego de %.0f s" % g.falta)
		igual(caiu[0] > 0, true, "quem impede ganha ao menos uma peça")
		await _sair()


func teste_na_praca_a_barra_para_e_a_guarda_entra() -> void:
	await _vale()
	_tomar(CASAL)
	_na(Guerra.Fase.TOMAM)
	g.guarda(CASAL).lacaios = 2
	_sem_gente()
	_forte()
	_exercito(2)
	j.levar_para(j.lugar_do_marco("casal_do_souto/0"))
	await _passos(5)
	confere(g.ele_defende(), "não conta como defesa")
	var falta := g.falta
	await _passos(120)
	igual(g.falta, falta, "a barra andou com ele na praça")
	var l: Lacaio = j.lacaios[0]
	await _passos(150)
	l.apanhar(99999, g.coluna.bando.vivos[0] if not g.coluna.bando.vivos.is_empty() else null)
	await _passos(3)
	igual(g.guarda(CASAL).lacaios, 1, "não entrou ninguém da guarda: %s" % [[Guerra.Fase.keys()[g.fase], g.ele_defende(), j.contas(), j.contas_maximas, is_instance_valid(l) and l.vida]])
	await _sair()


## Quem já caiu duas vezes na cidade não encontra a Padeira nem a Arqueira: no lugar delas vem gente comum, que existe.
func teste_na_folga_o_par_do_cabo_e_gente_comum() -> void:
	for nomes: Array in _r["retomada"]["cabos"]:
		for t: String in nomes:
			confere(Campones.existe(t), "não existe: " + t)
	await _vale()
	_tomar(CASAL)
	_tomar(VILAR)
	_tomar_de(CASAL)
	var c: Conquista = j.conquistas[CASAL]
	c.retomada["cabos"] = _r["retomada"]["cabos"][0]
	c.derrotas_no_chefe = 9
	_sem_gente()
	c._chamar_chefe()
	igual(c.chefes.membros.map(func(m: Dictionary) -> String: return m["tipo"]), ["capataz", "cepo"], "o par do cabo")
	for m in c.chefes.membros:
		confere(Campones.existe(m["tipo"]), "não existe: %s" % m["tipo"])
	await _sair()


## Parado noutra rua, ele segurava a cidade para sempre: a barra parada e eles na praça sem o ver.
func teste_parado_longe_da_praca_eles_vao_ter_com_ele() -> void:
	await _vale()
	_tomar(CASAL)
	_tomar(FEIRA)
	g.alvo = FEIRA
	g.feitio = "lenhadores"
	g.quantos = 6
	g.fase = Guerra.Fase.TOMAM
	g.falta = 60.0
	g.coluna.sair(g.fogo.lugar_de("lameiro"), FEIRA, g._armada(6), 1)
	g.coluna.andou = g.coluna.total
	g.coluna.passo(0.1, 99.0)
	_sem_gente()
	_forte()
	var cidade := g.alvo
	var praca := g.coluna.onde()
	var longe := Vector3.ZERO
	for i in j.regiao.lugar(cidade).quarteiroes.size():
		var m := j.lugar_do_marco("%s/%d" % [cidade, i])
		if m.distance_to(praca) > longe.distance_to(praca) or longe == Vector3.ZERO:
			longe = m
	j.levar_para(longe)
	await _passos(5)
	confere(g.ele_defende() and longe.distance_to(praca) > 9.0, "o posto não serve: %s" % longe.distance_to(praca))
	for i in 90:
		if g.coluna.bando.fase == Bando.Fase.ACORDADO:
			break
		await _passos(60)
	igual(g.coluna.bando.fase, Bando.Fase.ACORDADO, "ninguém o procurou")
	await _sair()


# --- travas ---

## Critério 7: até ter o vale, nunca duas perdidas; e a última dele nunca cai.
func teste_ignorar_tudo_nunca_perde_mais_do_que_uma_nem_a_ultima() -> void:
	await _vale()
	_tomar(CASAL)
	g.guarda(CASAL).lacaios = 0
	for i in 60:
		_correr(30.0)
		confere(j.mundo.tomado(CASAL), "a única cidade dele caiu")
	_tomar(VILAR)
	var tramas := 0
	for i in 80:
		_correr(30.0)
		for q: Guarnicao in g.guardas.values():
			q.lacaios = 0
			q.raiz = 0
		confere(g.retomadas.size() <= 1 and j.mundo.quantos_dele() >= 1, "perdidas: %d" % g.retomadas.size())
		if g.retomadas.size() == 1:
			tramas += int(g.tramando())
	igual([g.retomadas.size(), tramas], [1, 0], "uma perdida e nenhuma trama nova com ela perdida")
	igual(_soma(), int(g.conta["entraram"]), "a conta da gente")
	await _sair()


func teste_depois_de_ter_as_tres_a_ultima_nunca_e_atacada() -> void:
	await _vale()
	for id in LUGARES:
		_tomar(id)
	_tomar_de(CASAL)
	_tomar_de(VILAR)
	igual(j.mundo.quantos_dele(), 1, "ficou com uma")
	_correr(1800.0)
	igual([j.mundo.quantos_dele(), g.tramando()], [1, false], "atacaram a última")
	await _sair()


func teste_duas_mortes_em_dez_minutos_aliviam() -> void:
	await _vale()
	_tomar(CASAL)
	_tomar(VILAR)
	_na(Guerra.Fase.JUNTAM)
	var antes := g.vao()
	g.ele_morreu(100.0)
	igual([g.vao(), g.segura], [antes, 0.0], "uma morte só")
	g.ele_morreu(500.0)
	igual([g.vao(), g.segura], [antes - 2, 180.0], "duas em dez minutos")
	await _sair()


# --- (g): a última reunião, o cartão e a trégua ---

func teste_a_ultima_reuniao_cala_o_vale_e_o_cartao_soma_certo() -> void:
	await _vale()
	for id in LUGARES:
		_tomar(id)
	igual([g.gente, roundi(g.falta), g.e_a_ultima_reuniao()], [36, 150, true], "36 no mato, a última em 150 s")
	for q: Guarnicao in g.guardas.values():
		q.encher()
	confere(_na(Guerra.Fase.MARCHAM, 400.0), "não marcharam")
	igual([g.ultima, g.coluna.restam(), g.fogo.restam()], [true, 16, 16], "marcham e ficam")
	var cartao := [""]
	Eventos.vale_calou.connect(func(t: String) -> void: cartao[0] = t, CONNECT_ONE_SHOT)
	_sem_gente()
	await _derrubar_o_fogo()
	var entraram := int(g.conta["entraram"])
	var caidos := int(g.conta["fogo"]) + int(g.conta["estrada"])
	var fora := g.gente
	g.fogo.apagar()
	igual([g.fase, g.gente, g.coluna.ativa(), roundi(g.falta)], [Guerra.Fase.TREGUA, 0, false, 600], "trégua de dez minutos")
	igual(caidos + fora, entraram, "o cartão")
	confere(cartao[0].contains("Eram %d." % entraram) and cartao[0].contains("Dez minutos de silêncio."), cartao[0])
	var numeros := RegEx.create_from_string("\\d+").search_all(cartao[0]).map(func(m: RegExMatch) -> int: return m.get_string().to_int())
	igual(numeros.slice(1).reduce(func(s: int, n: int) -> int: return s + n, 0), numeros[0], "a soma do que está escrito: %s" % cartao[0])
	# a trégua dá tributo em dobro, para os encontros, e acaba numa leva nova
	var q: Guarnicao = g.guarda(CASAL)
	q.lacaios = 0
	q.lacaios_t = 0.0
	_correr(31.0)
	igual(q.lacaios, 1, "tributo em dobro")
	_correr(570.0)
	igual([g.leva, g.gente, g.ferro, g.fase], [1, 28, 1, Guerra.Fase.QUIETA], "leva 1")
	confere(_na(Guerra.Fase.JUNTAM, 125.0), "a leva não tramou")
	igual([g.ultima, g.alvo], [false, g.forte], "vão à cidade que querem")
	await _sair()


func teste_duas_tramas_depois_a_leva_junta_se_toda_e_as_levas_seguintes_mudam() -> void:
	await _vale()
	for id in LUGARES:
		_tomar(id)
	g.calar("fogo")
	var fortes: Array = []
	var feitios: Array = []
	for i in 6:
		g.chegar_leva()
		fortes.append(g.forte)
		feitios.append(g.feitio)
		igual(g.gente, mini(24 + 4 * (i + 1), 40), "gente da leva %d" % (i + 1))
	for i in 5:
		confere(fortes[i] != fortes[i + 1], "cidade forte repetida")
		confere(feitios[i] != feitios[i + 1], "feitio repetido")
	confere(g.peso().x > 1.09 and g.peso().x < 1.1, "a sexta leva pesa 1,03 três vezes: %.3f" % g.peso().x)
	g.leva = 3
	igual(g.peso(), Vector2.ONE, "até a terceira, nada")
	g.resolvidas = 0
	for q: Guarnicao in g.guardas.values():
		q.lacaios = 8
		q.raiz = 2
	for i in 2:
		g.ferro = 0
		confere(_na(Guerra.Fase.TOMAM), "trama %d" % i)
		igual(g.ultima, false, "ainda não é a última")
		confere(_correr_ate(func() -> bool: return g.fase == Guerra.Fase.QUIETA), "não acabou")
		for q: Guarnicao in g.guardas.values():
			q.lacaios = 8
	confere(_na(Guerra.Fase.JUNTAM) and g.ultima, "a terceira é a de todos: %s" % [[g.resolvidas, g.gente, g.falta, g.retomadas.keys(), _fatos]])
	await _sair()


func teste_com_as_tres_sem_nomes_o_vale_cala_se_sozinho_por_duas_levas() -> void:
	await _vale()
	for id in LUGARES:
		_tomar(id, true)
	igual([j.mundo.arrancados, g.tramando()], [3, false], "nenhuma cidade em guerra")
	_correr(1.0)
	igual([g.fase, g.leva], [Guerra.Fase.TREGUA, 0], "calou-se sem luta")
	_correr(601.0)
	igual([g.leva, g.fora(CASAL)], [1, true], "primeira leva: ninguém se lembra")
	_correr(125.0)
	confere(g.ultima and g.fogo.aceso() and g.alvo == "", "a última reunião não se acendeu logo")
	_correr(600.0)
	igual(j.mundo.quantos_dele(), 3, "sem nomes, nenhuma cai")
	g.calar("fogo")
	_correr(601.0)
	igual([g.leva, g.fora(CASAL)], [2, true], "segunda leva")
	g.fogo.desfazer()
	g.calar("fogo")
	_correr(601.0)
	igual([g.leva, g.fora(CASAL), j.mundo.arrancados], [3, false, 0], "à terceira entrou gente nova")
	confere(g.guarda(CASAL) != null, "voltou à guerra sem guarda")
	await _sair()


func teste_no_mosteiro_usar_chama_a_leva() -> void:
	await _vale()
	for id in LUGARES:
		_tomar(id)
	_sem_gente()
	g.calar("fogo")
	j.levar_para(Regiao.em3(j.regiao.inicio) + Vector3(3.6, 0, -2.6))
	await _passos(10)
	igual(j.uso_aqui(), "Chamar", "não oferece")
	confere((j.frade as Frade)._tentar("usar"), "não chamou")
	igual([g.leva, g.tregua()], [1, false], "a leva veio já")
	await _sair()


# --- saves de antes ---

func teste_save_zerado_ve_a_guerra_comecar_com_tudo_o_que_tinha() -> void:
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://testes/salvo_v2_vale_zerado.json"))
	await _vale({"salvo": d})
	igual([j.mundo.quantos_dele(), j.mundo.conquistas()], [3, 3], "as três cidades")
	for id in LUGARES:
		if not g.fora(id):
			igual([g.guarda(id).lacaios, g.guarda(id).raiz], [3, 2], "%s: guarda cheia" % id)
	confere(g.vale and g.gente > 0, "sem gente no mato")
	if g.guardas.is_empty():
		confere(true, "")
	else:
		confere(absf(g.falta - 300.0) < 2.0, "a última reunião em %.0f s" % g.falta)
		confere(_na(Guerra.Fase.JUNTAM, 310.0) and g.ultima, "não se juntaram")
	await _sair()


func teste_save_v3_sem_guerra_leva_os_lacaios_do_tributo_para_a_guarda() -> void:
	await _vale()
	_tomar(CASAL)
	_tomar(VILAR, true)
	var d: Dictionary = JSON.parse_string(JSON.stringify(j.to_dict()))
	d.erase("guerra")
	d["tributos"][CASAL]["lacaios"] = 2
	d["coluna"] = {"fase": 1, "origem": FEIRA, "destino": CASAL, "andou": 20.0, "forca": 3, "gente": ["cepo"], "espera": 60.0}
	await _sair()
	await _vale({"salvo": d})
	igual([g.guarda(CASAL).lacaios, g.guarda(VILAR), g.fora(VILAR), g.coluna.ativa()], [2, null, true, false], "guarda, nomes e coluna antiga")
	igual(g.gente, 12, "seis do Casal e metade dos doze de Vilar")
	confere(_na(Guerra.Fase.JUNTAM, 245.0), "a guerra não começou")
	await _sair()


## Tetos: o acampamento e a marcha nunca põem mais de oito em cena.
func teste_nunca_mais_de_oito_em_cena() -> void:
	await _vale()
	for id in LUGARES:
		_tomar(id)
	_na(Guerra.Fase.JUNTAM, 400.0)
	_forte()
	j.levar_para(j.terreno.limitar(g.fogo.centro, g.fogo.centro + Vector3(0, 0, 9.0), 0.4))
	g.fogo.bando.despertar()
	var pico := 0
	for i in 900:
		pico = maxi(pico, j.camponeses.size())
		if i % 40 == 0 and not j.camponeses.is_empty():
			j.camponeses[0].apanhar(99999, j.frade)
		await _passos(1)
	confere(pico <= 8 and pico >= 4, "%d em cena" % pico)
	await _sair()


## Quem só corta a marcha da última reunião tem de ficar a saber que é o fogo que cala o vale.
func teste_cortar_a_ultima_marcha_avisa_que_o_fogo_continua() -> void:
	await _vale()
	for id in LUGARES:
		_tomar(id)
	for q: Guarnicao in g.guardas.values():
		q.encher()
	confere(_na(Guerra.Fase.MARCHAM, 400.0) and g.ultima, "a última não marchou")
	var hud := Hud.new()
	var falas := Conselhos.new()
	add_child(hud)
	add_child(falas)
	falas.jornada = j
	falas.hud = hud
	hud.seguir(j)
	_sem_gente()
	_forte()
	j.levar_para(g.coluna.ponto(g.coluna.andou + 12.0))
	confere(await _ate(func() -> bool:
		for b in g.bandos():
			if b.fase == Bando.Fase.DORMINDO and b == g.coluna.bando:
				b.perceber()
			if b == g.coluna.bando:
				for q in b.vivos.duplicate():
					q.apanhar(99999, j.frade)
		return not g.coluna.ativa(), 20.0), "não acabou")
	igual([_fatos[-1][0], g.fogo.aceso(), g.revelado, g.ultima], ["marcha", true, true, true], "o fogo fica, à vista")
	hud.voz.calar()
	# há menos de 90 s do cartaz da marcha, diz-se numa linha; passados, em cartaz
	igual(g.recado.grande, false, "cartaz logo a seguir a outro")
	g.recado.ha = INF
	g.recado.falou()
	falas._da_guerra("fica_o_fogo", CASAL, 0)
	confere(await _ate(func() -> bool:
		j.sem_luta = 5.0
		return hud.faixa.texto() != "", 6.0), "nenhum recado")
	igual(hud.faixa.texto().contains("o fogo arde") and hud.faixa.texto().contains("Apague-o"), true, "recado: '%s'" % hud.faixa.texto())
	igual([j.o_que_importa(), g.onde_e_o_fogo(j.frade.position)], [FogoDeReuniao.ID, g.fogo.centro], "marcado no lugar certo")
	igual([TextosDaGuerra.linha(g), TextosDaGuerra.no_fogo(g)], ["O fogo deles continua aceso", "16 à espera"], "a linha e o mapa")
	falas.queue_free()
	hud.queue_free()
	await _sair()
