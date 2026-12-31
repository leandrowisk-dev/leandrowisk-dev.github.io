extends CasoDeJornada
## Os poderes lendários (livro/lendarios-e-ultimate.md, passo 2): a queda, o prêmio de cidade, e o que cada um faz com e sem ele vestido.

const ONDE := {"gume": "bracos", "pano": "pernas"}

var f: Frade


## Só ele, no pátio, com o poder pedido (ou sem nenhum) no melhor número.
func _so(id := "", arma := "pa_de_cova", sorte := 1.0) -> void:
	await _abrir()
	_exercito(0)
	_sem_gente()
	f = j.frade as Frade
	f.comando.bebe_sozinho = 0
	j.heroi.nivel = 9
	j.heroi.nos = {"avancar": 1, "estalar": 1, "cortejo": 1}
	j.heroi.espacos = ["estilhaco", "avancar", "estalar", "cortejo"] as Array[String]
	j.heroi.equipado = {"arma": Itens.feita("arma", 10, arma)}
	if id != "":
		_por(id, sorte)
	j.heroi.mudou.emit()
	f.position = Regiao.em3(j.regiao.inicio) + Vector3(2.5, 0, 0)
	f.comando.critico = Balde.new(1)


func _por(id: String, sorte := 1.0) -> Dictionary:
	var e: String = ONDE[Poderes.de(id)["vai_em"]]
	j.heroi.equipado[e] = Poderes.por(Itens.feita(e, 10, "couro_do_coveiro", "lendario"), id, sorte)
	return j.heroi.equipado[e]


func _a(d: Vector3, tipo := "cepo") -> Campones:
	var c := _boneco(tipo, f.position + d)
	c.position = f.position + d
	return c


func _forte(c: Campones, vida := 2000) -> Campones:
	c.vida_maxima = vida
	c.vida = vida
	return c


func _corpo(onde: Vector3) -> Corpo:
	return j._corpo_antigo(onde, j.meu)


func _um_lacaio(d: Vector3) -> Lacaio:
	j.nascer_do_marco(f.position + d)
	var l: Lacaio = j.lacaios[-1]
	await _ate(func() -> bool: return l.pronto)
	l.position = f.position + d
	return l


# --- os dados ---

func teste_todos_tem_efeito_valido_numero_na_faixa_e_texto() -> void:
	igual(Poderes.itens().size(), 23, "poderes que o jogo já sabe fazer")
	for id: String in Poderes.itens():
		confere(not id.begins_with("rubrica"), "%s pede uma tela que ainda não há" % id)
		confere(not Poderes.de(id).has("conta"), "%s trouxe a conta do simulador" % id)
		var faixa := Poderes._faixa(id)
		for sorte: float in [0.0, 0.37, 1.0]:
			igual(Registro.conferir(Poderes.efeito(id, sorte)), "", id)
			var n := Poderes.numero(id, sorte)
			confere(n >= minf(faixa[2], faixa[3]) and n <= maxf(faixa[2], faixa[3]), "%s: %s fora de %s" % [id, n, faixa])
			confere(not Poderes.texto(id, sorte).contains("{") and Poderes.texto(id, sorte, true).contains(" a "), Poderes.texto(id, sorte, true))
		confere(is_equal_approx(Poderes.numero(id, 0.0), faixa[2]) and is_equal_approx(Poderes.numero(id, 1.0), faixa[3]), "%s: pior e melhor" % id)
	igual(Poderes.texto("estouro_em_cadeia", 0.5, true), "Quem cai pelo Estalar também estoura: 38% (30 a 45) do dano, a 2 m, um salto só", "o número da peça e a faixa")
	igual(Poderes.texto("osso_que_volta", 1.0), "O corpo estalado se ergue 3 s depois, uma vez a cada 10 s", "segundos")
	igual(Poderes.texto("fila_sem_fim", 0.0), "Cada queda tira 0,8 s da recarga do Cortejo", "com fração")


func teste_toda_lendaria_que_cai_traz_poder_que_ele_pode_usar() -> void:
	await _abrir()
	var n := 0
	var servem := 0
	for nivel: int in [1, 3, 9]:
		j.heroi.nivel = nivel
		for i in 120:
			var item := j.despojos.sortear("lendario")
			var id := Poderes.da_peca(item)
			confere(Poderes.existe(id) and Poderes.cabe(id, item["encaixe"]) and j.heroi.abre_o_poder(id), "nível %d: %s em %s" % [nivel, id, item["encaixe"]])
			confere(Poderes.sorte_da_peca(item) >= 0.0 and Poderes.sorte_da_peca(item) <= 1.0, "sorte")
			confere(Itens.serve(item), "a peça volta do save")
			n += 1
			servem += int(j.heroi.serve_o_poder(id))
	confere(servem * 2 >= n, "metade serve: %d de %d" % [servem, n])
	confere(not j.despojos.sortear("raro").has("poder_lendario") or j.despojos.sortear("raro")["raridade"] == "lendario", "só a Lendária")
	await _fechar()


# --- o prêmio de cidade (critério 1) ---

func teste_o_casal_mostra_as_tres_e_so_uma_entra_na_bolsa() -> void:
	await _abrir()
	_exercito(3)
	var c := _vencer_ate_o_dobre("casal_do_souto")
	c.etapa = Conquista.Etapa.TOMADA
	c.dobre_completo.emit(c)
	var tres: Array = j.despojos.pendente["itens"]
	igual(tres.map(func(i: Dictionary) -> String: return Poderes.da_peca(i)), ["estouro_em_cadeia", "mao_que_marca", "dois_de_uma_vez"], "os três poderes")
	igual(tres.map(func(i: Dictionary) -> String: return i["raridade"]), ["lendario", "lendario", "lendario"], "todas Lendárias")
	igual(tres.map(func(i: Dictionary) -> int: return i["poder"]), [10, 10, 10], "o Poder de hoje")
	var encaixes := {}
	for i: Dictionary in tres:
		encaixes[i["encaixe"]] = true
	igual(encaixes.size(), 3, "encaixes diferentes")
	j.heroi.bolsa.clear()
	j.despojos.ficar_com(1)
	igual(j.heroi.bolsa.map(func(i: Dictionary) -> String: return Poderes.da_peca(i)), ["mao_que_marca"], "só a escolhida")
	await _fechar()


func teste_a_cidade_seguinte_oferece_o_que_ele_nao_tem_e_dois_que_servem() -> void:
	await _abrir()
	j.heroi.nivel = 7
	j.heroi.livro = {"estouro_em_cadeia": 0.5}
	j.heroi.equipado["peito"] = Poderes.por(Itens.feita("peito", 10, "couro_do_coveiro", "lendario"), "dois_de_uma_vez", 0.5)
	for i in 60:
		var tres := Premios.da_cidade(j.sorte, j.heroi, 20, 1, false)
		var ids := tres.map(func(q: Dictionary) -> String: return Poderes.da_peca(q))
		igual(ids.size(), 3, "três")
		confere("estouro_em_cadeia" not in ids and "dois_de_uma_vez" not in ids, "já os tem: %s" % [ids])
		confere(ids.filter(j.heroi.serve_o_poder).size() >= 2, "dois que servem: %s" % [ids])
		igual([tres[0]["encaixe"] != tres[1]["encaixe"], tres[1]["encaixe"] != tres[2]["encaixe"], tres[0]["encaixe"] != tres[2]["encaixe"]], [true, true, true], "encaixes")
	for id: String in Poderes.itens():
		j.heroi.livro[id] = 1.0
	igual(Premios.da_cidade(j.sorte, j.heroi, 20, 1, false).size(), 3, "com todos no Livro, ainda oferece três")
	await _fechar()


func teste_premio_com_a_bolsa_cheia_vai_para_o_bau() -> void:
	await _abrir()
	while j.heroi.cabe_na_bolsa():
		j.heroi.guardar(Itens.feita("peito", 10, "couro_do_coveiro"))
	j.despojos.premiar("casal_do_souto", 0)
	j.despojos.ficar_com(0)
	igual(j.heroi.bau.map(func(i: Dictionary) -> String: return Poderes.da_peca(i)), ["estouro_em_cadeia"], "no baú")
	igual(j.despojos.no_chao.size(), 0, "nada no chão")
	await _fechar()


# --- ligar, dormir, duas iguais ---

func teste_poder_dorme_fora_da_barra_e_acorda_com_ela() -> void:
	await _so("fila_sem_fim")
	confere(j.heroi.registro.ligado("poder:fila_sem_fim"), "Cortejo na barra: ligado")
	igual(j.heroi.porque_dorme("fila_sem_fim"), "", "acordado")
	j.heroi.espacos[3] = ""
	j.heroi.mudou.emit()
	confere(not j.heroi.registro.ligado("poder:fila_sem_fim"), "sem Cortejo: dorme")
	igual(j.heroi.porque_dorme("fila_sem_fim"), "Dorme sem Cortejo na barra", "e diz porquê")
	j.heroi.espacos[3] = "cortejo"
	j.heroi.mudou.emit()
	confere(j.heroi.registro.ligado("poder:fila_sem_fim"), "voltou à barra")
	j.heroi.equipado.erase("pernas")
	j.heroi.mudou.emit()
	confere(not j.heroi.registro.ligado("poder:fila_sem_fim"), "sem a peça, nada")
	await _fechar()


func teste_o_mesmo_poder_em_duas_pecas_vale_uma_vez_pelo_melhor() -> void:
	await _so()
	j.heroi.equipado["pernas"] = Poderes.por(Itens.feita("pernas", 10, "couro_do_coveiro", "lendario"), "ferro_preso", 0.0)
	j.heroi.equipado["pes"] = Poderes.por(Itens.feita("pes", 10, "couro_do_coveiro", "lendario"), "ferro_preso", 1.0)
	j.heroi.mudou.emit()
	var ligados := j.heroi.registro.ligados.filter(func(l: Dictionary) -> bool: return String(l["id"]).begins_with("poder:"))
	igual(ligados.size(), 1, "um só")
	igual(ligados[0]["efeito"]["faz"][0]["mana"]["ganha"], 6.0, "o melhor número")
	ligados[0]["espera"] = 0.7
	j.heroi.mudou.emit()
	igual(ligados[0]["espera"], 0.7, "mudar outra coisa não recomeça o relógio dele")
	await _fechar()


## Um corpo que ninguém ergue: o exército está cheio.
func _um_corpo(onde: Vector3) -> Corpo:
	f.comando.contas_maximas = 0
	return j._corpo_antigo(f.position + onde, f.comando)


# --- um a um, com e sem ---

func teste_estouro_em_cadeia() -> void:
	for id: String in ["", "estouro_em_cadeia"]:
		await _so(id)
		_um_corpo(Vector3(0, 0, 3))
		var cai := _a(Vector3(0, 0, 3.6), "restolha")
		cai.vida = 1
		var fora := _forte(_a(Vector3(0, 0, 3.6) + Vector3(0, 0, 1.9 + 1.3)))  # fora do Estalar (3 m), a menos de 2 m de quem cai
		cai.position = f.position + Vector3(0, 0, 5.4)
		fora.position = f.position + Vector3(0, 0, 7.2)
		var regra := f.regra_de("estalar")
		igual(j.estalar_corpo(regra, f), 1, "o Estalar só pega um")
		confere(not cai.vivo(), "e ele cai")
		var quer := roundi(roundi(f.comando.habilidade_em(null, float(regra["dano"]), false) * 0.45)) if id != "" else 0
		igual(2000 - fora.vida, quer, "%s: quem está ao lado de quem caiu" % id)
		await _fechar()


func teste_estouro_em_cadeia_para_no_primeiro_salto_e_nao_passa_de_quatro_por_segundo() -> void:
	await _so("estouro_em_cadeia")
	_um_corpo(Vector3(0, 0, 3))
	var fora: Array[Campones] = []
	for i in 6:  # em roda, cada um longe demais dos outros; atrás do primeiro, um que cai no salto, e atrás desse um forte
		var c := _a(Vector3(0, 0, 3), "restolha")
		c.position = f.position + Vector3(0, 0, 3) + Vector3(2.8, 0, 0).rotated(Vector3.UP, TAU * i / 6.0)
		c.vida = 1
		fora.append(c)
	var longe := _a(Vector3(0, 0, 3), "restolha")
	longe.position = f.position + Vector3(4.6, 0, 3)
	longe.vida = 1
	var ultimo := _forte(_a(Vector3(0, 0, 3)))
	ultimo.position = f.position + Vector3(6.4, 0, 3)
	var estouros := [0]
	var conta := func(_o: Vector3, _r: float) -> void: estouros[0] += 1
	Eventos.lacaio_estourou.connect(conta)
	var regra := f.regra_de("estalar")
	j.estalar_corpo(regra, f)
	Eventos.lacaio_estourou.disconnect(conta)
	igual(estouros[0], 4, "o Estalar e três em cadeia: quatro por segundo")
	confere(not longe.vivo(), "o salto alcança o vizinho")
	igual(ultimo.vida, 2000, "quem cai no salto não estoura outra vez")
	await _fechar()


func teste_lamina_larga_so_durante_o_avancar() -> void:
	for id: String in ["", "lamina_larga"]:
		for mandou: bool in [false, true]:
			await _so(id)
			var l := await _um_lacaio(Vector3(0, 0, 4))
			var a := _forte(_a(Vector3(0, 0, 5)))
			var b := _forte(_a(Vector3(0.9, 0, 4.0)))
			l.olhar_para(a.global_position)
			if mandou:
				j.mandar_avancar(a.position, a, f.regra_de("avancar"), f)
				await _passos(1)
			l.position = f.position + Vector3(0, 0, 4)
			l.olhar_para(a.global_position)
			var antes := [a.vida, b.vida]
			l._golpe_no_ponto()
			var tirou := [int(antes[0]) - a.vida, int(antes[1]) - b.vida]
			confere(tirou[0] > 0, "o golpe pega o da frente")
			igual(tirou[1] > 0, id != "" and mandou, "%s, mandou %s: o do lado" % [id, mandou])
			if tirou[1] > 0:
				igual(tirou[1], maxi(roundi(tirou[0] * 0.7), 1), "70% do dano")
			await _fechar()


func teste_mao_que_marca_so_vale_para_os_lacaios_e_passa() -> void:
	await _so("mao_que_marca")
	var c := _forte(_a(Vector3(0, 0, 1.4)))
	var dele: Array[Dictionary] = []
	f.ferir_com(c, 10, "", "golpe", false)
	igual(c.marca_pct(), 25.0, "marcado")
	f.comando.por_o_alvo(dele, c, false)
	igual(dele.size(), 0, "o golpe dele não ganha nada")
	f.comando.por_o_alvo(dele, c, false, false)
	igual(dele.map(func(x: Dictionary) -> float: return x["pct"]), [25.0], "o dos lacaios, sim")
	await _passos(4 * 60 + 5)
	igual(c.marca_pct(), 0.0, "passa em 4 s")
	await _fechar()


func teste_terceira_badalada_com_a_pa_gira_em_volta() -> void:
	for id: String in ["", "terceira_badalada"]:
		await _so(id)
		var frente := _forte(_a(Vector3(0, 0, 1.2)))
		var atras := _forte(_a(Vector3(0, 0, -1.4)))
		f.olhar_para(frente.global_position)
		var tirou: Array[int] = []
		for i in 3:
			f._emendado = 0
			f.golpe_de_agora = f._golpe
			var antes := frente.vida
			f.position = frente.position - Vector3(0, 0, 1.2)
			f._golpe_no_ponto()
			tirou.append(antes - frente.vida)
			frente.position = f.position + Vector3(0, 0, 1.2)
			atras.position = f.position + Vector3(0, 0, -1.4)
			frente.estados.limpar()  # a segunda pancada atordoa, e quem está atordoado leva mais
		igual(2000 - atras.vida > 0, id != "", "%s: quem está atrás" % id)
		if id != "":
			confere(tirou[2] >= roundi(tirou[1] * 1.55) and tirou[2] <= roundi(tirou[1] * 1.65), "160%% do dano: %s" % [tirou])
			f._golpe_no_ponto()
			f.comando.heroi.registro.passo(2.5)
			f._golpe_no_ponto()
			var la := atras.vida
			f._golpe_no_ponto()
			igual(atras.vida, la, "mais de 2 s sem bater: a conta recomeça")
		await _fechar()


func teste_terceira_badalada_no_cajado_e_na_mao_fria() -> void:
	await _so("terceira_badalada", "baculo")
	var solta := func() -> int: return j.get_children().filter(func(n: Node) -> bool: return n is LaminaFria).size()
	f._giro = Poderes.efeito("terceira_badalada", 1.0)["faz"][0]["gira"]
	confere(f._girar(f._golpe), "sozinho, resolve ele")
	igual(solta.call(), 1, "sem ninguém ao pé: a bola")
	var perto := _forte(_a(Vector3(0, 0, -1.4)))
	perto.position = f.position + Vector3(0, 0, -1.4)
	f._girar(f._golpe)
	confere(perto.vida < 2000, "com alguém ao pé, o cajado gira")
	j.heroi.pontos = 5
	j.heroi.nivel = 9
	j.heroi.nos["voto_mao_fria"] = 1
	j.heroi.mudou.emit()
	var antes: int = solta.call()
	f._girar(f._golpe)
	igual(int(solta.call()) - antes, 3, "Mão Fria: três lâminas em leque")
	await _fechar()


func teste_osso_que_volta() -> void:
	for id: String in ["", "osso_que_volta"]:
		await _so(id)
		var corpo := _um_corpo(Vector3(0, 0, 3))
		_forte(_a(Vector3(0, 0, 4)))
		f._comecar_habilidade("estalar")
		await _ate(func() -> bool: return corpo.gasto, 3.0)
		f.comando.contas_maximas = 3
		igual(j.lacaios.size(), 0, "estalou")
		await _passos(170)
		igual(j.lacaios.size(), 0, "antes de 3 s")
		await _passos(25)
		igual(j.lacaios.size(), 1 if id != "" else 0, "%s: depois de 3 s" % id)
		await _fechar()


func teste_fila_sem_fim() -> void:
	for id: String in ["", "fila_sem_fim"]:
		await _so(id)
		f.recargas["cortejo"] = 20.0
		var c := _a(Vector3(0, 0, 1.4), "restolha")
		c.apanhar(9999, f, "", "golpe")
		igual(snappedf(float(f.recargas["cortejo"]), 0.1), 18.7 if id != "" else 20.0, "%s: depois de uma queda" % id)
		await _fechar()


func teste_dois_de_uma_vez() -> void:
	for id: String in ["", "dois_de_uma_vez"]:
		await _so(id)
		for x: float in [1.0, 2.0, 3.0]:
			_corpo(f.position + Vector3(x, 0, 0))
		f.comando.esperas["ergue"] = 0.0
		j._passo_dos_corpos(j.meu)
		igual(j.lacaios.size(), 2 if id != "" else 1, "%s: de uma vez" % id)
		if id != "":
			igual(j.lacaios[1].vida, roundi(j.lacaios[1].vida_maxima * 0.8), "o segundo, com 80% da vida")
		await _fechar()


func teste_dois_de_uma_vez_nao_passa_do_que_o_exercito_leva() -> void:
	await _so("dois_de_uma_vez")
	while j.contas() < j.contas_maximas - 1:
		j.nascer_do_marco(f.position + Vector3(0, 0, -2))
	for x: float in [1.0, 2.0]:
		_corpo(f.position + Vector3(x, 0, 0))
	f.comando.esperas["ergue"] = 0.0
	j._passo_dos_corpos(j.meu)
	igual(j.contas(), j.contas_maximas, "cheio, e nem um a mais")
	await _fechar()


func teste_terra_faminta() -> void:
	for id: String in ["", "colheita_larga"]:
		await _so(id)
		while j.contas() < j.contas_maximas:
			j.nascer_do_marco(f.position + Vector3(0, 0, -2))
		var longe := _corpo(f.position + Vector3(4.5, 0, 0))
		var alem := _corpo(f.position + Vector3(6.5, 0, 0))
		f.mana = 0.0
		f.comando.mana_devolvida = Torneira.new(3.0)
		var inteiro := j.mana_de(longe, f)
		j._passo_dos_corpos(j.meu)
		igual(roundi(f.mana), roundi(inteiro * 0.6) if id != "" else 0, "%s: de longe, 60%% de um corpo" % id)
		confere(alem.usavel() and longe.usavel() == (id == ""), "só o que está a até 5 m")
		await _fechar()


func teste_ferro_preso() -> void:
	for id: String in ["", "ferro_preso"]:
		await _so(id)
		var c := _forte(_a(Vector3(0, 0, 1.4)))
		f.mana = 0.0
		f.comando.mana_devolvida = Torneira.new(3.0)
		f.ferir_com(c, 5, "", "golpe", false)
		igual(roundi(f.mana), 0, "alvo de pé firme: nada")
		c.por_estado("atordoamento", 0, f)
		f.ferir_com(c, 5, "", "golpe", false)
		igual(roundi(f.mana), 6 if id != "" else 0, "%s: em quem está Vulnerável" % id)
		f.ferir_com(c, 5, "", "golpe", false)
		igual(roundi(f.mana), 6 if id != "" else 0, "uma vez por segundo")
		await _fechar()


func teste_passo_de_claustro() -> void:
	for id: String in ["", "passo_de_claustro"]:
		await _so(id, "baculo")
		_forte(_a(Vector3(0, 0, 5)))
		f.mana = 100
		f._desde_dano = 2.0
		f._comecar_habilidade("estilhaco")
		confere(not f._certeiro, "apanhou há 2 s: ainda não")
		await _ate(func() -> bool: return not f.preso())
		f.mana = 100
		f._desde_dano = 5.0
		f._comecar_habilidade("estilhaco")
		igual(f._certeiro, id != "", "%s: 3 s sem apanhar" % id)
		igual(f._pressa_pct, 50.0 if id != "" else 0.0, "mais depressa")
		var pegou := [false]
		var viu := func(_a_: Node3D) -> void: pegou[0] = true
		Eventos.critico.connect(viu)
		f.comando.critico = Balde.new(1)
		await _ate(func() -> bool: return pegou[0], 1.5)
		Eventos.critico.disconnect(viu)
		if id != "":
			confere(pegou[0], "saiu crítica")
			confere(not f._certeiro, "só a seguinte")
			await _ate(func() -> bool: return not f.preso())
			f.mana = 100
			f._comecar_habilidade("estilhaco")
			confere(not f._certeiro, "uma vez a cada 8 s")
		await _fechar()


# --- do chão para o baú (ouro-e-mosteiro.md, 51) ---

func _no_chao(rara: String, onde: Vector3) -> Dictionary:
	var item := Itens.feita("peito", 10, "couro_do_coveiro", rara)
	j.despojos.largar(item, onde)
	return item


func _raridades(monte: Array) -> Array:
	return monte.map(func(i: Dictionary) -> String: return i["raridade"])


func teste_rara_e_lendaria_que_ficam_no_chao_vao_para_o_bau() -> void:
	for como: String in ["tempo", "longe", "viagem", "sete"]:
		await _abrir()
		_exercito(1)
		var la := j.frade.position + Vector3(8, 0, 0)
		for r: String in ["comum", "magico", "raro", "lendario"]:
			_no_chao(r, la)
		igual(j.heroi.bau.size(), 0, "%s: ainda no chão" % como)
		match como:
			"tempo":
				for n in j.despojos.no_chao:
					n["resta"] = 0.01
			"longe":
				j.frade.position += Vector3(-40, 0, 0)
			"viagem":
				j.levar_para(j.frade.position)
			"sete":
				for i in 3:
					_no_chao("lendario", la)
		await _passos(3)
		if como == "sete":  # sai a de menor raridade, que é comum: perde-se
			igual([_raridades(j.heroi.bau), j.despojos.no_chao.size()], [[], 6], "a sétima empurra a comum")
			for i in 2:
				_no_chao("lendario", la)
			igual(_raridades(j.heroi.bau), ["raro"], "e depois a Rara, para o baú")
		else:
			var tem := _raridades(j.heroi.bau)
			tem.sort()
			igual(tem, ["lendario", "raro"], "%s: as duas boas" % como)
		await _fechar()


func teste_cidade_tomada_com_a_bolsa_cheia_a_rara_esta_no_bau() -> void:
	await _abrir()
	_exercito(3)
	while j.heroi.cabe_na_bolsa():
		j.heroi.guardar(Itens.feita("peito", 10, "couro_do_coveiro"))
	var rara := _no_chao("raro", j.frade.position)
	await _passos(5)
	igual(j.despojos.no_chao.size(), 1, "bolsa cheia: fica no chão")
	var recados: Array[int] = []
	var ouvir := func(n: int) -> void: recados.append(n)
	Eventos.foram_para_o_bau.connect(ouvir)
	_tomar("casal_do_souto")
	confere(j.heroi.bau.any(func(i: Dictionary) -> bool: return is_same(i, rara)), "no baú")
	await _passos(90)
	Eventos.foram_para_o_bau.disconnect(ouvir)
	igual(recados.size(), 1, "um recado só: %s" % [recados])
	await _fechar()


func teste_quem_cai_ou_fecha_o_jogo_nao_perde_as_boas() -> void:
	await _abrir()
	_exercito(1)
	_no_chao("raro", j.frade.position + Vector3(8, 0, 0))
	var d: Dictionary = JSON.parse_string(JSON.stringify(j.to_dict()))
	igual([_raridades(d["heroi"]["bau"]), j.heroi.bau.size(), j.despojos.no_chao.size()], [["raro"], 0, 1], "o save já a tem no baú, e ela continua no chão")
	j.frade.apanhar(99999, null)
	await _ate(func() -> bool: return j.frade.vivo() and j.mortes == 1, 4.0)
	igual(_raridades(j.heroi.bau), ["raro"], "depois da queda")
	await _fechar()
	await _abrir({"salvo": Guardar.entender(Guardar.arrumar(d, {}))})
	igual([_raridades(j.heroi.bau), j.despojos._foram], [["raro"], 1], "ao abrir: no baú, e o recado")
	await _fechar()


func teste_bau_cheio_a_rara_vira_ferro_e_a_lendaria_entra() -> void:
	var h := Heroi.new()
	while h.cabe_no_bau():
		h.bau.append(Itens.feita("peito", 10, "couro_do_coveiro"))
	var rara := Itens.feita("peito", 10, "couro_do_coveiro", "raro")
	h.receber_no_bau(rara, Precos.desmancha(rara))
	igual([h.bau.size(), h.ferro], [40, 5], "a Rara vira 5 de Ferro")
	h.receber_no_bau(Itens.feita("peito", 10, "couro_do_coveiro", "lendario"), 12)
	igual([h.bau.size(), h.ferro, h.cabe_no_bau()], [41, 5, false], "a Lendária passa dos 40")
