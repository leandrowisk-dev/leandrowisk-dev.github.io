extends CasoDeJornada
## Os números de cada habilidade saem de arvore_livre.json: graus 1 e 5 comprados, 6 com peça. E as duas contas novas: a área e a principal
## que custa mais a quem leva muitas de ferir.

var f: Frade


func _so(nivel := 12) -> void:
	await _abrir()
	_exercito(0)
	_sem_gente()
	f = j.frade as Frade
	f.comando.bebe_sozinho = 0
	f.comando.critico._borda = INF
	j.heroi.nivel = nivel
	f.position = Regiao.em3(j.regiao.inicio) + Vector3(2.5, 0, 0)


func _no_grau(id: String, g: int) -> void:
	j.heroi.nos[id] = mini(g, 5)
	j.heroi.equipado = {}
	if g > 5:
		j.heroi.equipado["cabeca"] = Itens.feita("cabeca", 10, "couro_do_coveiro")
		j.heroi.equipado["cabeca"]["extras"]["grau_" + id] = 1


func teste_graus_1_5_e_6_dao_o_numero_do_arquivo() -> void:
	await _so()
	for id: String in Arvore.itens():
		var i := Arvore.item(id)
		if i["tipo"] not in ["habilidade", "ultimate"]:
			continue
		for g: int in [1, 5, 6] if i["tipo"] == "habilidade" else [1, 5]:
			_no_grau(id, g)
			var r := f.regra_de(id)
			for campo: String in i["valores"]:
				var tem: Variant = r["ultima"]["dano"] if campo == "ultima.dano" else r[campo]
				igual(snappedf(float(tem), 0.001), snappedf(float(i["valores"][campo][g - 1]), 0.001), "%s, %s no grau %d" % [id, campo, g])
			j.heroi.nos.clear()
	await _fechar()


func teste_o_golpe_e_os_mortos_por_grau() -> void:
	await _so()
	for g: int in [1, 5, 6]:
		_no_grau("golpe", g)
		igual(j.heroi.fontes("dano_pct").filter(func(q: Dictionary) -> bool: return q["de"] == "caminho").map(func(q: Dictionary) -> float: return q["pct"]), [] if g == 1 else [6.0 * (g - 1)], "golpe no grau %d" % g)
		_no_grau("erguer", g)
		igual(j.heroi.fontes("lacaio_dano_pct").filter(func(q: Dictionary) -> bool: return q["de"] == "arvore").map(func(q: Dictionary) -> float: return q["pct"]), [] if g == 1 else [6.0 * (g - 1)], "lacaios no grau %d" % g)
	await _fechar()


func _em_fila(quantos: int, centro: Vector3) -> Array[Campones]:
	var saida: Array[Campones] = []
	for i in quantos:
		var c := _boneco("cepo", centro)
		c.position = centro + Vector3(0.3 + 0.35 * i, 0, 0)
		c.vida_maxima = 9000
		c.vida = 9000
		saida.append(c)
	return saida


## As 4 mais perto do centro levam tudo; as outras 10%, mas o estado apanha-as a todas.
func teste_a_area_enche_quatro_e_o_resto_leva_dez_por_cento() -> void:
	await _so()
	var gente := _em_fila(7, f.position)
	var r := f.regra_de("sopro").merged({"cone": -1.0, "dano": 100.0}, true)
	j.soprar(r, f)
	var levou := gente.map(func(c: Campones) -> int: return 9000 - c.vida)
	var cheio: int = levou[0]
	confere(cheio >= 80, "o primeiro levou %d" % cheio)
	for i in 7:
		confere(absf(levou[i] - cheio * (1.0 if i < 4 else 0.1)) <= 1.0, "o %dº levou %d, e o 1º %d" % [i + 1, levou[i], cheio])
		confere(gente[i].estados.esta("lentidao"), "o %dº não ficou lento" % (i + 1))
	await _fechar()


func teste_quem_ele_tem_travado_conta_como_o_primeiro() -> void:
	await _so()
	var gente := _em_fila(6, f.position)
	f.comando.foco = gente[5]
	f.comando.foco_s = 3.0
	j.soprar(f.regra_de("sopro").merged({"cone": -1.0, "dano": 100.0}, true), f)
	var levou := gente.map(func(c: Campones) -> int: return 9000 - c.vida)
	confere(levou[5] == levou[0] and levou[3] < levou[0], "o travado leva tudo, e o 4º perde o lugar: %s" % [levou])
	await _fechar()


func teste_o_estalar_e_as_velas_da_suprema_seguem_a_area() -> void:
	await _so()
	f.comando.contas_maximas = 0
	var corpo := j._corpo_antigo(f.position, f.comando)
	var gente := _em_fila(6, corpo.position)
	igual(j.estalar_corpo(f.regra_de("estalar").merged({"dano": 100.0}, true), f), 6, "apanha todos")
	var levou := gente.map(func(c: Campones) -> int: return 9000 - c.vida)
	confere(levou[3] > 80 and levou[4] < 20 and levou[5] > 0, "estalar: %s" % [levou])
	for c in gente:
		c.vida = 9000
	f.comando.trevas.acender(f.regra_de("oficio_de_trevas"), f)
	j._ferir_com_a_vela(f.comando, {"raio": 6.0, "dano": 100.0, "estado": "atordoamento"})
	f.comando.trevas.acesas = 0
	levou = gente.map(func(c: Campones) -> int: return 9000 - c.vida)
	confere(levou[3] > 60 and levou[4] < 20 and levou[5] > 0, "velas da Suprema: %s" % [levou])
	confere(gente.all(func(c: Campones) -> bool: return c.atordoado()), "o estado é para todas")
	await _fechar()


func teste_a_vela_atira_em_duas_pessoas() -> void:
	await _so()
	var gente := _em_fila(3, f.position + Vector3(0, 0, 3))
	j.por_vela(f.position, f.regra_de("vela_posta"), f)
	await _ate(func() -> bool: return gente.any(func(c: Campones) -> bool: return c.vida < 9000), 2.0)
	igual(gente.filter(func(c: Campones) -> bool: return c.vida < 9000).size(), 2, "duas por vez")
	await _fechar()


func teste_a_principal_custa_mais_com_tres_e_com_quatro_de_ferir() -> void:
	await _so()
	for id: String in ["estalar", "sopro", "apagar", "corrente"]:
		j.heroi.nos[id] = 1
	for caso: Array in [[["estilhaco", "avancar", "", ""], 25.0], [["estilhaco", "estalar", "", ""], 25.0], [["estilhaco", "estalar", "sopro", ""], 28.75], [["estilhaco", "estalar", "sopro", "apagar"], 31.25], [["estilhaco", "corrente", "sopro", ""], 28.75]]:
		j.heroi.espacos.assign(caso[0])
		confere(is_equal_approx(float(f.regra_de("estilhaco")["mana"]), caso[1]), "%s: %s" % [caso, f.regra_de("estilhaco")["mana"]])
	await _fechar()
