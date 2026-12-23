extends "res://testes/caso_de_partida.gd"
## Grupos, limites, terreno, vitória e derrota (critérios 1, 9 e 10).


func teste_terreno_segura_nas_bordas_e_na_lenha() -> void:
	var t := Terreno.new(r["bairros"]["ponte"])
	var andar := func(de: Vector3, passo: Vector3, n: int) -> Vector3:
		for i in n:
			de = t.limitar(de, de + passo, 0.3)
		return de
	var fim: Vector3 = andar.call(Terreno.ponto(0, 10), Vector3(0, 0, -0.05), 200)
	confere(-fim.z < 14.0, "a lenha fechada deixou passar: %.2f" % -fim.z)
	fim = andar.call(Terreno.ponto(0, 10), Vector3(0.05, 0, 0), 300)
	igual(snappedf(fim.x, 0.01), 5.7, "borda da estrada")
	t.abrir("lenha_1")
	fim = andar.call(Terreno.ponto(4, 10), Vector3(0, 0, -0.05), 200)
	confere(-fim.z < 14.0, "entrou no rio: %.2f" % -fim.z)
	fim = andar.call(Terreno.ponto(1, 10), Vector3(0, 0, -0.05), 400)
	confere(-fim.z > 23.0 and -fim.z < 24.0, "parou em %.2f, devia ser na segunda lenha" % -fim.z)
	fim = andar.call(Terreno.ponto(0, 18), Vector3(0.05, 0, 0), 200)
	igual(snappedf(fim.x, 0.01), 2.2, "parapeito")
	t.abrir("lenha_2")
	fim = andar.call(Terreno.ponto(1, 20), Vector3(0, 0, -0.05), 900)
	igual(snappedf(-fim.z, 0.01), 41.7, "fim do largo")


func teste_rumo_passa_pela_ponte() -> void:
	var t := Terreno.new(r["bairros"]["ponte"])
	var alvo := t.rumo(Terreno.ponto(5, 10), Terreno.ponto(6, 30))
	confere(absf(alvo.x) < 2.0 and -alvo.z > 14.0 and -alvo.z < 15.0, "rumo foi %s" % alvo)


## Mata cada camponês assim que ele aparece e confere a sequência inteira.
func teste_o_bairro_inteiro_ate_a_vitoria() -> void:
	await abrir({"vazia": false})
	var fim: Array = []
	var ouvir := func(resumo: Dictionary) -> void: fim.append(resumo)
	Eventos.venceu.connect(ouvir)
	var pico := 0
	var vistos := {}
	p.frade.protegido = true
	for i in 60 * 120:
		var destino := p.proximo_destino()
		if destino != Vector3.INF:
			p.frade.direcao = (destino - p.frade.position).normalized()
		pico = maxi(pico, p.camponeses.size())
		for c: Campones in p.camponeses.duplicate():
			vistos[c.get_instance_id()] = c.tipo
			if c.acordado() and c.estado != Campones.Estado.ENTRA and i % 40 == 0:
				c.apanhar(999, p.frade)
				break
		await passos(1)
		if p.acabou():
			break
	igual(p.estado, Partida.Estado.VENCENDO, "estado")
	igual(vistos.size(), 40, "gente da vila (o chefe caiu sem chamar reforço)")
	igual(vistos.values().count("domingos"), 1, "Domingos")
	confere(pico <= int(r["limites"]["inimigos_vivos"]), "vivos ao mesmo tempo: %d" % pico)
	confere(p.terreno.fechadas.is_empty(), "as duas lenhas deviam abrir")
	await jogar(5.0)
	igual(p.estado, Partida.Estado.VENCIDA, "estado final")
	igual(fim.size(), 1, "avisos de vitória")
	confere(p.find_children("*", "Lacaio", false, false).size() >= 1, "os corpos do chão deviam se erguer")
	igual(p.frade.vida, p.frade.vida_maxima, "o cortejo não custa calor")
	Eventos.venceu.disconnect(ouvir)
	await fechar()


func teste_limite_de_vivos_e_de_golpes_por_vez() -> void:
	for semente: int in [1, 2, 3]:
		await abrir({"vazia": false, "semente": semente})
		seed(semente)
		p.terreno.abrir("lenha_1")
		p.terreno.abrir("lenha_2")
		p.frade.position = Vector3(0, 0, -28)
		for g in p.grupos:  # todos de uma vez: muito pior que o jogo
			g.disparado = true
			g.criar()
			g.perceber()
		var vivos := 0
		var golpes := 0
		for i in 60 * 20:
			p.frade.vida = p.frade.vida_maxima
			vivos = maxi(vivos, p.camponeses.size())
			golpes = maxi(golpes, p.camponeses.filter(func(c: Campones) -> bool:
				return c.golpeando() and p.vez.alvo_de(c) == p.frade).size())
			await passos(1)
		igual(vivos, int(r["limites"]["inimigos_vivos"]), "vivos no pico (semente %d)" % semente)
		confere(golpes >= 2 and golpes <= int(r["medo"]["atacantes_no_venancio"]), "golpeando no pico: %d (semente %d)" % [golpes, semente])
		await fechar()


func teste_quando_um_cai_quem_esta_perto_recua() -> void:
	await abrir()
	var a := p.criar_campones("restolha", p.frade.position + Vector3(0, 0, -3), true)
	var b := p.criar_campones("restolha", p.frade.position + Vector3(1, 0, -4))
	var de := b.distancia(p.frade)
	a.apanhar(999, p.frade)
	igual(b.estado, Campones.Estado.RECUA, "estado do vizinho")
	await jogar(0.9)
	confere(b.distancia(p.frade) > de + 1.5, "recuou %.2f m" % (b.distancia(p.frade) - de))
	await fechar()


func teste_so_um_avisa_e_os_outros_nao_ficam_presos() -> void:
	await abrir({"vazia": false})
	var g := p.grupo("largo")
	g.disparado = true
	g.criar()
	await passos(2)
	g.perceber()
	igual(g.vivos.filter(func(c: Campones) -> bool: return c.ator.acao == "alert").size(), 1, "avisando")
	g.voz.espantar(Vector3.ZERO, 1.0, 8.0)  # quem avisava foi interrompido
	await passos(3)
	igual(g.vivos.filter(func(c: Campones) -> bool: return c.estado == Campones.Estado.OUVE).size(), 0, "esperando o aviso")
	await fechar()


## Defeito achado pelo robô: o corpo de quem avisou sumia e o grupo ainda apontava para ele.
func teste_quem_avisou_some_e_o_grupo_continua() -> void:
	await abrir({"vazia": false})
	var g := p.grupo("largo")
	g.disparado = true
	g.criar()
	await passos(2)
	g.perceber()
	p.frade.protegido = true
	var outros := g.vivos.filter(func(c: Campones) -> bool: return c != g.voz)
	g.voz.apanhar(999, p.frade)
	await jogar(3.0)
	for c: Corpo in p.corpos.duplicate():
		c.afundar()
	await jogar(1.0)
	outros[0].voz = p.frade
	await passos(2)
	igual(outros[0].voz, null, "a voz que sumiu")
	await fechar()


func teste_derrota_avisa_quem_derrubou() -> void:
	await abrir()
	await erguer_ate_ficar_pronto()
	var quem: Array = []
	var ouvir := func(nome: String) -> void: quem.append(nome)
	Eventos.perdeu.connect(ouvir)
	var c := p.criar_campones("restolha", Vector3(4, 0, -3))
	p.frade.apanhar(999, c)
	await passos(2)
	igual(p.contas(), 0, "os lacaios caem juntos")
	igual(c.parado, true, "camponeses param")
	await jogar(0.6)
	igual(quem.size(), 0, "painel cedo demais")
	await jogar(0.3)
	igual(quem, ["a Restolha"], "quem derrubou")
	Eventos.perdeu.disconnect(ouvir)
	await fechar()


func teste_os_dois_ao_mesmo_tempo_vale_a_derrota() -> void:
	await abrir({"vazia": false})
	for g in p.grupos:
		g.criado = true
		g.disparado = true
	var ultimo := p.criar_campones("cepo", p.frade.position + Vector3(0, 0, -1), true)
	p.grupos[-1].vivos.append(ultimo)
	ultimo.percebeu.connect(p.grupos[-1].perceber)
	p.frade.apanhar(999, ultimo)
	ultimo.apanhar(999, p.frade)
	await passos(2)
	igual(p.estado, Partida.Estado.PERDENDO, "estado")
	await fechar()


func teste_kit_aumenta_o_calor_maximo() -> void:
	await abrir({"kit": 1})
	igual(p.frade.vida, 120, "calor inicial com o Kit de Couro")
	await fechar()
