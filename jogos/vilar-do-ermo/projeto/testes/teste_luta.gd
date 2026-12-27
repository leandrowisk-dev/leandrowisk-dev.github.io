extends "res://testes/caso_de_partida.gd"
## Golpes, tropeços e a janela da lâmina presa (critério 8).


func teste_golpe_acerta_na_hora_e_libera_logo() -> void:
	await abrir()
	var alvo := p.criar_campones("cepo", p.frade.position + Vector3(0, 0, 3.0), true)  # nas costas
	p.frade.olhar_para(alvo.position)
	p.frade.pedir("atacar")
	await jogar(0.28)
	igual(alvo.vida, 60, "vida antes de a bola sair")
	await jogar(0.2)
	igual(alvo.vida, 41, "15 de base vezes 1,25")
	confere(p.frade.preso(), "aos 0,48 s ainda está no golpe")
	await jogar(0.06)
	confere(not p.frade.preso(), "aos 0,54 s já pode andar ou usar outro botão")
	p.frade._tentar("atacar")
	confere(p.frade.ator.tempo > 0.3, "mas outro golpe só a 1 s")
	await jogar(0.5)
	p.frade._tentar("atacar")
	confere(p.frade.ator.tempo < 0.1, "a 1,04 s golpeia de novo")
	await fechar()


func teste_botao_apertado_cedo_fica_guardado() -> void:
	await abrir()
	var alvo := p.criar_campones("cepo", p.frade.position + Vector3(0, 0, -3.0), true)
	p.frade.pedir("atacar")
	await jogar(0.1)
	p.frade.pedir("atacar")  # cedo demais: a espera de 0,25 s vence antes
	await jogar(1.0)
	igual(alvo.vida, 41, "não devia repetir o golpe")
	p.frade.pedir("atacar")
	await jogar(0.85)
	p.frade.pedir("atacar")
	await jogar(0.8)
	igual(alvo.vida, 3, "três golpes no total")
	await fechar()


func teste_cepo_cai_em_4_tiros_ou_em_2_com_a_lamina_presa() -> void:
	await abrir()
	p.meu.critico._borda = INF
	var c := p.criar_campones("cepo", p.frade.position + Vector3(0, 0, -3.0), true)
	for i in 4:
		igual(c.vivo(), true, "vivo antes do tiro %d" % (i + 1))
		p.frade.pedir("atacar")
		await jogar(1.1)
	igual(c.vivo(), false, "vivo depois de 4 tiros")
	c = p.criar_campones("cepo", p.frade.position + Vector3(0, 0, -3.0), true)
	for i in 2:
		igual(c.vivo(), true, "vivo antes do tiro %d na lâmina" % (i + 1))
		c.agir("attack", c.ritmo_ataque)
		p.frade.protegido = true
		await jogar(0.75)  # lâmina presa de 0,71 a 1,45 s
		confere(c.descoberto(), "devia estar descoberto")
		p.frade.pedir("atacar")
		await jogar(1.4)
	igual(c.vivo(), false, "vivo depois de 2 tiros na lâmina")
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
	confere(not p.frade.apanhar(10, c), "0,25 s sem receber outro")
	await jogar(0.7)
	confere(p.frade.apanhar(10, c), "depois vale de novo")
	confere(p.frade.ator.acao != "hit", "mas ainda não tropeça")
	igual(p.frade.vida, p.frade.vida_maxima - 20, "calor")
	await jogar(2.0)
	p.frade.apanhar(10, c)
	igual(p.frade.ator.acao, "hit", "depois de 2,5 s tropeça")
	await jogar(0.3)
	confere(p.frade.apanhar(1, c), "0,3 s depois já apanha outra vez")
	await jogar(2.3)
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
