extends "res://testes/caso_de_partida.gd"
## A Besta do Ossário: doze segundos, um pisão a cada 1,5 s, três lacaios que voltam, e uma só Suprema de cada vez.

const ELA := "ossario_aberto"
var f: Frade
var h: Heroi


func _abre(escolhas: Array[String] = [], mortos := 0) -> void:
	await abrir()
	f = p.frade as Frade
	h = p.meu.heroi
	h.nivel = 12
	h.pontos = 20
	confere(h.escrever(ELA), "aprende a Besta: %s" % h.falta_para(ELA))
	for e in escolhas:
		confere(h.escrever(e), "escolhe %s: %s" % [e, h.falta_para(e)])
	f.habilidades.append(ELA)
	f.aplicar_heroi()
	p.meu.critico._borda = INF
	p.definir_contas(5)
	for i in mortos:
		var l := p.nascer_lacaio(Vector3(1.0 + i * 0.6, 0, 1.5), Vector3.ZERO) as Lacaio
		p.lacaios.append(l)
	await jogar(2.6)


func _saco(em: Vector3, vida := 5000) -> Campones:
	var c := p.criar_campones("restolha", f.position + em, true)
	c.vida = vida
	c.vida_maxima = vida
	return c


## O que este dano da habilidade tira dele, no nível e com as peças de agora.
func _dano(c: Campones, base: float) -> int:
	return p.meu.habilidade_em(c, base, false)


func _erguer() -> Besta:
	f.pedir(ELA)
	confere(await ate(func() -> bool: return p.meu.besta != null, 1.5), "não se ergueu")
	return p.meu.besta


func teste_sai_da_terra_e_pisa_sete_vezes_em_doze_segundos() -> void:
	await _abre()
	var c := _saco(Vector3(0, 0, -4.4))
	var t := 0
	f.pedir(ELA)
	while p.meu.besta == null and t < 120:
		await passos(1)
		t += 1
	confere(t >= 53 and t <= 56, "ergue-se aos 0,90 s do gesto: %d passos" % t)
	var b := p.meu.besta
	var quando: Array[float] = []
	var relogio := [0.0]
	var ouvir := func(_c: Vector3, _r: float, _p: Vector3, _n: int) -> void: quando.append(relogio[0])
	Eventos.besta_pisou.connect(ouvir)
	while p.meu.besta != null and relogio[0] < 14.0:
		await passos(1)
		relogio[0] += PASSO
	Eventos.besta_pisou.disconnect(ouvir)
	confere(absf(relogio[0] - 12.0) < 0.1, "fica 12 s: %.2f" % relogio[0])
	igual(quando.size(), 7, "pisões: %s" % str(quando))
	confere(absf(quando[0] - 2.67) < 0.08, "o primeiro aos 2,67 s: %.2f" % quando[0])
	for i in range(1, quando.size()):
		confere(absf(quando[i] - quando[i - 1] - 1.5) < 0.06, "um a cada 1,5 s: %.2f" % (quando[i] - quando[i - 1]))
	igual(5000 - c.vida, 7 * _dano(c, 20.0), "20 de cada vez, com o que ele tem")
	confere(not b.vivo() and b.ator.acao == "death", "desfaz-se")
	confere(f.falta_a_ultimate() > 59.0, "a recarga começa quando ela cai: %.1f" % f.falta_a_ultimate())
	await fechar()


func teste_o_primeiro_pisao_atordoa_e_so_fere_quem_esta_na_roda() -> void:
	await _abre()
	var dentro := _saco(Vector3(0.5, 0, -5.0))
	var fora := _saco(Vector3(0, 0, -8.6))
	var foge := _saco(Vector3(-0.8, 0, -4.6))
	var b := await _erguer()
	await jogar(1.0)
	foge.estado = Campones.Estado.FOGE
	var tira := _dano(dentro, 20.0)
	await ate(func() -> bool: return b.pisadas == 1, 3.0)
	confere(dentro.atordoado() and dentro.vida == 5000 - tira, "na roda: %d" % dentro.vida)
	igual([fora.vida, foge.vida], [5000, 5000], "longe, e quem foge")
	await fechar()


func teste_ocupa_tres_lugares_e_os_lacaios_voltam_com_a_vida_que_tinham() -> void:
	await _abre([], 5)
	igual(p.contas(), 5, "exército cheio")
	(p.lacaios[1] as Lacaio).vida = 7
	var b := await _erguer()
	igual([p.lacaios.size(), b.guardados.size(), p.contas()], [2, 3, 5], "sobram dois, e as contas continuam cheias")
	confere(b.guardados.any(func(g: Dictionary) -> bool: return g["vida"] < 0.5), "o ferido é dos que saem")
	b.resta = 0.1
	await ate(func() -> bool: return p.meu.besta == null, 3.0)
	igual([p.lacaios.size(), p.contas()], [5, 5], "voltaram os três")
	confere(p.lacaios.any(func(l: Lutador) -> bool: return l.vida == 7), "o ferido volta ferido")
	await fechar()


func teste_quem_a_mata_ganha_tempo_e_a_vila_bate_nela() -> void:
	await _abre()
	var b := await _erguer()
	await jogar(1.7)
	igual(b.vida_maxima, roundi(float(r["lacaio"]["vida"]) * h.vezes("lacaio_vida_pct") * 6.0), "vida de seis lacaios")
	confere(b in p.mortos() and b.is_in_group(Lutador.GRUPO), "é um dos mortos dele")
	b.apanhar(99999, null)
	await passos(2)
	confere(p.meu.besta == null and f.falta_a_ultimate() > 59.0, "caiu, e conta a recarga inteira")
	confere(not f.pode_usar(ELA), "só daqui a um minuto")
	await fechar()


func teste_as_tres_transformacoes() -> void:
	await _abre(["besta_que_desaba"])
	var c := _saco(Vector3(0, 0, -7.5))
	var b := await _erguer()
	await jogar(1.6)
	c.position = b.position + b.global_basis.z * 5.0
	var antes := c.vida
	b.resta = 0.0
	await jogar(1.0)
	igual(antes - c.vida, _dano(c, 60.0), "60 na faixa de 6 m")
	await fechar()
	await _abre(["besta_da_porta"])
	b = await _erguer()
	igual(b.vida_maxima, roundi(float(r["lacaio"]["vida"]) * h.vezes("lacaio_vida_pct") * 12.0), "aguenta o dobro")
	var onde := b.position
	_saco(Vector3(0, 0, -9.5))
	await jogar(4.0)
	igual(b.position, onde, "não anda")
	await fechar()
	await _abre(["besta_que_abraca"])
	var fraco := _saco(Vector3(0.6, 0, -4.4), 200)
	var forte := _saco(Vector3(-0.6, 0, -4.4))
	b = await _erguer()
	await ate(func() -> bool: return b.pisadas == 1, 3.0)
	confere(forte.estados.resta("atordoamento") > 3.5 and fraco.estados.resta("atordoamento") < 2.0, "4 s no mais forte: %.1f e %.1f" % [forte.estados.resta("atordoamento"), fraco.estados.resta("atordoamento")])
	await fechar()


func teste_os_ajustes() -> void:
	await _abre(["besta_guarda", "besta_dura"])
	igual([f.regra_de(ELA)["dura_s"], f.regra_de(ELA)["vida_dela"]], [16.0, 6.0], "mais 4 s")
	await _erguer()
	await passos(3)
	igual(h.do_momento["reducao_dano_pct"], 25.0, "à sombra dela")
	f.position += Vector3(0, 0, 9)
	await passos(3)
	igual(h.do_momento["reducao_dano_pct"], 0.0, "longe dela")
	await fechar()
	await _abre(["besta_larga", "besta_mana"])
	igual([f.regra_de(ELA)["raio_m"], f.regra_de(ELA)["cheia_mais"]], [3.7, 1.0], "mais larga")
	_saco(Vector3(0, 0, -4.4))
	var b := await _erguer()
	f.mana = 0.0
	await ate(func() -> bool: return b.pisadas == 1, 3.0)
	confere(f.mana >= 10.0, "dá mana: %.1f" % f.mana)
	await fechar()


func teste_so_uma_suprema_e_trocar_nao_encurta_a_recarga() -> void:
	await _abre()
	h.escrever("besta_larga")
	var antes := h.pontos + h.gastos()
	confere(h.escrever("oficio_de_trevas"), "troca: %s" % h.falta_para("oficio_de_trevas"))
	igual([h.ultimate(), h.tem(ELA), h.tem("besta_larga"), h.pontos + h.gastos()], ["oficio_de_trevas", false, false, antes], "os pontos voltam todos")
	confere(not h.escrever(ELA, false), "na luta não se troca")
	f.aplicar_heroi()
	f.repor_a_ultimate(40.0)
	h.escrever(ELA)
	f.aplicar_heroi()
	igual([f.ultimate(), f.falta_a_ultimate()], [ELA, 40.0], "a recarga passa para a nova")
	confere(not h.levar(ELA, 0), "não vai para a barra")
	await fechar()


func teste_ele_cai_e_ela_desfaz_se() -> void:
	await _abre([], 3)
	await _erguer()
	f.apanhar(99999, null)
	await passos(2)
	igual([p.meu.besta, p.lacaios.size() <= 3], [null, true], "sem dono não há Besta")
	await fechar()


func teste_tem_os_gestos_que_a_regra_pede() -> void:
	var a := Ator.new()
	add_child(a)
	a.carregar("gigante-do-ossario")
	for g: String in ["spawn", "idle", "walk", "stomp", "death"]:
		confere(a.tem(g), "sem %s" % g)
	igual([a.tocador.get_animation("stomp").length, a.tocador.get_animation("spawn").length], [3.0, 1.5], "os tempos de regras.json")
	# no primeiro acerto o punho direito está em baixo e à frente dela; no segundo, o esquerdo
	a.tocador.play("stomp", 0.0)
	for i in 2:
		var mao: String = ["mao_D", "mao_E"][i]
		var bate := float(r["besta"]["acertos_anim_s"][i])
		a.tocador.seek(bate - 0.35, true)
		var no_ar := a.osso_em(mao).origin.y
		a.tocador.seek(bate, true)
		var onde := a.osso_em(mao).origin
		confere(onde.y < no_ar - 0.8 and onde.z > 0.8 and signf(onde.x) == [-1.0, 1.0][i], "%s: %s, vinha de %.2f" % [mao, onde, no_ar])
	a.queue_free()


## Sem uma cópia viva, cada Besta montava o sombreador outra vez a meio da luta: 5 programas e um quadro de 1 s.
func teste_a_tinta_fica_viva_depois_de_ela_cair() -> void:
	await _abre()
	var antes := Ator.so_regras
	Ator.so_regras = false
	var b := Besta.nova(p, f.regra_de(ELA), p.meu, Vector3(0, 0, -3))
	p.add_child(b)
	var a_dela := b._brilho
	b.free()
	Ator.so_regras = antes
	confere(Besta._tinta != null and Besta._tinta != a_dela, "a tinta de todas não é a de uma")
	igual(Besta._tinta.distance_fade_mode, a_dela.distance_fade_mode, "o mesmo sombreador")
	await fechar()


## Com dano de sobra, um uso inteiro (sete pisões e a queda) não passa de 20% de um chefe nem de 60% de uma elite. O comum não tem teto.
func teste_um_uso_tem_teto_no_chefe_e_no_forte() -> void:
	await _abre(["besta_que_desaba"])
	var regra := f.regra_de(ELA)
	igual(regra["teto_por_uso_pct"], {"chefe": 20.0, "forte": 60.0}, "o que os dados dizem")
	var chefe := p.criar_campones("almotace", f.position + Vector3(0, 0, -4.4), true)
	var forte := p.criar_campones("miliciano", f.position + Vector3(1.4, 0, -4.4), true)
	forte.virar_elite(["muro"])
	var comum := _saco(Vector3(-1.4, 0, -4.4))
	var lugar := {chefe: chefe.position, forte: forte.position, comum: comum.position}
	for c: Campones in lugar:
		c.vida_maxima = 1000
		c.vida = 1000
	var b := await _erguer()
	b.regra["dano"] = 400.0
	b.regra["queda_dano"] = 400.0
	b.regra["raio_m"] = 5.0
	confere(await ate(func() -> bool:
		for c: Variant in lugar:
			if is_instance_valid(c) and (c as Campones).vivo():
				(c as Campones).position = lugar[c]
		return p.meu.besta == null, 14.0), "não acabou")
	await jogar(2.0)
	confere(b.pisadas >= 5, "pisou %d vezes" % b.pisadas)
	igual([1000 - chefe.vida, 1000 - forte.vida], [200, 600], "20% e 60%")
	confere(not is_instance_valid(comum) or not comum.vivo(), "o comum cai")
	await fechar()


func teste_ruge_duas_vezes_e_chama_os_comuns_e_as_elites_mas_nao_o_chefe() -> void:
	await _abre()
	var perto := _saco(Vector3(3.0, 0, -6.0))
	var elite := _saco(Vector3(-3.0, 0, -6.0))
	elite.virar_elite(["brasa"])
	var longe := _saco(Vector3(0, 0, -13.0))
	var chefe := p.criar_campones("almotace", f.position + Vector3(0, 0, -7.0), true)
	for c: Campones in [perto, elite, longe, chefe]:
		c.parado = true
		c.vida_maxima = 50000
		c.vida = 50000
	var rugiu := [0]
	var ouvir := func(_q: Node3D, _r: float, _s: float) -> void: rugiu[0] += 1
	Eventos.besta_rugiu.connect(ouvir)
	var b := await _erguer()
	await ate(func() -> bool: return b.rugidos == 1, 2.0)
	igual([perto.quem_o_chama(), elite.quem_o_chama(), longe.quem_o_chama(), chefe.quem_o_chama()], [b, b, null, null], "comum e elite perto; longe e chefe não")
	igual([perto._escolher_alvo(), b.max_atacantes], [b, 12], "vem a ela, e cabem mais em volta")
	await jogar(3.1)
	igual([perto.quem_o_chama(), b.max_atacantes], [null, 5], "passados 3 s, acaba")
	await ate(func() -> bool: return b.rugidos == 2, 5.0)
	confere(b.resta <= 6.0 and b.resta > 4.4, "o segundo a meio: %.1f s por gastar" % b.resta)
	await ate(func() -> bool: return p.meu.besta == null, 8.0)
	igual(rugiu[0], 2, "só dois")
	Eventos.besta_rugiu.disconnect(ouvir)
	await fechar()


func teste_o_rugido_tira_do_heroi_quem_ja_vinha_e_acaba_com_ela() -> void:
	await _abre()
	var vem: Array[Campones] = []
	for i in 6:
		var c := _saco(Vector3(-2.5 + i, 0, -6.5))
		c.parado = false
		c.lutar()
		vem.append(c)
	var b := await _erguer()
	await ate(func() -> bool: return b.rugidos == 1, 2.0)
	await passos(3)
	confere(vem.all(func(c: Campones) -> bool: return c.golpeando() or p.vez.alvo_de(c) in [null, b]), "ninguém continua a caminho dele")
	await jogar(1.5)
	confere(vem.any(func(c: Campones) -> bool: return p.vez.alvo_de(c) == b), "batem nela")
	b.apanhar(99999, null)
	await passos(3)
	igual(vem.filter(func(c: Campones) -> bool: return c.quem_o_chama() != null).size(), 0, "caída, já não chama ninguém")
	await fechar()
