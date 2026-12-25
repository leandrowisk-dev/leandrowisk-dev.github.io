extends "res://testes/caso_de_partida.gd"
## O modo "botao" (regras.json, erguer.modo): erguer e colher à mão, com as bordas.


func teste_erguer_ocupa_conta_nao_custa_nada_e_o_lacaio_luta_sozinho() -> void:
	await abrir()
	var corpo: Corpo = await por_corpo("restolha")
	var antes := p.frade.vida
	p.frade.pedir("erguer")
	igual(p.frade.ator.acao, "summon", "ação")
	await jogar(0.72)
	igual(p.frade.vida, antes, "vida antes do efeito")
	igual(p.contas(), 0, "contas antes do efeito")
	await jogar(0.14)
	igual([p.frade.vida, (p.frade as Frade).mana], [antes, 100.0], "vida e mana depois do efeito")
	igual(p.contas(), 1, "contas depois do efeito")
	confere(corpo.gasto, "o corpo devia afundar")
	confere(not p.lacaios[0].pronto, "o lacaio ainda nasce")
	await jogar(1.4)
	confere(p.lacaios[0].pronto, "o lacaio devia estar pronto aos 1,86 s")
	var alvo := p.criar_campones("restolha", p.lacaios[0].position + Vector3(0, 0, -3), true)
	confere(await ate(func() -> bool: return alvo.vida < alvo.vida_maxima, 6.0), "o lacaio não lutou sozinho")
	igual(alvo.vida_maxima - alvo.vida, int(r["lacaio"]["dano"]), "dano do lacaio")
	await fechar()


func teste_venancio_livre_depois_do_chamado() -> void:
	await abrir()
	await por_corpo("restolha")
	p.frade.pedir("erguer")
	p.frade.direcao = Vector3(1, 0, 0)
	var de := p.frade.position
	for i in 52:  # 0,87 s com o polegar apertado: não cancela nem anda
		p.frade.direcao = Vector3(1, 0, 0)
		await passos(1)
	igual(p.frade.position, de, "posição durante o chamado")
	for i in 14:
		p.frade.direcao = Vector3(1, 0, 0)
		await passos(1)
	confere(p.frade.position.x > de.x, "devia andar aos 0,95 s")
	igual(p.contas(), 1, "contas")
	await fechar()


func teste_apanhar_antes_do_efeito_desfaz_o_chamado() -> void:
	await abrir()
	var corpo: Corpo = await por_corpo("cepo")
	corpo.resta = 0.5
	var inimigo := p.criar_campones("restolha", Vector3(5, 0, -3), true)
	p.frade.pedir("erguer")
	await jogar(0.6)
	igual(corpo.resta, 0.5, "relógio do corpo parado durante o chamado")
	var antes := p.frade.vida
	p.frade.apanhar(10, inimigo)
	igual(p.frade.vida, antes - 10, "vida: só o golpe")
	igual(p.frade.ator.acao, "hit", "ação")
	igual(p.contas(), 0, "contas")
	confere(corpo.usavel(), "o corpo devia continuar servindo")
	confere(corpo.resta >= float(r["corpo"]["minimo_apos_interrupcao_s"]), "o corpo devia ter pelo menos 2 s")
	await jogar(1.5)
	igual(p.contas(), 0, "contas depois")
	igual(p.find_children("*", "Lacaio", false, false).size(), 0, "lacaios em cena")
	await fechar()


func teste_apanhar_depois_do_efeito_nao_impede_o_lacaio() -> void:
	await abrir()
	await por_corpo("restolha")
	var inimigo := p.criar_campones("restolha", Vector3(5, 0, -3), true)
	p.frade.pedir("erguer")
	await jogar(0.85)
	var antes := p.frade.vida
	p.frade.apanhar(10, inimigo)
	igual(p.frade.vida, antes - 10, "vida")
	igual(p.frade.ator.acao, "summon", "não tropeça")
	await jogar(1.4)
	confere(p.contas() == 1 and p.lacaios[0].pronto, "o lacaio devia nascer mesmo assim")
	await fechar()


func teste_atacar_desiste_do_chamado_so_antes_do_efeito() -> void:
	await abrir()
	var corpo: Corpo = await por_corpo("restolha")
	p.frade.pedir("erguer")
	await jogar(0.5)
	p.frade.pedir("atacar")
	igual(p.frade.ator.acao, "attack", "ação ao desistir")
	igual(p.frade.vida, p.frade.vida_maxima, "vida ao desistir")
	confere(corpo.usavel(), "o corpo fica")
	await jogar(0.7)
	p.frade.pedir("erguer")
	await jogar(0.85)
	p.frade.pedir("atacar")
	igual(p.frade.ator.acao, "summon", "depois do efeito não desiste")
	igual(p.contas(), 1, "contas")
	await fechar()


func teste_contas_cheias_recusam() -> void:
	await abrir({"contas": 3})
	for i in 3:
		await erguer_ate_ficar_pronto()
	igual(p.contas(), 3, "contas")
	await por_corpo("restolha")
	var antes := p.frade.vida
	var recusas := [0]
	var ouvir := func(_a: String) -> void: recusas[0] += 1
	Eventos.recusou.connect(ouvir)
	p.frade.pedir("erguer")
	igual(recusas[0], 1, "recusas")
	confere(p.frade.ator.acao != "summon", "não devia chamar")
	igual(p.frade.vida, antes, "vida")
	p.lacaios[0].apanhar(999, null)
	igual(p.contas(), 2, "contas liberadas na hora")
	igual(p.corpos.size(), 1, "lacaio não deixa corpo")
	await passos(2)
	p.frade.pedir("erguer")
	igual(p.frade.ator.acao, "summon", "volta a funcionar")
	Eventos.recusou.disconnect(ouvir)
	await fechar()


func teste_sem_corpo_recusa() -> void:
	await abrir()
	p.frade.pedir("erguer")
	confere(p.frade.ator.acao != "summon", "chamou sem corpo")
	await fechar()


func teste_cair_durante_o_chamado_e_derrota() -> void:
	await abrir()
	await por_corpo("restolha")
	var inimigo := p.criar_campones("cepo", Vector3(5, 0, -3), true)
	p.frade.vida = 20
	p.frade.pedir("erguer")
	await jogar(1.1)
	p.frade.apanhar(25, inimigo)
	await passos(2)
	igual(p.estado, Partida.Estado.PERDENDO, "estado")
	igual(p.contas(), 0, "contas")
	igual(p.frade.ultimo_agressor, "Lenhador", "quem derrubou")
	await fechar()


func teste_colher_da_mana_e_nao_da_vida() -> void:
	await abrir()
	var f := p.frade as Frade
	for tipo: String in ["cepo", "restolha"]:
		var corpo: Corpo = await por_corpo(tipo)
		f.vida = 30
		f.mana = 20.0
		f.pedir("colher")
		await jogar(0.5)
		confere(f.mana < 25.0, "%s: mana antes da hora" % tipo)
		await jogar(0.2)
		confere(absf(f.mana - 30.0) < 1.5, "%s: mana depois: %.1f" % [tipo, f.mana])
		igual(f.vida, 30, "%s: corpo não dá vida" % tipo)
		confere(corpo.gasto, "%s: o corpo devia sumir" % tipo)
		await jogar(0.8)
	await por_corpo("cepo")
	f.mana = 100.0
	f.pedir("colher")
	confere(f.ator.acao != "cast", "de mana cheia, recusa")
	await fechar()


func teste_apanhar_interrompe_a_colheita_so_antes_da_hora() -> void:
	await abrir()
	var f := p.frade as Frade
	var corpo: Corpo = await por_corpo("cepo")
	var inimigo := p.criar_campones("restolha", Vector3(5, 0, -3), true)
	f.vida = 40
	f.mana = 0.0
	f.pedir("colher")
	await jogar(0.4)
	f.apanhar(10, inimigo)
	await jogar(0.5)
	igual(f.vida, 30, "vida interrompida")
	confere(f.mana < 4.0 and corpo.usavel(), "o corpo fica, e nada entra")
	await jogar(2.2)
	f.pedir("colher")
	await jogar(0.6)
	f.apanhar(10, inimigo)
	igual(f.ator.acao, "cast", "depois da hora não tropeça")
	igual(f.vida, 20, "vida")
	confere(f.mana > 8.0 + 3.0 * 3.2, "mana %.1f" % f.mana)
	await fechar()


func teste_espanto_para_os_vizinhos_e_nao_repete() -> void:
	await abrir()
	await por_corpo("restolha")
	var perto := p.criar_campones("restolha", p.frade.position + Vector3(0, 0, -4))
	var longe := p.criar_campones("restolha", p.frade.position + Vector3(0, 0, -10))
	p.frade.max_atacantes = 0  # ninguém ataca: só o espanto interessa
	p.frade.pedir("erguer")
	await jogar(0.85)
	igual(perto.estado, Campones.Estado.ESPANTO, "quem está perto")
	confere(longe.estado != Campones.Estado.ESPANTO, "quem está longe não se espanta")
	await jogar(0.8)
	igual(perto.estado, Campones.Estado.ESPANTO, "ainda aos 0,8 s")
	await jogar(0.3)
	confere(perto.estado != Campones.Estado.ESPANTO, "passa depois de 1 s")
	perto.espantar(p.frade.position, 1.0, 8.0)
	confere(perto.estado != Campones.Estado.ESPANTO, "não se espanta de novo antes de 8 s")
	await fechar()
