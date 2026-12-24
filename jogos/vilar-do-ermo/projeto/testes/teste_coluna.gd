extends CasoDeTeste
## A coluna na estrada (defesas.md, seção 4) e cada borda dela. Sem desenhar cenário.

const CASAL := "casal_do_souto"
const VILAR := "vilar_do_ermo"
const FEIRA := "pedralva"

static var _regiao: Regiao
var j: Jornada
var _saidas: Array = []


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
	_saidas.clear()
	if not Eventos.coluna_saiu.is_connected(_anotar):
		Eventos.coluna_saiu.connect(_anotar)
	await _passos(2)


func _anotar(de: String, para: String, n: int) -> void:
	_saidas.append([de, para, n])


func _fechar() -> void:
	Eventos.coluna_saiu.disconnect(_anotar)
	j.queue_free()
	await _passos(2)
	await get_tree().process_frame


func _passos(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func _ate(condicao: Callable, limite := 6.0) -> bool:
	for i in roundi(limite * 60.0):
		if condicao.call():
			return true
		await get_tree().physics_frame
	return condicao.call()


func _conquista(id: String) -> Conquista:
	return j.conquistas[id]


func _tomar(id: String, arrancar := false) -> void:
	var c := _conquista(id)
	c.etapa = Conquista.Etapa.TOMADA
	c.dobre_completo.emit(c)
	j.despojos.pendente.erase("itens")
	j.decidir(arrancar)


func _imortal() -> void:
	j.frade.vida_maxima = 99999
	j.frade.vida = 99999


## Casal e Vilar são dele e a coluna acabou de sair de Pedralva.
func _em_marcha() -> Coluna:
	_tomar(VILAR)
	_tomar(CASAL)
	j.coluna.espera = 60.0
	await _passos(2)
	return j.coluna


## Ele no caminho dela, a `m` metros, e todos em cena.
func _diante(m := 15.0) -> void:
	var c := j.coluna
	c.andou = maxf(c.andou, 30.0)
	await _passos(1)
	j.levar_para(c.ponto(c.andou + m))
	await _ate(func() -> bool: return not c.bando.vivos.is_empty(), 4.0)


func _gente(id: String) -> int:
	return _conquista(id).contar()["total"]


# --- quando sai ---

func teste_sai_logo_depois_da_segunda_conquista_uma_vez_so() -> void:
	await _abrir()
	_tomar(CASAL)
	await _passos(roundi(20.0 * 60.0))
	igual(j.coluna.espera, 0.0, "espera com uma conquista")
	_tomar(VILAR)
	await _passos(roundi(4.0 * 60.0))
	igual(_saidas.size(), 0, "colunas em cima da conquista")
	confere(await _ate(func() -> bool: return _saidas.size() == 1, 3.0), "a coluna não saiu")
	igual(_saidas, [[FEIRA, VILAR, 8]], "de onde, para a última que ele tomou, e quantos")
	igual(j.coluna.bando.forca, j.mundo.forca(FEIRA) - 1, "força da coluna")
	igual(j.coluna.bando.membros.filter(func(m: Dictionary) -> bool: return m["tipo"] == "capataz").size(), 1, "capatazes")
	j.coluna.andou = j.coluna.total
	confere(await _ate(func() -> bool: return j.coluna.fase == Coluna.Fase.CHEGOU, 2.0), "não chegou")
	j.coluna.debandar(1.0)
	await _passos(roundi(70.0 * 60.0))
	igual(_saidas.size(), 1, "colunas no vale")
	await _fechar()


func teste_espera_a_luta_o_dobre_o_chefe_e_a_escolha() -> void:
	await _abrir()
	_tomar(CASAL)
	_tomar(VILAR)
	j.coluna.espera = 99.0
	j.despojos.pendente = {"lugar": VILAR}
	await _passos(10)
	igual(j.coluna.fase, Coluna.Fase.ESPERA, "com a escolha por fazer")
	j.despojos.pendente = {}
	var c := _conquista(FEIRA)
	c.etapa = Conquista.Etapa.DOBRANDO
	for i in 10:
		c.dobre = 0.2
		c._ondas_dadas = 9
		j.frade.position = c.praca()
		await _passos(1)
	igual(j.coluna.fase, Coluna.Fase.ESPERA, "durante o dobre")
	c.etapa = Conquista.Etapa.QUARTEIROES
	j.levar_para(Regiao.em3(j.regiao.inicio))
	j.sem_luta = 0.0
	await _passos(10)
	igual(j.coluna.fase, Coluna.Fase.ESPERA, "logo depois de uma luta")
	j.sem_luta = 99.0
	await _passos(3)
	igual(j.coluna.fase, Coluna.Fase.MARCHA, "com tudo calmo")
	await _fechar()


func teste_sai_com_ou_sem_tributo_mas_nao_num_vale_vencido() -> void:
	await _abrir()
	_tomar(CASAL, true)
	_tomar(VILAR, true)
	j.coluna.espera = 99.0
	await _passos(30)
	igual([j.coluna.fase, j.coluna.destino], [Coluna.Fase.MARCHA, VILAR], "todos os nomes arrancados")
	j.coluna.andou = j.coluna.total
	await _passos(3)
	igual([j.coluna.fase, j.mundo.conquistas()], [Coluna.Fase.CHEGOU, 2], "chegaram onde não há tributo")
	await _fechar()
	await _abrir()
	for id: String in [CASAL, VILAR, FEIRA]:
		_tomar(id)
	j.coluna.espera = 99.0
	await _passos(30)
	confere(not j.coluna.ativa() and _saidas.is_empty(), "coluna num vale vencido")
	await _fechar()


func teste_desligada_nao_sai() -> void:
	Dados.tabela("defesas")["coluna"]["ligada"] = false
	await _abrir()
	_tomar(CASAL)
	_tomar(VILAR)
	j.coluna.espera = 99.0
	await _passos(30)
	igual(j.coluna.fase, Coluna.Fase.ESPERA, "com o interruptor desligado")
	Dados.tabela("defesas")["coluna"]["ligada"] = true
	await _fechar()


# --- a estrada ---

func teste_as_tres_rotas_vao_pela_estrada_e_dao_para_andar() -> void:
	await _abrir()
	var t := j.terreno as TerrenoMundo
	for par: Array in [[FEIRA, CASAL], [VILAR, FEIRA], [CASAL, VILAR]]:
		j.coluna.origem = par[0]
		j.coluna.destino = par[1]
		j.coluna._formar(["cepo"], 0)
		var r := j.coluna.rota
		confere(r.size() > 10, "%s: sem caminho" % [par])
		var fora := 0
		var na_estrada := 0
		for p in r:
			var c := Vector2(p.x, p.z)
			if not j.regiao.lugar(par[1]).retangulo().grow(8.0).has_point(c):
				fora += 1
				na_estrada += int(j.regiao.uso_em(c) in [Regiao.Uso.ESTRADA, Regiao.Uso.RIO, Regiao.Uso.LOCAL, Regiao.Uso.LUGAR])
		confere(na_estrada > fora * 0.9, "%s: %d de %d pontos na estrada" % [par, na_estrada, fora])
		confere(j.regiao.lugar_em(Vector2(r[-1].x, r[-1].z)).id == par[1], "%s: não acaba na cidade" % [par])
		confere(j.coluna.total / j.coluna.passada() >= 89.0, "%s: chega em %.0f s" % [par, j.coluna.total / j.coluna.passada()])
		# de ponta a ponta, andando como quem anda
		var q := r[0]
		var i := 0
		for passo in 60 * 60 * 4:
			if i >= r.size():
				break
			if q.distance_to(r[i]) < 1.0:
				i += 1
				continue
			q = t.limitar(q, q + (t.rumo(q, r[i]) - q).normalized() * 0.05, 0.35)
		igual(i, r.size(), "%s: pontos alcançados a pé" % [par])
	await _fechar()


func teste_longe_ela_anda_no_mapa_e_perto_vira_gente() -> void:
	await _abrir()
	var c: Coluna = await _em_marcha()
	var antes := c.onde()
	await _passos(300)
	igual(j.camponeses.size(), 0, "gente longe dele")
	confere(c.onde().distance_to(antes) > 3.0, "o ponto não andou")
	await _diante()
	igual(c.bando.vivos.size(), 8, "em cena")
	confere(c.bando.fase == Bando.Fase.DORMINDO, "já nasceu lutando")
	var de := c.bando.vivos[0].position
	var ia := c.andou
	await _passos(90)
	var andou := c.bando.vivos[0].position.distance_to(de)
	confere(c.bando.fase == Bando.Fase.ACORDADO or absf(andou - (c.andou - ia)) < 0.6, "em cena andaram %.1f m, na conta %.1f" % [andou, c.andou - ia])
	for q in c.bando.vivos:
		confere(q.position.distance_to(c.onde()) < 8.0, "alguém ficou para trás")
	_imortal()
	confere(await _ate(func() -> bool: return c.bando.fase == Bando.Fase.ACORDADO, 12.0), "não perceberam o frade no caminho")
	await _fechar()


func teste_o_destino_marcado_leva_ao_encontro_dela() -> void:
	await _abrir()
	var c: Coluna = await _em_marcha()
	j.levar_para(j.lugar_do_marco("vilar_do_ermo/0"))
	igual(j.proximo_destino(), j.onde_fica(Coluna.ID), "a seta sem destino marcado")
	j.destino = FEIRA
	igual(j.proximo_destino() == j.onde_fica(Coluna.ID), false, "destino marcado por ele manda na seta")
	j.destino = Coluna.ID
	var p := j.proximo_destino()
	confere(p != Vector3.INF and p.distance_to(c.onde()) > 5.0, "a seta aponta onde ela está, não onde estará")
	c.debandar(1.0)
	igual(j.destino, "", "destino depois que ela acaba")
	confere(j.proximo_destino() != Vector3.INF, "a seta sumiu")
	await _fechar()


# --- cortar ---

func teste_quem_cai_na_estrada_falta_em_casa() -> void:
	await _abrir()
	var c: Coluna = await _em_marcha()
	var antes := _gente(FEIRA)
	var por_quarteirao := func() -> Array: return _conquista(FEIRA).quarteiroes.map(func(q: Array) -> int: return q.reduce(func(s: int, b: Bando) -> int: return s + b.restam(), 0))
	var qs: Array = por_quarteirao.call()
	await _diante()
	_imortal()
	c.bando.vivos[0].apanhar(9999, j.frade)
	await _passos(2)
	igual(_gente(FEIRA), antes - 1, "gente em Pedralva depois do primeiro")
	var depois: Array = por_quarteirao.call()
	igual(depois[qs.find(qs.max())], qs.max() - 1, "falta no quarteirão com mais gente")
	for q in c.bando.vivos.duplicate():
		q.apanhar(9999, j.frade)
	await _passos(2)
	igual(_gente(FEIRA), antes - 8, "gente em Pedralva depois dos oito")
	igual(_conquista(FEIRA).na_estrada(), 8, "baixas anotadas")
	for q: Array in _conquista(FEIRA).quarteiroes:
		for b: Bando in q:
			confere(b.restam() >= 1, "um grupo ficou sem ninguém e nunca cairia")
	igual(c.fase, Coluna.Fase.FEITA, "fase")
	# a morte dele não os traz de volta, nem o vale se refazer
	_conquista(FEIRA).repovoar()
	igual(_gente(FEIRA), antes - 8, "depois da morte dele")
	_conquista(FEIRA).refazer()
	igual(_gente(FEIRA), antes - 8, "depois de refazer a cidade")
	var restam := 0
	for q: Array in _conquista(FEIRA).quarteiroes:
		for b: Bando in q:
			restam += b.restam()
	igual(restam, por_quarteirao.call().reduce(func(s: int, n: int) -> int: return s + n, 0), "a conta da tela")
	confere(j.noticias.no_mapa(FEIRA).any(func(t: String) -> bool: return t.contains("8 caíram na estrada")), "o mapa não conta as baixas")
	await _fechar()


func teste_cortar_da_uma_peca_e_experiencia_e_meia() -> void:
	await _abrir()
	var c: Coluna = await _em_marcha()
	await _diante()
	_imortal()
	var q := c.bando.vivos[0]
	var na_estrada := q.xp()
	q.xp_vezes = 1.0
	confere(absf(na_estrada - 1.5 * q.xp()) < 0.01, "experiência na estrada: %.1f, comum %.1f" % [na_estrada, q.xp()])
	Dados.tabela("rpg")["quedas"]["chance_inimigo"] = 0.0
	Dados.tabela("rpg")["quedas"]["chance_elite"] = 0.0
	var pecas := [0]
	var conta := func(_i: Dictionary, _o: Vector3) -> void: pecas[0] += 1
	Eventos.item_caiu.connect(conta)
	for p in c.bando.vivos.duplicate():
		p.apanhar(9999, j.frade)
	await _passos(3)
	igual(pecas[0], 1, "peças por cortar a coluna")
	Eventos.item_caiu.disconnect(conta)
	Dados.tabela("rpg")["quedas"]["chance_inimigo"] = 0.06
	Dados.tabela("rpg")["quedas"]["chance_elite"] = 0.35
	await _fechar()


func teste_sobraram_alguns_seguem_viagem_se_ele_vai_embora() -> void:
	await _abrir()
	var c: Coluna = await _em_marcha()
	await _diante()
	_imortal()
	for i in 3:
		c.bando.vivos[0].apanhar(9999, j.frade)
	await _passos(2)
	var onde := c.andou
	j.levar_para(Regiao.em3(j.regiao.inicio))
	await _passos(120)
	igual(c.restam(), 5, "quantos sobraram")
	confere(c.marcha() and c.andou > onde, "pararam na estrada")
	c.andou = c.total
	await _passos(2)
	igual([c.fase, c.restam()], [Coluna.Fase.CHEGOU, 5], "os que chegam")
	await _fechar()


func teste_morrer_deixa_a_coluna_onde_estava_com_quem_sobrou() -> void:
	await _abrir()
	var c: Coluna = await _em_marcha()
	var antes := _gente(FEIRA)
	await _diante()
	for i in 2:
		c.bando.vivos[0].apanhar(9999, j.frade)
	await _passos(2)
	var onde := c.andou
	j.frade.apanhar(99999, c.bando.vivos[0])
	confere(await _ate(func() -> bool: return j.mortes == 1 and not j.acabou(), 4.0), "não voltou da morte")
	igual([c.restam(), c.marcha(), _gente(FEIRA)], [6, true, antes - 2], "quem sobrou, em marcha, e gente em Pedralva")
	confere(absf(c.andou - onde) < 3.0, "a coluna pulou de lugar")
	igual(j.camponeses.size(), 0, "gente em volta dele")
	await _fechar()


# --- se chegam ---

func teste_chegaram_o_tributo_para_e_so_isso() -> void:
	await _abrir()
	var c: Coluna = await _em_marcha()
	j.tributos[CASAL]["lacaios"] = 1
	var contas := j.contas_maximas
	c.andou = c.total
	await _passos(3)
	igual(c.fase, Coluna.Fase.CHEGOU, "fase")
	j._tributar(130.0)
	igual([int(j.tributos[CASAL]["lacaios"]), int(j.tributos[VILAR]["lacaios"])], [1, 1], "guardado no Casal (parado) e em Vilar (anda)")
	igual([j.mundo.tomado(CASAL), j.mundo.conquistas(), j.contas_maximas, _conquista(CASAL).etapa], [true, 2, contas, Conquista.Etapa.TOMADA], "conquista e contas")
	j.nascer_do_marco(j.cortejo.lugar(0))
	j.sem_luta = 99.0
	confere(j.viajar(CASAL), "não deixa viajar para lá")
	confere(await _ate(func() -> bool: return j.conquista_aqui() == _conquista(CASAL), 5.0), "não chegou de viagem")
	igual(j.lacaios.size() >= 1, true, "exército depois da viagem")
	igual(j.marco_perto(Regiao.em3(j.regiao.lugar(CASAL).quarteiroes[0]["c"]), 4.0), "casal_do_souto/0", "marco")
	igual(c.bando.fase, Bando.Fase.DORMINDO, "quem está na praça quando ele chega")
	confere(c.bando.vivos.all(func(q: Campones) -> bool: return q.distancia(j.frade) > c.bando.acorda_a), "nasceu no meio deles")
	await _passos(roundi(6.0 * 60.0))
	igual(c.bando.fase, Bando.Fase.DORMINDO, "seis segundos parado no marco")
	# vencê-los devolve o tributo; ali ninguém falta em casa
	_imortal()
	var antes := _gente(FEIRA)
	for q in c.bando.vivos.duplicate():
		igual(q.xp_vezes, 1.0, "experiência na praça")
		q.apanhar(9999, j.frade)
	await _passos(3)
	igual([c.fase, _gente(FEIRA)], [Coluna.Fase.FEITA, antes], "fase e gente em Pedralva")
	j._tributar(130.0)
	igual(int(j.tributos[CASAL]["lacaios"]) >= 1, true, "o tributo voltou")
	confere(not c.ocupa(CASAL), "a praça continua ocupada")
	await _fechar()


func teste_tomar_a_ultima_cidade_faz_a_coluna_fugir() -> void:
	for chegou: bool in [false, true]:
		await _abrir()
		var c: Coluna = await _em_marcha()
		if chegou:
			c.andou = c.total
			await _passos(3)
		else:
			await _diante()
		_tomar(FEIRA)
		igual([c.fase, c.restam(), c.ocupa(CASAL)], [Coluna.Fase.FEITA, 0, false], "coluna depois da última conquista")
		confere(await _ate(func() -> bool: return j.camponeses.is_empty(), 5.0), "ficou gente dela em cena")
		await _fechar()


# --- limites ---

func teste_com_gente_dormindo_por_perto_ela_entra_inteira_e_nao_passa_de_oito() -> void:
	await _abrir()
	var c: Coluna = await _em_marcha()
	c.andou = 30.0
	await _passos(1)
	var ele := c.ponto(c.andou + 21.0)
	j.levar_para(ele)
	var b := Bando.novo(j, "vizinhos", Vector2(ele.x + 12.0, ele.z), 0)
	for i in 4:
		b.por("vizinha", Vector2(ele.x + 12.0, ele.z + i))
	j.encontros.append({"dados": {}, "tipo": {"bau": false}, "volta": 0.0, "bando": b})
	b.montar()
	var pico := 0
	for i in 60 * 6:
		await get_tree().physics_frame
		pico = maxi(pico, j.camponeses.size())
	igual(c.bando.vivos.size(), 8, "a coluna em cena")
	confere(pico <= 8, "%d em cena" % pico)
	j.encontros.clear()
	await _fechar()


# --- salvar ---

func teste_a_coluna_volta_do_save() -> void:
	await _abrir()
	var c: Coluna = await _em_marcha()
	await _diante()
	for i in 3:
		c.bando.vivos[0].apanhar(9999, j.frade)
	await _passos(2)
	j.destino = Coluna.ID
	var gente := _gente(FEIRA)
	var tipos := c.bando.vivos.map(func(q: Campones) -> String: return q.tipo)
	var d: Dictionary = JSON.parse_string(JSON.stringify(j.to_dict()))
	var andou := c.andou
	await _fechar()
	await _abrir({"salvo": d})
	c = j.coluna
	igual([c.fase, c.origem, c.destino, c.restam()], [Coluna.Fase.MARCHA, FEIRA, CASAL, 5], "coluna")
	igual(c.bando.membros.map(func(m: Dictionary) -> String: return m["tipo"]), tipos, "quem sobrou")
	confere(absf(c.andou - andou) < 1.0, "tempo andado")
	igual([_gente(FEIRA), _conquista(FEIRA).na_estrada(), j.destino], [gente, 3, Coluna.ID], "gente em Pedralva, baixas e destino")
	c.andou = c.total
	await _passos(3)
	d = JSON.parse_string(JSON.stringify(j.to_dict()))
	await _fechar()
	await _abrir({"salvo": d})
	igual([j.coluna.fase, j.coluna.ocupa(CASAL), j.coluna.restam()], [Coluna.Fase.CHEGOU, true, 5], "parada na praça depois de abrir")
	await _fechar()


func teste_vale_vencido_em_versao_antiga_nunca_ve_coluna() -> void:
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://testes/salvo_v2_vale_zerado.json"))
	confere(not d.has("coluna"), "este não é o save antigo")
	await _abrir({"salvo": d})
	await _passos(roundi(70.0 * 60.0))
	confere(not j.coluna.ativa() and _saidas.is_empty(), "nasceu coluna num vale vencido")
	igual(j.coluna.fase, Coluna.Fase.FEITA, "fase")
	igual(j.mundo.habito, "", "hábito num save que não contava golpes")
	# e se o arquivo jurar que há uma
	d["coluna"] = {"fase": Coluna.Fase.MARCHA, "origem": FEIRA, "destino": CASAL, "andou": 20.0, "forca": 3, "gente": ["cepo"], "espera": 60.0}
	await _fechar()
	await _abrir({"salvo": d})
	confere(not j.coluna.ativa(), "coluna saída de cidade tomada")
	await _fechar()


## Quem parou com duas cidades na versão anterior: a espera começa do zero, e a coluna vem.
func teste_save_antigo_com_duas_conquistas_ve_a_coluna() -> void:
	await _abrir()
	_tomar(CASAL)
	_tomar(VILAR)
	var d: Dictionary = JSON.parse_string(JSON.stringify(j.to_dict()))
	d.erase("coluna")
	(d["mundo"] as Dictionary).erase("habito")
	for id: String in d["conquistas"]:
		(d["conquistas"][id] as Dictionary).erase("baixas")
		(d["conquistas"][id] as Dictionary).erase("golpes")
	await _fechar()
	await _abrir({"salvo": d})
	await _passos(roundi(3.0 * 60.0))
	igual(_saidas.size(), 0, "colunas antes da hora")
	confere(await _ate(func() -> bool: return _saidas.size() == 1, 5.0), "a coluna não veio")
	await _fechar()


## Os dois andam um para o outro: quem vai à última cidade pela seta dá com ela, em qualquer ordem.
func teste_quem_vai_a_ultima_cidade_cruza_com_ela() -> void:
	for ordem: Array in [[CASAL, VILAR, FEIRA], [VILAR, CASAL, FEIRA], [FEIRA, CASAL, VILAR], [CASAL, FEIRA, VILAR], [VILAR, FEIRA, CASAL], [FEIRA, VILAR, CASAL]]:
		await _abrir()
		_tomar(ordem[0])
		_tomar(ordem[1])
		j.levar_para(_conquista(ordem[1]).praca())
		j.destino = ordem[2]
		var perto := [0]
		var ouvir := func(_n: int) -> void: perto[0] += 1
		Eventos.coluna_perto.connect(ouvir)
		_imortal()
		var viu := await _ate(func() -> bool:
			var d := (j.terreno as TerrenoMundo).rumo(j.frade.position, j.proximo_destino()) - j.frade.position
			j.frade.direcao = d.normalized() if j.coluna.marcha() else Vector3.ZERO
			return j.coluna.ativa() and j.coluna.bando.vivos.any(func(c: Campones) -> bool: return c.distancia(j.frade) < 13.0), 110.0)
		confere(viu, "%s: chegou lá sem ver ninguém: ele %s, coluna %s, fase %d" % [ordem, j.frade.position, j.coluna.onde(), j.coluna.fase])
		igual(perto[0], 1, "%s: avisos de que estão perto" % [ordem])
		Eventos.coluna_perto.disconnect(ouvir)
		await _fechar()


## O recado grande fica sozinho: o que chega com ele na tela espera, e ele sai da frente se começa uma luta.
func teste_o_recado_da_coluna_nao_disputa_com_outro_texto() -> void:
	await _abrir()
	var hud := Hud.new()
	var falas := Conselhos.new()
	add_child(hud)
	add_child(falas)
	falas.jornada = j
	falas.hud = hud
	hud.faixa.jornada = j
	hud.anunciar("Você tomou")
	await _em_marcha()
	await get_tree().create_timer(0.8).timeout
	confere(hud.faixa.texto().contains("8 armados vêm atrás de você") and hud.faixa.texto().contains("São de Pedralva"), "na tela: '%s'" % hud.faixa.texto())
	Eventos.aviso.emit("conselho qualquer", 4.0)
	hud.anunciar("lugar qualquer")
	await get_tree().create_timer(0.5).timeout
	igual([hud._conselho.modulate.a, hud._anuncio.modulate.a], [0.0, 0.0], "outro texto por cima dele")
	hud.faixa._resta = 6.0
	j.em_paz = true
	for i in 90:
		j.sem_luta = 0.0
		await get_tree().process_frame
	confere(not hud.faixa.na_tela() and hud.faixa.ocupada(), "ficou na frente da luta")
	confere(hud._conselho.modulate.a > 0.5, "o conselho que esperava não veio")
	j.sem_luta = 5.0
	await get_tree().create_timer(0.6).timeout
	confere(hud.faixa.na_tela(), "não voltou depois da luta")
	falas.queue_free()
	hud.queue_free()
	await _fechar()


# --- a ponta na tela e o piloto ---

## Defeito achado aqui: atrás da câmera a projeção sai ao contrário, e a ponta mandava para o lado errado.
func teste_a_ponta_acerta_o_lado_de_quem_esta_atras_da_camera() -> void:
	var camera := Camera3D.new()
	var frade := Node3D.new()
	var ponta := AlvoDeFora.new()
	for no: Node in [camera, frade, ponta]:
		add_child(no)
	camera.position = Vector3(0, 12, 12)
	camera.look_at(Vector3.ZERO)
	camera.make_current()
	ponta.frade = frade
	for caso: Array in [[Vector3(0, 0, 60), Vector2.DOWN], [Vector3(0, 0, -60), Vector2.UP], [Vector3(60, 0, 0), Vector2.RIGHT]]:
		igual(ponta._achar(caso[0]), true, "%s fora da vista" % caso[0])
		confere(ponta._aonde.dot(caso[1]) > 0.95, "%s: aponta para %s" % [caso[0], ponta._aonde])
	for no: Node in [camera, frade, ponta]:
		no.queue_free()
	await get_tree().process_frame


func teste_o_piloto_corta_a_coluna_quando_decide() -> void:
	for corta: float in [1.0, 0.0]:
		await _abrir()
		var p: Node = (load("res://testes/piloto_mundo.gd") as GDScript).new()
		p.set("ordem", [FEIRA])
		p.set("corta", corta)
		add_child(p)
		p.call("preparar", j, "misturar", 1)
		for i in 5:
			j.nascer_do_marco(j.cortejo.lugar(i))
		_imortal()
		j.levar_para(Vector3(104, 0, -108))
		var c: Coluna = await _em_marcha()
		var foi := await _ate(func() -> bool: return j.destino == Coluna.ID, 10.0)
		igual(foi, corta > 0.0, "piloto com corta %.0f foi à coluna" % corta)
		if corta > 0.0:
			confere(await _ate(func() -> bool: return c.bando.fase == Bando.Fase.ACORDADO, 45.0), "não a alcançou")
		p.queue_free()
		await _fechar()
