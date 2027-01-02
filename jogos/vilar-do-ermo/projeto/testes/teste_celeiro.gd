extends CasoDeMasmorra
## O Celeiro do Casal (masmorras.md, parte 8): as filas de fardos, o Carro, a Caseira e o baú do encaixe.


func _init() -> void:
	qual = "celeiro"


## Ninguém em cena, e uma vaga por entrar, para a sala não se dar por vencida.
func _ninguem() -> void:
	m.agora.fila = [["feira", 1]]
	for b in m.bandos():
		b.dar_por_vencido()


func _sala_de(id: String) -> int:
	return (m_dados()["salas"] as Array).find_custom(func(s: Dictionary) -> bool: return s["id"] == id)


func m_dados() -> Dictionary:
	return Dados.tabela("masmorras")["celeiro"]


func _candeia(i := 0) -> Vector3:
	var ff := m.agora.fardos
	return ff.candeia_de(ff.filas[i])


## Anda contra a candeia desta fila, vindo do sul, até ela pegar. Devolve quantos segundos levou.
func _acender_a_andar(i := 0, de := Vector3(0, 0, 0.9)) -> float:
	j.frade.position = _candeia(i) + de
	var s := 0.0
	while not m.agora.fardos.filas[i]["acesa"] and s < 2.0:
		j.frade.direcao = -de.normalized()
		await _passos(1)
		s += 1.0 / 60.0
	j.frade.direcao = Vector3.ZERO
	return s


func _conta(como: FardosDaMasmorra.Troco, i := 0) -> int:
	var ff := m.agora.fardos
	return (ff.filas[i]["trocos"] as Array).filter(func(k: int) -> bool: return ff.trocos[k]["como"] == como).size()


func _longe() -> void:
	j.frade.position = m.entra()
	for l: Lacaio in j.lacaios:
		l.position = m.entra()


# --- a entrada ---

func teste_ligada_abre_no_nivel_dez_no_moinho() -> void:
	await _abrir()
	_exercito(1)
	m = j.atividades.masmorra
	m.escolher("celeiro")
	igual(m.qual, "celeiro", "agora escolhe-se")
	j.heroi.nivel = 9
	confere(not m.aberta() and j.sem_masmorra() == "A partir do nível 10.", "no 9 ainda não: %s" % j.sem_masmorra())
	j.heroi.nivel = 10
	confere(j.terreno.livre(m.frente(), 0.35), "diante da boca cabe-se")
	j.levar_para(m.frente())
	await _passos(4)
	confere(m.na_boca() and j.uso_aqui() == "Celeiro", "a boca chama: %s" % j.uso_aqui())
	var moinho := j.atividades.de("moinho_do_passadico")
	moinho.estado = Atividade.Estado.ANDANDO
	confere(not m.na_boca() and j.sem_masmorra() != "", "com o moinho a andar não se entra")
	moinho.estado = Atividade.Estado.LIVRE
	confere(j.jogar_masmorra(), "e entra-se")
	confere(await _ate(func() -> bool: return m.andando(), 4.0) and m.nome_da_sala() == "Eira Fechada", "na Eira")
	await _fechar()


func teste_planta_cabe_e_liga() -> void:
	for ordem in SorteDaMasmorra.ORDENS.size():
		for espelho: bool in [false, true]:
			for listas: int in [0, 31]:
				var g := Galeria.cavar("celeiro", Vector2(380, 240), 7 + ordem, {"ordem": ordem, "espelho": espelho, "listas": listas})
				for s in g.salas:
					var caixa: Rect2 = s["caixa"]
					for f: Dictionary in s["fardos"]:
						for q: Dictionary in f["trocos"]:
							confere(caixa.grow(0.05).has_point((q["c"] as Vector2) + Vector2(1.2, 0)) and caixa.grow(0.05).has_point((q["c"] as Vector2) - Vector2(1.2, 0)), "%s dentro da sala" % q["id"])
							g.terreno.abrir(q["id"])
				_ver_a_planta(g)


# --- o fardo ---

func teste_andar_contra_a_candeia_acende_e_a_fila_arde_no_tempo_certo() -> void:
	await _na_sala(0)
	await _pisar_a_sala()
	_ninguem()
	var ff := m.agora.fardos
	igual([ff.filas.size(), ff.trocos.size()], [3, 12], "uma fila de dez e dois soltos")
	confere(not j.terreno.livre(_candeia(), 0.3), "de pé, fecha o chão")
	var s := await _acender_a_andar()
	confere(s > 0.2 and s < 0.6, "um quarto de segundo a andar contra ela: %.2f" % s)
	igual(_conta(FardosDaMasmorra.Troco.AVISA), 1, "só o da candeia avisa")
	_longe()
	var abriu := 0.0
	var tudo := 0.0
	var t := 0.0
	while tudo == 0.0 and t < 12.0:
		await _passos(1)
		t += 1.0 / 60.0
		if abriu == 0.0 and ff.filas[0]["aberta"]:
			abriu = t
			confere(j.terreno.livre(Regiao.em3(ff.trocos[4]["c"]), 0.3), "cinza é chão livre")
		if _conta(FardosDaMasmorra.Troco.CINZA) == 10:
			tudo = t
	confere(absf(abriu - 5.2) < 0.15, "o primeiro vão aos 5,2 s: %.2f" % abriu)
	confere(absf(tudo - 7.2) < 0.2, "toda em cinza aos 7,2 s: %.2f" % tudo)
	igual(_conta(FardosDaMasmorra.Troco.DE_PE, 1) + _conta(FardosDaMasmorra.Troco.DE_PE, 2), 2, "não salta para os soltos")
	igual(ff.nele, 0, "longe, não leva nada")
	await _fechar()


func teste_so_a_candeia_e_so_ele() -> void:
	await _na_sala(0)
	await _pisar_a_sala()
	_ninguem()
	var ff := m.agora.fardos
	# outro troço da mesma fila
	var outro := Regiao.em3(ff.trocos[1]["c"])
	j.frade.position = outro + Vector3(0, 0, 0.9)
	for i in 60:
		j.frade.direcao = Vector3.FORWARD
		await _passos(1)
	confere(not ff.filas[0]["acesa"], "andar contra um fardo sem candeia não pega")
	# passar rente, e de costas
	j.frade.position = _candeia() + Vector3(0, 0, 0.9)
	for i in 12:
		j.frade.direcao = Vector3.RIGHT
		await _passos(1)
	j.frade.position = _candeia() + Vector3(0, 0, 0.9)
	for i in 6:
		j.frade.direcao = Vector3.BACK
		await _passos(1)
	j.frade.direcao = Vector3.ZERO
	# lacaio em cima dela, e uma habilidade em área
	j.lacaios[0].position = _candeia() + Vector3(0, 0, 0.9)
	for i in 30:
		m.abalar(_candeia(), 6.0, 500)
		await _passos(1)
	confere(not ff.filas[0]["acesa"], "nem rente, nem lacaio, nem habilidade em área")
	igual(m.tranqueira(_candeia(), 5.0), {}, "e os lacaios não a veem como coisa de partir")
	# um golpe no vazio que passa nela
	j.frade.position = _candeia() + Vector3(0, 0, 2.0)
	j.golpe_no_vazio(_candeia() + Vector3(0, 0, 0.7))
	confere(ff.filas[0]["acesa"], "um golpe dele nela acende")
	await _fechar()


func teste_tiro_passa_por_cima_e_acende_a_candeia() -> void:
	await _na_sala(0)
	await _pisar_a_sala()
	_ninguem()
	var ff := m.agora.fardos
	var t := j.terreno
	var de := Regiao.em3(ff.trocos[1]["c"]) + Vector3(0, 0, 0.6)
	confere(t.onde_para_o_tiro(de, de + Vector3(0, 0, -0.4)).distance_to(de + Vector3(0, 0, -0.4)) < 0.01, "o tiro passa por cima")
	confere(t.limitar(de, de + Vector3(0, 0, -0.4), 0.3).z > de.z - 0.35, "e um corpo não")
	j.frade.position = Regiao.em3(ff.trocos[1]["c"]) + Vector3(0, 0, 3)
	j.golpe_no_vazio(Regiao.em3(ff.trocos[1]["c"]) + Vector3(0, 0, -4))
	confere(not ff.filas[0]["acesa"], "longe da candeia não pega")
	j.frade.position = _candeia() + Vector3(0, 0, 4.0)
	j.golpe_no_vazio(_candeia() + Vector3(0, 0, -2.0))
	confere(ff.filas[0]["acesa"] and not ff.filas[1]["acesa"], "um tiro perdido que passa pela candeia acende-a")
	await _fechar()


func teste_quem_anda_ao_ver_o_aviso_nao_leva_nada() -> void:
	await _na_sala(0, {"partida": {"regras": []}})
	await _pisar_a_sala()
	_ninguem()
	(j.frade as Frade).protegido = false
	for vez in 20:
		var ff := m.agora.fardos
		if ff.filas[0]["acesa"]:
			for q in ff.trocos:
				q.merge({"como": FardosDaMasmorra.Troco.DE_PE, "t": 0.0, "vai": -1.0, "encosta": 0.0}, true)
				j.terreno.fechar(q["id"])
			ff.filas[0].merge({"acesa": false, "aberta": false}, true)
		await _acender_a_andar(0, Vector3(0.9 - 0.09 * vez, 0, 0.9))
		for i in 60 * 3:
			j.frade.direcao = Vector3.BACK if i > 15 and j.frade.position.z < _candeia().z + 3.0 else Vector3.ZERO
			await _passos(1)
		igual(ff.nele, 0, "vez %d" % vez)
	await _fechar()


func teste_parado_ao_lado_perde_ate_metade_e_fica_de_pe() -> void:
	await _na_sala(0, {"partida": {"regras": []}})
	await _pisar_a_sala()
	_ninguem()
	var f := j.frade as Frade
	f.protegido = false
	j.heroi.equipado = {"arma": j.heroi.equipado["arma"]}
	j.heroi.mudou.emit()
	f.vida = f.vida_maxima
	await _acender_a_andar()
	for l: Lacaio in j.lacaios:
		l.position = m.entra()
	var onde := f.position
	var maior := 0
	for i in 60 * 9:
		f.position = onde
		var antes := f.vida
		await _passos(1)
		maior = maxi(maior, antes - f.vida)
	var ff := m.agora.fardos
	var perdeu := 1.0 - f.vida / float(f.vida_maxima)
	confere(ff.nele >= 7 and ff.nele <= 9, "um toque a cada meio segundo, com os círculos a cruzarem-se: %d" % ff.nele)
	confere(f.vivo() and perdeu > 0.2 and perdeu <= 0.5, "perdeu %d%%" % roundi(perdeu * 100))
	confere(maior < f.vida_maxima * 0.083, "nenhum toque o faz tropeçar: %d em %d" % [maior, f.vida_maxima])
	await _fechar()


func teste_o_fogo_fere_os_outros_e_nao_quem_foge() -> void:
	await _na_sala(0)
	await _pisar_a_sala()
	_ninguem()
	await _passos(2)
	var ao_pe := _candeia() + Vector3(0, 0, 1.3)
	var casa := _boneco("vizinha", ao_pe + Vector3(0.4, 0, 0))
	var palha := _boneco("restolha", ao_pe + Vector3(-0.4, 0, 0))
	var foge := _boneco("ajudante", ao_pe + Vector3(0, 0, 0.2), false)
	foge.fugir(60.0)
	var vida_dele := foge.vida
	casa.engrossar(50.0)
	palha.engrossar(50.0)
	j.lacaios[0].position = ao_pe
	m.agora.fardos.acender(0)
	j.frade.position = m.entra()
	var ardeu := false
	for i in 60 * 6:
		for c: Campones in [casa, palha]:
			c.position = ao_pe
		foge.position = ao_pe
		j.frade.position = m.entra()
		ardeu = ardeu or palha.estados.esta("queimadura")
		await _passos(1)
	var da_casa := casa.vida_maxima - casa.vida
	var da_palha := palha.vida_maxima - palha.vida
	confere(da_casa > 60 and da_palha > da_casa * 1.3, "a palha arde mais: %d contra %d" % [da_palha, da_casa])
	confere(ardeu, "e fica a arder")
	igual(foge.vida, vida_dele, "quem largou a arma e foge não é ferido")
	await _fechar()


func teste_lacaio_sem_luta_sai_do_circulo() -> void:
	await _na_sala(0)
	await _pisar_a_sala()
	_ninguem()
	confere(await _ate(func() -> bool: return j.lacaios.all(func(l: Lacaio) -> bool: return l.pronto), 6.0), "de pé")
	m.agora.fardos.acender(0)
	j.frade.position = _candeia() + Vector3(0, 0, 5.0)
	for l: Lacaio in j.lacaios:
		l.position = _candeia() + Vector3(0.3, 0, 1.0)
	await _passos(72)
	igual(m.agora.fardos.nos_lacaios, 0, "afastam-se antes de arder")
	confere(j.lacaios.all(func(l: Lacaio) -> bool: return l.position.distance_to(_candeia()) > 2.0), "%s" % [j.lacaios.map(func(l: Lacaio) -> float: return l.position.distance_to(_candeia()))])
	await _fechar()


func teste_uma_queimadura_mais_forte_fica() -> void:
	await _na_sala(0)
	await _pisar_a_sala()
	_ninguem()
	var c := _boneco("cepo", _candeia() + Vector3(0, 0, 1.3))
	c.engrossar(50.0)
	c.por_estado("queimadura", 400, j.frade)
	m.agora.fardos.acender(0)
	await _passos(60 * 2)
	confere(c.estados.golpe_da_queima() == 400, "a dele era mais forte, e continua: %d" % c.estados.golpe_da_queima())
	await _fechar()


# --- quem está atrás ---

func teste_quem_dorme_atras_so_vem_quando_abre() -> void:
	await _na_sala(0)
	await _pisar_a_sala()
	var ff := m.agora.fardos
	igual(m.bandos().map(func(b: Bando) -> int: return b.fase), [Bando.Fase.DORMINDO, Bando.Fase.DORMINDO], "os dois dormem à vista")
	igual(m.agora.por_vir(), 84, "seis vagas à espera")
	_longe()
	await _passos(60 * 4)
	igual(m.bandos().size(), 2, "com a fila por abrir não entra ninguém")
	igual(m.alvo(), _candeia(), "a seta aponta a candeia")
	confere(not m.frase().contains("candeia"), "a frase ainda não: %s" % m.frase())
	ff._quieto = 20.0
	confere(m.frase().contains("candeia"), "aos 20 s sem perceber, diz-se: %s" % m.frase())
	await _acender_a_andar()
	_longe()
	var antes := await _ate(func() -> bool: return m.bandos().any(func(b: Bando) -> bool: return b.fase == Bando.Fase.ACORDADO), 4.5)
	confere(not antes, "enquanto avisa e arde, dormem")
	confere(await _ate(func() -> bool: return ff.filas[0]["aberta"], 2.0), "abriu")
	await _passos(2)
	confere(m.bandos().all(func(b: Bando) -> bool: return b.fase == Bando.Fase.ACORDADO), "e vêm os dois")
	confere(j.camponeses.filter(func(c: Campones) -> bool: return c.vivo() and c.parado).is_empty(), "ninguém fica preso ao lugar")
	await _fechar()


func teste_acordar_por_cima_acende_a_fila_e_esperam_no_lugar() -> void:
	await _na_sala(0)
	await _pisar_a_sala()
	_longe()
	var c: Campones = m.bandos()[0].vivos[0]
	c.engrossar(50.0)
	var onde := c.position
	c.apanhar(1, j.frade)
	await _passos(3)
	var ff := m.agora.fardos
	igual([ff.filas[0]["acesa"], ff.sozinhas, ff.acesas], [true, 1, 0], "a fila acendeu-se sozinha")
	igual(m.bandos()[0].fase, Bando.Fase.ACORDADO, "o grupo dele acordou")
	await _passos(60 * 4)
	confere(c.position.distance_to(onde) < 0.6, "espera no lugar: andou %.2f" % c.position.distance_to(onde))
	confere(await _ate(func() -> bool: return ff.filas[0]["aberta"], 2.0), "abriu")
	await _passos(60)
	confere(not c.parado and c.position.distance_to(onde) > 0.5, "e então vem")
	await _fechar()


## Ficavam a tropeçar até ao fim da sala: esperar cortava-lhes o gesto, e o estado nunca acabava.
func teste_quem_tropeca_atras_da_fila_nao_fica_preso() -> void:
	await _na_sala(0)
	await _pisar_a_sala()
	var b := m.bandos()[0]
	var c := b.vivos.filter(func(q: Campones) -> bool: return q.ficha["tropeca_no_ataque"])[0] as Campones
	c.engrossar(50.0)
	c.apanhar(1, j.frade)
	await _passos(3)
	c.apanhar(1, j.frade)
	igual(c.estado, Campones.Estado.TROPECA, "o segundo golpe fê-lo tropeçar")
	_longe()
	await _passos(90)
	confere(c.parado and c.estado == Campones.Estado.DORME, "espera: %s" % Campones.Estado.keys()[c.estado])
	confere(await _ate(func() -> bool: return m.agora.fardos.filas[0]["aberta"], 7.0), "abriu")
	var onde := c.position
	confere(await _ate(func() -> bool: return c.position.distance_to(onde) > 0.6, 5.0), "e vem: %s" % Campones.Estado.keys()[c.estado])
	await _fechar()


## Oito pessoas paradas dentro do fogo, de vida sem fim: nenhuma fica a tropeçar sem parar.
func teste_o_fogo_nao_prende_ninguem_em_tropeco() -> void:
	await _na_sala(3, {"partida": {"regras": []}})
	await _pisar_a_sala()
	_ninguem()
	(m.agora as SalaDoFogoAtras)._t = 22.5
	j.frade.position = m.galeria.salas[3]["centro"] + Vector3(0, 0, -7.0)
	var quem: Array[Campones] = []
	for t: String in ["fornada", "vara", "vizinha", "ajudante", "cepo", "miliciano", "restolha", "rezadeira"]:
		var c := _boneco(t, m.entra() + Vector3(quem.size() - 4.0, 0, -2.0))
		c.engrossar(80.0)
		quem.append(c)
	var seguidos := {}
	var pior := 0.0
	for i in 60 * 13:
		await _passos(1)
		for c in quem:
			c.position = m.entra() + Vector3(quem.find(c) - 4.0, 0, -2.0)
			seguidos[c] = float(seguidos.get(c, 0.0)) + 1.0 / 60.0 if c.estado == Campones.Estado.TROPECA else 0.0
			pior = maxf(pior, seguidos[c])
	confere(m.agora.fardos.nos_outros > 100, "arderam: %d toques" % m.agora.fardos.nos_outros)
	confere(pior < 2.0, "o pior tropeço seguido: %.1f s" % pior)
	await _fechar()


func teste_sem_lugar_na_cena_ninguem_nasce_atras_dos_fardos() -> void:
	await _abrir()
	j.horda.ritmo.por_teto(14)
	await vale_todo()
	m = j.atividades.masmorra
	m.escolher(qual)
	(j.frade as Frade).protegido = true
	m.cavar()
	m.partida().merge({"sala": 0, "ordem": 0, "espelho": false, "listas": 0}, true)
	j._masmorra_pedida = qual
	j._entrar_na_masmorra()
	await _passos(2)
	await _pisar_a_sala()
	_longe()
	await _passos(60 * 3)
	confere(m.bandos().all(func(b: Bando) -> bool: return b.fase in [Bando.Fase.DORMINDO, Bando.Fase.LONGE]), "ninguém acordado do outro lado: %s" % [m.bandos().map(func(b: Bando) -> int: return b.fase)])
	igual(await _limpar_a_sala(260.0), true, "e mesmo assim acaba: %s" % m.frase())
	await _fechar()


func teste_cair_poe_os_fardos_de_pe() -> void:
	await _na_sala(0)
	await _pisar_a_sala()
	m.agora.fardos.acender(0)
	await _passos(60 * 6)
	confere(m.agora.fardos.filas[0]["aberta"], "abriu")
	j._voltar_a_sala()
	await _passos(2)
	igual([_conta(FardosDaMasmorra.Troco.DE_PE), m.agora.fardos.filas[0]["aberta"]], [10, false], "todos de pé outra vez")
	confere(not j.terreno.livre(_candeia(), 0.3), "e o chão fechado")
	await _fechar()


func teste_a_pedra_espera_pelo_fogo() -> void:
	await _na_sala(0, {"partida": {"regras": ["pedra_solta"]}})
	await _pisar_a_sala()
	_ninguem()
	_boneco("cepo", m.entra() + Vector3(5, 0, 0))
	m.agora.fardos.acender(0)
	var caiu := [0]
	var conta := func(que: String, _o: Vector3) -> void: caiu[0] += int(que == "pedra_avisa")
	Eventos.no_lugar.connect(conta)
	while m.agora.fardos.fogo_perto(_candeia(), 0.5):
		j.frade.position = _candeia() + Vector3(0, 0, 2.6)
		await _passos(1)
	igual(caiu[0], 0, "ao pé do fogo não cai pedra")
	for i in 60 * 7:
		j.frade.position = m.entra()
		await _passos(1)
	confere(caiu[0] >= 1, "longe dele, cai")
	Eventos.no_lugar.disconnect(conta)
	await _fechar()


func teste_cem_filas_acabam_todas_em_cinza() -> void:
	await _na_sala(0)
	await _pisar_a_sala()
	_ninguem()
	_longe()
	var acabaram := 0
	for vez in 100:
		var ff := FardosDaMasmorra.new(m.agora)
		ff.preparar()
		ff.acender(vez % 3, vez % 2 == 0)
		for i in 60 * 9:
			ff.passo(1.0 / 60.0)
		var da_fila: Array = ff.filas[vez % 3]["trocos"]
		acabaram += int(da_fila.all(func(k: int) -> bool: return ff.trocos[k]["como"] == FardosDaMasmorra.Troco.CINZA and j.terreno.livre(Regiao.em3(ff.trocos[k]["c"]), 0.3)))
	igual(acabaram, 100, "todas")
	await _fechar()


# --- a Eira inteira ---

func teste_eira_acaba_com_listas_e_lados() -> void:
	for como: Dictionary in [{}, {"espelho": true, "listas": 31}]:
		await _na_sala(0, {"partida": como})
		await _pisar_a_sala()
		igual(await _limpar_a_sala(200.0), true, "%s acaba: %s" % [como, m.frase()])
		confere(m.fardos_de_tras != null and m.fardos_de_tras.trocos.all(func(q: Dictionary) -> bool: return q["como"] in [FardosDaMasmorra.Troco.DE_PE, FardosDaMasmorra.Troco.CINZA]), "o que ficou para trás já não arde")
		await _fechar()


func teste_os_do_fogo_pagam_uma_vez_e_a_sala_larga_se() -> void:
	await _na_sala(0)
	await _pisar_a_sala()
	var b := m.bandos()[0]
	var c := b.vivos[0]
	m.agora.fardos.acender(0)
	j.frade.position = m.entra()
	while c.vivo() and not m.agora.fardos.filas[0]["trocos"].all(func(k: int) -> bool: return m.agora.fardos.trocos[k]["como"] == FardosDaMasmorra.Troco.CINZA):
		c.position = _candeia() + Vector3(0, 0, -1.2)
		await _passos(1)
	confere(not c.vivo(), "o fogo matou-o")
	confere(m.pagos.keys().any(func(k: String) -> bool: return k.begins_with(b.id)), "e pagou: %s" % [m.pagos.keys()])
	var sala: WeakRef = weakref(m.agora)
	var ff: WeakRef = weakref(m.agora.fardos)
	j._sair_da_masmorra()
	await _passos(2)
	igual([sala.get_ref(), ff.get_ref()], [null, null], "ao sair, nada fica na memória")
	await _fechar()


# --- os três currais ---

func teste_currais_pede_dois_e_o_terceiro_nao_conta() -> void:
	for listas: int in [0, 31]:
		await _na_sala(1, {"partida": {"listas": listas}})
		j.horda.ritmo.por_teto(40)
		m.preparar_sala()
		await _pisar_a_sala()
		var s := m.agora as SalaDosCurrais
		igual(s.currais.size(), 3, "três")
		confere(s.currais.all(func(q: Dictionary) -> bool: return (q["b"] as Bando).fase == Bando.Fase.DORMINDO and (q["b"] as Bando).vivos.size() == (q["b"] as Bando).membros.size()), "todos à vista: %s de %d" % [m.bandos().map(func(b: Bando) -> int: return b.vivos.size()), j.horda.teto(false)])
		for q in s.currais:
			for c: Campones in (q["b"] as Bando).vivos:
				confere(j.terreno.livre(c.position, 0.2) and c.position.distance_to((q["b"] as Bando).posto) < 2.6, "%s dorme dentro do curral" % c.tipo)
		confere((s.currais[1]["b"] as Bando).membros.any(func(q: Dictionary) -> bool: return q.has("elite")), "a elite está com os duros")
		igual([m.frase(), m.agora.rotulos().size()], ["Abra dois currais: 0 de 2", 3], "o que se lê")
		igual(m.agora.restam(), 10, "só conta o grupo do meio")
		var r := RotulosDaSala.new()
		r.masmorra = m
		confere(r.com_nome(s.fardos.candeia_de(s.fardos.filas[0])) == (j.frade.position.distance_to(s.fardos.candeia_de(s.fardos.filas[0])) <= RotulosDaSala.NOME_A_M), "de perto lê-se o nome")
		r.calados = func() -> bool: return true
		confere(not r.com_nome(j.frade.position), "com o título da sala na tela, espera")
		r.free()
		await _matar(m.bandos()[0].vivos.duplicate())
		confere(not s.feita(), "sem abrir nenhum não acaba")
		for k in 2:
			m.agora.fardos.acender(k)
			confere(await _ate(func() -> bool: return m.agora.fardos.filas[k]["aberta"], 7.0), "abriu")
			await _passos(2)
			confere(m.bandos().any(func(b: Bando) -> bool: return b.membros.size() == 10 and b.restam() == 10), "entram dez das bocas")
		igual([m.agora.rotulos().size(), m.agora.fardos.convida(), m.agora.marcas().size()], [0, Vector3.INF, 0], "abertos dois, o terceiro cala-se")
		var nesta := m.sala
		var terceiro: Bando = s.currais[2]["b"]
		confere(await _limpar_a_sala(200.0) and m.sala == nesta + 1, "acaba: %s" % m.frase())
		confere(terceiro.fase == Bando.Fase.VENCIDO, "e o terceiro foi-se embora sem lutar")
		await _fechar()


func teste_terceiro_aceso_tem_de_ser_vencido() -> void:
	await _na_sala(1)
	await _pisar_a_sala()
	var s := m.agora as SalaDosCurrais
	for k in 3:
		m.agora.fardos.acender(k)
	_longe()
	confere(await _ate(func() -> bool: return s.abertos() == 3, 8.0), "abriram os três")
	m.agora.fila.clear()
	for b in m.bandos():
		if b != s.currais[2]["b"]:
			b.dar_por_vencido()
	await _passos(2)
	confere(not s.feita() and m.agora.restam() > 0, "falta o terceiro")
	await _fechar()


func teste_currais_com_uma_elite_de_dois_poderes_no_tormento_3() -> void:
	await _na_sala(1)
	j._sair_da_masmorra()
	j.heroi.ondas["degrau_aberto"] = Dificuldade.pede("tormento_3") + 1
	j.trocar_dificuldade("tormento_3")
	m.partida()["sala"] = 1
	j._entrar_na_masmorra()
	await _passos(2)
	igual(j.dificuldade, "tormento_3", "no Tormento 3")
	var elites := []
	for b in m.bandos():
		elites.append_array(b.membros.filter(func(q: Dictionary) -> bool: return q.has("elite")).map(func(q: Dictionary) -> Variant: return q["elite"]))
	igual(elites.size(), 1, "uma elite, como nos outros Tormentos")
	igual(m.da_faixa(m.regra()["poderes_da_elite"]), 2, "com dois poderes, como no Normal")
	await _fechar()


func teste_numa_maquina_fraca_ha_gente_em_cada_curral() -> void:
	for teto: int in [24, 14]:
		await _abrir()
		j.horda.ritmo.por_teto(teto)
		await vale_todo()
		m = j.atividades.masmorra
		m.escolher(qual)
		(j.frade as Frade).protegido = true
		m.cavar()
		m.partida().merge({"sala": 1, "ordem": 0, "espelho": false, "listas": 0}, true)
		j._masmorra_pedida = qual
		j._entrar_na_masmorra()
		await _passos(2)
		await _pisar_a_sala()
		confere(j.camponeses.size() <= teto, "até %d: %d" % [teto, j.camponeses.size()])
		confere((m.agora as SalaDosCurrais).currais.all(func(q: Dictionary) -> bool: return not (q["b"] as Bando).vivos.is_empty()), "em cada curral vê-se alguém com teto %d" % teto)
		confere(await _limpar_a_sala(260.0), "com %d acaba: %s" % [teto, m.frase()])
		await _fechar()


# --- o fogo nas costas ---

func teste_costas_arde_as_horas_certas_e_nunca_ao_fundo() -> void:
	await _na_sala(3)
	await _pisar_a_sala()
	_ninguem()
	var ff := m.agora.fardos
	confere(j.terreno.fechadas.has("sul_%d" % m.sala), "a porta fecha-se")
	j.frade.position = m.galeria.salas[3]["centro"] + Vector3(0, 0, -7.0)
	var horas := {}
	var t := 0.0
	while t < 66.0:
		await _passos(1)
		t += 1.0 / 60.0
		if m.agora.fila.is_empty():
			m.agora.fila = [["feira", 1]]
		for i in 2:
			for o_que: Array in [["acende", ff.filas[i]["acesa"]], ["abre", ff.filas[i]["aberta"]], ["avisa", ff.faixas[i]["como"] == FardosDaMasmorra.Troco.AVISA], ["arde", ff.faixas[i]["como"] == FardosDaMasmorra.Troco.ARDE], ["apaga", ff.faixas[i]["como"] == FardosDaMasmorra.Troco.CINZA]]:
				var k := "%s%d" % [o_que[0], i]
				if o_que[1] and not horas.has(k):
					horas[k] = t
	var certo := {"acende0": 13.0, "abre0": 18.2, "avisa0": 20.0, "arde0": 23.0, "apaga0": 33.0, "acende1": 41.0, "abre1": 46.2, "avisa1": 48.0, "arde1": 51.0, "apaga1": 61.0}
	for k: String in certo:
		confere(absf(float(horas.get(k, -9.0)) - float(certo[k])) < 0.15, "%s aos %s s: %.2f" % [k, certo[k], horas.get(k, -9.0)])
	igual(ff.nele, 0, "ao fundo não arde nunca")
	await _fechar()


## De candeia em candeia, sem lutar e sem correr: critério 9.
func teste_costas_quem_segue_em_frente_nao_leva_fogo() -> void:
	for vez in 20:
		await _na_sala(3, {"partida": {"regras": [], "espelho": vez % 2 == 1}})
		await _pisar_a_sala()
		_ninguem()
		var ff := m.agora.fardos
		for i in 2:
			await _ir_a(_candeia(i) + Vector3(0, 0, 0.95), 12.0)
			await _acender_a_andar(i, j.frade.position - _candeia(i))
			await _ir_a(_candeia(i) + Vector3(0, 0, 2.8), 3.0)
			confere(await _ate(func() -> bool: return ff.trocos[ff.filas[i]["candeia"]]["como"] == FardosDaMasmorra.Troco.CINZA, 8.0), "abriu")
			await _passos(75)  # o fogo afasta-se do vão
			await _ir_a(_candeia(i) + Vector3(0, 0, -2.8), 6.0)
		igual(ff.nele, 0, "vez %d" % vez)
		await _fechar()


func _ir_a(onde: Vector3, limite: float) -> void:
	var t := 0.0
	while t < limite and j.frade.position.distance_to(onde) > 0.25:
		j.frade.direcao = ((onde - j.frade.position) * Vector3(1, 0, 1)).normalized()
		await _passos(1)
		t += 1.0 / 60.0
	j.frade.direcao = Vector3.ZERO


func teste_costas_a_faixa_queima_todos_com_o_mesmo_relogio() -> void:
	await _na_sala(3, {"partida": {"regras": []}})
	await _pisar_a_sala()
	_ninguem()
	(j.frade as Frade).protegido = false
	var ff := m.agora.fardos
	(m.agora as SalaDoFogoAtras)._t = 12.5
	var onde := _candeia() + Vector3(0, 0, 1.3)
	var antes := 0
	for i in 60 * 16:
		j.frade.position = onde
		j.frade.vida = j.frade.vida_maxima
		await _passos(1)
		if ff.faixas[0]["como"] == FardosDaMasmorra.Troco.AVISA:
			antes = ff.nele
	var na_faixa := ff.nele - antes
	confere(na_faixa >= 9 and na_faixa <= 12, "em cinco segundos de faixa, com a fila ao lado, dez toques: %d" % na_faixa)
	await _fechar()


func teste_costas_as_vagas_esperam_e_a_sala_acaba() -> void:
	await _na_sala(3)
	await _pisar_a_sala()
	var s := m.agora as SalaDoFogoAtras
	igual(s.fila.size(), 3, "três vagas")
	confere(not s._vagas_podem(), "nenhuma entra antes de a primeira fila abrir")
	s._t = 47.9
	await _passos(60)
	confere(not s._vagas_podem(), "nem com a faixa do meio a avisar")
	s._t = 10.0
	await _fechar()
	for como: Dictionary in [{}, {"espelho": true, "listas": 31}]:
		await _na_sala(3, {"partida": como})
		await _pisar_a_sala()
		confere(await _limpar_a_sala(200.0), "%s acaba: %s" % [como, m.frase()])
		await _fechar()


func teste_cair_nas_costas_recomeca_o_relogio() -> void:
	await _na_sala(3)
	await _pisar_a_sala()
	(m.agora as SalaDoFogoAtras)._t = 27.0
	await _passos(3)
	j._voltar_a_sala()
	await _passos(2)
	await _pisar_a_sala()
	confere((m.agora as SalaDoFogoAtras)._t < 1.0 and m.agora.fardos.faixas[0]["como"] == FardosDaMasmorra.Troco.DE_PE, "do princípio")
	await _fechar()


# --- o carro ---

func teste_carro_anda_com_ele_e_abre_as_filas() -> void:
	await _na_sala(2, {"partida": {"regras": []}})
	await _pisar_a_sala()
	var s := m.agora as SalaDoCarro
	var tudo := s.metros_que_faltam()
	confere(tudo > 38.0 and tudo < 42.0, "são 40 m: %.1f" % tudo)
	_longe_do_carro(s)
	await _passos(120)
	igual(s.metros_que_faltam(), tudo, "sem ele não anda, nem com um lacaio ao pé")
	confere(m.frase().begins_with("Volte para o carro"), m.frase())
	var acesas := [0.0, 0.0]
	var t := 0.0
	while not s.chegou() and t < 70.0:
		j.frade.position = Regiao.em3(s.onde) + Vector3(0, 0, 1.0)
		for b in m.bandos():
			for c in b.vivos.duplicate():
				c.vida = 1
				if c.na_luta():
					c.apanhar(9999, j.frade)
		await _passos(1)
		t += 1.0 / 60.0
		for i in 2:
			if acesas[i] == 0.0 and s.fardos.filas[i]["acesa"]:
				acesas[i] = t
				confere(s.onde.distance_to(s.fardos.trocos[s.fardos.filas[i]["ponta"]]["c"]) <= 3.11, "acende a 3,1 m")
		confere(j.terreno.livre(Regiao.em3(s.onde), 0.3), "nunca passa por cima de um fardo de pé") if Engine.get_physics_frames() % 20 == 0 else null
	confere(s.chegou() and t > 43.0 and t < 50.0, "perto de 46 s: %.1f" % t)
	igual(s.fardos.nele, 0, "quem anda com ele não leva fogo")
	igual(s._vieram.filter(func(q: String) -> bool: return not q.begins_with("ponto") or q == "ponto_3"), ["fila_0", "ponto_3", "fila_1", "fim"] as Array[String], "os quatro grupos, por esta ordem")
	await _fechar()


func _longe_do_carro(s: SalaDoCarro) -> void:
	j.frade.position = Regiao.em3(s.onde) + Vector3(-6.0, 0, 1.0)
	j.lacaios[0].position = Regiao.em3(s.onde) + Vector3(0.5, 0, 0.5)


func teste_carro_acaba_com_listas_e_lados() -> void:
	for como: Dictionary in [{}, {"espelho": true, "listas": 31}]:
		await _na_sala(2, {"partida": como})
		await _pisar_a_sala()
		confere(await _limpar_a_sala(260.0), "%s acaba: %s" % [como, m.frase()])
		confere(m.coisas().any(func(q: Dictionary) -> bool: return q["que"] == "carro"), "o carro fica à vista")
		await _fechar()


# --- a Caseira ---

func _com_a_caseira(com := {}) -> SalaDaCaseira:
	await _na_sala(4, {"partida": {"regras": []}.merged(com)})
	await _pisar_a_sala()
	var s := m.agora as SalaDaCaseira
	s.chefe().engrossar(50.0)
	for l: Lacaio in j.lacaios.duplicate():
		j.recolher_calado(l)
	for c: Campones in j.camponeses.duplicate():
		if c != s.chefe():
			c.apanhar(9999999, j.frade)
	m.bandos()[0].perceber(true)
	return s


func teste_caseira_chama_e_sem_fogo_vem_gente() -> void:
	var s := await _com_a_caseira()
	j.frade.position = m.entra()
	confere(await _ate(func() -> bool: return s.como == SalaDaCaseira.Chama.VAI, 11.5), "aos 10 s vai chamar")
	confere(s.monte >= 0 and s.pede_fogo().distance_to(j.frade.position) >= 3.0, "a um monte a 3 m dele ou mais")
	igual([m.frase(), m.alvo()], ["Ela vai chamar gente: fogo nos fardos", s.pede_fogo()], "diz-se, e a seta aponta")
	confere(m.marcas().any(func(q: Dictionary) -> bool: return q["alto"] > 5.0), "e o monte acende o feixe")
	var vida := s.chefe().vida
	confere(await _ate(func() -> bool: return s.como == SalaDaCaseira.Chama.CHAMA, 9.0), "chega lá")
	confere(s.chefe().position.distance_to(s.fardos.candeia_de(s.fardos.filas[s.monte])) < 1.6, "encostada ao monte")
	igual(s.chefe().vida, vida, "correr não lhe toca na vida")
	s.chefe().apanhar(5, j.frade)
	confere(s.chefe().vida < vida and s.chefe().estado == Campones.Estado.CHAMADO, "apanha como sempre, e não se cala")
	var t := 0.0
	while s.como == SalaDaCaseira.Chama.CHAMA and t < 8.0:
		await _passos(1)
		t += 1.0 / 60.0
	confere(absf(t - 4.5) < 0.2, "chama 4,5 s: %.2f" % t)
	igual(m.bandos()[-1].membros.size(), 6, "e vêm seis")
	confere(s.chefe().estado != Campones.Estado.CHAMADO, "ela volta à luta")
	await _fechar()


func teste_caseira_com_fogo_fica_descoberta_e_ninguem_entra() -> void:
	var s := await _com_a_caseira()
	j.frade.position = m.entra()
	await _ate(func() -> bool: return s.como == SalaDaCaseira.Chama.CHAMA, 21.0)
	var grupos := m.bandos().size()
	await _passos(60 * 3)
	s.fardos.acender(s.monte)  # aos 3 s: o fogo só pega aos 4,2
	var de := s.fardos.candeia_de(s.fardos.filas[s.monte])
	confere(await _ate(func() -> bool: return s.chefe().exposto(), 2.0), "fica descoberta")
	igual([s.calados, m.bandos().size()], [1, grupos], "e ninguém entra")
	igual(m.frase(), "Está aberta: bata!", "diz-se")
	var vida := s.chefe().vida
	s.chefe().apanhar(100, null)
	igual(vida - s.chefe().vida, 250, "leva duas vezes e meia")
	await _passos(60 * 2)
	confere(s.chefe().position.distance_to(de) > 2.4, "saiu do círculo: %.1f" % s.chefe().position.distance_to(de))
	confere(await _ate(func() -> bool: return not s.chefe().exposto(), 6.0), "sete segundos")
	await _fechar()


func teste_caseira_nao_chama_mais_de_quatro_vezes_nem_sem_montes() -> void:
	var s := await _com_a_caseira()
	j.frade.position = m.entra()
	for i in s.fardos.filas.size():  # já arderam todos
		s.fardos._virar_cinza(s.fardos.trocos[s.fardos.filas[i]["ponta"]])
		s.fardos.filas[i]["acesa"] = true
	for k in 6:
		s._falta = minf(s._falta, 0.1)
		await _ate(func() -> bool: return s.como != SalaDaCaseira.Chama.LUTA, 3.0)
		igual(s.monte, -1, "sem monte, chama onde está")
		await _ate(func() -> bool: return s.como == SalaDaCaseira.Chama.LUTA, 8.0)
		for c: Campones in j.camponeses.duplicate():
			if c != s.chefe():
				c.apanhar(9999999, j.frade)
	igual(s.chamados, 4, "quatro, e mais nenhum")
	await _fechar()


func teste_caseira_a_meio_da_vida_chama_logo() -> void:
	var s := await _com_a_caseira()
	j.frade.position = m.entra()
	await _passos(30)
	s.chefe().apanhar(s.chefe().vida / 2 + 10, null)
	confere(await _ate(func() -> bool: return s.como == SalaDaCaseira.Chama.VAI, 2.5), "vai logo")
	igual(j.camponeses.filter(func(c: Campones) -> bool: return c.estado == Campones.Estado.CHAMA).size(), 0, "sem o chamado de sempre")
	await _fechar()


func teste_caseira_atordoada_retoma_e_a_sala_acaba() -> void:
	var s := await _com_a_caseira()
	j.frade.position = m.entra()
	await _ate(func() -> bool: return s.como == SalaDaCaseira.Chama.CHAMA, 21.0)
	s.chefe()._atordoar(1.0)
	await _passos(100)
	igual(s.chefe().estado, Campones.Estado.CHAMADO, "continua a chamar")
	await _fechar()
	for como: Dictionary in [{}, {"espelho": true, "listas": 31}]:
		await _na_sala(4, {"partida": como})
		await _pisar_a_sala()
		confere(await _limpar_a_sala(200.0) or m.fase == Masmorra.Fase.VITORIA, "%s acaba: %s" % [como, m.frase()])
		await _fechar()


# --- o baú ---

func teste_bau_pergunta_o_encaixe_e_da_duas_dele() -> void:
	await _abrir()
	m = j.atividades.masmorra
	j.heroi.nivel = 20
	for e: String in Itens.ENCAIXES:
		j.heroi.equipado[e] = Itens.feita(e, 30, Itens.que_caem(e, 3)[0])
	j.heroi.equipado["bracos"]["poder"] = 12
	igual(Premios.mais_fraco(j.heroi), "bracos", "o de menos Poder")
	j.heroi.equipado.erase("pes")
	igual(Premios.mais_fraco(j.heroi), "pes", "e antes dele o vazio")
	for e: String in Itens.ENCAIXES:
		for vez in 4:
			var tinha := j.heroi.bolsa.size()
			j.heroi.bolsa.clear()
			j.despojos.pendente = {}
			j.despojos.bau_da_masmorra(m.premio("celeiro"), 1, true)
			igual([j.heroi.bolsa[0]["encaixe"], j.heroi.bolsa[0]["raridade"]], ["pes", "raro"], "a Rara é do mais fraco (tinha %d)" % tinha) if vez == 0 else null
			confere(j.despojos.pendente.has("encaixe") and not j.despojos.pendente.has("itens"), "ainda não há peças: pergunta-se primeiro")
			var poder := int(j.despojos.pendente["poder"])
			j.despojos.lendaria_para("nenhum")
			confere(j.despojos.pendente.has("encaixe"), "um encaixe que não há não conta")
			j.despojos.lendaria_para(e)
			var duas: Array = j.despojos.pendente["itens"]
			igual([duas.size(), duas[0]["encaixe"], duas[1]["encaixe"], duas[0]["raridade"], int(duas[0]["poder"])], [2, e, e, "lendario", poder], "duas Lendárias dele")
			confere(Poderes.da_peca(duas[0]) != Poderes.da_peca(duas[1]), "poderes diferentes")
			confere(duas.all(func(i: Dictionary) -> bool: return Poderes.cabe(Poderes.da_peca(i), e)), "que cabem ali")
			j.despojos.lendaria_para("arma")
			igual(j.despojos.pendente["itens"], duas, "depois não se muda")
	j.despojos.pendente = {}
	await _fechar()


func teste_bau_vem_na_primeira_e_a_cada_quatro() -> void:
	await _abrir()
	m = j.atividades.masmorra
	j.heroi.nivel = 30
	var da: Array[int] = []
	for v in 9:
		j.heroi.masmorras["vitorias"]["celeiro"] = v
		if m.faltam_para_a_lendaria("celeiro") == 1:
			da.append(v + 1)
	igual(da, [1, 5, 9] as Array[int], "a primeira e de quatro em quatro")
	j.heroi.masmorras["vitorias"]["celeiro"] = 0
	igual(TextosDaMasmorra.no_mapa(m)[m_dados()["lugar"]]["linhas"][1][1], "1 Lendária, no encaixe que você escolher", "o mapa promete o que dá")
	m.escolher("celeiro")
	igual(TextosDaMasmorra.da_entrada(m, "")[-1], "E uma Lendária: no encaixe que você escolher.", "e a entrada também")
	confere("celeiro" in Masmorra.todas() and Masmorra.do_sinal("masmorra:celeiro") == "celeiro", "está à vista de quem joga")
	await _fechar()


func teste_bau_fechado_em_cada_tela_volta_a_mesma() -> void:
	await _abrir()
	m = j.atividades.masmorra
	j.despojos.pendente = {}
	j.despojos.bau_da_masmorra(m.premio("celeiro"), 1, true)
	var ida: Dictionary = JSON.parse_string(JSON.stringify(j.despojos.pendente))
	j.despojos.pendente = ida
	j.despojos.lendaria_para("peito")
	var duas := JSON.stringify(j.despojos.pendente["itens"])
	j.despojos.pendente = JSON.parse_string(JSON.stringify(j.despojos.pendente))
	igual(JSON.parse_string(JSON.stringify(j.despojos.pendente["itens"])), JSON.parse_string(duas), "as mesmas duas")
	confere(j.despojos.pendente.has("do_encaixe") and not j.despojos.pendente.has("encaixe"), "e já não pergunta")
	j.heroi.bolsa.clear()
	j.despojos.ficar_com(1)
	j.despojos.ficar_com(0)
	igual(j.heroi.bolsa.size(), 1, "paga uma vez só")
	confere(j.despojos.pendente.is_empty(), "e acabou")
	await _fechar()


func teste_tela_dos_encaixes_marca_e_confirma() -> void:
	await _abrir()
	m = j.atividades.masmorra
	var tela := Escolha.new()
	add_child(tela)
	var escolhidos: Array[int] = []
	tela.escolheu.connect(func(i: int) -> void: escolhidos.append(i))
	j.heroi.equipado.erase("pernas")
	tela.abrir_para_onde(j.heroi)
	tela._aberto_em = -1000
	var fitas := range(6).filter(func(i: int) -> bool: return tela._fila.get_child(i).has_node("Fita"))
	igual(fitas, [Itens.ENCAIXES.find(Premios.mais_fraco(j.heroi))], "uma fita, no mais fraco")
	confere(tela._ficar.disabled, "sem marcar, não se confirma")
	tela._tocou(2)
	tela._tocou(3)
	igual([escolhidos, tela._ficar.text], [[] as Array[int], "Escolher"], "tocar só marca")
	tela._ficar.tocado.emit()
	igual(escolhidos, [3] as Array[int], "o botão confirma")
	tela.abrir_encaixe(j.heroi, "raro")
	tela._aberto_em = -1000
	tela._tocou(1)
	igual(escolhidos, [3, 1] as Array[int], "a das gotas continua a escolher ao primeiro toque")
	tela.queue_free()
	await _fechar()


## Medido: em 4 de 8 partidas acordou-os com um tiro da passagem, a porta fechou-se com ele de fora, e nunca mais seguiu.
func teste_porta_das_costas_espera_por_ele() -> void:
	await _na_sala(2)
	await _pisar_a_sala()
	m._venceu_a_sala()
	var fora := m.entra() + Vector3(0, 0, 3.6)
	j.frade.position = fora
	m.bandos()[0].perceber(true)
	await _passos(5)
	igual(m.fase, Masmorra.Fase.SALA, "a sala começou, com ele na passagem")
	confere(not j.terreno.fechadas.has("sul_%d" % m.sala), "a porta espera")
	igual((m.agora as SalaDoFogoAtras)._t, 0.0, "e o relógio também")
	j.frade.position = m.entra() + Vector3(0, 0, -1.5)
	await _passos(5)
	confere(j.terreno.fechadas.has("sul_%d" % m.sala), "fecha-se quando ele entra")
	confere((m.agora as SalaDoFogoAtras)._t > 0.0, "e o relógio anda")
	await _fechar()
