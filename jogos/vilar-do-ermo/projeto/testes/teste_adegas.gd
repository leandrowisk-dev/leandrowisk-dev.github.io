extends CasoDeMasmorra
## As Adegas de Vilar (masmorras.md, parte 7): a segunda masmorra, no mesmo código da Galeria, e cada uma com o que é seu.


func _init() -> void:
	qual = "adegas"


func _entrar(em: String) -> void:
	j._masmorra_pedida = em
	j._entrar_na_masmorra()
	await _passos(2)


# --- duas masmorras ---

func teste_abre_no_nivel_oito_na_carvoaria() -> void:
	await _abrir()
	m = j.atividades.masmorra
	_exercito(1)
	m.escolher("adegas")
	j.heroi.nivel = 7
	confere(not m.aberta() and m.aberta("galeria") and j.sem_masmorra() == "A partir do nível 8.", "no nível 7 só a Galeria: %s" % j.sem_masmorra())
	j.heroi.nivel = 8
	confere(j.terreno.livre(m.frente(), 0.35), "diante da boca cabe-se")
	var la := m.frente()
	m.escolher("galeria")
	j.levar_para(la)
	await _passos(8)
	confere(m.qual == "adegas" and m.na_boca() and j.uso_aqui() == "Adegas", "ao pé da boca é dela que se trata: %s %s" % [m.qual, j.uso_aqui()])
	confere(j.jogar_masmorra(), "e entra-se")
	confere(await _ate(func() -> bool: return m.andando(), 4.0), "chegou lá dentro")
	confere(m.galeria.id == "adegas" and m.nome_da_sala() == "Rampa das Pipas", "na Rampa")
	m.escolher("galeria")
	igual(m.qual, "adegas", "lá dentro não se troca")
	confere(j.sem_viagem().contains("das adegas"), "e diz-se onde está: %s" % j.sem_viagem())
	await _fechar()


## O forno a aquecer vem primeiro, e os dois botões nunca estão no mesmo sítio.
func teste_o_forno_e_a_boca_nao_se_cruzam() -> void:
	await _abrir()
	m = j.atividades.masmorra
	j.heroi.nivel = 10
	m.escolher("adegas")
	var forno := j.atividades.de("carvoaria_do_cepo")
	j.levar_para(m.frente())
	await _passos(4)
	confere(m.na_boca() and j.atividades.rotulo() == "Adegas", "à boca, Adegas")
	forno.estado = Atividade.Estado.ANDANDO
	confere(not m.na_boca() and j.sem_masmorra() != "", "com o forno a aquecer não se entra: %s" % j.sem_masmorra())
	m.escolher("galeria")
	igual(j.sem_masmorra(), "", "na Galeria o forno não manda")
	forno.estado = Atividade.Estado.LIVRE
	await _fechar()


func teste_cair_sair_e_voltar() -> void:
	await _na_galeria()
	igual(m.galeria.id, "adegas", "está nas adegas")
	await _pisar_a_sala()
	(j.frade as Frade).protegido = false
	j.frade.morrer()
	await _passos(3)
	confere(await _ate(func() -> bool: return not j.acabou(), 3.0) and m.andando() and m.quedas == 1, "caiu e voltou à porta da sala")
	j.sair_da_masmorra()
	confere(await _ate(func() -> bool: return not m.andando(), 2.0), "saiu")
	confere(j.frade.position.distance_to(m.frente()) < 2.0 and m.frente().distance_to(Regiao.em3(m.lugar_de("adegas")["c"])) < 12.0, "para a boca das adegas")
	await _fechar()


func _mesma(uma: Dictionary, outra: Dictionary, o_que: String) -> void:
	for campo: String in outra:
		igual(uma.get(campo), outra[campo], "%s: %s" % [o_que, campo])


## Cada uma continua onde estava, também depois de fechar e reabrir.
func teste_trocar_entre_as_duas_a_meio() -> void:
	qual = "galeria"
	await _na_galeria()
	m.partida().merge({"sala": 2, "quedas": 1, "pagos": ["a:1"]}, true)
	var da_galeria: Dictionary = m.partida().duplicate(true)
	j._sair_da_masmorra()
	await _entrar("adegas")
	confere(m.qual == "adegas" and m.sala == 0 and m.partida() != da_galeria, "as adegas começam do princípio")
	m.partida()["pagos"] = ["b:2"]
	var das_adegas: Dictionary = m.partida().duplicate(true)
	_mesma(m.partida("galeria"), da_galeria, "a da Galeria ficou guardada")
	var salvo: Dictionary = JSON.parse_string(JSON.stringify(j.to_dict()))
	await _fechar()
	await _abrir({"salvo": salvo})
	m = j.atividades.masmorra
	confere(m.qual == "adegas" and j.frade.position.distance_to(m.frente()) < 2.0, "abre à boca da que jogava: %s" % m.qual)
	_mesma(m.partida("adegas"), das_adegas, "as adegas iguais")
	_mesma(m.partida("galeria"), da_galeria, "a Galeria igual")
	await _entrar("galeria")
	confere(m.qual == "galeria" and m.sala == 2, "continua na sala 3")
	igual(m.partida("adegas")["pagos"], ["b:2"], "e agora esperam as adegas")
	j._sair_da_masmorra()
	await _fechar()


## Um baú por fechar trava as duas, e paga-se uma vez.
func teste_um_bau_trava_as_duas() -> void:
	await _abrir()
	await vale_todo(12)  # o nível que abre todas
	m = j.atividades.masmorra
	j.heroi.masmorras["guardadas"]["galeria"] = {"qual": "galeria", "semente": 5, "regras": [], "sala": 1, "quedas": 0, "pagos": [], "bau": false}
	await _entrar("adegas")
	m._acabou()
	j._ao_vale()
	j.despojos.pendente = {}
	igual([m.vitorias("adegas"), m.vitorias("galeria")], [1, 0], "conta só para as adegas")
	for q in Masmorra.todas():
		m.escolher(q)
		confere(m.deve() and j.sem_masmorra() == "Abra primeiro o baú.", "%s espera o baú: %s" % [q, j.sem_masmorra()])
	m.firmar("")
	igual(int(j.heroi.masmorras["firmeza"]), 10, "10 pontos")
	m.firmar("")
	igual(int(j.heroi.masmorras["firmeza"]), 10, "uma vez só")
	igual([j.sem_masmorra(), int(m.partida("galeria")["sala"])], ["", 1], "e a Galeria continua onde estava")
	await _fechar()


func teste_save_da_14_e_guardadas_tortas() -> void:
	var d := Guardar.migrar(JSON.parse_string(FileAccess.get_file_as_string("res://testes/salvo_v9_2a.json")))
	d["versao"] = 14
	var h: Dictionary = (d["herois"] as Dictionary).values()[0]
	h["masmorras"] = {"vitorias": {"galeria": 2.0}, "firmeza": 10.0, "ultima_regra": "pressa", "ultima_ordem": 3.0, "partida": {"qual": "galeria", "semente": 77.0, "regras": ["pressa"], "sala": 3.0, "quedas": 1.0, "ordem": 4.0, "espelho": true, "listas": 9.0, "pagos": ["a:1"], "bau": false}}
	var antes: Dictionary = h.duplicate(true)
	var no_15: Dictionary = (Guardar.migrar(d.duplicate(true))["herois"] as Dictionary).values()[0]
	for campo: String in antes:
		confere(campo == "masmorras" or no_15[campo] == antes[campo], "%s igual" % campo)
	var mm: Dictionary = no_15["masmorras"]
	for campo: String in antes["masmorras"]["partida"]:
		igual(var_to_str(mm["partida"][campo]).trim_suffix(".0"), var_to_str(antes["masmorras"]["partida"][campo]).trim_suffix(".0"), "partida: %s" % campo)
	igual([int(mm["vitorias"]["galeria"]), int(mm["firmeza"]), mm["ultima_regra"], mm["guardadas"], mm["ultima"]], [2, 10, "pressa", {}, ""], "o resto")
	for torto: Variant in [null, 3, [1], {"galeria": 2}, {"nao_ha": {"qual": "nao_ha"}}, {"galeria": {"qual": "adegas"}}, {"galeria": {"qual": "galeria", "bau": true}}]:
		igual(Heroi._masmorras_de({"guardadas": torto})["guardadas"], {}, "guardada torta: %s" % [torto])


# --- o que se lê ---

func teste_missoes_mapa_e_entrada_dizem_qual() -> void:
	await _abrir()
	j.heroi.nivel = 8
	m = j.atividades.masmorra
	var meta := func() -> Dictionary: return Metas._masmorra(j)
	igual([meta.call()["nome"], meta.call()["leva"]], ["Vencer a Galeria da Pedreira", "masmorra"], "as duas por estrear: a primeira")
	j.heroi.masmorras["vitorias"]["galeria"] = 1
	j.heroi.masmorras["ultima"] = "galeria"
	igual([meta.call()["nome"], meta.call()["leva"], Masmorra.do_sinal(meta.call()["leva"])], ["Vencer as Adegas de Vilar", "masmorra:adegas", "adegas"], "nas Adegas a Lendária está a 1")
	j.heroi.masmorras["vitorias"]["adegas"] = 1
	j.heroi.masmorras["ultima"] = "adegas"
	igual(meta.call()["masmorra"], "galeria", "empatadas: a que não fez por último")
	j.heroi.masmorras["vitorias"]["adegas"] = 2
	igual(meta.call()["masmorra"], "adegas", "a da Lendária mais perto")
	confere(Metas.cumprida(j, {"id": "", "qual": "masmorra", "masmorra": "adegas", "alvo": 1}) and not Metas.cumprida(j, {"id": "", "qual": "masmorra", "masmorra": "galeria", "alvo": 1}), "cada meta conta as suas vitórias")
	var mapa := TextosDaMasmorra.no_mapa(m)
	igual([mapa.keys(), mapa["carvoaria_do_cepo"]["nome"], mapa["pedreira_da_ponte"]["nome"]], [["pedreira_da_ponte", "carvoaria_do_cepo"], "Adegas de Vilar", "Galeria da Pedreira"], "cada lugar com a sua")
	igual([mapa["carvoaria_do_cepo"]["linhas"][1][1], mapa["pedreira_da_ponte"]["linhas"][1][1]], ["Lendária daqui a 2 vitórias", "Lendária daqui a 3 vitórias"], "e com a conta dela")
	j.heroi.nivel = 7
	igual(TextosDaMasmorra.no_mapa(m).keys(), ["pedreira_da_ponte"], "antes do 8, só a Galeria")
	await _fechar()


# --- a planta ---

func teste_planta_das_adegas_cabe_e_liga() -> void:
	for ordem in SorteDaMasmorra.ORDENS.size():
		for espelho: bool in [false, true]:
			for listas: int in [0, 31]:
				_ver_a_planta(Galeria.cavar("adegas", Vector2(380, 240), 7 + ordem, {"ordem": ordem, "espelho": espelho, "listas": listas}))


# --- a pipa parada ---

## Empurra a pipa `i` andando contra ela, deste lado, e espera que ela acabe. Devolve quanto demorou a pôr-se a andar.
func _empurrar(i: int, de: Vector2) -> float:
	var q: Dictionary = m.agora.pipas.paradas[i]
	j.frade.position = Regiao.em3((q["c"] as Vector2) + de.normalized() * 1.25)
	var s := 0.0
	while q["como"] == PipasDaMasmorra.Parada.DE_PE and s < 1.5:
		j.frade.direcao = Regiao.em3(-de.normalized())
		await _passos(1)
		s += 1.0 / 60.0
	j.frade.direcao = Vector3.ZERO
	return s


func teste_empurrar_a_pipa_rola_para_longe_e_acorda() -> void:
	await _na_sala(0)
	await _pisar_a_sala()
	var pp := m.agora.pipas
	igual(pp.paradas.size(), 3, "três na Rampa")
	var q: Dictionary = pp.paradas[0]
	var c: Vector2 = q["c"]
	confere(not j.terreno.livre(Regiao.em3(c), 0.3), "parada, fecha o chão")
	igual(m.tranqueira(Regiao.em3(c), 5.0), {}, "e os lacaios não a veem como coisa de partir")
	# o grupo que dorme em (-7, 8.5) está na linha do sítio de onde se chega
	var grupo := Vector2(Regiao.em3(m.galeria.na_sala(0, -7, 8.5)).x, Regiao.em3(m.galeria.na_sala(0, -7, 8.5)).z)
	confere(m.bandos().all(func(b: Bando) -> bool: return b.fase != Bando.Fase.ACORDADO), "ninguém acordou ainda")
	var vida := j.frade.vida
	var s := await _empurrar(0, c - grupo)
	confere(s >= 0.24 and s < 0.6, "um quarto de segundo: %.2f" % s)
	confere(await _ate(func() -> bool: return q["como"] == PipasDaMasmorra.Parada.FOI, 4.0), "rebentou")
	confere(j.terreno.livre(Regiao.em3(c), 0.3), "e o chão abriu")
	confere((q["c"] as Vector2).distance_to(c) > 3.0 and ((q["c"] as Vector2) - c).normalized().dot((grupo - c).normalized()) > 0.97, "a direito para longe dele: %s" % [(q["c"] as Vector2) - c])
	confere(pp.acertos >= 2, "apanhou gente: %d" % pp.acertos)
	confere(j.frade.vida == vida, "e a ele não")
	await _passos(30)
	confere(m.bandos().any(func(b: Bando) -> bool: return b.fase == Bando.Fase.ACORDADO), "e abriu a luta")
	q = pp.paradas[2]
	c = q["c"]
	# passar rente não a empurra
	j.frade.position = Regiao.em3(c + Vector2(0, 1.1))
	for i in 40:
		j.frade.direcao = Vector3.RIGHT
		j.frade.position = Regiao.em3(c + Vector2(0, 1.1))
		await _passos(1)
	igual(q["como"], PipasDaMasmorra.Parada.DE_PE, "rente, não")
	await _fechar()


func teste_quem_a_pipa_apanha_tropeca_e_o_vinho_prende() -> void:
	await _na_sala(0)
	await _pisar_a_sala()
	m.bandos().clear()
	_ninguem()
	var pp := m.agora.pipas
	var q: Dictionary = pp.paradas[2]
	var onde: Vector2 = q["c"]
	var comum := _boneco("ajudante", Regiao.em3(onde + Vector2(0.3, -2.5)))
	var chefe := _boneco("domingos", Regiao.em3(onde + Vector2(-0.3, -4.0)))
	var fora := _boneco("ajudante", Regiao.em3(onde + Vector2(3.5, -2.5)))
	for c: Campones in [comum, chefe, fora]:
		c.vida_maxima = 9000
		c.vida = 9000
	var lacaio := j.lacaios[0]
	j.frade.position = Regiao.em3(onde + Vector2(0, 2.5))
	await _passos(1)
	var antes := lacaio.vida
	pp.tocar(Regiao.em3(onde + Vector2(0, 1.0)), 0.6)
	igual(q["como"], PipasDaMasmorra.Parada.TREME, "um golpe também a empurra")
	var de_x := comum.position.x
	var tropecou := [false, false]
	while q["como"] != PipasDaMasmorra.Parada.FOI:
		lacaio.position = Regiao.em3(q["c"])
		await _passos(1)
		tropecou[0] = tropecou[0] or comum.estado == Campones.Estado.TROPECA
		tropecou[1] = tropecou[1] or chefe.estado == Campones.Estado.TROPECA
	var esperado := roundi(40 * m.agora.forca_do_dano())
	confere(9000 - comum.vida >= esperado and 9000 - comum.vida < esperado * 2, "o comum levou um golpe: %d de %d" % [9000 - comum.vida, esperado])
	confere(chefe.vida < 9000 and 9000 - chefe.vida < esperado * 2, "o chefe também, uma vez: %d" % (9000 - chefe.vida))
	igual(tropecou, [true, false], "tropeça o comum, e o chefe não")
	confere(comum.position.x - de_x > 0.5, "foi para o lado: %.2f" % (comum.position.x - de_x))
	igual(fora.vida, 9000, "quem está ao lado não leva nada")
	igual(lacaio.vida, antes, "nem os dele")
	comum.position = Regiao.em3(q["c"])
	fora.position = Regiao.em3((q["c"] as Vector2) + Vector2(4, 0))
	await _passos(20)
	confere(comum.estados.esta("lentidao") and not fora.estados.esta("lentidao"), "no vinho anda devagar")
	igual(pp.vinhos.size(), 1, "uma poça")
	await _passos(60 * 5)
	igual(pp.vinhos.size(), 0, "que seca")
	await _fechar()


## Critério 9: cem empurrões, de todos os lados.
func teste_cem_empurroes() -> void:
	await _na_sala(0, {"vale": false})
	await _pisar_a_sala()
	m.bandos().clear()
	var pp := m.agora.pipas
	var caixa: Rect2 = m.galeria.salas[0]["caixa"]
	var vida := j.frade.vida
	var rebentaram := 0
	var fora := 0
	for k in 100:
		for l in j.lacaios:
			l.vida = l.vida_maxima
		if k % 3 == 0:
			pp.largar()
			pp.preparar()
		var q: Dictionary = pp.paradas[k % 3]
		j.frade.position = Regiao.em3((q["c"] as Vector2) + Vector2.RIGHT.rotated(TAU * k * 0.381966) * 1.6)
		pp._empurrar(q)
		for i in 60 * 4:
			if q["como"] == PipasDaMasmorra.Parada.FOI:
				break
			j.frade.position = Regiao.em3(q["c"])  # em cima dela
			pp.passo(1.0 / 60.0)
			fora += int(not caixa.grow(-0.3).has_point(q["c"]))
		rebentaram += int(q["como"] == PipasDaMasmorra.Parada.FOI)
	igual([rebentaram, fora, j.frade.vida], [100, 0, vida], "rebentam todas, nenhuma sai, a ele nunca")
	confere(j.lacaios.all(func(l: Lacaio) -> bool: return l.vida == l.vida_maxima), "nem aos dele")
	await _fechar()


func teste_cair_repoe_as_pipas() -> void:
	await _na_sala(0)
	await _pisar_a_sala()
	var c: Vector2 = m.agora.pipas.paradas[1]["c"]
	m.agora.pipas._empurrar(m.agora.pipas.paradas[1])
	await _passos(30)
	j._voltar_a_sala()
	await _passos(2)
	confere(m.agora.pipas.paradas.all(func(q: Dictionary) -> bool: return q["como"] == PipasDaMasmorra.Parada.DE_PE) and not j.terreno.livre(Regiao.em3(c), 0.3), "todas de volta")
	await _fechar()


func teste_ninguem_dorme_dentro_de_uma_pipa() -> void:
	await _abrir()
	await vale_todo()
	m = j.atividades.masmorra
	for listas: int in [0, 31]:
		for sala in Dados.tabela("masmorras")["adegas"]["salas"].size():
			j._masmorra_pedida = "adegas"
			m.escolher("adegas")
			m.cavar()
			m.partida().merge({"sala": sala, "ordem": 0, "espelho": listas > 0, "listas": listas}, true)
			j._entrar_na_masmorra()
			await _passos(1)
			for b in m.bandos():
				for q in b.membros:
					confere(j.terreno.livre(Regiao.em3(q["c"]), 0.3), "sala %d: posto de %s em %s" % [sala, q["tipo"], q["c"]])
			j._sair_da_masmorra()
	await _fechar()


# --- a pipa solta ---

## Na Ladeira (`n`), sozinho, com a sala começada e uma pessoa longe que não morre nem ataca, para haver luta.
func _na_ladeira() -> Campones:
	await _na_sala(_qual_sala("ladeira"), {"vale": false})
	await _pisar_a_sala()
	m.bandos().clear()
	m.agora.fila.clear()
	_ninguem()
	for l in j.lacaios.duplicate():
		l.queue_free()
	j.lacaios.clear()
	var longe := _boneco("ajudante", m.centro_da_sala() + Vector3(-10, 0, -8))
	longe.vida = 99999
	longe.vida_maxima = 99999
	for k in 20:
		var outro := _boneco("ajudante", m.centro_da_sala() + Vector3(-9 + k * 0.4, 0, -7.5))
		outro.vida = 99999
	(j.frade as Frade).protegido = false
	return longe


## Ninguém em cena, e um bando que dorme longe para a sala não acabar.
func _ninguem() -> void:
	for c: Campones in j.camponeses.duplicate():
		c.queue_free()
	j.camponeses.clear()
	var b := m.agora.novo_bando("so_para_a_sala_nao_acabar", Vector2(m.centro_da_sala().x, m.centro_da_sala().z))
	for i in 12:
		b.por("ajudante", Vector2(b.posto.x, b.posto.z))
	b.fase = Bando.Fase.DORMINDO
	m.bandos().append(b)


func _qual_sala(id: String) -> int:
	var salas: Array = Dados.tabela("masmorras")["adegas"]["salas"]
	return range(salas.size()).filter(func(i: int) -> bool: return salas[i]["id"] == id)[0]


func _curar() -> void:
	j.frade.vida = j.frade.vida_maxima


## Critério 8: parado na faixa leva uma; quem anda ao ver o aviso, do meio da faixa, não leva nenhuma.
func teste_a_solta_fere_uma_vez_e_de_quem_anda_nenhuma() -> void:
	await _na_ladeira()
	var pp := m.agora.pipas
	var z := pp.na_faixa_z()
	var lados := {}
	var avisos: Array[float] = []
	for vez in 23:
		var anda := vez >= 3
		j.frade.position = Vector3(m.centro_da_sala().x + (vez % 5 - 2) * 3.0, 0, z)
		_curar()
		var antes := pp.nele
		confere(await _ate(func() -> bool:
			j.frade.position = Vector3(j.frade.position.x, 0, z)
			return not pp.solta.is_empty(), 12.0), "veio a %d" % vez)
		avisos.append(pp.solta["aviso"])
		lados[pp.solta["lado"]] = int(lados.get(pp.solta["lado"], 0)) + 1
		await _passos(18)  # o tempo de a ver
		while not pp.solta.is_empty():
			j.frade.direcao = Vector3.BACK if anda and absf(j.frade.position.z - z) < 1.2 else Vector3.ZERO
			await _passos(1)
		j.frade.direcao = Vector3.ZERO
		if anda:
			igual(pp.nele - antes, 0, "a andar, nenhuma (%d)" % vez)
		else:
			igual(pp.nele - antes, 1, "parado, uma (%d)" % vez)
			confere(j.frade.vida > j.frade.vida_maxima * 0.5 and j.frade.vida < j.frade.vida_maxima, "dói e não mata: %d de %d" % [j.frade.vida, j.frade.vida_maxima])
	igual(avisos.slice(0, 3), [2.0, 1.2, 1.2], "a primeira avisa 2 s")
	confere(absi(int(lados.get(1.0, 0)) - int(lados.get(-1.0, 0))) <= 1, "ora de um lado, ora do outro: %s" % lados)
	await _fechar()


func teste_a_solta_fere_todos_e_espera_por_quem_entra() -> void:
	await _na_ladeira()
	var pp := m.agora.pipas
	var z := pp.na_faixa_z()
	var c := _boneco("ajudante", Vector3(m.centro_da_sala().x, 0, z))
	c.vida_maxima = 9000
	c.vida = 9000
	j.nascer_do_marco(Vector3(m.centro_da_sala().x + 2, 0, z))
	var l := j.lacaios[-1]
	l.pronto = true
	l.vida_maxima = 9000
	l.vida = 9000
	j.frade.position = m.entra()
	await _ate(func() -> bool: return pp.rolando(), 12.0)
	while not pp.solta.is_empty():
		if c.vida == 9000:
			c.position = Vector3(m.centro_da_sala().x, 0, z)
		if l.vida == 9000:
			l.position = Vector3(m.centro_da_sala().x + 2, 0, z)
		await _passos(1)
	confere(c.vida < 9000 and l.vida < 9000 and l.vida >= 9000 - 60, "apanha os outros e os dele: %d %d" % [c.vida, l.vida])
	# com alguém a entrar pela boca, não sai
	var boca: Vector3 = (m.agora.planta["bocas"] as Array[Vector3])[0]
	for i in 60 * 10:
		c.position = boca
		await _passos(1)
		if not pp.solta.is_empty():
			break
	confere(pp.solta.is_empty(), "espera por quem entra")
	c.queue_free()
	j.camponeses.erase(c)
	confere(await _ate(func() -> bool: return not pp.solta.is_empty(), 2.0), "e sai logo que a boca fica livre")
	await _fechar()


func teste_sem_luta_nao_ha_solta() -> void:
	await _na_ladeira()
	_ninguem()
	var pp := m.agora.pipas
	await _passos(60 * 12)
	igual(pp.soltas, 0, "nenhuma")
	await _fechar()


# --- Os Três Tonéis ---

func teste_toneis_esvaziam_ao_pe_e_sair_pausa() -> void:
	await _na_sala(_qual_sala("toneis"))
	var s := m.agora as SalaDosToneis
	await _pisar_a_sala()
	igual([s.toneis.size(), s.secos(), s.fila.size()], [3, 0, 0], "três cheios")
	confere(not j.terreno.livre(s.toneis[1]["c"], 0.3), "são sólidos")
	var ao_pe := (s.toneis[1]["c"] as Vector3) + Vector3(0, 0, 2.5)
	j.lacaios[0].position = s.toneis[2]["c"] + Vector3(0, 0, 1.5)
	for i in 60 * 7:
		j.frade.position = ao_pe
		await _passos(1)
	confere(absf(float(s.toneis[1]["t"]) - 7.0) < 0.2 and float(s.toneis[2]["t"]) == 0.0, "sete segundos dele, e o lacaio não conta: %s" % [s.toneis])
	igual(s.toneis[1]["chamou"], 1, "ao começar, um grupo")
	for i in 120:
		j.frade.position = m.entra()
		await _passos(1)
	confere(absf(float(s.toneis[1]["t"]) - 7.0) < 0.2, "longe, pausa e não perde")
	for i in 60 * 2:
		j.frade.position = ao_pe
		await _passos(1)
	igual(s.toneis[1]["chamou"], 2, "aos oito, o segundo")
	for i in 60 * 8:
		j.frade.position = ao_pe
		await _passos(1)
	igual(s.secos(), 1, "seco aos 16: %s" % s.frase())
	confere(not s.feita() and s.restam() + s.por_vir() > 20, "e há quem acabar: %d" % (s.restam() + s.por_vir()))
	j._voltar_a_sala()
	await _passos(2)
	igual((m.agora as SalaDosToneis).secos(), 0, "caiu: a sala recomeça")
	await _fechar()


func teste_toneis_acaba_quando_cai_quem_entrou() -> void:
	await _na_sala(_qual_sala("toneis"))
	await _pisar_a_sala()
	var s := m.agora as SalaDosToneis
	igual(await _limpar_a_sala(200.0), true, "acaba: %s" % m.frase())
	igual(s.secos(), 3, "com os três secos")
	await _fechar()


# --- Corredor das Chaves ---

func teste_a_chave_corre_em_roda_para_longe_dele() -> void:
	await _na_sala(_qual_sala("chaves"), {"vale": false})
	await _pisar_a_sala()
	var s := m.agora as SalaDasChaves
	confere(await _ate(func() -> bool: return is_instance_valid(s.corredora), 6.0), "entrou a primeira")
	var c := s.corredora
	var r: Dictionary = s.regra["chaves"]
	var cheia := int(r["vida"])
	igual([c.tipo, c.vida], ["vizinha", cheia], "uma Vizinha com a vida da regra")
	confere(s.coisas().any(func(q: Dictionary) -> bool: return q["que"] == "chave" and q["ha"]), "com o feixe")
	var batia := [0]
	var visitou := {}
	var rapida := 0.0
	var antes := c.position
	for i in 60 * 18:  # já cansada a meio
		j.frade.position = m.entra()
		await _passos(1)
		visitou[s._para] = true
		rapida = maxf(rapida, c.position.distance_to(antes) * 60.0)
		antes = c.position
		batia[0] += int(c.golpeando())
	confere(visitou.size() >= 3, "corre de ponto em ponto: %s" % [visitou.keys()])
	igual(batia[0], 0, "não ataca")
	confere(rapida <= 2.9, "nunca mais depressa do que ele: %.2f" % rapida)
	await _passos(60 * 4)
	confere(is_equal_approx(s._velocidade(), float(r["velocidade"]) * float(r["cansada_vezes"])) and float(r["cansa_a_s"]) < 20.0, "cansa-se: %.2f" % s._velocidade())
	# um golpe que não a mata: tropeça, e continua com a vida que tinha
	c.apanhar(30, j.frade)
	await _passos(3)
	igual(c.vida, cheia - 30, "fica com o que tinha")
	confere(await _ate(func() -> bool: return c.estado == Campones.Estado.CORRE, 6.0) and c.vida == cheia - 30, "levanta-se e corre: %d" % c.vida)
	confere(s.restam() == m.bandos().reduce(func(t: int, b: Bando) -> int: return t + (b.restam() if b.fase != Bando.Fase.VENCIDO else 0), 0) - 1, "não conta para os últimos")
	await _matar([c])
	await _passos(2)
	igual(s.apanhadas, 1, "caiu, e a chave conta logo")
	confere(s.frase().contains("1 de 3"), s.frase())
	await _fechar()


func teste_chaves_acaba_e_cada_uma_vem_a_seu_tempo() -> void:
	await _na_sala(_qual_sala("chaves"))
	await _pisar_a_sala()
	var s := m.agora as SalaDasChaves
	igual(await _limpar_a_sala(260.0), true, "acaba: %s" % m.frase())
	igual([s.apanhadas, s.duraram.size()], [3, 3], "as três")
	await _fechar()


# --- o chefe e o baú ---

func teste_o_cepo_e_a_restolha() -> void:
	await _na_sala(4)
	var s := m.agora as SalaDaAdega
	await _passos(3)
	var cepo := s.chefe()
	var dela: Campones = j.camponeses.filter(func(c: Campones) -> bool: return c.tipo == "constanca")[0]
	confere(absf(cepo.vida_maxima / float(dela.vida_maxima) - 4.0) < 0.1 and cepo.vida_maxima > 2400 and cepo.vida_maxima < 3000, "ele quatro vezes a vida dela: %d e %d" % [cepo.vida_maxima, dela.vida_maxima])
	await _pisar_a_sala()
	# uma pipa abre-o; outra logo a seguir, não
	var q: Dictionary = s.pipas.paradas[0]
	s.pipas._apanhar(Vector2(cepo.position.x - 1, cepo.position.z), Vector2(cepo.position.x, cepo.position.z), q["feridos"], false)
	confere(cepo.exposto() and s.acertos == 1 and s.frase() == "Está aberto: bata!", "descoberto: %s" % s.frase())
	s.pipas._apanhar(Vector2(cepo.position.x - 1, cepo.position.z), Vector2(cepo.position.x, cepo.position.z), {}, false)
	igual(s.acertos, 1, "a segunda não conta")
	var aberto := 0
	while cepo.exposto() and aberto < 600:
		await _passos(1)
		aberto += 1
	confere(aberto >= 410 and aberto <= 425, "sete segundos: %d" % aberto)
	# uma pedra da regra da vez não o abre
	s._descanso = 0.0
	igual([s._apanha_com_a_pedra(cepo), cepo.exposto(), s.da_pedra()], [true, false, {}], "a pedra não o abre, e sem a regra não cai")
	# aos 50% chama oito, uma vez
	var antes := s.restam()
	cepo.estados.tem.clear()
	cepo.vida = cepo.vida_maxima / 2 + 1
	cepo.apanhar(5, j.frade)
	confere(await _ate(func() -> bool: return s.restam() >= antes + m.gente(8), 8.0), "chamou oito: %d e %d" % [antes, s.restam()])
	# cai ele: ela bate mais seguido, a seta vai para ela, e a sala não acabou
	var pausa := dela.pausa_vezes
	await _matar([cepo])
	await _passos(3)
	igual(dela.pausa_vezes, pausa * 0.5, "ela enfurece")
	await _matar(j.camponeses.filter(func(c: Campones) -> bool: return c.tipo != "constanca"))
	confere(not s.feita() and s.frase() == "Falta a Restolha", "falta ela: %s" % s.frase())
	confere(await _ate(func() -> bool:
		for c: Campones in j.camponeses.duplicate():
			if c.tipo != "constanca" and c.vivo():
				c.apanhar(9999999, j.frade)
		return s.restam() == 1, 12.0), "só ela: %d" % s.restam())
	confere(m.alvo().distance_to(dela.position) < 0.5, "a seta aponta para ela")
	await _fechar()


## Critério 11: o que o baú dá é do lado do chefe, nas duas.
func teste_a_lendaria_e_a_rara_sao_do_lado_do_chefe() -> void:
	await _abrir()
	await vale_todo()
	m = j.atividades.masmorra
	for par: Array in [["galeria", ["arma", "cabeca", "bracos"]], ["adegas", ["peito", "pernas", "pes"]]]:
		m.escolher(par[0])
		var raras := {}
		for k in 40:
			j.heroi.bolsa.clear()
			j.heroi.bau.clear()
			j.despojos.pendente = {}
			j.despojos_da_masmorra(m.premio(), 3, k % 4 == 0)
			confere(j.heroi.bolsa.size() == 1 and j.heroi.bolsa[0]["encaixe"] in par[1] and j.heroi.bolsa[0]["raridade"] in ["raro", "lendario"], "%s: Rara %s" % [par[0], j.heroi.bolsa.map(func(q: Dictionary) -> String: return q["encaixe"] + " " + q["raridade"])])
			raras[j.heroi.bolsa[0]["encaixe"]] = true
			if k % 4 == 0:
				var tres: Array = j.despojos.pendente["itens"]
				confere(tres.size() == 3 and tres.all(func(q: Dictionary) -> bool: return q["encaixe"] in par[1]), "%s: Lendárias %s" % [par[0], tres.map(func(q: Dictionary) -> String: return q["encaixe"])])
		igual(raras.size(), 3, "%s: os três encaixes saem" % par[0])
	j.despojos.pendente = {}
	await _fechar()


## Critério 4: nada depende de pipa.
func teste_sem_pipas_as_cinco_salas_acabam() -> void:
	for n in 5:
		await _na_sala(n)
		m.agora.pipas.largar()
		m.agora.regra.erase("solta")
		await _pisar_a_sala()
		var acabou := await _limpar_a_sala(240.0)
		confere(acabou, "sala %d acaba sem pipas: %s" % [n + 1, m.frase() if m.andando() else ""])
		await _fechar()


func teste_partida_inteira_das_adegas() -> void:
	await _na_galeria()
	while m.andando():
		await _pisar_a_sala()
		if not await _limpar_a_sala(260.0):
			confere(false, "a sala %d não acabou: %s" % [m.sala + 1, m.frase()])
			break
		if m.fase == Masmorra.Fase.VITORIA:
			igual(m.frase(), "As adegas são suas", "vencida")
			await _ate(func() -> bool: return not m.andando(), 6.0)
	igual([m.vitorias("adegas"), m.vitorias("galeria"), m.deve()], [1, 0, true], "conta para as Adegas")
	confere(j.despojos.pendente.has("itens"), "e a primeira dá Lendária")
	await _fechar()


## Critério 3: 36 combinações (ordem, espelho, listas A, B e misturadas), cada uma com um dos três tetos do aparelho, até ao baú.
func _as_seis_de(ordem: int) -> void:
	var k := 0
	for espelho: bool in [false, true]:
		for listas: int in [0, 31, 10 + ordem]:
			await _na_sala(0, {"partida": {"ordem": ordem, "espelho": espelho, "listas": listas}})
			j.horda.ritmo.por_teto([40, 24, 14][(k + ordem) % 3])
			while m.andando() and m.fase != Masmorra.Fase.VITORIA:
				await _pisar_a_sala()
				if not await _limpar_a_sala(260.0):
					confere(false, "ordem %d, espelho %s, listas %d: a sala %d não acabou: %s" % [ordem, espelho, listas, m.sala + 1, m.frase()])
					break
			await _ate(func() -> bool: return not m.andando(), 8.0)
			igual(m.vitorias("adegas"), 1, "ordem %d, espelho %s, listas %d: vencida" % [ordem, espelho, listas])
			await _fechar()
			k += 1


func teste_combinacoes_0() -> void:
	await _as_seis_de(0)


func teste_combinacoes_1() -> void:
	await _as_seis_de(1)


func teste_combinacoes_2() -> void:
	await _as_seis_de(2)


func teste_combinacoes_3() -> void:
	await _as_seis_de(3)


func teste_combinacoes_4() -> void:
	await _as_seis_de(4)


func teste_combinacoes_5() -> void:
	await _as_seis_de(5)


## Critério 3: 200 sementes, sem luta. Com as pipas no sítio, chega-se da porta a cada entrada, boca, grupo, tonel e ponto da chave.
func teste_duzentas_sementes() -> void:
	var sorte := RandomNumberGenerator.new()
	sorte.seed = 200
	var maus := 0
	var vistos := 0
	for k in 200:
		var g := Galeria.cavar("adegas", Vector2(380, 240), sorte.randi() & 0xffffff, {"ordem": k % 6, "espelho": k % 2 == 0, "listas": sorte.randi() % 32})
		for p in g.portas:
			if p["id"] != "sul_0":
				g.terreno.abrir(p["id"])
		var marcas := g.terreno.alcance(g.salas[0]["entra"], true)
		for s in g.salas:
			var r: Dictionary = s["regra"]
			var pontos: Array = [s["entra"]] + s["bocas"]
			for q: Array in r["grupos"]:
				pontos.append(Regiao.em3(g.na_sala(s["n"], q[2], q[3])))
			for q: Array in r.get("toneis", {}).get("onde", []) + r.get("chaves", {}).get("pontos", []):
				pontos.append(Regiao.em3(g.na_sala(s["n"], q[0], q[1])))
			for o: Vector3 in pontos:
				vistos += 1
				var chega := g.terreno.alcancado(marcas, o)
				for v: Vector3 in [Vector3(1.4, 0, 0), Vector3(-1.4, 0, 0), Vector3(0, 0, 1.4), Vector3(0, 0, -1.4)]:
					chega = chega or r.has("toneis") and g.terreno.alcancado(marcas, o + v)  # ao tonel chega-se ao pé
				if not chega:
					maus += 1
					if maus < 6:
						confere(false, "semente %d, sala %s: não se chega a %s" % [k, s["id"], o])
	confere(maus == 0 and vistos > 200 * 20, "%d de %d pontos por alcançar" % [maus, vistos])


## As três regras da vez valem aqui como lá.
func teste_as_regras_da_vez() -> void:
	await _na_sala(0, {"partida": {"regras": []}})
	var passo := j.camponeses.map(func(c: Campones) -> float: return c.velocidade)
	await _fechar()
	await _na_sala(0, {"partida": {"regras": ["gente_de_mando", "pressa"]}})
	var agora := j.camponeses.map(func(c: Campones) -> float: return c.velocidade)
	confere(passo.size() == agora.size() and range(passo.size()).all(func(i: int) -> bool: return is_equal_approx(agora[i], passo[i] * 1.15)), "com pressa andam 15% mais")
	igual(m.elites_em(0), 1, "com gente de mando a Rampa tem uma elite")
	await _fechar()
	for n: int in [_qual_sala("rampa"), _qual_sala("adega")]:
		await _na_sala(n, {"partida": {"regras": ["pedra_solta"]}})
		await _pisar_a_sala()
		for b in m.bandos():
			b.perceber(true)
		confere(await _ate(func() -> bool: return not m.pedra().is_empty(), 15.0), "na sala %d cai pedra" % n)
		await _fechar()
