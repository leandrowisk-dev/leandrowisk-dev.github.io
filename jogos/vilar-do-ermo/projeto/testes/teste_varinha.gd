extends "res://testes/caso_de_partida.gd"
## A Varinha: tiros rápidos numa pessoa só, a andar; o quarto atravessa três e deixa-os Vulneráveis. Números do livro, em armas.json.

const LADO_E_COSTAS := {"lado": Vector2(1, 0), "costas": Vector2(0, 1)}
var f: Frade


func _abre(elemento := "") -> void:
	await abrir()
	f = p.frade as Frade
	p.meu.critico._borda = INF
	var arma := Itens.feita("arma", 10, "varinha_de_osso")
	if elemento != "":
		arma["elemento"] = elemento
	p.meu.heroi.equipado["arma"] = arma
	f.aplicar_heroi()
	await passos(2)


func _saco(em: Vector3) -> Campones:
	var c := p.criar_campones("restolha", f.position + em, true)
	c.vida = 5000
	c.vida_maxima = 5000
	return c


func teste_quatro_tiros_por_volta_no_tempo_do_animador() -> void:
	await _abre()
	_saco(Vector3(0, 0, -5))
	var saiu: Array[float] = []
	var fortes: Array[bool] = []
	var relogio := [0.0]
	var ouvir := func(_o: Vector3, forte: bool, _c: Color) -> void:
		saiu.append(relogio[0])
		fortes.append(forte)
	Eventos.tiro_saiu.connect(ouvir)
	f.segurando = true
	for i in 200:
		await passos(1)
		relogio[0] += 1.0 / 60.0
	Eventos.tiro_saiu.disconnect(ouvir)
	confere(saiu[0] >= 0.13 and saiu[0] <= 0.19, "o primeiro sai aos 0,14 a 0,16 s: %.2f" % saiu[0])
	var ciclo := (saiu[4] - saiu[0]) / 4.0
	confere(absf(ciclo - 0.35) < 0.02, "um tiro a cada 0,35 s: %.3f" % ciclo)
	igual(fortes.slice(0, 8), [false, false, false, true, false, false, false, true], "o quarto é o forte")
	await fechar()


func teste_tres_numa_pessoa_e_o_quarto_em_tres_que_ficam_vulneraveis() -> void:
	await _abre()
	var fila: Array[Campones] = []
	for i in 4:
		fila.append(_saco(Vector3(0, 0, -3.0 - 0.9 * i)))
	f.mana = 0.0
	var tiros := [0]
	var ouvir := func(_o: Vector3, _f: bool, _c: Color) -> void: tiros[0] += 1
	Eventos.tiro_saiu.connect(ouvir)
	f.segurando = true
	await ate(func() -> bool: return tiros[0] == 3, 3.0)
	await jogar(0.17)
	igual(fila.map(func(c: Campones) -> bool: return c.vida < 5000), [true, false, false, false], "três tiros, só no da frente")
	igual(5000 - fila[0].vida, roundi(f.dano * 0.3) * 3, "0,3 do dano cada um")
	confere(not fila[0].estados.esta("vulneravel"), "ainda não")
	var sozinha := float(p.meu.heroi.da_classe()["recurso"]["volta_por_s"]) * 1.3
	confere(f.mana >= 9.0 and f.mana < 9.1 + sozinha, "3 de mana cada um, e a que volta sozinha: %.1f" % f.mana)
	await ate(func() -> bool: return tiros[0] == 4, 3.0)
	f.segurando = false
	await jogar(0.4)
	igual(fila.map(func(c: Campones) -> bool: return c.estados.esta("vulneravel")), [true, true, true, false], "o quarto fura três")
	igual(5000 - fila[1].vida, roundi(f.dano), "o dano inteiro")
	igual(fila[3].vida, 5000, "e para no terceiro")
	Eventos.tiro_saiu.disconnect(ouvir)
	await fechar()


func teste_atira_a_andar_e_acerta_para_o_lado_e_de_costas() -> void:
	for nome: String in LADO_E_COSTAS:
		await _abre()
		var c := _saco(Vector3(0, 0, -4))
		await jogar(0.3)
		var antes := f.position
		f.direcao = Vector3((LADO_E_COSTAS[nome] as Vector2).x, 0, (LADO_E_COSTAS[nome] as Vector2).y)
		f.segurando = true
		await jogar(1.0)
		var andou := f.position.distance_to(antes)
		var inteira := f.velocidade
		confere(andou > inteira * 0.45 and andou < inteira * 0.75, "%s: andou %.2f m em 1 s, de %.2f" % [nome, andou, inteira])
		confere(c.vida < 5000, "%s: não acertou" % nome)
		confere(absf(f.ator.pes) > 1.2, "%s: os pés vão para onde ele anda: %.1f" % [nome, f.ator.pes])
		await fechar()


func teste_dez_de_critico_so_no_golpe_e_so_com_ela() -> void:
	await _abre()
	var h := p.meu.heroi
	confere(absf(h.chance_no_golpe() - (h.chance_de_critico() + 10.0)) < 0.01, "no golpe")
	h.equipado["arma"] = Itens.feita("arma", 10, "baculo")
	confere(absf(h.chance_no_golpe() - (h.chance_de_critico())) < 0.01, "com o cajado")
	await fechar()


func teste_a_mao_fria_gela_o_tiro_e_o_quarto_fura_a_fila_toda() -> void:
	await _abre()
	var fila: Array[Campones] = []
	for i in 5:
		fila.append(_saco(Vector3(0, 0, -2.6 - 0.9 * i)))
	var golpe: Dictionary = f._golpe.merged({"forte": (f._golpe["forte"] as Dictionary).merged(f._arma["mao_fria"], true)}, true)
	f.olhar_para(fila[0].position)
	p.atirar_da_varinha(f, golpe, 1.0, false, true)
	await jogar(0.8)
	confere(fila.all(func(c: Campones) -> bool: return c.vida < 5000), "até 7 m, todos")
	await fechar()


func teste_sai_da_ponta_e_os_dedos_ficam_fechados_nela() -> void:
	await _abre()
	var a := f.ator
	await jogar(0.4)
	var ponta := f.ponto("cajado")
	confere(ponta.distance_to(a.ponto({"osso": "mixamorig_RightHand", "em": [0, 0, 0]})) > 0.3, "a ponta não é a mão")
	var osso := a.esqueleto.find_bone("mixamorig_RightHandIndex2")
	var fechado := a.esqueleto.get_bone_pose_rotation(osso)
	f.pedir("esquivar")
	await jogar(0.2)
	confere(a.esqueleto.get_bone_pose_rotation(osso).angle_to(fechado) < 0.01, "abriu a mão na esquiva")
	p.meu.heroi.equipado["arma"] = Itens.feita("arma", 10, "baculo")
	f.aplicar_heroi()
	await jogar(1.0)
	confere(a.postura.is_empty() and a.tocador.current_animation == "idle", "de volta ao cajado: %s" % a.tocador.current_animation)
	await fechar()


func teste_o_terco_nao_entra_na_saia_a_correr() -> void:
	await _abre()
	var a := f.ator
	var osso := a.esqueleto.find_bone("sec_rosario_1")
	f.direcao = Vector3(0, 0, 1)
	var pior := 0.0
	for i in 150:
		await get_tree().process_frame
		var pende := a.esqueleto.get_bone_global_pose(osso)
		var ponta := pende * Vector3(0, float(a.postura["pendente"]["comprido_m"]), 0)
		pior = maxf(pior, a.fora_da_saia(ponta, a.postura["pendente"]).distance_to(ponta))
		confere(pende.basis.y.y < 0.05, "o terço ficou de pé: %s" % pende.basis.y) if i > 30 else null
	confere(pior < 0.05, "entrou %.2f m na saia" % pior)
	await fechar()


func teste_cai_entre_as_armas_com_o_nome_e_o_corpo_dela() -> void:
	var sorte := RandomNumberGenerator.new()
	sorte.seed = 3
	var conta := {}
	for i in 2000:
		var t := Itens.tipo(Itens.sortear(sorte, 20, "comum", "arma"))
		conta[t] = int(conta.get(t, 0)) + 1
	confere(int(conta.get("varinha", 0)) > 220 and int(conta.get("varinha", 0)) < 380, "umas 15 em 100: %s" % conta)
	confere(int(conta["pa"]) > 850, "e a pá continua a metade: %s" % conta)
	var item := Itens.feita("arma", 20, "varinha_de_osso", "raro")
	igual([Itens.nome(item), Itens.modelo(item), item["fixa"]], ["Varinha de Osso", "varinha", {"dano_pct": 16.0}], "a peça")
	confere(Folhas.tem("itens", FolhaDeCelas.figura(item)) and FolhaDeCelas.figura(item).contains("varinha"), "a foto dela")
