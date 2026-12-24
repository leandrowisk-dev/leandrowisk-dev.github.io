extends "res://testes/caso_de_partida.gd"
## A conta única dá, inteiro a inteiro, o que o jogo dava antes dela; e obedece às partes, aos tipos e aos tetos dos dados.

const CAMPOS: Array[String] = ["dano_pct", "calor_maximo", "lacaio_dano_pct", "lacaio_vida_pct", "reducao_dano_pct", "recarga_pct", "dizimo_calor", "calor_colhido_pct", "xp_pct"]

var _eco: Registro
var _ecos := 0


## A soma como era: nível, treinos, contas além do teto e peças, com o teto do campo.
func _soma_de_antes(h: Heroi, campo: String) -> float:
	var g: Dictionary = Dados.tabela("rpg")
	var total := float(g["nivel"]["por_nivel"].get(campo, 0.0)) * (h.nivel - 1)
	for t: String in h.treinos:
		total += float(g["treinos"][t].get(campo, 0.0)) * int(h.treinos[t])
	total += float(g["exercito"]["conta_alem_do_teto"].get(campo, 0.0)) * h.contas_alem()
	for e: String in h.equipado:
		total += Itens.valor(h.equipado[e], campo)
	return minf(total, float({"reducao_dano_pct": 35.0, "recarga_pct": 40.0, "dizimo_calor": 8.0}.get(campo, INF)))


func _heroi(sorte: RandomNumberGenerator) -> Heroi:
	var h := Heroi.new()
	h.nivel = sorte.randi_range(1, 9)
	h.contas_ganhas = sorte.randi_range(0, 6)
	for t: String in Dados.tabela("rpg")["treinos"]:
		if sorte.randf() < 0.6:
			h.treinos[t] = sorte.randi_range(1, 5)
	for e in Itens.ENCAIXES:
		if sorte.randf() < 0.7:
			h.equipado[e] = Itens.sortear(sorte, sorte.randi_range(1, 6), "simples", e)
	return h


func teste_dano_calor_recarga_e_dizimo_iguais_aos_de_antes() -> void:
	var sorte := RandomNumberGenerator.new()
	sorte.seed = 4
	for i in 400:
		var h := _heroi(sorte)
		for campo in CAMPOS:
			igual(h.soma(campo), _soma_de_antes(h, campo), "soma de %s" % campo)
		igual(h.dano(), roundi(15.0 * (1.0 + _soma_de_antes(h, "dano_pct") / 100.0)), "dano do golpe")
		igual(h.calor_maximo(), 100 + roundi(_soma_de_antes(h, "calor_maximo")), "calor")
		var golpe := sorte.randi_range(1, 60)
		igual(Conta.receber(golpe, h.soma("reducao_dano_pct")), maxi(roundi(golpe * (1.0 - _soma_de_antes(h, "reducao_dano_pct") / 100.0)), 1), "dano recebido")


func teste_golpe_e_vida_de_lacaio_iguais_aos_de_antes() -> void:
	await abrir()
	var sorte := RandomNumberGenerator.new()
	sorte.seed = 9
	var golpes := 0
	for i in 200:
		p.heroi = _heroi(sorte)
		var elite := i % 3 == 0
		var l := Lacaio.novo(p, p.frade.position, elite)
		igual(l.vida_maxima, roundi(65.0 * (1.0 + _soma_de_antes(p.heroi, "lacaio_vida_pct") / 100.0) * (1.6 if elite else 1.0)), "vida")
		for ordem: float in [0.0, 100.0, 130.0, 160.0]:
			p.ordem["resta"] = 1.0 if ordem > 0.0 else 0.0
			p.ordem["dano_pct"] = ordem
			var antes := 5.0 * 1.0 * (1.0 + _soma_de_antes(p.heroi, "lacaio_dano_pct") / 100.0) * (1.4 if elite else 1.0) * (1.0 + ordem / 100.0)
			igual(Conta.fechar(5.0, l.fontes_do_golpe()), antes, "golpe com ordem de %d%%" % ordem)
			golpes += 1
		l.ator.free()  # fora da cena, o corpo não vai junto
		l.free()
	p.ordem["resta"] = 0.0
	igual(golpes, 800, "golpes conferidos")
	await fechar()


func teste_atributos_parados_em_dez_nao_mudam_nada_e_acima_disso_entram_na_segunda_parte() -> void:
	var h := Heroi.new()
	igual(h.atributos, {"forca": 10, "saber": 10, "comando": 10, "vigor": 10}, "de começo")
	confere(h.fontes("dano_pct").is_empty(), "nível 1, sem nada: nenhuma fonte")
	h.nivel = 6  # +30%
	h.atributos["forca"] = 30  # 20 x 0,6 = 12%
	igual(h.dano(), roundi(15.0 * 1.30 * 1.12), "o atributo multiplica o que se veste")


func teste_dentro_soma_entre_multiplica_e_do_mesmo_tipo_vale_o_maior() -> void:
	var f: Array[Dictionary] = [Conta.fonte("peca", 20.0), Conta.fonte("nivel", 30.0), Conta.fonte("arvore", 10.0), Conta.fonte("poder", 40.0)]
	igual(roundi(Conta.fechar(100.0, f)), 225, "1,5 x 1,5")
	f.append(Conta.fonte("poder", 25.0, "marca"))
	f.append(Conta.fonte("poder", 15.0, "marca"))
	igual(roundi(Conta.soma(f, "joga")), 75, "duas marcas: vale a maior")
	f.append(Conta.fonte("vulneravel", 80.0))
	igual(roundi(Conta.soma(f, "joga")), 125, "Vulnerável para no teto dele")
	igual(roundi(Conta.fechar(100.0, [Conta.do_elemento("frio", "frio", "")] as Array[Dictionary])), 125, "fraca ao elemento")
	igual(roundi(Conta.fechar(100.0, [Conta.do_elemento("", "", "osso")] as Array[Dictionary])), 80, "vazio é osso")
	igual(roundi(Conta.fechar(100.0, [Conta.do_elemento("fogo", "frio", "raio")] as Array[Dictionary])), 100, "nem uma coisa nem outra")


## As partes, a ordem e os limites são dados: mudar lá muda aqui, sem código.
func teste_a_parte_de_cada_fonte_vem_dos_dados() -> void:
	var t: Dictionary = Dados.tabela("combate")
	var antes: Dictionary = t["fontes"]["ordem"].duplicate()
	var f := func() -> Array[Dictionary]: return [Conta.fonte("poder", 50.0), Conta.fonte("ordem", 100.0)] as Array[Dictionary]
	igual(roundi(Conta.fechar(100.0, f.call())), 300, "hoje o Avançar multiplica à parte")
	t["fontes"]["ordem"] = {"parte": "joga", "tipo": "ordem"}
	igual(roundi(Conta.fechar(100.0, f.call())), 250, "quando a árvore entrar, é só mudar a parte dele")
	t["fontes"]["ordem"] = antes
	for nome: String in t["fontes"]:
		confere((t["partes"] as Array).any(func(p: Dictionary) -> bool: return p["id"] == t["fontes"][nome]["parte"]), "%s entra numa parte que não existe" % nome)


# --- efeitos: quando / se / faz ---

func teste_efeito_de_nome_desconhecido_nao_entra() -> void:
	var bom: Dictionary = Dados.tabela("efeitos")["exemplos"]["ordem_que_rende"]
	igual(Registro.conferir(bom), "", "o exemplo")
	for troca: Array in [["quando", "chuva"], ["se", {"lua": 1}], ["faz", [{"voar": {}}]], ["faz", []], ["limite", {"cor": 1}], ["faz", [{"muda": {"campo": "dano_pct", "pct": 5}}]]]:
		var ruim := bom.duplicate(true)
		ruim[troca[0]] = troca[1]
		confere(Registro.conferir(ruim) != "", "devia recusar %s" % [troca])
		confere(not Registro.new().ligar("x", ruim), "ligou %s" % [troca])


## O exemplo inteiro, em jogo: 3 quedas durante o Avançar devolvem metade da recarga dele, uma vez por ordem.
func teste_tres_quedas_no_avancar_devolvem_metade_da_recarga() -> void:
	await abrir()
	var f := p.frade as Frade
	confere(p.heroi.registro.ligar("ordem_que_rende", Dados.tabela("efeitos")["exemplos"]["ordem_que_rende"]), "não ligou")
	var derrubar := func() -> void:
		p.criar_campones("restolha", f.position + Vector3(0, 0, -6), true).apanhar(9999, f, "", "golpe")
	f.recargas["avancar"] = 12.0
	for i in 3:
		derrubar.call()
	igual(f.recargas["avancar"], 12.0, "sem a ordem, nada volta")
	p.mandar_avancar(f.position, null, f.regra_de("avancar"), f)
	await passos(2)
	derrubar.call()
	derrubar.call()
	confere(f.recargas["avancar"] > 11.8, "com duas ainda não")
	derrubar.call()
	confere(absf(float(f.recargas["avancar"]) - 6.0) < 0.2, "ficou em %.2f" % f.recargas["avancar"])
	for i in 3:
		derrubar.call()
	confere(float(f.recargas["avancar"]) > 5.8, "vale uma vez por ordem")
	p.ordem["resta"] = 0.0
	await passos(2)
	p.mandar_avancar(f.position, null, f.regra_de("avancar"), f)
	await passos(2)
	f.recargas["avancar"] = 12.0
	for i in 3:
		derrubar.call()
	confere(absf(float(f.recargas["avancar"]) - 6.0) < 0.2, "na ordem seguinte vale de novo")
	await fechar()


func teste_efeito_de_sempre_entra_na_conta_e_o_nascido_de_efeito_nao_dispara_outro() -> void:
	var h := Heroi.new()
	h.registro.ligar("a", {"quando": "sempre", "tipo": "animo", "faz": [{"muda": {"campo": "dano_pct", "pct": 40}}]})
	h.registro.ligar("b", {"quando": "sempre", "tipo": "animo", "faz": [{"muda": {"campo": "dano_pct", "pct": 20}}]})
	igual(h.dano(), roundi(15.0 * 1.4), "do mesmo tipo vale o maior")
	h.registro.desligar("a")
	igual(h.dano(), roundi(15.0 * 1.2), "tirou a peça")
	_eco = h.registro
	h.registro.ensinar("calor", _ecoar)
	h.registro.ligar("eco", {"quando": "ergueu", "faz": [{"calor": {"quanto": 1}}]})
	h.registro.aconteceu("ergueu")
	igual(_ecos, 1, "sem saltos, para no primeiro")
	h.registro.ligar("eco", {"quando": "ergueu", "faz": [{"calor": {"quanto": 1}}], "limite": {"saltos": 2, "a_cada_s": 0.0}})
	h.registro.aconteceu("ergueu")
	igual(_ecos, 4, "com dois saltos, mais dois")
	h.registro.ligar("eco", {"quando": "ergueu", "faz": [{"calor": {"quanto": 1}}], "limite": {"a_cada_s": 5.0}})
	h.registro.aconteceu("ergueu")
	h.registro.aconteceu("ergueu")
	igual(_ecos, 5, "descansa entre uma vez e outra")
	h.registro.passo(5.1)
	h.registro.aconteceu("ergueu")
	igual(_ecos, 6, "e volta")
	_eco = null


func _ecoar(_p: Dictionary, _x: Dictionary) -> void:
	_ecos += 1
	_eco.aconteceu("ergueu")
