extends "res://testes/caso_de_partida.gd"
## Beber é só imagem: um gesto dos braços e da cabeça por cima do que o corpo faz.


func teste_beber_mexe_o_braco_e_deixa_as_pernas() -> void:
	await abrir()
	var f := p.frade as Frade
	var e := f.ator.esqueleto
	await jogar(0.5)
	var mao := e.find_bone("mixamorig_LeftHand")
	var pe := e.find_bone("mixamorig_LeftFoot")
	var antes := [e.get_bone_global_pose(mao).origin, e.get_bone_global_pose(pe).origin]
	f.vida = 20
	f.pedir("beber")
	igual(f.vida, 55, "a cura é no toque")
	igual(f.ator.acao, "idle", "beber não é ação: ele continua livre")
	await jogar(0.28)
	confere((e.get_bone_global_pose(mao).origin as Vector3).distance_to(antes[0]) > 0.25, "a mão não subiu")
	confere((e.get_bone_global_pose(pe).origin as Vector3).distance_to(antes[1]) < 0.05, "o pé mexeu")
	await jogar(0.6)
	igual(f.ator.por_cima_em(), -1.0, "acabou")
	confere((e.get_bone_global_pose(mao).origin as Vector3).distance_to(antes[0]) < 0.08, "a mão não voltou")
	await fechar()


func teste_golpe_corta_o_gesto_de_beber_e_no_golpe_so_ha_luz() -> void:
	await abrir()
	var f := p.frade as Frade
	f.vida = 20
	f.pedir("beber")
	await jogar(0.1)
	f.pedir("atacar")
	igual(f.ator.acao, "attack", "o golpe espera pelo gole")
	await jogar(0.1)
	igual(f.ator.por_cima_em(), -1.0, "o gesto ficou por cima do golpe")
	await jogar(1.0)
	f.pedir("atacar")
	await jogar(0.05)
	f.vida = 20
	f.beber()
	igual([f.vida, f.ator.por_cima_em()], [55, -1.0], "a meio do golpe cura sem mexer a mão")
	await fechar()


func teste_no_meio_do_golpe_o_frasco_aparece_na_mao_e_some() -> void:
	await abrir()
	var f := p.frade as Frade
	var frasco := Frasco.new(Classe.atual())
	add_child(frasco)
	f.pedir("atacar")
	await jogar(0.05)
	f.vida = 20
	f.beber()
	await jogar(0.2)
	confere(frasco.visible, "o frasco não apareceu")
	confere(frasco.global_position.distance_to(f.ponto("frasco")) < 0.05, "o frasco não está na mão")
	await jogar(0.6)
	confere(not frasco.visible, "o frasco ficou à vista")
	frasco.queue_free()
	await fechar()
