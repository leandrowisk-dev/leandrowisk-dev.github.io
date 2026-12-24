extends "res://testes/caso_de_partida.gd"
## Os jeitos próprios de lutar (jogo/jeitos): a Garça, o Vara e a Fornada.


## `solto` = pensa e anda; senão, só faz o que o teste manda.
func _no(tipo: String, onde: Vector3, solto := false) -> Campones:
	var c := p.criar_campones(tipo, p.frade.position + onde, not solto)
	c.olhar_para(p.frade.position)
	return c


## Vai até a hora do acerto, e um pouco mais.
func _ate_acertar(c: Campones, folga := 0.12) -> void:
	await jogar(c.ate_acertar() + folga)


func teste_todo_golpe_novo_avisa_com_tempo_de_reagir() -> void:
	await abrir()
	for tipo: String in ["garca", "vara", "fornada", "domingos"]:
		var c := _no(tipo, Vector3(0, 0, -9))
		confere(c.ate_acertar() >= 0.65, "%s avisa só %.2f s antes" % [tipo, c.ate_acertar()])
		confere(c.ate_acertar() - c.ate_travar() >= 0.3, "%s: depois de travar sobram %.2f s" % [tipo, c.ate_acertar() - c.ate_travar()])
	await fechar()


func teste_a_flecha_acerta_quem_fica_parado() -> void:
	await abrir()
	var g := _no("garca", Vector3(0, 0, -6))
	g.golpear(p.frade)
	await jogar(g.ate_acertar() - 0.1)
	igual(p.frade.vida, p.frade.vida_maxima, "ainda não saiu")
	await jogar(0.9)
	igual(p.frade.vida_maxima - p.frade.vida, g.dano, "parado, leva a flecha")
	await fechar()


func teste_sair_do_risco_depois_de_travar_livra_da_flecha() -> void:
	await abrir()
	var g := _no("garca", Vector3(0, 0, -6))
	g.golpear(p.frade)
	await jogar(g.ate_travar() + 0.25)  # o tempo de uma pessoa ver
	p.frade.direcao = Vector3.RIGHT
	await jogar(1.4)
	igual(p.frade.vida, p.frade.vida_maxima, "um passo de lado basta")
	await fechar()


func teste_o_morto_no_caminho_leva_a_flecha() -> void:
	await abrir()
	var l := Lacaio.novo(p, p.frade.position + Vector3(0, 0, -2.5), false)
	p.add_child(l)
	p.lacaios.append(l)
	await ate(func() -> bool: return l.pronto)
	var g := _no("garca", Vector3(0, 0, -6))
	g.golpear(p.frade)
	await jogar(g.ate_acertar())
	l.position = p.frade.position + Vector3(0, 0, -2.5)
	await jogar(0.6)
	igual(p.frade.vida, p.frade.vida_maxima, "o Venâncio está coberto")
	confere(l.vida < l.vida_maxima or not l.vivo(), "o morto levou no lugar dele")
	await fechar()


func teste_apanhar_cala_a_garca() -> void:
	await abrir()
	var g := _no("garca", Vector3(0, 0, -6))
	g.golpear(p.frade)
	await jogar(0.6)
	g.apanhar(3, p.frade)
	await jogar(1.0)
	igual(p.get_children().filter(func(n: Node) -> bool: return n is Flecha).size(), 0, "nenhuma flecha saiu")
	igual(p.frade.vida, p.frade.vida_maxima, "não acertou")
	await fechar()


func teste_a_garca_foge_de_quem_chega_mas_cansa() -> void:
	await abrir()
	p.frade.protegido = true
	var g := _no("garca", Vector3(0, 0, -2), true)
	var longe := 0.0
	for i in 90:
		await passos(1)
		longe = maxf(longe, g.distancia(p.frade))
	confere(longe > 3.2, "fugiu até %.1f m" % longe)
	p.frade.position = g.position + Vector3(0, 0, 1.6)
	var de := g.position
	await jogar(0.8)
	confere(g.position.distance_to(de) < 1.5, "sem fôlego, não corre de novo: andou %.1f m" % g.position.distance_to(de))
	await fechar()


func teste_a_garca_nunca_mira_de_fora_do_quadro() -> void:
	await abrir()
	confere(p.no_quadro(p.frade.position + Vector3(-4, 0, -4)), "ao fundo, dentro")
	confere(not p.no_quadro(p.frade.position + Vector3(4, 0, 4)), "atrás da câmera, fora")
	p.frade.protegido = true
	var g := _no("garca", Vector3(6, 0, 6), true)
	for i in 600:
		await passos(1)
		if g.golpeando():
			confere(p.no_quadro(g.position), "mirou de %s" % (g.position - p.frade.position))
			break
	confere(g.golpeando(), "achou lugar e mirou")
	await fechar()


func teste_so_uma_mira_por_vez() -> void:
	await abrir()
	p.frade.protegido = true
	var um := _no("garca", Vector3(-1, 0, -6), true)
	var dois := _no("garca", Vector3(1, 0, -6), true)
	var tiros := 0
	for i in 480:
		await passos(1)
		confere(not (um.golpeando() and dois.golpeando()), "as duas miram juntas")
		tiros += int(um.golpeando() or dois.golpeando())
	confere(tiros > 0, "ninguém atirou")
	await fechar()


func teste_a_vara_passa_por_cima_da_primeira_fila_e_erra_quem_cola() -> void:
	await abrir()
	var v := _no("vara", Vector3(0, 0, -2.2))
	_no("ajudante", Vector3(0, 0, -1.2)).set_physics_process(false)
	v.golpear(p.frade)
	await _ate_acertar(v)
	igual(p.frade.vida_maxima - p.frade.vida, v.dano, "alcança por cima do da frente")
	await jogar(1.5)
	var antes := p.frade.vida
	v.position = p.frade.position + Vector3(0, 0, -0.7)
	v.golpear(p.frade)
	await _ate_acertar(v)
	igual(p.frade.vida, antes, "colado, passa por cima dele")
	await fechar()


func teste_a_pa_pega_todos_e_joga_longe() -> void:
	await abrir()
	var l := Lacaio.novo(p, p.frade.position + Vector3(0.9, 0, 0), false)
	p.add_child(l)
	p.lacaios.append(l)
	await ate(func() -> bool: return l.pronto)
	l.position = p.frade.position + Vector3(0.7, 0, 0)
	l.set_physics_process(false)
	var antes := l.vida
	var f := _no("fornada", Vector3(0, 0, -1.4))
	var d := f.distancia(p.frade)
	f.golpear(p.frade)
	await _ate_acertar(f, 0.5)
	igual(p.frade.vida_maxima - p.frade.vida, f.dano, "pega o Venâncio")
	confere(l.vida < antes, "e o morto ao lado")
	confere(f.distancia(p.frade) > d + 0.8, "joga longe: de %.1f para %.1f m" % [d, f.distancia(p.frade)])
	await fechar()


func teste_a_pa_fica_aberta_depois_do_golpe() -> void:
	await abrir()
	var f := _no("fornada", Vector3(0, 0, -1.4))
	f.golpear(p.frade)
	confere(not f.descoberto(), "no aviso não")
	await _ate_acertar(f, 0.35)
	confere(f.descoberto(), "depois de varrer, sim")
	await fechar()


func teste_grupo_nunca_junta_muitos_especiais() -> void:
	conferencias += 1
	var sorte := RandomNumberGenerator.new()
	for semente in 300:
		sorte.seed = semente
		for n in [3, 5, 8]:
			for forca in [0, 1, 2, 4, 7]:
				var t: Array = Bando.compor(sorte, n, forca, false)
				var e := t.filter(func(x: String) -> bool: return x in Bando.especiais())
				confere(e.size() <= ceili(n / 4.0), "%d em %d: %s" % [e.size(), n, e])
				confere(e.count("garca") <= 1, "duas de longe")
				if forca == 0:
					confere(e.is_empty(), "o começo é de gente comum")


## Letreiro, aviso, notícia e derrota saem do mesmo campo: ofício para gente repetida, alcunha para quem é um só, nome de batismo nunca.
func teste_na_tela_oficio_ou_alcunha_nunca_o_nome() -> void:
	for par: Array in [["garca", "Arqueira"], ["vara", "Forcado"], ["fornada", "Padeira"], ["cepo", "Lenhador"], ["restolha", "Ceifeira"], ["cravo", "o Cravo"]]:
		igual(Campones.ficha_de(par[0])["nome"], par[1], par[0])
	for tipo in Aquecimento.inimigos():
		var f := Campones.ficha_de(tipo)
		var nome: String = f["nome"]
		var um_so: bool = f.get("chefe", false) or f.get("elite", false)
		confere((nome.begins_with("o ") or nome.begins_with("a ")) == um_so, "%s aparece como %s" % [tipo, nome])
	var cena: GDScript = load("res://cenas/principal.gd")
	igual(cena.call("_quem_foi", "Arqueira"), "Uma arqueira", "gente repetida, na derrota")
	igual(cena.call("_quem_foi", "Forcado"), "Um forcado", "gente repetida, na derrota")
	igual(cena.call("_quem_foi", "o Cepo"), "O Cepo", "um só, na derrota")
	for frase in Conselhos.frases():
		for slug: String in Dados.tabela("elenco"):
			var de_batismo: String = (Dados.ficha(slug)["nome"] as String).get_slice(" ", 0)
			confere(slug in ["venancio-cardo", "lacaio-do-ermo"] or not frase.contains(de_batismo), "%s em: %s" % [de_batismo, frase])


## Quem não caiu enfrenta os especiais mais duros; a primeira morte volta ao normal, a segunda os tira. O Cravo não muda.
func teste_o_aperto_de_quem_nao_caiu_some_com_a_primeira_morte() -> void:
	var j := Jornada.nova({"semente": 1, "cenario": false})
	add_child(j)
	await passos(2)
	igual(j.dureza_dos_especiais(), 1.0, "sem cidade tomada, normal")
	j.mundo.forcas_tomadas["casal_do_souto"] = 0
	confere(j.mundo.conquistas() == 1, "uma cidade")
	confere(j.dureza_dos_especiais() > 1.0, "sem cair, aperta")
	j.mortes = 1
	igual(j.dureza_dos_especiais(), 1.0, "caiu uma vez")
	confere(j.quer_especiais(), "ainda aparecem")
	j.mortes = 2
	confere(not j.quer_especiais(), "caiu duas: gente de antes")
	j.queue_free()
	await get_tree().process_frame
	await get_tree().process_frame


func teste_a_folga_devolve_exatamente_o_grupo_de_antes() -> void:
	await abrir()
	var trocou := false
	for f in [1, 2, 4]:
		for i in 12:
			var b := Bando.novo(p, "b%d" % i, Vector2.ZERO, f)
			p.sorte.seed = i
			for t in Bando.compor(p.sorte, 6, f, false, [], false):
				b.por(t, Vector2.ZERO)
			var antes := b.membros.map(func(m: Dictionary) -> String: return m["tipo"])
			b.misturar_membros()
			trocou = trocou or antes != b.membros.map(func(m: Dictionary) -> String: return m["tipo"])
			b.so_comuns()
			igual(b.membros.map(func(m: Dictionary) -> String: return m["tipo"]), antes, "mesmo grupo")
	confere(trocou, "em algum deles entrou especial")
	await fechar()
