extends CasoDeMasmorra
## A Cisterna de Pedralva (masmorras.md, parte 9): a água e as rodas, o Tanque, as Três Comportas, os Braseiros e a Maré, e
## o que muda para quem já tinha um jogo salvo antes de ela existir.


func _init() -> void:
	qual = "cisterna"


func m_dados() -> Dictionary:
	return Dados.tabela("masmorras")["cisterna"]


func _sala_de(id: String) -> int:
	return (m_dados()["salas"] as Array).find_custom(func(s: Dictionary) -> bool: return s["id"] == id)


## Ninguém em cena, e uma vaga por entrar, para a sala não se dar por vencida.
func _ninguem() -> void:
	m.agora.fila = [["feira", 1]]
	for b in m.bandos():
		b.dar_por_vencido()


func _roda(i := 0) -> Vector3:
	return Regiao.em3(m.agora.agua.rodas[i]["c"])


## Anda contra esta roda, vindo do sul, até ela girar. Devolve quantos segundos levou.
func _girar_a_andar(i := 0, de := Vector3(0, 0, 0.75)) -> float:
	var a := m.agora.agua
	j.frade.position = _roda(i) + de
	var s := 0.0
	while a.pares[a.rodas[i]["par"]]["como"] == AguaDaMasmorra.Roda.PARADA and s < 2.0:
		j.frade.direcao = -de.normalized()
		await _passos(1)
		s += 1.0 / 60.0
	j.frade.direcao = Vector3.ZERO
	return s


func _longe() -> void:
	j.frade.position = m.entra()
	for l: Lacaio in j.lacaios:
		l.position = m.entra()


func _no_meio(tanque: int) -> Vector3:
	return Regiao.em3((m.agora.agua.tanques[tanque]["caixa"] as Rect2).get_center())


# --- a entrada ---

func teste_escondida_nao_existe_e_aberta_esta_em_todo_o_lado() -> void:
	await _abrir()
	j.heroi.nivel = 30
	m = j.atividades.masmorra
	m_dados()["escondida"] = true  # o campo continua a servir para a próxima que se construa
	confere("cisterna" not in Masmorra.todas() and m.a_melhor() != "cisterna", "escondida, não está na lista de que saem o Mapa, Missões, a boca e os sinais")
	m.escolher("cisterna")
	igual(m.qual, "galeria", "nem se escolhe")
	m_dados().erase("escondida")
	igual(Masmorra.todas(), ["galeria", "adegas", "celeiro", "cisterna"] as Array[String], "as quatro, e ela no fim: a primeira da lista tem o sinal sem nome")
	igual([Masmorra.sinal_de("cisterna"), Masmorra.do_sinal("masmorra:cisterna")], ["masmorra:cisterna", "cisterna"], "o sinal vai e volta")
	await _fechar()


func teste_missoes_e_mapa_dizem_a_cisterna() -> void:
	await _abrir()
	m = j.atividades.masmorra
	for q: String in ["galeria", "adegas", "celeiro"]:
		j.heroi.masmorras["vitorias"][q] = 1
	j.heroi.nivel = 11
	confere(not TextosDaMasmorra.no_mapa(m).has("arraial_da_vigia") and Metas._masmorra(j)["masmorra"] != qual, "no 11 ainda não")
	j.heroi.nivel = 12
	var meta := Metas._masmorra(j)
	igual([meta["nome"], meta["leva"], meta["botao"], meta["feitos"], meta["de"]], ["Vencer a Cisterna de Pedralva", "masmorra:cisterna", "Jogar", 0, 1], "a folha de Missões")
	var mapa: Dictionary = TextosDaMasmorra.no_mapa(m)
	igual(mapa.size(), 4, "uma marca por masmorra, cada uma no seu lugar")
	var dela_no_mapa: Dictionary = mapa["arraial_da_vigia"]
	igual([dela_no_mapa["nome"], dela_no_mapa["regras"], dela_no_mapa["linhas"][1][1]], ["Cisterna de Pedralva", [], "1 Lendária: poder que você não tem"], "o cartão do Mapa; na primeira visita não há regra da vez")
	j.heroi.masmorras["vitorias"][qual] = 1
	j.heroi.masmorras["ultima"] = qual
	igual(TextosDaMasmorra.no_mapa(m)["arraial_da_vigia"]["linhas"][1][1], "Lendária daqui a 3 vitórias", "vencida, a conta recomeça")
	confere(Metas.cumprida(j, meta), "e a missão cumpre-se")
	await _fechar()


# --- quem já tinha um jogo salvo ---

## O mesmo herói com a Cisterna ainda escondida, e depois com ela aberta: nada do que era dele muda.
func teste_jogo_salvo_antes_dela_abre_e_fica_igual() -> void:
	var d := Guardar.migrar(JSON.parse_string(FileAccess.get_file_as_string("res://testes/salvo_v9_2a.json")))
	var h: Dictionary = (d["herois"] as Dictionary).values()[0]
	h["nivel"] = 14
	h["masmorras"] = {"vitorias": {"galeria": 4.0, "adegas": 2.0, "celeiro": 1.0}, "firmeza": 10.0, "ultima_regra": "pressa", "ultima_ordem": 3.0, "ultima": "adegas",
		"partida": {"qual": "celeiro", "semente": 77.0, "regras": ["pedra_solta"], "sala": 3.0, "quedas": 1.0, "quedas_aqui": 0.0, "ofereceu": false, "ordem": 4.0, "espelho": true, "listas": 9.0, "pagos": ["a:1"], "bau": false, "pontos": 0.0},
		"guardadas": {"galeria": {"qual": "galeria", "semente": 5.0, "regras": ["pressa"], "sala": 2.0, "quedas": 0.0, "ordem": 1.0, "espelho": false, "listas": 3.0, "pagos": [], "bau": false}}}
	var texto := JSON.stringify(d)
	var viu := []
	for escondida: bool in [true, false]:
		if escondida:
			m_dados()["escondida"] = true
		else:
			m_dados().erase("escondida")
		await _abrir({"salvo": Guardar.migrar(JSON.parse_string(texto))})
		m = j.atividades.masmorra
		igual([m.qual, j.heroi.nivel, j.frade.position.distance_to(m.frente()) < 2.0], ["celeiro", 14, true], "abre à boca da que tinha a meio")
		viu.append(JSON.stringify([j.heroi.masmorras, j.regiao.assinatura(), m.regras("galeria"), m.regras("adegas"), m.faltam_para_a_lendaria("galeria"), m.faltam_para_a_lendaria("adegas"), m.faltam_para_a_lendaria("celeiro")]))
		if not escondida:
			igual([m.aberta(qual), m.vitorias(qual), m.partida(qual), m.regras(qual)], [true, 0, {}, []], "a Cisterna está aberta e por estrear")
			igual(Metas._masmorra(j)["masmorra"], qual, "e passa a ser a de Missões: a Lendária está a uma vitória, e dá o poder que lhe falta")
			j._masmorra_pedida = qual  # entrar nela não perde as outras duas
			m.escolher(qual)
			j._entrar_na_masmorra()
			await _passos(2)
			igual([m.qual, int(m.partida("celeiro")["sala"]), int(m.partida("galeria")["sala"])], [qual, 3, 2], "as duas que tinha a meio esperam por ele")
			var de_novo: Dictionary = JSON.parse_string(JSON.stringify(j.to_dict()))
			await _fechar()
			await _abrir({"salvo": de_novo})
			m = j.atividades.masmorra
			igual([m.qual, int(m.partida("celeiro")["sala"]), int(m.partida("galeria")["sala"])], [qual, 3, 2], "e gravar e abrir lá dentro também")
		await _fechar()
	igual(viu[1], viu[0], "vitórias, partidas, vale, regras e contas iguais às de antes")


func teste_aberta_entra_se_pelo_arraial_no_nivel_doze() -> void:
	await _abrir()
	await _exercito(1)
	m = j.atividades.masmorra
	m.escolher(qual)
	j.heroi.nivel = 11
	confere(not m.aberta(), "no 11 ainda não")
	j.heroi.nivel = 12
	confere(m.aberta() and j.terreno.livre(m.frente(), 0.35), "no 12 sim, e diante da boca cabe-se")
	j.levar_para(m.frente())
	await _passos(4)
	confere(m.na_boca() and j.uso_aqui() == "Cisterna", "a boca chama: %s" % j.uso_aqui())
	var arraial := j.atividades.de("arraial_da_vigia")
	confere(not arraial.andando(), "sem acordar o arraial")
	arraial.estado = Atividade.Estado.ANDANDO
	confere(not m.na_boca(), "com o arraial a andar não se entra")
	arraial.estado = Atividade.Estado.LIVRE
	await _fechar()


func teste_planta_cabe_e_liga() -> void:
	for ordem in SorteDaMasmorra.ORDENS.size():
		for espelho: bool in [false, true]:
			for listas: int in [0, 31]:
				var g := Galeria.cavar("cisterna", Vector2(380, 240), 7 + ordem, {"ordem": ordem, "espelho": espelho, "listas": listas})
				for s in g.salas:
					var caixa: Rect2 = s["caixa"]
					for q: Dictionary in s["tanques"]:
						confere((q["caixa"] as Rect2).size.x > 0.0 and caixa.grow(0.05).encloses(q["caixa"]), "%s dentro da sala" % q["id"])
						if q["fundo"]:
							confere(not g.terreno.livre(Regiao.em3((q["caixa"] as Rect2).get_center()), 0.3), "%s cheio fecha o chão" % q["id"])
							g.terreno.abrir(q["id"])
					for q: Dictionary in s["rodas"]:
						confere(g.terreno.livre(Regiao.em3(q["c"]) + Vector3(0, 0, 0.8), 0.3), "à frente da %s cabe-se" % q["id"])
				_ver_a_planta(g)


## Cheia, a água nunca tira mais de 30% do chão.
func teste_o_raso_cheio_nunca_passa_de_trinta_por_cento() -> void:
	for s: Dictionary in m_dados()["salas"]:
		var tanques: Array = s["aguas"]["tanques"]
		var area := func(i: int) -> float:
			var c: Array = tanques[i]["caixa"]
			return 0.0 if tanques[i].get("fundo", false) else (float(c[2]) - float(c[0])) * (float(c[3]) - float(c[1]))
		var soma := 0.0
		var vistos: Array = []
		for q: Dictionary in s["aguas"]["comportas"]:
			if q["leva"] not in vistos:
				vistos.append(q["leva"])
				soma += maxf(area.call(int(q["leva"][0])), area.call(int(q["leva"][1])))
		var fundo: float = {"tanque": 16.0, "comportas": 18.0, "braseiros": 18.0, "mare": 18.0, "cisterna": 22.0}[s["id"]]
		confere(soma / (24.0 * fundo) < 0.305, "%s: %d%%" % [s["id"], roundi(100.0 * soma / (24.0 * fundo))])


# --- a roda e os tempos ---

func teste_andar_contra_a_roda_muda_a_agua_no_tempo_certo() -> void:
	await _na_sala(0)
	await _pisar_a_sala()
	_ninguem()
	var a := m.agora.agua
	var fundo := _no_meio(0)
	confere(not j.terreno.livre(fundo, 0.3), "cheio, o fundo fecha o chão")
	confere(j.terreno.livre(_no_meio(1), 0.3) and not a.molha(_no_meio(1)), "o raso está vazio")
	var s := await _girar_a_andar()
	confere(s > 0.2 and s < 0.6, "um quarto de segundo a andar contra ela: %.2f" % s)
	igual(a.giradas, 1, "girou ele")
	_longe()
	var t := 0.0
	var molhou := 0.0
	while not a.filas[0]["aberta"] and t < 6.0:
		await _passos(1)
		t += 1.0 / 60.0
		if molhou == 0.0 and a.molha(_no_meio(1)):
			molhou = t
	confere(absf(t - 2.7) < 0.12, "1,2 de aviso e 1,5 a mudar: abriu aos %.2f" % t)
	confere(molhou > 1.2 and molhou < t, "a meio de encher já atrasa: %.2f" % molhou)
	confere(j.terreno.livre(fundo, 0.3), "vazio, passa-se")
	confere(a.molha(_no_meio(1)), "e a água está no raso")
	await _passos(1)
	a.girar(0)
	igual(a.pares[0]["como"], AguaDaMasmorra.Roda.GIRADA, "esta só se gira uma vez")
	confere(not j.terreno.livre(_roda(), 0.3), "a roda continua a ser um corpo no chão")
	await _fechar()


## O jogador chega à roda por onde calha: dos lados, de norte e pelas quinas.
func teste_a_roda_gira_se_de_qualquer_lado() -> void:
	await _na_sala(2)
	await _pisar_a_sala()
	_ninguem()
	var a := m.agora.agua
	for de: Vector3 in [Vector3(0, 0, 0.75), Vector3(0, 0, -0.75), Vector3(1.1, 0, 0), Vector3(-1.1, 0, 0), Vector3(1.0, 0, 0.7), Vector3(-1.0, 0, -0.7)]:
		for i in a.pares.size():
			a.pares[i]["como"] = AguaDaMasmorra.Roda.PARADA
		for q: Dictionary in a.rodas:
			q["encosta"] = 0.0
		var s := await _girar_a_andar(0, de)
		confere(s < 0.6, "vindo de %s: %.2f" % [de, s])
	await _fechar()


func teste_so_ele_gira_a_roda() -> void:
	await _na_sala(0)
	await _pisar_a_sala()
	_ninguem()
	var a := m.agora.agua
	j.frade.position = _roda() + Vector3(0, 0, 0.75)
	for i in 12:
		j.frade.direcao = Vector3.RIGHT
		await _passos(1)
	j.frade.position = _roda() + Vector3(0, 0, 0.75)
	for i in 6:
		j.frade.direcao = Vector3.BACK
		await _passos(1)
	j.frade.direcao = Vector3.ZERO
	j.lacaios[0].position = _roda() + Vector3(0, 0, 0.75)
	for i in 30:
		m.abalar(_roda(), 6.0, 500)
		await _passos(1)
	igual(a.pares[0]["como"], AguaDaMasmorra.Roda.PARADA, "nem rente, nem lacaio, nem habilidade em área")
	j.frade.position = _roda() + Vector3(0, 0, 2.0)
	j.golpe_no_vazio(_roda() + Vector3(0, 0, 0.5))
	igual(a.pares[0]["como"], AguaDaMasmorra.Roda.AVISA, "um golpe dele nela gira")
	await _fechar()


func teste_tiro_passa_por_cima_do_fundo_cheio() -> void:
	await _na_sala(0)
	await _pisar_a_sala()
	var de := _no_meio(0) + Vector3(0, 0, 3.0)
	var ate := _no_meio(0) - Vector3(0, 0, 3.0)
	confere(j.terreno.onde_para_o_tiro(de, ate).distance_to(ate) < 0.1, "o tiro sim")
	await _fechar()


# --- quem está dentro ---

func teste_a_agua_atrasa_cada_um_a_sua_medida() -> void:
	await _na_sala(0)
	await _pisar_a_sala()
	_ninguem()
	for l: Lacaio in j.lacaios.slice(1):
		j.lacaios.erase(l)
		l.queue_free()
	j.lacaios[0].alvo = null
	var a := m.agora.agua
	var meio := _no_meio(1)
	var casa := _boneco("ajudante", meio)
	var ferro := _boneco("miliciano", meio + Vector3(1.0, 0, 0))
	var fora := _boneco("ajudante", meio + Vector3(0, 0, -2.6))
	_longe()
	await _passos(20)
	igual([casa.vagar(), ferro.vagar()], [1.0, 1.0], "raso vazio não atrasa ninguém")
	a.girar(0)
	await _ate(func() -> bool: return a.filas[0]["aberta"], 4.0)
	for k in 20:
		casa.position = meio
		ferro.position = meio + Vector3(1.0, 0, 0)
		await _passos(1)
	confere(absf(casa.vagar() - 0.65) < 0.01, "os outros 35%%: %.2f" % casa.vagar())
	confere(absf(ferro.vagar() - 0.5) < 0.01, "quem veste ferro 50%%: %.2f" % ferro.vagar())
	igual(fora.vagar(), 1.0, "quem está fora, nada")
	for c: Campones in [casa, ferro]:
		confere(c.vida == c.vida_maxima or c.ultimo_golpe_de is Lacaio, "a água não tira vida a ninguém")
	# sai da água, e passa
	casa.position = meio + Vector3(0, 0, -2.6)
	await _passos(40)
	igual(casa.vagar(), 1.0, "fora dela volta ao passo")
	# ele e os dele, 20%
	j.frade.position = meio
	j.lacaios[0].position = meio + Vector3(-1, 0, 0)
	confere(absf(j.passo_do_chao(j.frade) - 0.8) < 0.001 and absf(j.passo_do_chao(j.lacaios[0]) - 0.8) < 0.001, "ele e o lacaio 20%")
	confere(j.agua_aos_pes(j.frade) > 0.05, "o aro dele boia à altura da água")
	_longe()
	igual(j.passo_do_chao(j.frade), 1.0, "e no seco, nada")
	await _fechar()


## A passada mede-se a andar, e não pelo número: o do lacaio tinha de passar pelo sítio em que ele corre.
func teste_ele_anda_mesmo_mais_devagar() -> void:
	await _na_sala(0)
	await _pisar_a_sala()
	_ninguem()
	m.regra()["vaga_com"] = -1
	j.camponeses.clear()
	var a := m.agora.agua
	var andou: Array[float] = []
	for cheio: bool in [false, true]:
		if cheio:
			a.girar(0)
			await _ate(func() -> bool: return a.filas[0]["aberta"], 4.0)
		var de := _no_meio(1) + Vector3(-4, 0, 0)
		j.frade.position = de
		for k in 60:
			j.frade.direcao = Vector3.RIGHT
			await _passos(1)
		andou.append(j.frade.position.distance_to(de))
		j.frade.direcao = Vector3.ZERO
	confere(absf(andou[1] / andou[0] - 0.8) < 0.04, "%.2f m contra %.2f" % [andou[1], andou[0]])
	await _fechar()


func teste_elite_atrasa_se_sem_encher_a_barra() -> void:
	await _na_sala(0)
	await _pisar_a_sala()
	_ninguem()
	var a := m.agora.agua
	var c := _boneco("capataz", _no_meio(1))
	c.estados._chefe = true
	c.ficha["chefe"] = true
	c.engrossar(200.0)
	a.girar(0)
	await _ate(func() -> bool: return a.filas[0]["aberta"], 4.0)
	for k in 60 * 7:
		c.position = _no_meio(1)
		await _passos(1)
	igual(c.estados.barra, 0.0, "sete segundos na água e a barra de atordoar vazia")
	confere(c.vagar() < 0.7, "mas anda devagar: %.2f" % c.vagar())
	for k in 90:
		c.position = _roda() + Vector3(1.5, 0, 0)
		await _passos(1)
	igual(c.vagar(), 1.0, "e passa-lhe")
	await _fechar()


# --- quem está atrás ---

func teste_quem_dorme_atras_do_fundo_so_vem_quando_abre() -> void:
	await _na_sala(0)
	await _pisar_a_sala()
	igual(m.bandos().map(func(b: Bando) -> int: return b.fase), [Bando.Fase.DORMINDO, Bando.Fase.DORMINDO], "os dois dormem à vista")
	igual(m.agora.por_vir(), 60, "cinco vagas à espera")
	_longe()
	await _passos(60 * 4)
	igual(m.bandos().size(), 2, "com o fundo cheio não entra ninguém")
	igual(m.alvo(), _roda(), "a seta aponta a roda")
	confere(not m.frase().contains("roda"), "a frase ainda não: %s" % m.frase())
	m.agora.agua._quieto = 20.0
	confere(m.frase().contains("roda"), "aos 20 s diz-se: %s" % m.frase())
	await _girar_a_andar()
	_longe()
	confere(await _ate(func() -> bool: return m.agora.agua.filas[0]["aberta"], 4.0), "abriu")
	await _passos(2)
	confere(m.bandos().all(func(b: Bando) -> bool: return b.fase == Bando.Fase.ACORDADO), "e vêm os dois")
	confere(j.camponeses.filter(func(c: Campones) -> bool: return c.vivo() and c.parado).is_empty(), "ninguém fica preso ao lugar")
	await _fechar()


func teste_acordar_por_cima_gira_a_roda_sozinha() -> void:
	await _na_sala(0)
	await _pisar_a_sala()
	_longe()
	var c: Campones = m.bandos()[0].vivos[0]
	c.engrossar(50.0)
	var onde := c.position
	c.apanhar(1, j.frade)
	await _passos(3)
	var a := m.agora.agua
	igual([a.filas[0]["acesa"], a.sozinhas, a.giradas], [true, 1, 0], "a roda girou sozinha")
	await _passos(60 * 2)
	confere(c.position.distance_to(onde) < 0.6, "espera no lugar: andou %.2f" % c.position.distance_to(onde))
	confere(await _ate(func() -> bool: return a.filas[0]["aberta"], 2.0), "abriu")
	await _passos(60)
	confere(not c.parado and c.position.distance_to(onde) > 0.5, "e então vem")
	await _fechar()


func teste_cair_a_meio_repoe_a_agua() -> void:
	await _na_sala(0)
	await _pisar_a_sala()
	m.agora.agua.girar(0)
	await _ate(func() -> bool: return m.agora.agua.filas[0]["aberta"], 4.0)
	m.caiu()
	m.preparar_sala()
	await _passos(3)
	var a := m.agora.agua
	igual([a.tanques[0]["nivel"], a.tanques[1]["nivel"], a.filas[0]["aberta"]], [1.0, 0.0, false], "a água onde estava")
	confere(not j.terreno.livre(_no_meio(0), 0.3), "e o fundo fecha outra vez")
	await _fechar()


func teste_o_tanque_joga_se_ate_ao_fim_e_a_agua_fica() -> void:
	await _na_sala(0)
	await _pisar_a_sala()
	confere(await _limpar_a_sala(), "venceu-se")
	igual(m.sala, 1, "e passa-se à seguinte")
	confere(m.agua_de_tras != null and m.agua_de_tras.molha(Regiao.em3((m.agua_de_tras.tanques[1]["caixa"] as Rect2).get_center())), "a água de trás continua à vista")
	confere(m.aguas().size() == 2, "e vê-se com a da sala nova")
	await _fechar()


# --- a Maré ---

func teste_a_mare_so_corre_com_luta_e_avisa_tres_segundos() -> void:
	await _na_sala(_sala_de("mare"))
	await _pisar_a_sala()
	_ninguem()
	m.regra()["vaga_com"] = -1  # e a que falta não entra
	var a := m.agora.agua
	_longe()
	await _passos(60 * 16)
	igual([a.sozinhas, a.pares[0]["como"]], [0, AguaDaMasmorra.Roda.PARADA], "sem luta, a água não mexe")
	j.frade.position = _roda() + Vector3(0, 0, 0.9)
	for k in 40:
		j.frade.direcao = Vector3.FORWARD
		await _passos(1)
	j.frade.direcao = Vector3.ZERO
	j.golpe_no_vazio(_roda())
	igual(a.giradas, 0, "a esta roda ninguém a gira")
	_boneco("ajudante", m.centro_da_sala()).engrossar(900.0)
	var viradas: Array[float] = []
	var avisos: Array[float] = []
	var antes: int = a.pares[0]["como"]
	for k in 60 * 31:
		_longe()
		await _passos(1)
		var agora: int = a.pares[0]["como"]
		if agora != antes and agora == AguaDaMasmorra.Roda.AVISA:
			avisos.append(k / 60.0)
		if agora != antes and agora == AguaDaMasmorra.Roda.MUDA:
			viradas.append(k / 60.0)
		antes = agora
	igual(viradas.size(), 2, "duas viradas em 31 s: %s" % [viradas])
	confere(absf(viradas[0] - avisos[0] - 3.0) < 0.1, "três segundos de aviso: %s %s" % [avisos, viradas])
	confere(absf(viradas[1] - viradas[0] - 14.0) < 0.2, "e uma a cada 14 s: %s" % [viradas])
	igual(a.pares[0]["foi"], 0.0, "foi e voltou")
	await _fechar()


func teste_quem_dorme_no_tanque_que_enche_acorda() -> void:
	await _na_sala(_sala_de("mare"))
	await _pisar_a_sala()
	var a := m.agora.agua
	_longe()
	await _passos(3)
	var de := func(i: int) -> Bando: return m.bandos()[i]
	igual([de.call(1).fase, de.call(2).fase], [Bando.Fase.DORMINDO, Bando.Fase.DORMINDO], "dois dormem no tanque do fundo")
	a.girar(0, true)
	await _passos(60 * 2)
	confere(de.call(1).fase == Bando.Fase.DORMINDO, "o aviso não os acorda")
	confere(await _ate(func() -> bool: return a.pares[0]["como"] == AguaDaMasmorra.Roda.MUDA, 2.0), "a virar")
	await _passos(3)
	igual([de.call(1).fase, de.call(2).fase], [Bando.Fase.ACORDADO, Bando.Fase.ACORDADO], "a água acorda-os")
	await _fechar()


func teste_a_mare_joga_se_ate_ao_fim() -> void:
	await _na_sala(_sala_de("mare"))
	await _pisar_a_sala()
	confere(await _limpar_a_sala(), "venceu-se")
	await _fechar()


# --- os Braseiros ---

func _aceso() -> Dictionary:
	return (m.agora as SalaDosBraseiros).aceso()


func teste_a_agua_apaga_em_oito_segundos_e_tira_la_so_pausa() -> void:
	await _na_sala(_sala_de("braseiros"))
	await _pisar_a_sala()
	var s := m.agora as SalaDosBraseiros
	var a := s.agua
	await _passos(3)
	igual(s.braseiros.map(func(q: Dictionary) -> int: return q["como"]), [1, 0, 0], "um aceso de cada vez")
	_ninguem()
	s.fila.clear()
	confere(s.pede_roda() and s.alvo() == _roda(), "a seco, a seta aponta a roda")
	a.girar(0)
	_longe()
	var q := _aceso()
	confere(await _ate(func() -> bool: return float(q["t"]) > 3.0, 7.0), "com água, conta")
	igual(s.fila.size(), 0, "aos 3 s ainda não vem outro grupo")
	confere(not s.pede_roda(), "a água está onde é precisa")
	# tira-lhe a água a meio
	confere(await _ate(func() -> bool: return a.pode(0), 9.0), "a roda volta a obedecer")
	var t := float(q["t"])
	if q["como"] == SalaDosBraseiros.Lume.ACESO:
		a.girar(0)
		await _ate(func() -> bool: return a.pares[0]["como"] == AguaDaMasmorra.Roda.DESCANSA, 4.0)
		t = float(q["t"])
		await _passos(60 * 3)
		igual(float(q["t"]), t, "sem água, pausa: nada se perde")
		confere(await _ate(func() -> bool: return a.pode(0), 7.0), "descansou")
		a.girar(0)
	confere(await _ate(func() -> bool: return q["como"] == SalaDosBraseiros.Lume.APAGADO, 14.0), "apagou-se: %.1f" % float(q["t"]))
	confere(absf(float(q["t"]) - 8.0) < 0.05, "com oito segundos de água: %.2f" % float(q["t"]))
	igual(s.braseiros[1]["como"], SalaDosBraseiros.Lume.ACESO, "e acende-se o seguinte, do outro lado")
	confere(s.braseiros[1]["tanque"] != s.braseiros[0]["tanque"] and s.pede_roda() or not a.pode(0), "que está a seco")
	await _fechar()


func teste_cada_braseiro_traz_dois_grupos() -> void:
	await _na_sala(_sala_de("braseiros"))
	await _pisar_a_sala()
	var s := m.agora as SalaDosBraseiros
	await _passos(3)
	var total: int = s.grupos.size() + s.fila.size()
	igual(total, 2, "o que dormia, e o do primeiro")
	s.agua.girar(0)
	await _ate(func() -> bool: return float(_aceso()["t"]) > 4.1, 9.0)
	igual(s.grupos.size() + s.fila.size(), 3, "aos quatro segundos, outro")
	await _fechar()


func teste_os_braseiros_jogam_se_ate_ao_fim() -> void:
	await _na_sala(_sala_de("braseiros"))
	await _pisar_a_sala()
	confere(await _limpar_a_sala(), "venceu-se: %s" % m.frase())
	await _fechar()


# --- as Três Comportas ---

func teste_as_tres_comportas_por_qualquer_ordem() -> void:
	for ordem: Array in [[0, 1, 2], [0, 2, 1], [1, 0, 2], [1, 2, 0], [2, 0, 1], [2, 1, 0]]:
		await _na_sala(_sala_de("comportas"))
		await _pisar_a_sala()
		_ninguem()
		m.agora.fila.clear()
		var s := m.agora as SalaDasComportas
		var a := s.agua
		for k in 3:
			a.girar(ordem[k])
			a.girar(ordem[k])
			await _passos(3)
			_ninguem()
			confere(await _ate(func() -> bool: return a.pares[ordem[k]]["como"] == AguaDaMasmorra.Roda.GIRADA, 4.0), "girou")
			confere(absf(float(a.tanques[0]["nivel"]) - (1.0 - (k + 1) / 3.0)) < 0.01, "%s: o fundo desce um terço por cada uma: %.2f" % [ordem, a.tanques[0]["nivel"]])
			confere(a.molha(_no_meio(int(ordem[k]) + 1)), "%s: e a água está no tanque dela" % [ordem])
			igual(a.filas[0]["aberta"], k == 2, "%s: abre só à terceira" % [ordem])
			igual(j.terreno.livre(_no_meio(0), 0.3), k == 2, "%s: e só então se passa" % [ordem])
		confere(not s.falta_girar(), "giradas as três")
		await _fechar()


func teste_cada_comporta_traz_gente_e_girar_a_correr_nao_junta_mais() -> void:
	await _na_sala(_sala_de("comportas"))
	await _pisar_a_sala()
	var s := m.agora as SalaDasComportas
	igual([s.grupos.size(), s.fila.size()], [1, 0], "ao entrar só o do meio")
	for k in 3:
		s.agua.girar(k)
		await _passos(2)
	igual(s.grupos.size() + s.fila.size(), 6, "três com elas, e dois a seguir")
	for k in 60 * 8:
		_longe()
		await _passos(1)
	confere(s.restam() <= 15 + 12, "com muita gente de pé, os outros esperam: %d" % s.restam())
	confere(not s.feita(), "e a sala não acaba sem eles")
	await _fechar()


func teste_as_comportas_jogam_se_ate_ao_fim() -> void:
	await _na_sala(_sala_de("comportas"))
	await _pisar_a_sala()
	confere(await _limpar_a_sala(200.0), "venceu-se: %s" % m.frase())
	await _fechar()


## Ao espelho, a comporta de leste continua a encher o tanque de leste.
func teste_ao_espelho_cada_roda_enche_o_tanque_do_seu_lado() -> void:
	for id: String in ["tanque", "comportas", "braseiros", "mare"]:
		await _na_sala(_sala_de(id), {"partida": {"espelho": true}})
		var a := m.agora.agua
		for p in a.pares:
			var raso: Dictionary = a.tanques[p["leva"][1]]
			confere((raso["caixa"] as Rect2).size.x > 0.0, "%s: a caixa não virou do avesso" % id)
			confere(a.na_beira(p["leva"][1], a.rodas[p["rodas"][0]]["c"]).distance_to(a.rodas[p["rodas"][0]]["c"]) < 4.7, "%s: a roda fica ao pé do tanque dela" % id)
		if id == "braseiros":
			confere((m.agora as SalaDosBraseiros).braseiros.all(func(q: Dictionary) -> bool: return q["tanque"] >= 0), "cada braseiro dentro de um tanque")
		await _fechar()


# --- os elementos na água (passo 4) ---

## A água num raso, sem ninguém na sala: devolve o meio dele.
func _raso_cheio() -> Vector3:
	await _na_sala(2)
	await _pisar_a_sala()
	_ninguem()
	_longe()
	return _no_meio(0)


func teste_molhado_fica_quatro_segundos_depois_de_sair() -> void:
	var meio := await _raso_cheio()
	var c := _boneco("ajudante", meio)
	c.engrossar(900.0)
	await _passos(20)
	confere(c.estados.molhado > 3.6, "na água está Molhado: %.1f" % c.estados.molhado)
	c.por_estado("queimadura", 100, j.frade)
	igual(snappedf(float(c.estados.tem["fere"]["por_s"]), 0.01), 5.0, "e arde metade")
	c.position = m.centro_da_sala() + Vector3(0, 0, 4.0)
	for k in 200:
		c.position = m.centro_da_sala() + Vector3(0, 0, 4.0)
		await _passos(1)
	confere(c.estados.molhado > 0.0, "3,3 s depois ainda")
	await _passos(60)
	igual(c.estados.molhado, 0.0, "aos 4 passa")
	await _fechar()


func teste_descarga_salta_para_dois_molhados_e_nao_passa_dali() -> void:
	var meio := await _raso_cheio()
	var eles: Array[Campones] = []
	for k in 5:  # quatro em linha na água, a 1,2 m uns dos outros; o último a seco
		eles.append(_boneco("vizinha", meio + Vector3(0, 0, 1.2 * k) if k < 4 else m.centro_da_sala()))
		eles[k].engrossar(900.0)
	for c in eles.slice(0, 4):
		c.molhar()
	var d: Dictionary = Dados.tabela("elementos")["descarga"]
	var tirou := func() -> Array: return eles.map(func(c: Campones) -> int: return c.vida_maxima - c.vida)
	eles[0].apanhar(1000, j.frade, "raio", "corrente")
	var t: Array = tirou.call()
	var vale := roundi(1000 * float(d["parte"]) * Estados.vezes("raio", "vizinha", "descarga"))
	igual([t[1], t[2], t[3], t[4]], [vale, vale, 0, 0], "30% do golpe nos dois mais perto, e quem recebe não passa")
	eles[0].apanhar(1000, j.frade, "raio", "corrente")
	t = tirou.call()
	igual([t[1], t[2], t[3]], [vale, vale, vale], "no mesmo segundo só salta para quem ainda não levou")
	eles[4].apanhar(1000, j.frade, "raio", "corrente")
	igual((tirou.call() as Array).slice(1, 4), [vale, vale, vale], "de quem está seco não salta")
	for c in eles:
		c.descarga_s = 0.0
	eles[0].apanhar(1000, j.frade, "frio", "corrente")
	igual((tirou.call() as Array).slice(1, 4), [vale, vale, vale], "nem com outro elemento")
	await _fechar()


func teste_a_agua_apaga_o_chao_das_elites() -> void:
	var meio := await _raso_cheio()
	var c := _boneco("capataz", m.centro_da_sala())
	var r: Dictionary = Dados.tabela("elites")["poderes"]["brasa"]
	var seco := _no_meio(1)
	j.elites.marcar("brasa", seco, r, c)
	j.elites.marcar("brasa", m.centro_da_sala(), r, c)
	j.elites.marcar("brasa", meio, r, c)
	j.elites.areas.map(func(a: Dictionary) -> void: a["dura"] = 30.0)
	await _passos(20)
	igual(j.elites.areas.map(func(a: Dictionary) -> Vector3: return a["onde"]), [seco, m.centro_da_sala()].map(func(v: Vector3) -> Vector3: return Vector3(v.x, 0, v.z)), "dentro de água nem pega")
	m.agora.agua.girar(0)
	_longe()
	await _passos(60 * 3)
	igual(j.elites.areas.size(), 1, "a água chegou e apagou o dali; o do seco continua")
	await _fechar()


# --- o Almotacé e o Cravo (passo 5) ---

func _com_o_chefe() -> SalaDaCisterna:
	await _na_sala(4)
	await _pisar_a_sala()
	_longe()
	var s := m.agora as SalaDaCisterna
	for b in m.bandos():
		if b.fase == Bando.Fase.DORMINDO:
			b.perceber(true)
	for c in j.camponeses.duplicate():
		if c != s.chefe() and c != s.o_par():
			await _matar([c])
	await _ate(func() -> bool: return s.chefe().na_luta() and s.o_par().na_luta(), 4.0)
	s.chefe().engrossar(50.0)
	s.o_par().engrossar(50.0)
	return s


func _segurar(quais: Dictionary, quadros: int) -> void:
	for k in quadros:
		for c: Campones in quais:
			c.position = quais[c]
		_longe()
		await _passos(1)


func teste_o_ferro_atola_uma_vez_de_tempos_a_tempos() -> void:
	var s: SalaDaCisterna = await _com_o_chefe()
	var a := s.agua
	var d: Dictionary = a.r["atola"]
	var cheio := _no_meio(0)
	var fora := _no_meio(1)
	await _segurar({s.chefe(): cheio, s.o_par(): fora}, 40)
	igual([s.chefe().exposto(), a.atolados], [false, 0], "0,7 s ainda não")
	await _segurar({s.chefe(): cheio, s.o_par(): fora}, 12)
	igual([s.chefe().exposto(), s.o_par().exposto(), a.atolados], [true, false, 1], "aos 0,8 atola, e só quem lá está")
	confere(s.frase().contains("Almotacé atolou"), s.frase())
	var antes := s.chefe().vida
	s.chefe().apanhar(100, j.frade)
	igual(antes - s.chefe().vida, roundi(100 * float(d["expoe_vezes"])), "leva o dobro")
	await _segurar({s.chefe(): cheio, s.o_par(): cheio + Vector3(1.5, 0, 0)}, 60)
	igual(a.atolados, 2, "o Cravo tem o relógio dele")
	await _segurar({s.chefe(): cheio, s.o_par(): fora}, 60 * 9)
	igual([s.chefe().exposto(), a.atolados], [false, 2], "passados os 7 s levanta-se, e ainda não volta a atolar")
	await _segurar({s.chefe(): cheio, s.o_par(): fora}, 60 * 8)
	igual(a.atolados, 3, "aos 18 s, outra vez")
	igual(s.chefe().estados.barra, 0.0, "a barra de atordoar não encheu com a água")
	await _fechar()


func teste_no_seco_a_roda_chama_e_a_agua_vai_ter_com_ele() -> void:
	var s: SalaDaCisterna = await _com_o_chefe()
	var seco := _no_meio(1)
	await _segurar({s.chefe(): seco, s.o_par(): m.entra()}, 5)
	confere(s.convida_a_roda(0) and s.frase() == "Ele está no seco: gire a roda", s.frase())
	confere(s.agua.rodas.any(func(q: Dictionary) -> bool: return Regiao.em3(q["c"]) == s.alvo()), "a seta aponta a roda mais perto")
	s.agua.girar(0)
	await _segurar({s.chefe(): seco, s.o_par(): m.entra()}, 60 * 4)
	confere(s.chefe().exposto(), "e atola")
	igual([s.agua.pela_roda, s.chefe().exposto_vezes()], [1, float(s.agua.r["atola"]["da_roda_vezes"])], "pela roda leva mais do que por acaso")
	igual(s.agua.pares.size(), 1, "as duas rodas movem a mesma água")
	await _fechar()


## Acima dos 66% a água é só dele. Abaixo, vem ter com ele de 16 em 16 s; no fim, de 10 em 10.
## Atolou há pouco por acaso: o relógio ainda não deixava, mas a roda que ele gira apanha-o na mesma, até à beira do tanque.
func teste_a_roda_apanha_sem_esperar_pelo_relogio_e_ate_a_beira() -> void:
	var s: SalaDaCisterna = await _com_o_chefe()
	var a := s.agua
	await _segurar({s.chefe(): _no_meio(0), s.o_par(): m.entra()}, 60)
	igual([a.atolados, a.pela_roda], [1, 0], "por acaso")
	var caixa: Rect2 = a.tanques[1]["caixa"]
	var beira := Vector3(caixa.position.x - 1.0 if caixa.get_center().x > a.rodas[0]["c"].x else caixa.end.x + 1.0, 0, caixa.get_center().y)
	await _segurar({s.chefe(): beira, s.o_par(): m.entra()}, 60 * 7)
	confere(not s.chefe().exposto() and not a.pode_atolar(s.chefe()), "levantou-se, e por acaso ainda não volta a atolar")
	confere(s.convida_a_roda(0), "mas a roda chama")
	a.girar(0)
	await _segurar({s.chefe(): beira, s.o_par(): m.entra()}, 60 * 4)
	igual([a.atolados, a.pela_roda], [2, 1], "a onda apanhou-o")
	await _fechar()


func teste_ferido_o_almotace_manda_a_agua_para_onde_ele_esta() -> void:
	var s: SalaDaCisterna = await _com_o_chefe()
	var c := s.chefe()
	c.ficha.erase("chama_grupo_com_vida")
	var ele := _no_meio(1)
	var quando: Array[float] = []
	var braco: Array[float] = []
	for parte: float in [0.8, 0.6, 0.3]:
		quando.clear()
		braco.clear()
		c.vida = roundi(c.vida_maxima * parte)
		var mandou := s.mandadas
		for k in 60 * 36:
			c.position = m.entra() + Vector3(0, 0, -3.0)
			s.o_par().position = m.entra() + Vector3(6, 0, -3.0)
			# ele muda sempre para o lado seco
			j.frade.position = _no_meio(0 if s.agua.vai_para(0, 1) and s.agua.pares[0]["como"] == AguaDaMasmorra.Roda.PARADA else 1) if s._braco < 0.0 else j.frade.position
			var no_ar := s._braco
			await _passos(1)
			if no_ar < 0.0 and s._braco >= 0.0:
				braco.append(k / 60.0)
			if s.mandadas > mandou:
				mandou = s.mandadas
				quando.append(k / 60.0)
				confere(s.agua.vai_para(0, s._para_onde()), "para o tanque onde ele está")
		if parte == 0.8:
			igual(quando.size(), 0, "a 80% só ele manda na água")
			continue
		confere(quando.size() >= (2 if parte == 0.6 else 3), "a %d%%: %s" % [parte * 100, quando])
		confere(absf(quando[0] - braco[0] - 1.1) < 0.1, "1,1 s de braço no alto: %s %s" % [braco, quando])
		var passou := quando[-1] - quando[-2]
		confere(absf(passou - ((16.0 if parte == 0.6 else 10.0) + 1.1)) < 1.2, "a %d%%, de %.1f em %.1f s" % [parte * 100, passou, passou])
	await _fechar()


## Encostado à beira de um tanque cheio, a ordem não podia ficar sem efeito: o piloto punha-se lá e a água nunca mais mexia.
func teste_de_fora_dos_tanques_a_ordem_muda_a_agua_na_mesma() -> void:
	var s: SalaDaCisterna = await _com_o_chefe()
	s.chefe().vida = roundi(s.chefe().vida_maxima * 0.5)
	s.chefe().ficha.erase("chama_grupo_com_vida")
	var caixa: Rect2 = s.agua.tanques[0]["caixa"]
	for k in 60 * 8:
		j.frade.position = Regiao.em3(Vector2(caixa.end.x + 0.6, caixa.end.y + 0.6))
		s.chefe().position = m.entra() + Vector3(0, 0, -2.0)
		await _passos(1)
	igual([s.mandadas, s.agua.vai_para(0, 1)], [1, true], "a água saiu da frente dele")
	await _fechar()


## Critério 11: quem começa a andar com o braço no ar sai antes de encher, de qualquer ponto.
func teste_quem_olha_para_o_braco_sai_a_tempo() -> void:
	var s: SalaDaCisterna = await _com_o_chefe()
	var c := s.chefe()
	c.vida = roundi(c.vida_maxima * 0.5)
	c.ficha.erase("chama_grupo_com_vida")
	var caixa: Rect2 = s.agua.tanques[1]["caixa"]
	for k in 3:
		for p in s.agua.pares:
			p.merge({"foi": 0.0, "para": 0, "como": AguaDaMasmorra.Roda.PARADA, "t": 0.0}, true)
		s.agua._contar_os_niveis()
		s._falta = 0.0
		c.position = m.entra() + Vector3(0, 0, -3.0)
		var de: Vector2 = [caixa.get_center(), caixa.position + Vector2(4.0, 2.0), caixa.end - Vector2(4.0, 1.0)][k]
		j.frade.position = Regiao.em3(de)
		confere(await _ate(func() -> bool: return s._braco >= 0.0, 6.0), "ergueu o braço")
		var molhou := false
		for q in 60 * 4:
			j.frade.direcao = Vector3.RIGHT if caixa.has_point(Vector2(j.frade.position.x, j.frade.position.z)) else Vector3.ZERO
			await _passos(1)
			molhou = molhou or s.agua.molha(j.frade.position)
		confere(not molhou, "de %s saiu a tempo" % de)
	await _fechar()


func teste_a_corrida_dele_acaba_na_agua() -> void:
	var s: SalaDaCisterna = await _com_o_chefe()
	var c := s.chefe()
	_matar([s.o_par()])
	await _passos(5)
	var caixa: Rect2 = s.agua.tanques[0]["caixa"]
	c.position = Regiao.em3(Vector2(caixa.end.x + 1.2, caixa.get_center().y))
	var ele := Regiao.em3(Vector2(caixa.end.x - 4.0, caixa.get_center().y))
	c.investida._so = 99.0
	var correu := false
	for k in 60 * 4:
		j.frade.position = ele
		await _passos(1)
		if c.estado == Campones.Estado.INVESTE:
			correu = true
		elif correu:
			break
	confere(correu, "correu para ele")
	confere(c.position.x > caixa.end.x - 1.6, "e parou mal entrou na água: %.1f m dentro" % (caixa.end.x - c.position.x))
	await _fechar()


## O golpe da mão dele e o do par: caindo o Almotacé a água já não muda sozinha; caindo o Cravo, o outro fica. Sem usar a água também se vence.
func teste_caindo_o_almotace_a_agua_fica_quieta_e_falta_o_cravo() -> void:
	var s: SalaDaCisterna = await _com_o_chefe()
	s.chefe().vida = roundi(s.chefe().vida_maxima * 0.5)
	await _matar([s.chefe()])
	await _matar(j.camponeses.filter(func(c: Campones) -> bool: return c != s.o_par()))
	var ja := s.agua.sozinhas
	await _segurar({s.o_par(): _no_meio(1)}, 60 * 20)
	igual(s.agua.sozinhas, ja, "a água só muda pela mão dele")
	confere(s.frase().contains("Cravo") and s.alvo().distance_to(s.o_par().position) < 12.0, s.frase())
	confere(not s.feita(), "falta o Cravo")
	await _matar(j.camponeses.duplicate())
	confere(await _ate(func() -> bool: return m.agora != s or s.feita(), 4.0), "e acabou")
	await _fechar()


func teste_a_masmorra_inteira_vence_se() -> void:
	await _na_galeria({"semente": 3})
	for n in 5:
		await _pisar_a_sala()
		confere(await _limpar_a_sala(), "sala %d: %s" % [n + 1, m.frase()])
	confere(await _ate(func() -> bool: return not m.andando(), 20.0), "venceu")
	igual(m.vitorias(), 1, "conta a vitória")
	await _fechar()


# --- o baú: o poder que falta (passo 6) ---

func _lendaria() -> Dictionary:
	return m_dados()["premio"]["lendaria"]


func _nivel_doze() -> Heroi:
	await _abrir()
	await vale_todo(12)
	j.heroi.livro.clear()
	for lista: Array in [j.heroi.bolsa, j.heroi.bau]:
		lista.clear()
	for i: Dictionary in j.heroi.equipado.values():
		i.erase("poder_lendario")
	return j.heroi


func teste_os_quatro_casos_do_poder_que_falta() -> void:
	var h: Heroi = await _nivel_doze()
	var abertos: Array = Poderes.itens().keys().filter(h.abre_o_poder)
	var sorte := RandomNumberGenerator.new()
	# faltam 3 ou mais: três novos, ao menos um que serve já, de encaixes diferentes; nunca um por abrir
	for id: String in abertos.slice(0, 5):
		h.livro[id] = 0.4
	for k in 200:
		sorte.seed = k
		var tres := Premios.do_que_falta(sorte, h, 30, 3, _lendaria())
		var ids := tres.map(Poderes.da_peca)
		if tres.size() != 3 or ids.any(func(id: String) -> bool: return h.ja_tem_o_poder(id) or id not in abertos) or not ids.any(h.serve_o_poder) \
				or _diferentes(ids) != 3 or _diferentes(tres.map(func(i: Dictionary) -> String: return i["encaixe"])) != 3 or not tres.all(func(i: Dictionary) -> bool: return Poderes.cabe(Poderes.da_peca(i), i["encaixe"])):
			confere(false, "sorteio %d: %s" % [k, ids])
			break
	# dois dos três são para experimentar outra coisa
	sorte.seed = 1
	igual(Premios.do_que_falta(sorte, h, 30, 3, _lendaria()).filter(func(i: Dictionary) -> bool: return h.serve_o_poder(Poderes.da_peca(i))).size(), 1, "um serve já, dois são de fora da barra")
	# falta um: esse, e os dois mais fracos com 20 pontos a mais
	for id: String in abertos:
		h.livro[id] = 0.9
	h.livro.erase(abertos[3])
	h.livro[abertos[0]] = 0.3
	h.livro[abertos[1]] = 0.5
	for k in 200:
		sorte.seed = k
		var por := {}
		for i in Premios.do_que_falta(sorte, h, 30, 3, _lendaria()):
			por[Poderes.da_peca(i)] = roundi(Poderes.sorte_da_peca(i) * 100.0)
		if por.size() != 3 or not por.has(abertos[3]) or por.get(abertos[0]) != 50 or por.get(abertos[1]) != 70:
			confere(false, "falta um, sorteio %d: %s" % [k, por])
			break
	# nenhum: os três mais fracos, até 100
	h.livro[abertos[3]] = 0.95
	for id: String in abertos:
		if id not in [abertos[0], abertos[1], abertos[3]]:
			h.livro[id] = 1.0
	var fortes := Premios.do_que_falta(sorte, h, 30, 3, _lendaria()).map(func(i: Dictionary) -> int: return roundi(Poderes.sorte_da_peca(i) * 100.0))
	fortes.sort()
	igual(fortes, [50, 70, 100], "nenhum falta: os três mais fracos, com o teto em 100")
	# tudo a 100: como no baú das Ondas, e 12 de Ferro
	for id: String in abertos:
		h.livro[id] = 1.0
	igual(Premios.do_que_falta(sorte, h, 30, 3, _lendaria()).size(), 3, "três de qualquer lado")
	var ferro := h.ferro
	m = j.atividades.masmorra
	m.escolher(qual)
	j.despojos_da_masmorra(m.premio(), 4, true)
	igual(h.ferro - ferro, int(m.premio()["ferro"]) + 12, "e mais 12 de Ferro")
	await _fechar()


func _diferentes(de: Array) -> int:
	var vistos := {}
	for x: Variant in de:
		vistos[x] = true
	return vistos.size()


func teste_o_poder_escolhido_fica_no_livro_e_paga_uma_vez() -> void:
	var h: Heroi = await _nivel_doze()
	m = j.atividades.masmorra
	m.escolher(qual)
	var tem := h.equipado.size()
	h.equipado["pes"] = Poderes.por(h.equipado["pes"], "fila_sem_fim", 0.5) if h.equipado.has("pes") else {}
	j.despojos_da_masmorra(m.premio(), 4, true)
	confere(tem > 0 and j.despojos.pendente.has("do_que_falta"), "deixa a escolha")
	var tres: Array = (j.despojos.pendente["itens"] as Array).duplicate(true)
	# o arquivo guarda as mesmas três
	var d: Dictionary = JSON.parse_string(JSON.stringify(j.despojos.pendente))
	j.despojos.pendente = d
	igual((d["itens"] as Array).map(Poderes.da_peca), tres.map(Poderes.da_peca), "fechar e abrir: as mesmas")
	var ha := h.bolsa.size() + h.bau.size()
	h.livro_ensinado = true
	j.despojos.ficar_com(1)
	var id := Poderes.da_peca(tres[1])
	confere(h.livro.has(id) and absf(float(h.livro[id]) - Poderes.sorte_da_peca(tres[1])) < 0.001, "fica no Livro com a força da peça")
	igual(h.bolsa.size() + h.bau.size(), ha + 1, "e a peça é dele, com o poder")
	confere(not h.livro.has(Poderes.da_peca(tres[0])), "os outros dois não")
	h.bolsa.clear()
	h.bau.clear()
	confere(id not in Premios.que_faltam(h), "vendida a peça, o poder não volta a faltar")
	j.despojos.ficar_com(0)
	igual(h.bolsa.size() + h.bau.size(), 0, "paga uma vez só")
	await _fechar()


## Firma-se primeiro: o poder que ele acabou de firmar ficava só 10 pontos acima, e não os 20.
func teste_firmar_antes_nao_come_os_pontos_do_repetido() -> void:
	var h: Heroi = await _nivel_doze()
	m = j.atividades.masmorra
	m.escolher(qual)
	for id: String in Poderes.itens().keys():
		h.livro[id] = 0.4
	h.masmorras["partida"] = {"qual": qual, "bau": true, "pontos": 10, "regras": [], "sala": 0}
	j.despojos_da_masmorra(m.premio(), 4, true)
	var id := Poderes.da_peca(j.despojos.pendente["itens"][0])
	m.firmar(id)
	igual(roundi(float(h.livro[id]) * 100.0), 50, "firmado")
	igual(roundi(Poderes.sorte_da_peca(j.despojos.pendente["itens"][0]) * 100.0), 70, "e o da tela continua 20 acima")
	igual(roundi(Poderes.sorte_da_peca(j.despojos.pendente["itens"][1]) * 100.0), 60, "os outros ficam como estavam")
	await _fechar()


func teste_a_rara_vai_para_onde_nao_ha_poder() -> void:
	var h: Heroi = await _nivel_doze()
	for e: String in h.equipado:
		if e != "peito" and e != "pernas":
			h.equipado[e]["poder_lendario"] = {"id": "fila_sem_fim", "sorte": 0.5}
	h.equipado["peito"]["poder"] = 30
	h.equipado["pernas"]["poder"] = 20
	h.equipado["pes" if h.equipado.has("pes") else "arma"]["poder"] = 5
	var vazios := Itens.ENCAIXES.filter(func(e: String) -> bool: return not h.equipado.has(e))
	igual(Premios.sem_poder(h), "pernas" if vazios.is_empty() else vazios[0], "dos que não trazem poder, o mais fraco")
	for e: String in Itens.ENCAIXES:
		if not h.equipado.has(e):
			h.equipado[e] = Itens.de_raridade(j.sorte, e, 40, "raro")
		h.equipado[e]["poder_lendario"] = {"id": "fila_sem_fim", "sorte": 0.5}
	igual(Premios.sem_poder(h), Premios.mais_fraco(h), "todos trazem: o mais fraco de todos")
	await _fechar()


func teste_no_empate_ganha_a_do_poder_que_falta_e_so_enquanto_falta() -> void:
	var h: Heroi = await _nivel_doze()
	m = j.atividades.masmorra
	igual(m.a_melhor(), qual, "nenhuma vencida: a que dá o poder que falta")
	confere(m.que_promete(qual).contains("não tem"), m.que_promete(qual))
	for id: String in Poderes.itens().keys():
		h.livro[id] = 0.5
	confere(m.a_melhor() != qual, "sem nenhum a faltar, as outras primeiro")
	confere(m.que_da(qual).contains("mais forte"), m.que_da(qual))
	await _fechar()
