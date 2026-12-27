extends "res://testes/caso_de_partida.gd"
## Golpe em arco, segurar, exército, dízimo, habilidades e o chefe (gdd.md, seções 4, 9 e 12).


func _lacaio(onde: Vector3) -> Lacaio:
	var l := p.nascer_lacaio(onde, onde + Vector3(0, 0, -5)) as Lacaio
	p.lacaios.append(l)
	return l


func _pronto(l: Lacaio) -> void:
	await ate(func() -> bool: return l.pronto)


func teste_o_cabo_pega_quem_encosta_e_empurra() -> void:
	await abrir()
	var f := p.frade.position
	var frente := [p.criar_campones("cepo", f + Vector3(-0.8, 0, -1.2), true), p.criar_campones("ajudante", f + Vector3(0, 0, -1.3), true),
		p.criar_campones("restolha", f + Vector3(0.8, 0, -1.2), true)]
	var atras := p.criar_campones("cepo", f + Vector3(0, 0, 1.9), true)
	(p.frade as Frade).mana = 0.0
	p.frade.pedir("atacar")
	await jogar(0.3)
	for c: Campones in frente:
		igual(c.vida, c.vida_maxima - 9, "%s: 0,6 da base" % c.tipo)
	igual(atras.vida, atras.vida_maxima, "quem está atrás")
	confere((p.frade as Frade).mana < 2.0, "o cabo não gera mana")
	await jogar(0.6)
	var leve: float = -frente[1].position.z + f.z - 1.3
	var pesado: float = Vector2(frente[0].position.x, frente[0].position.z - f.z).length() - Vector2(0.8, 1.2).length()
	confere(leve > 1.1 and leve < 1.7, "o Ajudante andou %.2f m para trás" % leve)
	confere(pesado < leve * 0.6, "o Cepo é pesado: %.2f m" % pesado)
	(frente[1] as Campones).position = f + Vector3(0, 0, -1.3)
	p.frade.pedir("atacar")
	await jogar(0.1)
	confere(not (p.frade as Frade).golpe_de_agora.has("a_cada_s"), "o cabo só volta 3 s depois: agora atira")
	await fechar()


func teste_vizinha_cai_com_um_tiro_e_o_ajudante_com_dois() -> void:
	await abrir()
	var v := p.criar_campones("vizinha", p.frade.position + Vector3(0, 0, -3.0), true)
	p.frade.pedir("atacar")
	await jogar(1.05)
	igual(v.vivo(), false, "a Vizinha, depois de um")
	var a := p.criar_campones("ajudante", p.frade.position + Vector3(0, 0, -3.0), true)
	for i in 2:
		igual(a.vivo(), true, "o Ajudante antes do %dº" % (i + 1))
		p.frade.pedir("atacar")
		await jogar(1.05)
	igual(a.vivo(), false, "Ajudante depois de dois")
	await fechar()


func teste_segurar_repete_e_vai_ate_o_alvo() -> void:
	await abrir()
	var alvo := p.criar_campones("cepo", p.frade.position + Vector3(0, 0, -7.6), true)
	p.frade.segurando = true
	confere(await ate(func() -> bool:
		p.frade.direcao = Vector3.ZERO  # polegar solto
		return alvo.vida <= alvo.vida_maxima - 30, 4.0), "devia ir até ele e bater duas vezes")
	p.frade.segurando = false
	await jogar(0.6)
	var antes := alvo.vida
	await jogar(1.0)
	igual(alvo.vida, antes, "soltou, parou")
	await fechar()


func teste_andar_cancela_a_recuperacao_mas_nao_o_golpe() -> void:
	await abrir()
	var alvo := p.criar_campones("cepo", p.frade.position + Vector3(0, 0, -1.2), true)
	var de := p.frade.position
	p.frade.pedir("atacar")
	for i in 14:
		p.frade.direcao = Vector3(1, 0, 0)
		await passos(1)
	igual(p.frade.position, de, "antes do acerto fica no lugar")
	for i in 14:
		p.frade.direcao = Vector3(1, 0, 0)
		await passos(1)
	confere(alvo.vida < alvo.vida_maxima, "o golpe sai")
	confere(p.frade.position.x > de.x + 0.2, "anda antes do fim da animação")
	await fechar()


func teste_queda_nao_devolve_vida() -> void:
	await abrir()
	var l := _lacaio(p.frade.position + Vector3(1, 0, 0))
	await _pronto(l)
	p.frade.vida = 50
	p.criar_campones("restolha", Vector3(4, 0, -9), true).apanhar(999, l)
	igual(p.frade.vida, 50, "queda do lacaio não cura")
	p.criar_campones("restolha", Vector3(4, 0, -9), true).apanhar(999, p.frade)
	igual(p.frade.vida, 50, "nem a dele")
	await fechar()


func teste_sem_lacaio_a_vila_perde_o_medo() -> void:
	await abrir()
	p.quedas = 10
	var c := p.criar_campones("restolha", p.frade.position + Vector3(0, 0, -3))
	await passos(2)
	igual(p.frade.max_atacantes, int(Dados.tabela("rpg")["exercito"]["sem_lacaio"]["atacantes_no_venancio"]), "atacantes sem exército")
	c.ver_queda(c.position)
	confere(c.estado != Campones.Estado.RECUA, "ninguém recua")
	var l := _lacaio(p.frade.position + Vector3(1, 0, 0))
	await passos(2)
	igual(p.frade.max_atacantes, int(r["medo"]["atacantes_no_venancio"]), "atacantes com exército")
	c.ver_queda(c.position)
	igual(c.estado, Campones.Estado.RECUA, "com exército, o medo volta")
	confere(l.vivo(), "lacaio de pé")
	await fechar()


func teste_avancar_manda_e_fortalece_o_exercito() -> void:
	await abrir()
	var recusas := [0]
	var ouvir := func(_a: String) -> void: recusas[0] += 1
	Eventos.recusou.connect(ouvir)
	p.frade.pedir("avancar")
	igual(recusas[0], 1, "sem lacaio, recusa")
	igual(float(p.frade.recargas.get("avancar", 0.0)), 0.0, "recusa não gasta recarga")
	Eventos.recusou.disconnect(ouvir)
	var l := _lacaio(p.frade.position + Vector3(1, 0, 0))
	await _pronto(l)
	var alvo := p.criar_campones("cepo", p.frade.position + Vector3(0, 0, -8.8), true)
	alvo.vida_maxima = 999
	alvo.vida = 999
	p.frade.pedir("avancar")
	await jogar(0.55)
	confere(p.avancando(), "a ordem devia valer aos 0,5 s")
	confere(await ate(func() -> bool: return alvo.vida < 999, 4.0), "o lacaio devia chegar e bater")
	igual(999 - alvo.vida, int(r["lacaio"]["dano"]) * 2, "dano dobrado")
	confere(float(p.frade.recargas["avancar"]) > 5.0, "recarga")
	await fechar()


func teste_estalar_gasta_um_corpo_e_nenhum_lacaio_e_fere_em_volta() -> void:
	await abrir()
	var longe := _lacaio(p.frade.position + Vector3(3, 0, 1))
	await _pronto(longe)
	longe.figurante = true
	var perto := await por_corpo("restolha", 4.0)
	var outro := await por_corpo("restolha", 9.0)
	var a := p.criar_campones("vizinha", perto.position + Vector3(1, 0, -1), true)
	var b := p.criar_campones("cepo", perto.position + Vector3(-1.5, 0, 0), true)
	var c := p.criar_campones("cepo", perto.position + Vector3(0, 0, -5), true)
	p.frade.pedir("estalar")
	await jogar(0.55)
	igual([p.lacaios, perto.gasto, outro.gasto], [[longe] as Array[Lutador], true, false], "estoura o corpo que está no meio deles")
	igual([a.vivo(), b.vida_maxima - b.vida, c.vida_maxima - c.vida], [false, 16, 0], "quem o estouro pega: um fraco cai")
	igual([p.frade.vida, (p.frade as Frade).mana], [p.frade.vida_maxima, 100.0], "nem vida nem mana")
	igual((p.frade as Frade).regra_de("estalar")["recarga_s"], 1.5, "recarga")
	await fechar()


func teste_estalar_sem_corpo_a_12_m_diz_porque_e_nao_gasta_a_recarga() -> void:
	await abrir()
	_lacaio(p.frade.position + Vector3(0, 0, -2))
	await por_corpo("restolha", 12.6)
	p.criar_campones("cepo", p.frade.position + Vector3(0, 0, -3), true)
	var disse: Array = []
	var ouvir := func(a: String, porque: String) -> void: disse.append([a, porque])
	Eventos.recusou_porque.connect(ouvir)
	p.frade.pedir("estalar")
	await passos(3)
	Eventos.recusou_porque.disconnect(ouvir)
	igual(disse, [["estalar", "Sem corpo"]], "o botão diz")
	igual([float((p.frade as Frade).recargas.get("estalar", 0.0)), p.contas()], [0.0, 1], "nada gasto")
	await fechar()


func teste_cortejo_ergue_todos_e_o_que_passa_das_contas_dura_pouco() -> void:
	await abrir({"contas": 1})
	for i in 3:
		await por_corpo("restolha", 1.0 + i)
	p.frade.pedir("cortejo")
	await jogar(0.9)
	igual(p.contas(), 3, "lacaios")
	igual(p.corpos.size(), 0, "corpos")
	igual(p.frade.vida, p.frade.vida_maxima, "vida")
	confere((p.frade as Frade).mana < 60.0, "custa mana")
	await jogar(14.2)
	igual(p.contas(), 1, "só fica quem cabe nas contas")
	await fechar()


func teste_apanhar_no_meio_da_habilidade_nao_gasta_nada() -> void:
	await abrir()
	var l := _lacaio(p.frade.position + Vector3(1, 0, 0))
	await _pronto(l)
	var corpo := await por_corpo("restolha", 3.0)
	var inimigo := p.criar_campones("cepo", Vector3(5, 0, -3), true)
	p.frade.pedir("estalar")
	await jogar(0.3)
	p.frade.apanhar(18, inimigo)
	await jogar(0.6)
	confere(l.vivo() and not corpo.gasto, "o corpo continua")
	confere(p.frade.pode_usar("estalar"), "sem recarga gasta")
	await fechar()


func teste_martelo_prende_e_bate_de_novo() -> void:
	await abrir()
	var f := Campones.com_forca((r["inimigos"]["domingos"] as Dictionary).duplicate(), 0)  # já com o dano_deles do mundo
	var d := p.criar_campones("domingos", p.frade.position + Vector3(0, 0, -1.4), true)
	d.olhar_para(p.frade.position)
	d.golpear(p.frade)
	var acerta := d.ate_acertar()
	confere(acerta >= 0.65, "o aviso dura %.2f s" % acerta)
	await jogar(acerta - 0.1)
	igual(p.frade.vida, p.frade.vida_maxima, "a pausa no alto adia o acerto")
	await jogar(0.2)
	igual(p.frade.vida_maxima - p.frade.vida, int(f["dano"]), "a primeira batida")
	confere(p.frade.agarrado > 0.0, "pegou: ele não larga")
	await jogar(0.9)
	igual(p.frade.vida_maxima - p.frade.vida, int(f["dano"]) + int(f["dano_segundo"]), "a segunda")
	await jogar(0.3)
	igual(p.frade.agarrado, 0.0, "solta")
	await fechar()


func teste_quem_sai_do_martelo_escapa_das_duas_batidas() -> void:
	await abrir()
	var d := p.criar_campones("domingos", p.frade.position + Vector3(0, 0, -1.4), true)
	d.olhar_para(p.frade.position)
	d.golpear(p.frade)
	await jogar(0.3)
	p.frade.position.x += 3.0
	await jogar(1.0)
	igual(p.frade.vida, p.frade.vida_maxima, "escapou")
	await fechar()


func teste_chefe_ferido_chama_reforco() -> void:
	await abrir({"vazia": false})
	for g in p.grupos:
		g.criado = true
		g.disparado = true
	var g := p.grupo("portas")
	g.criado = false
	g.criar()
	p.frade.protegido = true
	await jogar(2.0)
	var chefe: Campones = p.camponeses.filter(func(c: Campones) -> bool: return c.tipo == "domingos")[0]
	var antes := g.vivos.size() + g._faltam.size()
	chefe.apanhar(int(chefe.vida_maxima * 0.4), p.frade)
	confere(await ate(func() -> bool: return g._reforcos == 1, 8.0), "devia chamar abaixo de 66%")
	igual(g.vivos.size() + g._faltam.size(), antes + 4, "vêm quatro")
	await fechar()


func teste_variante_parte_da_base() -> void:
	var base := Campones.ficha_de("cepo")
	var m := Campones.ficha_de("miliciano")
	igual(m["vida"], float(base["vida"]) * 1.25, "vida do Miliciano")
	igual(m["slug"], base["slug"], "modelo")
	igual(Campones.ficha_de("ajudante")["alcance"], base["alcance"], "o Ajudante herda o alcance")


func teste_figuras_em_cena_ficam_no_teto() -> void:
	await abrir()
	for i in 7:
		_lacaio(p.frade.position + Vector3(i - 3, 0, 2))
	for i in 3:
		await por_corpo("restolha", 1.0 + i)
	p.frade.pedir("cortejo")
	await jogar(0.9)
	igual(p.contas(), 9, "no máximo dois além das contas")
	for i in 3:
		p.criar_campones("vizinha", p.frade.position + Vector3(i, 0, -5), true).apanhar(999, p.frade)
	await jogar(2.5)
	igual(p.corpos.size(), 4, "todos ficam")
	for i in 15:
		p._corpo_antigo(p.frade.position + Vector3(i - 7, 0, 6), p.meu)
	igual(p.corpos.size(), 15 - 2, "corpos cedem lugar aos lacaios a mais")
	await fechar()
