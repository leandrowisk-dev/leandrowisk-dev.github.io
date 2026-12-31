extends CasoDeJornada
## O nome não começa por "dificuldade" de propósito: carregado antes de `Jornada`, o ciclo dos scripts vaza ao sair (como em `teste_defesas_aperto.gd`).
## Critério 10: trocar a dificuldade muda a vida e o dano deles nos valores escritos, e nada muda sozinho depois.
## A ajuda escondida saiu: a mesma cidade tem sempre a mesma gente, caia ele quantas vezes cair.

const CAMPOS := {"vida": "vida_deles", "dano": "dano_deles", "dano_segundo": "dano_deles", "dano_em_lacaio": "dano_em_lacaio"}


func _todos_os_tipos() -> Array[String]:
	return Aquecimento.inimigos().filter(func(t: String) -> bool: return Campones.ficha_de(t).has("dano"))


func _um(tipo: String, forca: int) -> Dictionary:
	var c := Campones.novo(j, tipo, Vector3(3, 0, 0), forca)
	var f := {"vida_maxima": c.vida_maxima, "dano_dele": c.dano, "xp": c.xp(), "aviso": c.ficha.get("aviso", false), "sinal": c.ficha.has("tiro") or c.ficha.has("estocada")}
	for campo: String in CAMPOS:
		if c.ficha.has(campo):
			f[campo] = float(c.ficha[campo])
	c.ator.free()
	c.free()
	return f


# --- os valores escritos ---

func teste_a_tabela_tem_os_valores_do_plano() -> void:
	igual(Dificuldade.todas(), ["facil", "normal", "dificil", "tormento_1", "tormento_2", "tormento_3"], "a ordem")
	var f := Dificuldade.de("facil")
	igual([f["vida_deles"], f["dano_deles"], f["experiencia"], f["pocao_volta_s"], f["pocao_automatica"]], [0.85, 0.7, 1.0, 20.0, true], "Fácil")
	var n := Dificuldade.de("normal")
	igual([n["vida_deles"], n["dano_deles"], n["experiencia"], n["pocao_volta_s"], n["pocao_automatica"], n["atacantes_a_mais"]], [1.0, 1.0, 1.0, 30.0, false, 0.0], "Normal")
	igual(Dificuldade.de("dificil")["experiencia"], 1.25, "experiência no Difícil")
	igual([n["espera_da_investida"], Dificuldade.de("dificil")["espera_da_investida"]], [1.0, 0.5], "no Difícil o chefe corre em metade do tempo")
	for id: String in Dificuldade.todas():
		for campo: String in n:
			confere(Dificuldade.de(id).has(campo) or campo == "diz" and Dificuldade.e_tormento(id), "%s não diz %s" % [id, campo])


func teste_cada_um_nasce_com_a_vida_e_o_dano_escritos() -> void:
	await _abrir()
	for forca: int in [0, 2, 5]:
		for tipo in _todos_os_tipos():
			j.dificuldade = "normal"
			var antes := _um(tipo, forca)
			for id: String in ["facil", "dificil"]:
				j.dificuldade = id
				var m := j.medida()
				var agora := _um(tipo, forca)
				for campo: String in CAMPOS:
					if antes.has(campo):
						var quer := float(antes[campo]) * float(m[CAMPOS[campo]])
						if campo in ["dano", "dano_segundo"]:
							quer = minf(quer, floorf(Campones.vida_prevista(forca) * float(m["teto_do_golpe_pct"]) / 100.0))
						confere(absf(float(agora[campo]) - quer) < 1.0, "%s força %d, %s no %s: %.2f, esperado %.2f" % [tipo, forca, campo, id, agora[campo], quer])
				confere(absf(float(agora["xp"]) - float(antes["xp"]) * float(m["experiencia"])) < 0.01, "%s: experiência no %s" % [tipo, id])
	await _fechar()


func teste_no_dificil_nenhum_golpe_passa_do_limite_dele_e_o_forte_avisa() -> void:
	await _abrir()
	for id: String in Dificuldade.todas():
		j.dificuldade = id
		for forca in 8:
			for tipo in _todos_os_tipos():
				var c := _um(tipo, forca)
				var pior := maxf(c["dano_dele"], c.get("dano_segundo", 0.0))
				var vida := Campones.vida_prevista(forca, j.medida())
				confere(pior <= vida * float(j.medida()["teto_do_golpe_pct"]) / 100.0 + 0.5, "%s, %s, força %d: %.0f de %.0f" % [id, tipo, forca, pior, vida])
				confere(pior <= vida * 0.25 + 0.5 or c["aviso"] or c["sinal"], "%s, %s, força %d: %.0f de %.0f sem aviso" % [id, tipo, forca, pior, vida])
	await _fechar()


func teste_a_experiencia_dos_premios_segue_a_dificuldade() -> void:
	await _abrir({"dificuldade": "dificil"})
	var antes := j.heroi.xp
	j._xp_do_evento(20.0)
	igual(j.heroi.xp - antes, 25, "20 de prêmio no Difícil")
	await _fechar()


func teste_a_pocao_volta_no_tempo_de_cada_uma() -> void:
	await _abrir({"dificuldade": "facil"})
	_sem_gente()
	var f := j.frade as Frade
	f.pocoes = 0
	await _passos(60 * 19)
	igual(f.pocoes, 0, "aos 19 s, ainda não")
	await _passos(60 * 2)
	igual(f.pocoes, 1, "aos 20 s no Fácil")
	j.trocar_dificuldade("normal")
	await _passos(60 * 25)
	igual(f.pocoes, 1, "no Normal leva 30")
	await _fechar()


func teste_a_pocao_automatica_e_da_dificuldade_ate_ele_mexer() -> void:
	await _abrir({"dificuldade": "facil"})
	_sem_gente()
	var f := j.frade as Frade
	var fere := func() -> int:
		f.encher_pocoes()
		f.vida = roundi(f.vida_maxima * 0.3)
		await _passos(70)
		return f.pocoes
	igual(await fere.call(), 3, "Fácil: bebeu sozinho")
	j.meu.bebe_sozinho = 0
	igual(await fere.call(), 4, "Fácil, desligada por ele")
	j.trocar_dificuldade("normal")
	j.meu.bebe_sozinho = -1
	igual(await fere.call(), 4, "Normal: não bebe")
	j.meu.bebe_sozinho = 1
	igual(await fere.call(), 3, "Normal, ligada por ele")
	await _fechar()


# --- quando a troca vale ---

func teste_a_troca_vale_para_quem_ainda_nao_luta() -> void:
	await _abrir()
	_sem_gente()
	var luta := _boneco("cepo", j.frade.position + Vector3(9, 0, 0))
	var dorme := Campones.novo(j, "cepo", j.frade.position + Vector3(12, 0, 0))
	j.receber_campones(dorme)
	await _passos(2)
	dorme.parado = true
	var antes := luta.vida_maxima
	j.trocar_dificuldade("dificil")
	igual(j.dificuldade, "dificil", "vale já")
	igual([luta.vida_maxima, luta.dano], [antes, _um_normal("cepo")], "quem luta fica como nasceu")
	igual([dorme.vida_maxima, dorme.vida], [roundi(antes * float(j.medida()["vida_deles"])), dorme.vida_maxima], "quem dorme muda inteiro")
	j.trocar_dificuldade("normal")
	igual([dorme.vida_maxima, dorme.dano], [antes, _um_normal("cepo")], "e volta exatamente ao que era")
	await _fechar()


func _um_normal(tipo: String) -> int:
	var qual := j.dificuldade
	j.dificuldade = "normal"
	var d: int = _um(tipo, 0)["dano_dele"]
	j.dificuldade = qual
	return d


func teste_a_meio_de_um_chefe_a_troca_espera() -> void:
	await _abrir()
	_sem_gente()
	var chefe := _boneco("estevao", j.frade.position + Vector3(9, 0, 0))
	await _passos(2)
	confere(j.em_luta_de_chefe(), "é luta de chefe")
	var antes := chefe.vida_maxima
	j.trocar_dificuldade("facil")
	await _passos(30)
	igual([j.dificuldade, j.dificuldade_pedida, chefe.vida_maxima], ["normal", "facil", antes], "a meio, nada muda")
	igual(j.to_dict()["dificuldade"], "facil", "se fechar o jogo agora, fica a pedida")
	j.trocar_dificuldade("normal")
	igual(j.dificuldade_pedida, "", "voltar atrás desfaz o pedido")
	j.trocar_dificuldade("facil")
	chefe.apanhar(99999, j.frade)
	await _passos(3)
	igual([j.dificuldade, j.dificuldade_pedida], ["facil", ""], "acabou a luta: vale")
	await _fechar()


# --- a mesma gente ---

func _gente_de(c: Conquista) -> Array:
	return c.todos().map(func(b: Bando) -> Array: return [b.id, b.forca, b.entram_com, b.membros.map(func(m: Dictionary) -> Array: return [m["tipo"], m["caiu"]])])


func teste_cair_muitas_vezes_nao_muda_a_gente_das_cidades() -> void:
	await _abrir()
	_tomar("casal_do_souto")
	var c: Conquista = j.conquistas["pedralva"]
	c.refazer()
	var antes := _gente_de(c)
	var dureza := j.dureza_dos_especiais()
	confere(antes.any(func(b: Array) -> bool: return (b[3] as Array).any(func(m: Array) -> bool: return m[0] in Bando.especiais())), "há especiais em Pedralva")
	for i in 6:
		j.frade.position = c.planta.quarteiroes[0]["grupos"][0]["posto"].x * Vector3.RIGHT + c.planta.quarteiroes[0]["grupos"][0]["posto"].y * Vector3.BACK
		j._morreu()
		j._voltar()
	igual(j.mortes, 6, "caiu seis vezes")
	igual(_gente_de(c), antes, "os mesmos")
	c.refazer()
	igual(_gente_de(c), antes, "os mesmos, refeitos do zero")
	igual(j.dureza_dos_especiais(), dureza, "e com a mesma dureza")
	igual(j.dificuldade, "normal", "a dificuldade não anda sozinha")
	var d: Dictionary = JSON.parse_string(JSON.stringify(j.to_dict()))
	await _fechar()
	await _abrir({"salvo": d})
	igual(_gente_de(j.conquistas["pedralva"]), antes, "os mesmos depois de salvar e abrir")
	await _fechar()


func teste_cair_nao_atrasa_os_eventos() -> void:
	await _abrir()
	_tomar("casal_do_souto")
	_tomar("vilar_do_ermo")
	var antes := [j.regente.falta_grande, j.regente.falta_pequeno]
	for i in 3:
		j.regente.ele_morreu()
	igual([j.regente.falta_grande, j.regente.falta_pequeno], antes, "relógios")
	await _fechar()


func teste_a_estrada_volta_inteira_depois_da_queda() -> void:
	await _abrir()
	j.comecou = true
	var b: Bando = j.encontros[0]["bando"]
	var antes := b.restam()
	b.fase = Bando.Fase.ACORDADO
	j._morreu()
	j._voltar()
	igual((j.encontros[0]["bando"] as Bando).restam(), antes, "os de trás também")
	await _fechar()


# --- a oferta ---

func _cair_em(id: String) -> Array:
	var ofertas := []
	var ouve := func(para: String, lugar: String) -> void: ofertas.append([para, lugar])
	Eventos.dificuldade_oferecida.connect(ouve)
	var posto: Vector2 = j.regiao.lugar(id).quarteiroes[0]["grupos"][0]["posto"]
	j.frade.position = Vector3(posto.x, 0, posto.y)
	j._morreu()
	j._voltar()
	Eventos.dificuldade_oferecida.disconnect(ouve)
	return ofertas


func teste_a_oferta_vem_na_segunda_queda_no_mesmo_lugar_e_uma_vez() -> void:
	await _abrir()
	j.comecou = true
	igual(_cair_em("pedralva"), [], "uma queda: nada")
	igual(_cair_em("vilar_do_ermo"), [], "noutro lugar: nada")
	igual(_cair_em("pedralva"), [["facil", "Pedralva da Feira"]], "segunda em Pedralva")
	igual(_cair_em("pedralva"), [], "não insiste")
	igual(j.dificuldade, "normal", "oferecer não muda nada")
	var d: Dictionary = JSON.parse_string(JSON.stringify(j.to_dict()))
	await _fechar()
	await _abrir({"salvo": d})
	igual(_cair_em("pedralva"), [], "nem depois de fechar e abrir")
	igual(_cair_em("vilar_do_ermo"), [["facil", "Vilar do Ermo"]], "a queda de antes conta")
	await _fechar()


func teste_do_dificil_oferece_o_normal_e_no_facil_nao_ha_o_que_oferecer() -> void:
	await _abrir({"dificuldade": "dificil"})
	j.comecou = true
	_cair_em("pedralva")
	igual(_cair_em("pedralva"), [["normal", "Pedralva da Feira"]], "do Difícil")
	j.trocar_dificuldade("facil")
	_cair_em("pedralva")
	igual(_cair_em("pedralva"), [], "do Fácil")
	await _fechar()


# --- guardar ---

func teste_a_dificuldade_vai_e_volta_do_arquivo_e_save_antigo_abre_em_normal() -> void:
	await _abrir({"dificuldade": "dificil"})
	Guardar.apagar()
	Guardar.gravar(j.to_dict())
	await _fechar()
	var salvo := Guardar.ler()
	igual(salvo["dificuldade"], "dificil", "no arquivo")
	await _abrir({"salvo": salvo})
	igual(j.dificuldade, "dificil", "ao abrir")
	await _fechar()
	for nome: String in ["salvo_v2_no_meio", "salvo_v4_nivel_8", "salvo_v5"]:
		await _abrir({"salvo": JSON.parse_string(FileAccess.get_file_as_string("res://testes/%s.json" % nome))})
		igual(j.dificuldade, "normal", nome)
		await _fechar()
	salvo["dificuldade"] = "tormento_9"
	await _abrir({"salvo": salvo})
	igual(j.dificuldade, "normal", "dificuldade que este jogo não conhece")
	await _fechar()
	Guardar.apagar()
