extends CasoDeTeste
## Vale para qualquer jogo: todo personagem do elenco funciona de verdade na engine.


## Não luta como os outros: não corre nem tropeça, e o golpe dela é um ciclo. Os gestos dela são de teste_besta.gd.
const DE_OUTRA_FEICAO: Array[String] = ["gigante-do-ossario"]


func teste_todos_carregam_com_as_animacoes_basicas() -> void:
	var elenco := Dados.tabela("elenco")
	confere(not elenco.is_empty(), "o elenco está vazio")
	for slug: String in elenco:
		var ator := Ator.new()
		add_child(ator)
		confere(ator.carregar(slug), "%s não carregou" % slug)
		if ator.ficha.get("parado", false):  # gente que só está ali: não anda nem golpeia
			confere(ator.tem("idle") and ator.tem("talk") and not ator.ficha.has("kits"), "%s: parado e a falar" % slug)
			igual(ator.tocador.get_animation("idle").loop_mode, Animation.LOOP_LINEAR, "%s: idle repete" % slug)
			ator.queue_free()
			continue
		if slug in DE_OUTRA_FEICAO:
			ator.queue_free()
			continue
		for acao: String in ["idle", "walk", "run", "attack", "hit", "death"]:
			confere(ator.tem(acao), "%s não tem %s" % [slug, acao])
		for acao: String in ["idle", "walk", "run"]:
			if not ator.tem(acao):
				continue
			confere(ator.tocador.get_animation(acao).loop_mode == Animation.LOOP_LINEAR, "%s: %s não repete" % [slug, acao])
		confere(ator.ficha.get("impactos", {}).get("attack", -1.0) > 0.0, "%s sem o tempo do golpe" % slug)
		ator.queue_free()


func teste_kits_seguem_o_esqueleto() -> void:
	conferencias += 1  # num elenco sem kits não há o que conferir
	for slug: String in Dados.tabela("elenco"):
		var ator := Ator.new()
		add_child(ator)
		ator.carregar(slug)
		for encaixe: String in ator.ficha.get("kits", {}):
			for nivel: String in ator.ficha["kits"][encaixe]:
				ator.equipar(encaixe, nivel)
				var malha: MeshInstance3D = ator._pecas[encaixe]
				confere(malha.get_node_or_null(malha.skeleton) == ator.esqueleto, "%s: %s %s fora do esqueleto" % [slug, encaixe, nivel])
				for i in malha.skin.get_bind_count():
					var osso := malha.skin.get_bind_name(i)
					confere(osso == &"" or ator.esqueleto.find_bone(osso) >= 0, "%s: %s %s pede o osso %s" % [slug, encaixe, nivel, osso])
		ator.queue_free()


func teste_golpe_tira_vida_so_na_hora_do_impacto() -> void:
	var slugs: Array = Dados.tabela("elenco").keys().filter(func(s: String) -> bool: return not Dados.ficha(s).get("parado", false) and s not in DE_OUTRA_FEICAO)
	for slug: String in slugs:
		var heroi := Lutador.criar(slug, Vector3(0, 0, 0))
		var alvo := Lutador.criar(slugs[0], Vector3(0, 0, 1.1))
		add_child(heroi)
		add_child(alvo)
		alvo.olhar_para(Vector3.ZERO)
		var tempo: float = heroi.ator.ficha["impactos"]["attack"]
		confere(heroi.atacar(), "%s não atacou" % slug)
		await esperar(tempo - 0.15)
		igual(alvo.vida, alvo.vida_maxima, "%s: vida do alvo antes do impacto" % slug)
		await esperar(0.35)
		igual(alvo.vida, alvo.vida_maxima - 1, "%s: vida do alvo depois do impacto" % slug)
		heroi.queue_free()
		alvo.queue_free()
		await get_tree().process_frame


func teste_morto_nao_age() -> void:
	var l := Lutador.criar(Dados.tabela("elenco").keys()[0], Vector3.ZERO)
	add_child(l)
	l.apanhar(99, l)
	igual(l.vivo(), false, "vivo")
	igual(l.atacar(), false, "ataque de morto")
	igual(l.ator.acao, "death", "ação")
	l.queue_free()


func teste_golpe_dado_correndo_nao_acelera() -> void:
	var ator := Ator.new()
	add_child(ator)
	ator.carregar(Dados.tabela("elenco").keys()[0])
	ator.locomover(4.5)
	confere(ator.tocador.speed_scale > 1.2, "a corrida devia acelerar as pernas")
	ator.agir("attack")
	igual(ator.tocador.speed_scale, 1.0, "ritmo do golpe")
	ator.queue_free()


func teste_so_o_golpe_fere() -> void:
	var slug: String = Dados.tabela("elenco").keys()[0]
	var heroi := Lutador.criar(slug, Vector3.ZERO)
	var alvo := Lutador.criar(slug, Vector3(0, 0, 1.1))
	add_child(heroi)
	add_child(alvo)
	heroi.ator.impacto.emit("cast")
	igual(alvo.vida, alvo.vida_maxima, "vida depois de um impacto que não é golpe")
	heroi.queue_free()
	alvo.queue_free()
