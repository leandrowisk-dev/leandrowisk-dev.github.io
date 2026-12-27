extends "res://testes/caso_de_partida.gd"
## Critérios 1 a 5 da revisão B1a: duas barras, golpe que gera, poção, esquiva e corpo que se ergue sozinho.

var f: Frade


func _abre(modo := "sozinho") -> void:
	await abrir({}, modo)
	f = p.frade as Frade
	p.meu.critico._borda = INF


## Alguém que não cai e não bate.
func _saco(onde: Vector3, tipo := "restolha") -> Campones:
	var c := p.criar_campones(tipo, f.position + onde, true)
	c.vida_maxima = 90000
	c.vida = 90000
	return c


# --- 1: habilidade nunca tira vida; nada diz "calor" ---

func teste_nenhuma_habilidade_tira_vida_e_todas_menos_o_estalar_gastam_mana() -> void:
	await _abre("botao")
	p.definir_contas(4)
	p.heroi.nivel = 9
	p.heroi.pontos = 30
	for id: String in ["pano_grosso", "mao_pesada", "cova_antiga"]:
		p.heroi.escrever(id)
	for qual: String in ["estilhaco", "avancar", "cova_antiga", "cortejo"]:
		for l in p.lacaios.duplicate():
			p.perder_lacaio(l)
			l.queue_free()
		var l := p.nascer_lacaio(f.position + Vector3(1, 0, -2), f.position) as Lacaio
		p.lacaios.append(l)
		await ate(func() -> bool: return l.pronto)
		await por_corpo("restolha", 1.5)
		f.habilidades.assign([qual])
		f.recargas.clear()
		f.vida = 61
		f.mana = 90.0
		var custo := int(f.regra_de(qual)["mana"])
		confere(custo > 0, "%s é de graça" % qual)
		f.pedir(qual)
		confere(await ate(func() -> bool: return f.mana < 90.0 or not f.preso(), 3.0), "%s não saiu" % qual)
		confere(f.mana >= 90.0 - custo and f.mana <= 90.0 - custo + 3.5, "%s: ficou com %.1f, custa %d" % [qual, f.mana, custo])
		igual(f.vida, 61, "%s tirou vida" % qual)
		await ate(func() -> bool: return not f.preso())
	await fechar()


## Todo texto que a tela pode mostrar mora num script de tela, num texto do jogo ou nos dados.
func teste_nada_na_tela_diz_calor_dizimo_nem_brasa() -> void:
	var achados: Array[String] = []
	var texto := RegEx.create_from_string("\"([^\"\\\\\\n]*)\"")
	var proibido := RegEx.create_from_string("(?i)\\b(calor|d[íi]zimo|transbordo|tr[ée]gua|ch[ãa]o frio)\\b")
	for pasta: String in ["res://interface", "res://jogo", "res://jogo/lugares", "res://mundo", "res://cenas", "res://arte"]:
		if not DirAccess.dir_exists_absolute(pasta):
			continue
		for arq in DirAccess.get_files_at(pasta):
			if not arq.ends_with(".gd"):
				continue
			for linha in FileAccess.get_file_as_string(pasta + "/" + arq).split("\n"):
				if linha.strip_edges().begins_with("#"):
					continue
				for m in texto.search_all(linha.get_slice("  #", 0)):
					var frase := m.get_string(1)
					# id de uma palavra só, em minúsculas, é nome de código, e não frase
					if proibido.search(frase) and (frase.contains(" ") or frase != frase.to_lower()):
						achados.append("%s: %s" % [arq, frase])
	for tabela: String in ["arvore", "eventos", "defesas", "locais", "mundo", "itens", "classes/necromante", "armas", "vilas"]:
		if FileAccess.file_exists("res://dados/%s.json" % tabela):
			_procurar(Dados.tabela(tabela), tabela, proibido, achados)
	igual(achados, [] as Array[String], "textos")


func _procurar(o: Variant, onde: String, proibido: RegEx, achados: Array[String]) -> void:
	if o is Dictionary:
		for k: String in o:
			if not k.begins_with("_"):
				_procurar(o[k], onde + "/" + k, proibido, achados)
	elif o is Array:
		for i in (o as Array).size():
			_procurar(o[i], "%s/%d" % [onde, i], proibido, achados)
	elif o is String and proibido.search(o) and (String(o).contains(" ") or o != String(o).to_lower()):
		achados.append("%s: %s" % [onde, o])


# --- 2: a vida só volta por poção ou por atributo ---

func teste_vida_nao_sobe_sozinha_nem_com_corpo_nivel_ou_queda() -> void:
	await _abre()
	f.vida = 30
	f.pocoes = 4
	await por_corpo_sozinho()
	await jogar(4.0)
	igual([p.contas(), f.vida], [1, 30], "um corpo que se ergue")
	p.criar_campones("restolha", f.position + Vector3(0, 0, -4), true).apanhar(999, p.lacaios[0])
	p.criar_campones("restolha", f.position + Vector3(0, 0, -5), true).apanhar(999, f)
	await jogar(6.0)
	igual(f.vida, 30, "quedas, mais corpos e seis segundos")
	p.heroi.nivel += 1
	f.aplicar_heroi()
	igual([f.vida, f.vida_maxima > 100], [30, true], "nível novo: só o máximo cresce")
	f.ganhar_pocoes(1)
	igual(f.vida, 30, "ganhar poção não cura")
	f.pedir("beber")
	igual(f.vida, 30 + roundi(f.vida_maxima * 0.35), "o gole cura 35%")
	await fechar()


func por_corpo_sozinho() -> void:
	p.criar_campones("restolha", f.position + Vector3(0, 0, -3), true).apanhar(999, f)
	await ate(func() -> bool: return p.corpos.size() > 0)


func teste_pocao_cargas_volta_e_quando_nao_bebe() -> void:
	await _abre()
	f.pedir("beber")
	igual(f.pocoes, 4, "com a vida cheia não se gasta")
	f.vida = 10
	f.pedir("beber")
	igual([f.vida, f.pocoes], [45, 3], "um gole")
	f.vida = 10
	f._tentar("beber")
	igual([f.vida, f.pocoes], [10, 3], "outro, só um segundo depois")
	await jogar(1.1)
	for i in 3:
		f.vida = 10
		f.pedir("beber")
		await jogar(1.1)
	igual(f.pocoes, 0, "acabaram")
	f.vida = 10
	var recusas := [0]
	var ouvir := func(a: String) -> void: recusas[0] += 1 if a == "beber" else 0
	Eventos.recusou.connect(ouvir)
	f._tentar("beber")
	Eventos.recusou.disconnect(ouvir)
	igual([f.vida, recusas[0]], [10, 1], "sem carga avisa e não cura")
	await jogar(float(Dificuldade.de("normal")["pocao_volta_s"]) - 5.0)
	igual(f.pocoes, 0, "um segundo antes ainda não")
	await jogar(2.0)
	igual(f.pocoes, 1, "uma a cada volta_s")
	f.ganhar_pocoes(9)
	igual(f.pocoes, 4, "o cinto só leva quatro")
	await fechar()


func teste_elite_devolve_um_gole() -> void:
	await _abre()
	var c := p.criar_campones("cepo", f.position + Vector3(0, 0, -4), true)
	f.pocoes = 1
	c.apanhar(9999, f)
	igual(f.pocoes, 1, "gente comum não dá")
	c = p.criar_campones("cepo", f.position + Vector3(0, 0, -4), true)
	c.ficha = c.ficha.duplicate()
	c.ficha["elite"] = true
	c.apanhar(9999, f)
	igual(f.pocoes, 2, "queda de elite")
	await fechar()


# --- 3: a mana ---

func teste_parado_em_luta_junta_um_estilhaco_em_oito_segundos() -> void:
	await _abre()
	f.mana = 0.0
	_saco(Vector3(0, 0, -30))
	var t := 0.0
	while f.mana < 25.0 and t < 12.0:
		await passos(1)
		t += PASSO
	print("NOTA parado: %.1f s para 25 de mana" % t)
	confere(t >= 8.0 and t <= 9.0, "levou %.1f s" % t)
	await fechar()


func teste_batendo_sem_parar_junta_um_estilhaco_em_tres_segundos() -> void:
	await _abre()
	var c := _saco(Vector3(0, 0, -1.4), "cepo")
	f.mana = 0.0
	f.segurando = true
	f.pedir("atacar")
	var t := 0.0
	while f.mana < 25.0 and t < 12.0:
		c.position = f.position + f.global_basis.z * 1.4
		await passos(1)
		t += PASSO
	f.segurando = false
	print("NOTA batendo: %.1f s para 25 de mana" % t)
	confere(t <= 3.0, "levou %.1f s" % t)
	igual(f.vida, f.vida_maxima, "golpe não custa vida")
	await fechar()


func teste_golpe_no_vazio_nao_gera_mana() -> void:
	await _abre()
	_saco(Vector3(0, 0, -30))
	f.mana = 0.0
	f.pedir("atacar")
	await jogar(0.8)
	confere(f.mana < 3.0, "gerou %.1f" % f.mana)
	await fechar()


# --- o Estilhaço ---

func teste_estilhaco_atravessa_quatro_e_vai_a_sete_metros() -> void:
	await _abre()
	var fila: Array[Campones] = []
	for i in 5:
		fila.append(_saco(Vector3(0, 0, -2.0 - i * 1.0)))
	f.pedir("estilhaco")
	confere(await ate(func() -> bool: return fila[3].vida < 90000, 2.0), "não acertou")
	await jogar(0.6)
	igual(fila.map(func(c: Campones) -> int: return 90000 - c.vida), [1, 1, 1, 1, 0].map(func(v: int) -> int: return v * roundi(f.dano * 1.7)), "1,7x em quatro, e para")
	confere(f.mana < 80.0, "não gastou mana")
	await fechar()
	await _abre()
	var longe := _saco(Vector3(0, 0, -8.6))
	f.olhar_para(longe.position)
	f.pedir("estilhaco")
	await jogar(1.5)
	igual(longe.vida, 90000, "a mais de 7 m não chega")
	await fechar()


func teste_sem_mana_o_estilhaco_recusa_e_nao_mexe_na_vida() -> void:
	await _abre()
	_saco(Vector3(0, 0, -4))
	f.mana = 20.0
	f.vida = 80
	f._tentar("estilhaco")
	igual([f.ator.acao == "cast", f.vida], [false, 80], "saiu sem mana")
	await fechar()


# --- 4: a esquiva ---

func teste_esquiva_apertada_antes_do_acerto_evita_vinte_de_vinte() -> void:
	await _abre()
	f.max_atacantes = 9
	var evitou := 0
	var bateria := 0
	for i in 20:
		var tipo: String = ["restolha", "cepo"][i % 2]
		var c := p.criar_campones(tipo, f.position + Vector3(0, 0, -1.3).rotated(Vector3.UP, i * 0.7), true)
		c.olhar_para(f.position)
		f.vida = f.vida_maxima
		f.recargas.clear()
		f._imune = 0.0
		f.direcao = Vector3.ZERO
		await ate(func() -> bool: return not f.preso())
		c.agir("attack", c.ritmo_ataque)
		var hora := float(c.ator.ficha["impactos"]["attack"]) / c.ritmo_ataque
		await jogar(hora - 0.12)
		if c.no_cone(f, float(c.cone)) and f.distancia(c) <= c.alcance + 0.2:
			bateria += 1
		f.pedir("esquivar")
		await jogar(0.8)
		evitou += 1 if f.vida == f.vida_maxima else 0
		p.camponeses.erase(c)
		c.queue_free()
		await passos(2)
	igual([bateria, evitou], [20, 20], "golpes que acertariam, golpes evitados")
	await fechar()


func teste_esquiva_anda_tres_metros_e_meio_e_descansa_cinco_segundos() -> void:
	await _abre()
	var de := f.position
	f.direcao = Vector3(1, 0, 0)
	f.pedir("esquivar")
	confere(f.esquivando(), "não saiu")
	f._imune = 0.0
	igual(f.apanhar(30, null), false, "apanhou no meio")
	f.direcao = Vector3.ZERO
	await jogar(0.45)
	confere(absf((f.position - de).x - 3.5) < 0.1 and absf((f.position - de).z) < 0.05, "andou %s" % (f.position - de))
	confere(not f.esquivando(), "ainda invulnerável aos 0,45 s")
	confere(not f.pode_esquivar(), "outra logo a seguir")
	await jogar(4.4)
	confere(not f.pode_esquivar(), "antes dos 5 s")
	await jogar(0.3)
	confere(f.pode_esquivar(), "depois dos 5 s")
	# sem direção, para trás
	de = f.position
	var frente := f.global_basis.z
	f.pedir("esquivar")
	await jogar(0.45)
	confere((f.position - de).normalized().dot(frente) < -0.98, "sem direção devia ir para trás")
	await fechar()


func teste_esquiva_corta_o_gesto_sem_gastar_mana() -> void:
	await _abre()
	_saco(Vector3(0, 0, -5))
	f.pedir("estilhaco")
	await jogar(0.1)
	igual(f.ator.acao, "cast", "o gesto começou")
	f.pedir("esquivar")
	confere(f.esquivando(), "não cortou o gesto")
	await jogar(0.8)
	igual([f.mana, f.recargas.get("estilhaco", 0.0)], [100.0, 0.0], "mana e recarga")
	await fechar()


func teste_esquiva_passa_por_gente() -> void:
	await _abre()
	var c := _saco(Vector3(0, 0, -1.2), "cepo")
	var onde := c.position
	var de := f.position
	f.direcao = Vector3(0, 0, -1)
	f.pedir("esquivar")
	f.direcao = Vector3.ZERO
	await jogar(0.36)
	confere(de.z - f.position.z > 3.0, "ficou preso: %.2f m" % (de.z - f.position.z))
	confere(c.position.distance_to(onde) < 0.4, "empurrou quem estava no caminho")
	await fechar()


# --- erguer sozinho ---

func teste_corpos_erguem_se_um_a_cada_tres_segundos_e_nao_custam() -> void:
	await _abre()
	p.definir_contas(2)
	for i in 3:
		p.criar_campones("restolha", f.position + Vector3(i - 1.0, 0, -4), true).apanhar(999, f)
	confere(await ate(func() -> bool: return p.contas() == 1, 4.0), "o primeiro não se ergueu")
	await jogar(2.5)
	igual(p.contas(), 1, "o segundo antes dos 3 s")
	await jogar(0.8)
	igual(p.contas(), 2, "o segundo aos 3 s")
	await jogar(4.0)
	igual([p.contas(), p.corpos.filter(func(c: Corpo) -> bool: return c.usavel()).size()], [2, 1], "exército cheio: o corpo fica")
	igual(f.vida, f.vida_maxima, "erguer não custa")
	# passar por cima recolhe a mana
	f.mana = 0.0
	f.vida = 40
	f.position = p.corpos.filter(func(c: Corpo) -> bool: return c.usavel())[0].position
	await passos(3)
	confere(f.mana >= 8.0 and f.mana < 9.5, "mana ao passar por cima: %.1f" % f.mana)
	igual(f.vida, 40, "vida")
	await fechar()


func teste_corpo_longe_nao_se_ergue() -> void:
	await _abre()
	p.criar_campones("restolha", f.position + Vector3(0, 0, -7.5), true).apanhar(999, f)
	confere(await ate(func() -> bool: return p.corpos.size() == 1), "sem corpo")
	await jogar(4.0)
	igual(p.contas(), 0, "a mais de 6 m")
	await fechar()


func teste_no_modo_botao_nada_se_ergue_sozinho() -> void:
	await _abre("botao")
	await por_corpo("restolha", 1.5)
	await jogar(4.0)
	igual([p.contas(), Frade.corpo_no_botao(), f.pode_erguer()], [0, true, true], "modo botao")
	await fechar()


func teste_vitalidade_aumenta_a_vida() -> void:
	var h := Heroi.new()
	var antes := h.vida_maxima()
	h.atributos["vigor"] = 20
	igual(h.vida_maxima(), roundi(antes * 1.06), "dez pontos dão 6%% sobre %d" % antes)


func teste_mana_de_efeitos_nao_passa_de_cinco_por_segundo_na_media() -> void:
	await abrir()
	var f := p.frade as Frade
	f.mana = 0.0
	var veio := 0.0
	for i in 10:
		f.comando.novo_golpe()  # o teto de cada golpe é outro (`teste_premio_do_bando`)
		veio += f.devolver_mana(8.0)
	igual(veio, 25.0, "5 por segundo, na média de 5 s")
	await fechar()


func teste_arvore_e_grevas_juntas_tiram_no_maximo_15_por_cento() -> void:
	var h := Heroi.new()
	h.nos = {"pano_grosso": 2, "ultimo_calor": 2}
	h.do_momento["reducao_dano_pct"] = 18.0
	igual(h.soma("reducao_dano_pct"), 15.0, "6 + 18, só com a árvore")
	h.equipado["pernas"] = Itens.feita("pernas", 30, "aco_do_copista")
	igual(h.soma("reducao_dano_pct"), 15.0, "as grevas entram na mesma soma")
	h.registro.ligar("guarda", {"quando": "sempre", "faz": [{"muda": {"campo": "reducao_dano_pct", "pct": 15}}]})
	igual(h.soma("reducao_dano_pct"), 30.0, "o que não é árvore nem peça soma por fora")
