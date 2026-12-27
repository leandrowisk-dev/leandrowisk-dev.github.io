extends "res://testes/caso_de_partida.gd"
## Critério 7 do GDD e limites de corpos no chão.


func teste_corpo_pisca_e_some() -> void:
	await abrir()
	var corpo: Corpo = await por_corpo("restolha")
	await jogar(13.8)
	confere(not corpo.piscando(), "cedo demais para piscar")
	await jogar(0.4)
	confere(corpo.piscando(), "devia piscar nos últimos 4 s")
	await jogar(3.6)
	confere(not corpo.gasto, "sumiu antes de 18 s")
	await jogar(0.3)
	confere(corpo.gasto, "devia sumir aos 18 s")
	igual(p.corpos.size(), 0, "corpos")
	p.frade.pedir("erguer")
	confere(p.frade.ator.acao != "summon", "corpo afundando não serve")
	await jogar(0.8)
	confere(not is_instance_valid(corpo), "devia sair de cena")
	await fechar()


func teste_so_serve_depois_da_queda() -> void:
	await abrir()
	var c := p.criar_campones("cepo", p.frade.position + Vector3(0, 0, -1), true)
	c.apanhar(999, p.frade)
	await jogar(1.6)
	igual(p.corpos.size(), 0, "corpos antes do fim da queda")
	await jogar(0.5)
	igual(p.corpos.size(), 1, "corpos depois da queda")
	await fechar()


func teste_corpo_demais_leva_o_mais_antigo() -> void:
	await abrir()
	var primeiro: Corpo = await por_corpo("restolha")
	for i in int(r["limites"]["corpos_no_chao"]):
		p._corpo_antigo(p.frade.position + Vector3(i * 0.5, 0, 4), p.meu)
	confere(not is_instance_valid(primeiro) or primeiro.gasto, "o mais antigo devia afundar")
	igual(p.corpos.size(), int(r["limites"]["corpos_no_chao"]), "corpos no chão")
	await fechar()


func teste_mira_o_corpo_mais_perto_e_no_alcance() -> void:
	await abrir()
	var longe: Corpo = await por_corpo("restolha", 2.7)
	igual(p.frade.corpo_mirado, longe, "corpo mirado")
	var perto: Corpo = await por_corpo("restolha", 0.8)
	igual(p.frade.corpo_mirado, perto, "o mais perto")
	p.frade.position.x += 4.0
	await passos(2)
	igual(p.frade.corpo_mirado, null, "fora do alcance")
	await fechar()
