extends "res://testes/caso_de_partida.gd"
## A vila responde a quem atira de longe: Arqueira em cada quarteirão, chefe que investe, e o tiro que acorda o grupo inteiro.

var _r: Dictionary = Dados.tabela("regras")["investida"]


func _chefe(tipo: String, longe: float) -> Campones:
	var c := p.criar_campones(tipo, p.frade.position + Vector3(0, 0, -longe))
	c.lutar()
	return c


## Fica a esta distância, sempre no mesmo rumo, até ele se decidir a correr.
func _ate_investir(c: Campones, limite := 8.0) -> float:
	var t := 0.0
	while t < limite and c.estado != Campones.Estado.INVESTE:
		c.position = p.frade.position + Vector3(0, 0, -6)
		await passos(1)
		t += 1.0 / 60.0
	return t


func teste_o_chefe_que_nao_alcanca_ninguem_investe_e_fere() -> void:
	await abrir()
	for tipo: String in ["estevao", "almotace", "cravo", "domingos"]:
		p.frade.vida = p.frade.vida_maxima
		var c := _chefe(tipo, 6.0)
		c.dano = 5
		var t := await _ate_investir(c)
		confere(absf(t - float(_r["sem_ninguem_s"])) < 0.2, "%s correu aos %.2f s" % [tipo, t])
		await jogar(float(_r["aviso_s"]) - 0.1)
		igual(p.frade.vida, p.frade.vida_maxima, "%s ainda avisa" % tipo)
		await jogar(1.2)
		igual(p.frade.vida_maxima - p.frade.vida, 5, "%s: parado, leva uma vez" % tipo)
		confere(c.estado != Campones.Estado.INVESTE, "acabou")
		igual(c.velocidade, float(c.ficha["velocidade"]), "volta ao passo dele")
		p.camponeses.erase(c)
		c.queue_free()
		await jogar(1.0)
	await fechar()


func teste_um_passo_de_lado_livra_da_investida() -> void:
	await abrir()
	var c := _chefe("estevao", 6.0)
	await _ate_investir(c)
	await jogar(float(_r["trava_s"]) + 0.1)
	var t := 0.0
	while t < 1.6:
		p.frade.direcao = Vector3.RIGHT if t < 0.5 else Vector3.ZERO
		await passos(1)
		t += 1.0 / 60.0
	igual(p.frade.vida, p.frade.vida_maxima, "saiu da faixa")
	await fechar()


func teste_a_esquiva_livra_da_investida() -> void:
	await abrir()
	var c := _chefe("estevao", 6.0)
	await _ate_investir(c)
	await ate(func() -> bool: return c.distancia(p.frade) < 2.2)
	p.frade.pedir("esquivar")
	await jogar(0.8)
	igual(p.frade.vida, p.frade.vida_maxima, "a esquiva deixa-o passar")
	await fechar()


func teste_o_morto_no_caminho_leva_e_nao_para_a_investida() -> void:
	await abrir()
	var l := Lacaio.novo(p, p.frade.position + Vector3(0, 0, 2.0), false)
	p.add_child(l)
	p.lacaios.append(l)
	await ate(func() -> bool: return l.pronto)
	l.set_physics_process(false)
	l.position = p.frade.position + Vector3(0, 0, -1.6)
	var c := _chefe("estevao", 6.0)
	await _ate_investir(c)
	await jogar(1.8)
	confere(p.frade.vida < p.frade.vida_maxima, "chega ao Venâncio na mesma")
	confere(not is_instance_valid(l) or l.vida < l.vida_maxima, "o morto levou")
	await fechar()


## Defeito: os mortos estão sempre em cima do chefe, e assim ele quase nunca corria.
func teste_com_um_morto_ao_pe_o_chefe_investe_na_mesma() -> void:
	await abrir()
	var c := _chefe("estevao", 6.0)
	var l := Lacaio.novo(p, c.position + Vector3(2.5, 0, 0), false)
	p.add_child(l)
	p.lacaios.append(l)
	var t := 0.0
	while t < 8.0 and c.estado != Campones.Estado.INVESTE:
		l.vida = l.vida_maxima
		c.position = p.frade.position + Vector3(0, 0, -6)
		l.position = c.position + Vector3(2.5, 0, 0)
		await passos(1)
		t += 1.0 / 60.0
	igual(c.estado, Campones.Estado.INVESTE, "corre")
	await fechar()


func teste_com_o_venancio_ao_pe_o_chefe_nao_investe() -> void:
	await abrir()
	var c := _chefe("estevao", 3.0)
	var t := 0.0
	while t < 5.0 and c.estado != Campones.Estado.INVESTE:
		p.frade.vida = p.frade.vida_maxima
		c.position = p.frade.position + Vector3(0, 0, -3)
		await passos(1)
		t += 1.0 / 60.0
	confere(c.estado != Campones.Estado.INVESTE, "luta de perto")
	await fechar()


func teste_tiro_nao_para_a_investida() -> void:
	await abrir()
	var c := _chefe("estevao", 6.0)
	await _ate_investir(c)
	c.apanhar(5, p.frade)
	igual(c.estado, Campones.Estado.INVESTE, "continua")
	await fechar()


func teste_a_caseira_do_casal_fica_como_esta() -> void:
	await abrir()
	igual(_chefe("caseira", 6.0).investida, null, "não corre")
	await fechar()


## Defeito: uma Vizinha que caía do primeiro tiro não acordava ninguém, e o primeiro ferido ganhava dois segundos de aviso.
func teste_um_tiro_acorda_o_grupo_inteiro() -> void:
	await abrir()
	for dano: int in [1, 9999]:
		var b := Bando.novo(p, "tiro%d" % dano, Vector2(p.frade.position.x, p.frade.position.z - 7.0), 0)
		b.acorda_a = 1.0
		for i in 3:
			b.por("ajudante", Vector2(p.frade.position.x + i * 1.5 - 1.5, p.frade.position.z - 7.0))
		b.montar()
		await passos(2)
		igual(b.fase, Bando.Fase.DORMINDO, "dormem")
		b.vivos[2].apanhar(dano, p.frade)
		igual(b.fase, Bando.Fase.ACORDADO, "acordaram")
		for c in b.vivos:
			confere(c.estado not in [Campones.Estado.DORME, Campones.Estado.OUVE, Campones.Estado.AVISA], "todos já vêm")
		b.dormir_de_novo()
	await fechar()


func teste_cada_quarteirao_de_vilar_em_diante_tem_uma_arqueira() -> void:
	for id: String in ["casal_do_souto", "vilar_do_ermo", "pedralva"]:
		for semente in 4:
			var j := Jornada.nova({"semente": semente, "cenario": false})
			add_child(j)
			await get_tree().physics_frame
			var c: Conquista = j.conquistas[id]
			if id == "pedralva":  # antes da segunda cidade, o quarteirão de quem vem direto do Casal só tem gente comum
				j.mundo.ja_tomou["casal_do_souto"] = 0
				j.mundo.ja_tomou["vilar_do_ermo"] = 0
			c.refazer()
			for q in c.quarteiroes.size():
				var ha := 0
				for b: Bando in c.quarteiroes[q]:
					ha += b.membros.filter(func(m: Dictionary) -> bool: return m["tipo"] == "garca" and not m["caiu"]).size()
				if id == "casal_do_souto":
					igual(ha, 0, "o Casal fica como está")
				else:
					confere(ha >= 1, "%s, quarteirão %d, semente %d: %d arqueiras" % [id, q, semente, ha])
			j.queue_free()
			await get_tree().process_frame


## Quem já caiu duas vezes na cidade continua a enfrentar só gente comum.
func teste_a_folga_tambem_dispensa_a_arqueira() -> void:
	var j := Jornada.nova({"semente": 1, "cenario": false})
	add_child(j)
	await get_tree().physics_frame
	var c: Conquista = j.conquistas["vilar_do_ermo"]
	c.derrotas[0] = 2
	c.refazer()
	for b in c.todos():
		confere("garca" not in b.de_pe(), "sem arqueira")
	j.queue_free()
	await get_tree().process_frame
