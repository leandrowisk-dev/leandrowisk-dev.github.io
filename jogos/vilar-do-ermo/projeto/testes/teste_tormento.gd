extends CasoDeJornada
## Os Tormentos 1 a 3 (sem-fim.md, passo 4): quem os abre, o que caem, o teto de um golpe, o Ferreiro, a faixa dos degraus e o save.

const T: Array[String] = ["tormento_1", "tormento_2", "tormento_3"]


func _com_degrau(d: int, com := {}) -> void:
	await _abrir(com)
	j.heroi.ondas["degrau_aberto"] = d


# --- abrir ---

func teste_o_degrau_vencido_abre_o_tormento() -> void:
	for caso: Array in [[1, "", T[0]], [3, "", T[0]], [4, T[0], T[1]], [6, T[0], T[1]], [7, T[1], T[2]], [10, T[1], T[2]], [11, T[2], ""], [40, T[2], ""]]:
		igual([Dificuldade.maior_tormento(caso[0]), Dificuldade.proxima(caso[0])], [caso[1], caso[2]], "com o degrau %d por jogar" % caso[0])
	igual(Dificuldade.de_sempre(), ["facil", "normal", "dificil"], "o herói novo só escolhe estas")
	igual([Dificuldade.mais_leve(T[2]), Dificuldade.mais_leve(T[0])], [T[1], "dificil"], "a que se oferece a quem cai")


func teste_fechado_nao_se_liga() -> void:
	await _com_degrau(6, {"dificuldade": "dificil"})
	j.trocar_dificuldade(T[1])
	igual([j.dificuldade, j.dificuldade_pedida], ["dificil", ""], "o 2 pede o degrau 6 vencido")
	j.trocar_dificuldade(T[0])
	igual(j.dificuldade, T[0], "o 1 está aberto")
	j.trocar_dificuldade("facil")
	igual(j.dificuldade, "facil", "e desce-se quando se quer")
	await _fechar()


func teste_fechado_nao_se_liga_por_um_save_alterado() -> void:
	await _com_degrau(6)
	Guardar.apagar()
	var d: Dictionary = JSON.parse_string(JSON.stringify(j.to_dict()))
	await _fechar()
	for caso: Array in [[T[0], T[0]], [T[1], "dificil"], [T[2], "dificil"], ["tormento_9", "normal"], [7, "normal"]]:
		d["dificuldade"] = caso[0]
		await _abrir({"salvo": d})
		igual(j.dificuldade, caso[1], "save com %s" % caso[0])
		if caso[0] is String and caso[0] in T:
			Guardar.gravar(j.to_dict())
		await _fechar()
	d["dificuldade"] = T[2]
	Guardar.gravar(d)
	igual(Guardar.resumos().values()[0]["dificuldade"], "dificil", "a tela de início diz o que vai abrir")
	Guardar.apagar()


func teste_as_telas_so_ligam_o_aberto() -> void:
	await _com_degrau(4)
	var tela := TelaDasOndas.new()
	add_child(tela)
	var ligou := []
	tela.ligou.connect(func(id: String) -> void: ligou.append(id))
	tela.abrir_tormentos(j.atividades.ondas, j.heroi, "normal")
	for i in 3:
		tela._aberto_em = -9999
		tela._marcar(i)
		tela._confirmar()
	igual(ligou, [T[0]], "só o 1 responde")
	tela.abrir_tormentos(j.atividades.ondas, j.heroi, T[0])
	tela._aberto_em = -9999
	tela._marcar(0)
	tela._confirmar()
	igual(ligou, [T[0], "dificil"], "tocar no ligado desliga-o")
	tela.queue_free()
	var op := TelaDeOpcoes.new()
	op.opcoes = Opcoes.new("user://teste_tormento_opcoes.json")
	add_child(op)
	op.atualizar("normal", "", true, 0)
	igual([op._mostra_t, (op._celas["tormento"] as Control).visible], [[], false], "sem Ondas, as Opções não falam deles")
	op.atualizar(T[0], "", true, 4)
	igual(op._mostra_t, [T[0], T[1]], "os abertos e o próximo")
	igual([(op._tormento._botoes[T[0]] as BotaoToque).disabled, (op._tormento._botoes[T[1]] as BotaoToque).disabled], [false, true], "o próximo está trancado")
	igual(op._quando.text, "Tormento 2: vença o degrau 6 das Ondas.", "e diz o que lhe falta")
	confere("+60%" in op._diz.text and "Poder 40" in op._diz.text and "Lendária 3%" in op._diz.text, "numa linha: %s" % op._diz.text)
	op.queue_free()
	await _fechar()


func teste_mudar_de_tormento_nao_devolve_cidade() -> void:
	await _com_degrau(11)
	for id in LUGARES:
		_tomar(id)
	j.despojos.pendente = {}
	var antes := [j.mundo.to_dict(), LUGARES.map(func(id: String) -> int: return (j.conquistas[id] as Conquista).etapa)]
	for id: String in T + ["facil", T[2], "normal"] as Array:
		j.trocar_dificuldade(id)
		await _passos(4)
		igual(j.dificuldade, id, "ligou")
		igual([j.mundo.to_dict(), LUGARES.map(func(l: String) -> int: return (j.conquistas[l] as Conquista).etapa)], antes, "as cidades em %s" % id)
	confere(j.mundo.vale_inteiro(), "o vale é dele")
	await _fechar()


func teste_duas_quedas_oferecem_o_de_baixo() -> void:
	await _com_degrau(11)
	j.comecou = true
	for caso: Array in [[T[2], T[1]], [T[0], "dificil"]]:
		j.trocar_dificuldade(caso[0])
		var ofertas := []
		var ouve := func(para: String, _l: String) -> void: ofertas.append(para)
		Eventos.dificuldade_oferecida.connect(ouve)
		for i in 2:
			var posto: Vector2 = j.regiao.lugar("pedralva").quarteiroes[0]["grupos"][0]["posto"]
			j.frade.position = Vector3(posto.x, 0, posto.y)
			j._morreu()
			j._voltar()
		Eventos.dificuldade_oferecida.disconnect(ouve)
		igual(ofertas, [caso[1]], "de %s" % caso[0])
	await _fechar()


# --- eles ---

func _um(tipo: String, forca: int, elite := false) -> Dictionary:
	var c := Campones.novo(j, tipo, Vector3(3, 0, 0), forca)
	if elite:
		c.virar_elite(["brasa"])
	var f := {"vida": c.vida_maxima, "pior": maxf(c.dano, float(c.ficha.get("dano_segundo", 0.0))), "lacaio": float(c.ficha.get("dano_em_lacaio", 0.0)), "xp": c.xp()}
	c.ator.free()
	c.free()
	return f


## A vida do nível previsto, sem uma peça vestida, aguenta qualquer golpe de qualquer um: de chefe, de elite, em qualquer força.
func teste_nenhum_golpe_sozinho_derruba_quem_chega_no_nivel_previsto() -> void:
	await _abrir()
	var h := Heroi.new()
	for id in T:
		j.dificuldade = id
		h.nivel = int(j.medida()["nivel_previsto"])
		var vida := int(Classe.atual()["vida"]) + int(Dados.tabela("rpg")["nivel"]["por_nivel"]["vida_maxima"]) * (h.nivel - 1)
		var maior := 0.0
		for tipo: String in Aquecimento.inimigos():
			if not Campones.ficha_de(tipo).has("dano"):
				continue
			for forca in 8:
				for elite in [false, true]:
					maior = maxf(maior, _um(tipo, forca, elite)["pior"])
		confere(maior < vida and maior <= ceilf(vida * 0.5), "%s: o pior golpe tira %d de %d" % [id, maior, vida])
		confere(maior > vida * 0.35, "%s: e o teto não é o do nível 6 (%d de %d)" % [id, maior, vida])
	await _fechar()


func teste_vida_dano_e_experiencia_crescem_de_tormento_para_tormento() -> void:
	await _abrir()
	var antes := {}
	for id: String in ["dificil"] + T:
		j.dificuldade = id
		var agora := _um("cepo", 6)
		if not antes.is_empty():
			confere(agora["vida"] > antes["vida"] and agora["pior"] > antes["pior"] and agora["xp"] > antes["xp"], "%s: %s depois de %s" % [id, agora, antes])
		antes = agora
	await _fechar()


# --- o que cai ---

func teste_o_poder_do_que_cai_fica_entre_30_e_o_teto() -> void:
	var sorte := RandomNumberGenerator.new()
	sorte.seed = 7
	for caso: Array in [["normal", 21, 30], ["dificil", 21, 30], [T[0], 31, 40], [T[1], 36, 45], [T[2], 41, 50]]:
		var vistos := {}
		for i in 500:
			sorte.randi()
			vistos[Itens.poder_da_queda(sorte, 14, caso[0])] = true
		igual([vistos.keys().min(), vistos.keys().max()], [caso[1], caso[2]], "queda em %s" % caso[0])
		igual(Itens.poder_do_premio(14, caso[0]), caso[2], "prêmio em %s" % caso[0])
		var banca := Banca.new()
		banca.renovar(3, 3, 14, caso[0])
		confere(banca.pecas.all(func(p: Dictionary) -> bool: return int(p["poder"]) >= caso[1] and int(p["poder"]) <= caso[2]), "banca em %s" % caso[0])
		for p: Dictionary in banca.pecas:
			confere(Itens.serve(p), "a peça de %s guarda-se e abre-se" % caso[0])
	igual(Itens.poder_da_queda(sorte, 5, T[0]) >= 30, true, "nem com o herói fraco cai abaixo de 30")


func teste_as_raridades_saem_com_a_chance_escrita() -> void:
	var sorte := RandomNumberGenerator.new()
	sorte.seed = 11
	for caso: Array in [["", 0.1, 0.02], [T[0], 0.14, 0.03], [T[1], 0.16, 0.04], [T[2], 0.18, 0.05]]:
		var c := Itens.chances(caso[0])
		confere(absf(float(c.values().reduce(func(s: float, v: float) -> float: return s + v, 0.0)) - 1.0) < 0.0001, "somam 1")
		var n := {}
		for i in 20000:
			var r := Itens._raridade(sorte, "comum", caso[0])
			n[r] = int(n.get(r, 0)) + 1
		confere(absf(n["raro"] / 20000.0 - caso[1]) < 0.01 and absf(n["lendario"] / 20000.0 - caso[2]) < 0.005 and absf(n["magico"] / 20000.0 - 0.28) < 0.012, "%s: %s" % [caso[0], n])


func teste_o_ferreiro_melhora_ate_ao_maior_tormento_aberto() -> void:
	await _com_degrau(3)
	var h := j.heroi
	h.ouro = 99999
	h.ferro = 9999
	var peca := func(poder: int) -> Dictionary: return Itens.feita("peito", poder, "couro_da_cova", "raro")
	var item: Dictionary = peca.call(28)
	while Oficina.melhorar(h, item):
		pass
	igual(int(item["poder"]), 30, "sem Tormento")
	for caso: Array in [[4, 40], [7, 45], [11, 50]]:
		h.ondas["degrau_aberto"] = caso[0]
		item = peca.call(int(caso[1]) - 2)
		var antes := float(item["fixa"]["armadura"])
		while Oficina.melhorar(h, item):
			pass
		igual([int(item["poder"]), j.dificuldade], [caso[1], "normal"], "degrau %d, com o Normal ligado" % caso[0])
		confere(float(item["fixa"]["armadura"]) > antes and "Poder %d" % caso[1] in Oficina.parada(h, item), "mais armadura, e diz o teto")
	await _fechar()


# --- a faixa dos degraus ---

func teste_o_degrau_paga_pela_faixa_dele() -> void:
	await _com_degrau(20)
	await vale_todo()
	var o := j.atividades.ondas
	for caso: Array in [[1, "normal", 21, 30], [3, "normal", 21, 30], [4, T[0], 31, 40], [7, T[1], 36, 45], [10, T[1], 36, 45], [11, T[2], 41, 50]]:
		igual(Dificuldade.do_degrau(caso[0]), caso[1], "faixa do degrau %d" % caso[0])
		for mundo_em: String in ["normal", T[2]]:
			j.trocar_dificuldade(mundo_em)
			o.pedir_degrau(caso[0])
			o.comecar()
			o.almas = 500
			o.acabar_partida("venceu")
			j.heroi.bolsa.clear()
			o.almas = 500
			var ouro := j.heroi.ouro
			confere(j.abrir_bau_das_ondas("ouro"), "ouro")
			confere(absf(j.heroi.ouro - ouro - Precos.da_queda("evento", 3, Dificuldade.de(caso[1]), j.heroi) * 3.0) <= 1.0, "ouro do degrau %d com %s" % [caso[0], mundo_em])
			confere(j.abrir_bau_das_ondas("pecas"), "peças")
			j.despojos.escolher_encaixe("peito")
			confere(j.abrir_bau_das_ondas("lendario"), "Lendária")
			for p: Dictionary in j.heroi.bolsa + (j.despojos.pendente["itens"] as Array):
				confere(int(p["poder"]) >= caso[2] and int(p["poder"]) <= caso[3], "degrau %d com %s: Poder %d" % [caso[0], mundo_em, p["poder"]])
			j.despojos.ficar_com(0)
			j.fechar_ondas()
	await _fechar()


## A vida e o dano deles são só do degrau: o Tormento do mundo não se soma, nem o da faixa. A experiência é a da faixa.
func teste_nas_ondas_o_tormento_nao_multiplica_os_inimigos() -> void:
	await _com_degrau(20)
	await vale_todo()
	(j.frade as Frade).protegido = true
	var o := j.atividades.ondas
	var vida := {}
	for caso: Array in [[1, "normal"], [1, T[2]], [7, "normal"], [7, T[2]]]:
		j.trocar_dificuldade(caso[1])
		o.pedir_degrau(caso[0])
		j._comecar_ondas()
		confere(await _ate(func() -> bool: return j.camponeses.any(func(c: Campones) -> bool: return c.tipo == "vizinha"), 12.0), "veio gente")
		var c: Campones = j.camponeses.filter(func(q: Campones) -> bool: return q.tipo == "vizinha")[0]
		vida[caso] = [c.vida_maxima, c.dano, c.xp()]
		o.largar()
		await _passos(2)
	igual(vida[[1, T[2]]], vida[[1, "normal"]], "degrau 1")
	igual(vida[[7, T[2]]], vida[[7, "normal"]], "degrau 7")
	confere(absf(float(vida[[7, "normal"]][0]) / float(vida[[1, "normal"]][0]) - pow(1.12, 6)) < 0.05, "vida do 7: só o degrau %s" % [vida])
	confere(absf(float(vida[[7, "normal"]][2]) / float(vida[[1, "normal"]][2]) - 1.7) < 0.01, "experiência do 7: a do Tormento 2")
	await _fechar()


## A sala dos pendões mostrava os Tormentos a quem começa.
func teste_o_heroi_novo_nao_ve_tormentos_na_sala_dos_pendoes() -> void:
	var sala := SalaDosPendoes.new()
	add_child(sala)
	sala.abrir(true, "normal")
	var s := sala.find_children("*", "Seletor", true, false)
	igual(s.size(), 1, "um seletor")
	if s.size() == 1:
		igual((s[0] as Seletor)._botoes.keys(), Dificuldade.de_sempre(), "só as de sempre")
	sala.queue_free()
	await get_tree().process_frame


# --- mais gente no campo ---

func _bandos() -> Dictionary:
	var saida := {}
	for e in j.encontros:
		var b: Bando = e["bando"]
		if b.fase == Bando.Fase.LONGE:
			saida[b.id] = b
	return saida


## O bando cresce o que a tabela diz, com gente que já existe, e o prêmio cresce igual. De volta ao Normal, a gente de sempre.
func teste_os_bandos_do_campo_crescem_com_o_tormento() -> void:
	await _com_degrau(11)
	for id in LUGARES:
		_tomar(id)
	j.despojos.pendente = {}
	j.trocar_dificuldade("dificil")
	var tipos := {}
	var premio := {}
	var antes := _bandos()
	for id: String in antes:
		tipos[id] = (antes[id] as Bando).membros.map(func(m: Dictionary) -> String: return m["tipo"])
		premio[id] = _premio(antes[id])
	for t: String in T:
		j.trocar_dificuldade(t)
		var vezes := float(Dificuldade.de(t)["gente_no_campo"])
		var soma := [0, 0]
		var agora := _bandos()
		for id: String in agora:
			var b: Bando = agora[id]
			soma[0] += (tipos[id] as Array).size()
			soma[1] += b.membros.size()
			confere(absf(_premio(b) - float(premio[id]) * vezes) < 0.01, "%s em %s: prêmio %.2f, era %.2f" % [id, t, _premio(b), premio[id]])
		confere(absf(float(soma[1]) / soma[0] - vezes) < 0.05, "%s: de %d para %d" % [t, soma[0], soma[1]])
	j.trocar_dificuldade("normal")
	var depois := _bandos()
	for id: String in depois:
		igual((depois[id] as Bando).membros.map(func(m: Dictionary) -> String: return m["tipo"]), tipos[id], "a gente de sempre em " + id)
	await _fechar()


## O que os comuns do bando valem juntos.
func _premio(b: Bando) -> float:
	var soma := 0.0
	for m in b.membros:
		if m["tipo"] != "capataz" and not m.has("elite"):
			soma += float(m["premio_vezes"])
	return soma


## Nunca mais de pé do que o teto. Quem não coube fica de fora até a cena cair para metade, e só então vem.
func teste_a_segunda_leva_espera_que_a_primeira_caia_para_metade() -> void:
	await _com_degrau(11)
	j.trocar_dificuldade(T[2])
	j.frade.vida = 999999
	j.frade.vida_maxima = 999999
	for c: Campones in j.camponeses.duplicate():
		j.camponeses.erase(c)
		c.queue_free()
	j.encontros.clear()
	j.horda.ritmo.por_teto(24)
	var teto := j.teto_de_vivos()
	var b := Bando.novo(j, "grande", Vector2(j.frade.position.x, j.frade.position.z), 3)
	b.segunda_leva_a = float(Dados.tabela("horda")["ondas"]["segunda_leva_a"])
	for i in teto + 6:
		b.por("ajudante", Vector2(j.frade.position.x + 2.0 + 0.1 * i, j.frade.position.z))
	for i in teto:
		b._por_em_cena(i, j.terreno.limitar(j.frade.position, j.frade.position + Vector3(3, 0, 0).rotated(Vector3.UP, i), 0.3))
	b.fase = Bando.Fase.DORMINDO
	b._faltam.assign(range(teto, teto + 6))
	b.perceber(true)
	var metade := floori(teto * b.segunda_leva_a)
	while b.vivos.size() > metade + 1:
		b.vivos[0].morrer()
		b.passo(0.1, 0.0)
	for i in 40:
		b.passo(0.1, 0.0)
	igual(b.por_entrar(), 6, "acima da metade ninguém entra")
	b.vivos[0].morrer()
	for i in 60:
		b.passo(0.1, 0.0)
	igual(b.por_entrar(), 0, "na metade entra a segunda leva")
	confere(j.camponeses.size() <= teto, "%d de pé, teto %d" % [j.camponeses.size(), teto])
	b.dormir_de_novo()
	await _fechar()
