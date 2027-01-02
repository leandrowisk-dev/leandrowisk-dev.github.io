extends CasoDeMasmorra
## A Cisterna de Pedralva (masmorras.md, parte 9): a água e as rodas, o Tanque, as Três Comportas, os Braseiros e a Maré. A entrada ainda
## está escondida; aqui abre-se, e volta a esconder-se no fim de cada teste.


func _init() -> void:
	qual = "cisterna"


func m_dados() -> Dictionary:
	return Dados.tabela("masmorras")["cisterna"]


func _abrir(com := {}) -> void:
	m_dados()["escondida"] = false
	await super(com)


func _fechar() -> void:
	await super()
	m_dados()["escondida"] = true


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

func teste_escondida_nao_existe_para_quem_joga() -> void:
	confere(m_dados()["escondida"], "o dado esconde-a")
	confere("cisterna" not in Masmorra.todas(), "não está na lista de que saem o Mapa, Missões, a boca e os sinais")
	await super._abrir()
	j.heroi.nivel = 30
	m = j.atividades.masmorra
	m.escolher("cisterna")
	igual(m.qual, "galeria", "não se escolhe")
	confere(m.a_melhor() != "cisterna", "nem se propõe")
	var arraial: Dictionary = j.regiao.locais.lista[j.regiao.locais.lista.find_custom(func(l: Dictionary) -> bool: return l["id"] == "arraial_da_vigia")]
	j.levar_para(Regiao.em3(Planta.para_fora(arraial, Vector2(7.2, 8.7))))
	await _passos(4)
	confere(not m.na_boca() and j.uso_aqui() != "Cisterna", "e a boca não chama: %s" % j.uso_aqui())
	await super._fechar()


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
	var fora := _boneco("ajudante", meio + Vector3(0, 0, 3.4))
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
	casa.position = meio + Vector3(0, 0, 3.4)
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
	igual(m.agora.por_vir(), 36, "três vagas à espera")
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
