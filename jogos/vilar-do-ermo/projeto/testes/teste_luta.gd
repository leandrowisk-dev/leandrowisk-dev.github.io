extends "res://testes/caso_de_partida.gd"
## Golpes, tropeços e a janela da lâmina presa (critério 8).


func teste_golpe_acerta_na_hora_e_libera_logo() -> void:
	await abrir()
	var alvo := p.criar_campones("cepo", p.frade.position + Vector3(0, 0, 1.2), true)  # nas costas
	p.frade.olhar_para(alvo.position)
	p.frade.pedir("atacar")
	await jogar(0.22)
	igual(alvo.vida, 60, "vida antes do impacto")
	await jogar(0.1)
	igual(alvo.vida, 45, "vida depois do impacto")
	confere(p.frade.preso(), "aos 0,32 s ainda está no golpe")
	await jogar(0.05)
	confere(not p.frade.preso(), "aos 0,37 s já pode andar ou usar outro botão")
	p.frade._tentar("atacar")
	confere(p.frade.ator.tempo > 0.3, "mas outro golpe só aos 0,48 s")
	await jogar(0.15)
	p.frade._tentar("atacar")
	confere(p.frade.ator.tempo < 0.1, "aos 0,52 s golpeia de novo")
	await fechar()


func teste_botao_apertado_cedo_fica_guardado() -> void:
	await abrir()
	var alvo := p.criar_campones("cepo", p.frade.position + Vector3(0, 0, -1.2), true)
	p.frade.pedir("atacar")
	await jogar(0.1)
	p.frade.pedir("atacar")  # cedo demais: a espera de 0,25 s vence antes
	await jogar(0.5)
	confere(not p.frade.preso(), "não devia repetir o golpe")
	p.frade.pedir("atacar")
	await jogar(0.35)
	p.frade.pedir("atacar")
	await jogar(0.55)
	igual(alvo.vida, 15, "três golpes no total")
	await fechar()


func teste_cepo_cai_em_4_golpes_ou_em_2_com_a_lamina_presa() -> void:
	await abrir()
	var c := p.criar_campones("cepo", p.frade.position + Vector3(0, 0, -1.2), true)
	for i in 4:
		igual(c.vivo(), true, "vivo antes do golpe %d" % (i + 1))
		p.frade.pedir("atacar")
		await jogar(0.7)
	igual(c.vivo(), false, "vivo depois de 4 golpes")
	c = p.criar_campones("cepo", p.frade.position + Vector3(0, 0, -1.2), true)
	for i in 2:
		igual(c.vivo(), true, "vivo antes do golpe %d na lâmina" % (i + 1))
		c.agir("attack", c.ritmo_ataque)
		p.frade.protegido = true
		await jogar(0.75)  # lâmina presa de 0,71 a 1,45 s
		confere(c.descoberto(), "devia estar descoberto")
		p.frade.pedir("atacar")
		await jogar(1.4)
	igual(c.vivo(), false, "vivo depois de 2 golpes na lâmina")
	await fechar()


func teste_cepo_nao_tropeca_no_ataque_e_a_restolha_sim() -> void:
	await abrir()
	var cepo := p.criar_campones("cepo", Vector3(3, 0, -5), true)
	var restolha := p.criar_campones("restolha", Vector3(-3, 0, -5), true)
	cepo.agir("attack", cepo.ritmo_ataque)
	restolha.agir("attack")
	cepo.apanhar(15, p.frade)
	restolha.apanhar(15, p.frade)
	igual(cepo.ator.acao, "attack", "Cepo")
	igual(restolha.ator.acao, "hit", "Restolha")
	await fechar()


func teste_venancio_apanha_tropeca_e_ganha_folego() -> void:
	await abrir()
	var c := p.criar_campones("restolha", Vector3(4, 0, -3), true)
	p.frade.pedir("atacar")
	await jogar(0.2)
	confere(p.frade.apanhar(10, c), "o primeiro golpe vale")
	igual(p.frade.ator.acao, "hit", "tropeça e perde o golpe")
	confere(not p.frade.apanhar(10, c), "0,5 s sem receber outro")
	await jogar(0.7)
	confere(p.frade.apanhar(10, c), "depois vale de novo")
	confere(p.frade.ator.acao != "hit", "mas ainda não tropeça")
	igual(p.frade.vida, p.frade.vida_maxima - 20, "calor")
	await jogar(2.0)
	p.frade.apanhar(10, c)
	igual(p.frade.ator.acao, "hit", "depois de 2,5 s tropeça")
	await jogar(2.6)
	p.frade.apanhar(6, c)
	confere(p.frade.ator.acao != "hit", "golpe pequeno não tira o controle")
	await fechar()


func teste_golpe_so_acerta_a_outra_equipe() -> void:
	await abrir()
	var l: Lacaio = await erguer_ate_ficar_pronto()
	l.figurante = true
	l.direcao = Vector3.ZERO
	l.position = p.frade.position + Vector3(0, 0, -1.0)
	var alvo := p.criar_campones("cepo", p.frade.position + Vector3(0, 0, -1.5), true)
	p.frade.pedir("atacar")
	await jogar(0.4)
	igual(l.vida, l.vida_maxima, "vida do lacaio")
	confere(alvo.vida < alvo.vida_maxima, "acerta o Cepo atrás do lacaio")
	await fechar()


func teste_andar_e_correr_pela_inclinacao() -> void:
	await abrir()
	for caso: Array in [[0.05, 0.0], [0.4, 1.0], [0.9, 3.4]]:
		p.frade.position = Vector3(-4, 0, -5)
		for i in 60:
			p.frade.direcao = Vector3(caso[0], 0, 0)
			await passos(1)
		confere(absf(p.frade.position.x + 4.0 - float(caso[1])) < 0.12, "inclinação %s andou %.2f m em 1 s" % [caso[0], p.frade.position.x + 4.0])
	await fechar()


func teste_restolha_desfaz_lacaio_com_dano_dobrado() -> void:
	await abrir()
	var l: Lacaio = await erguer_ate_ficar_pronto()
	l.figurante = true
	var c := p.criar_campones("restolha", l.position + Vector3(0, 0, -3))
	confere(await ate(func() -> bool: return l.vida < l.vida_maxima, 8.0), "a Restolha devia caçar o lacaio")
	igual(l.vida_maxima - l.vida, int(r["inimigos"]["restolha"]["dano_em_lacaio"]), "dano no lacaio")
	confere(c.vivo(), "viva")
	await fechar()


func teste_lacaio_perdido_ressurge_perto() -> void:
	await abrir()
	var l: Lacaio = await erguer_ate_ficar_pronto()
	l.apanhar(10, null)
	await jogar(1.0)
	l.velocidade = 0.0
	p.terreno.abrir("lenha_1")
	p.terreno.abrir("lenha_2")
	p.frade.position = Vector3(0, 0, -30)
	await jogar(2.2)
	confere(l.distancia(p.frade) < 3.0, "devia ressurgir perto")
	igual(l.vida, l.vida_maxima - 10, "vida")
	igual(p.contas(), 1, "contas")
	await fechar()
