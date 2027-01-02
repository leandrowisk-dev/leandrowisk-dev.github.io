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
