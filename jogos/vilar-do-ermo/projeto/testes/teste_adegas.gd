extends CasoDeMasmorra
## As Adegas de Vilar (masmorras.md, parte 7): a segunda masmorra, no mesmo código da Galeria, e cada uma com o que é seu.


func _init() -> void:
	qual = "adegas"


func _entrar(em: String) -> void:
	j._masmorra_pedida = em
	j._entrar_na_masmorra()
	await _passos(2)


# --- duas masmorras ---

func teste_abre_no_nivel_oito_na_carvoaria() -> void:
	await _abrir()
	m = j.atividades.masmorra
	_exercito(1)
	m.escolher("adegas")
	j.heroi.nivel = 7
	confere(not m.aberta() and m.aberta("galeria") and j.sem_masmorra() == "A partir do nível 8.", "no nível 7 só a Galeria: %s" % j.sem_masmorra())
	j.heroi.nivel = 8
	confere(j.terreno.livre(m.frente(), 0.35), "diante da boca cabe-se")
	var la := m.frente()
	m.escolher("galeria")
	j.levar_para(la)
	await _passos(8)
	confere(m.qual == "adegas" and m.na_boca() and j.uso_aqui() == "Adegas", "ao pé da boca é dela que se trata: %s %s" % [m.qual, j.uso_aqui()])
	confere(j.jogar_masmorra(), "e entra-se")
	confere(await _ate(func() -> bool: return m.andando(), 4.0), "chegou lá dentro")
	confere(m.galeria.id == "adegas" and m.nome_da_sala() == "Rampa das Pipas", "na Rampa")
	m.escolher("galeria")
	igual(m.qual, "adegas", "lá dentro não se troca")
	confere(j.sem_viagem().contains("das adegas"), "e diz-se onde está: %s" % j.sem_viagem())
	await _fechar()


## O forno a aquecer vem primeiro, e os dois botões nunca estão no mesmo sítio.
func teste_o_forno_e_a_boca_nao_se_cruzam() -> void:
	await _abrir()
	m = j.atividades.masmorra
	j.heroi.nivel = 10
	m.escolher("adegas")
	var forno := j.atividades.de("carvoaria_do_cepo")
	j.levar_para(m.frente())
	await _passos(4)
	confere(m.na_boca() and j.atividades.rotulo() == "Adegas", "à boca, Adegas")
	forno.estado = Atividade.Estado.ANDANDO
	confere(not m.na_boca() and j.sem_masmorra() != "", "com o forno a aquecer não se entra: %s" % j.sem_masmorra())
	m.escolher("galeria")
	igual(j.sem_masmorra(), "", "na Galeria o forno não manda")
	forno.estado = Atividade.Estado.LIVRE
	await _fechar()


func teste_cair_sair_e_voltar() -> void:
	await _na_galeria()
	igual(m.galeria.id, "adegas", "está nas adegas")
	await _pisar_a_sala()
	(j.frade as Frade).protegido = false
	j.frade.morrer()
	await _passos(3)
	confere(await _ate(func() -> bool: return not j.acabou(), 3.0) and m.andando() and m.quedas == 1, "caiu e voltou à porta da sala")
	j.sair_da_masmorra()
	confere(await _ate(func() -> bool: return not m.andando(), 2.0), "saiu")
	confere(j.frade.position.distance_to(m.frente()) < 2.0 and m.frente().distance_to(Regiao.em3(m.lugar_de("adegas")["c"])) < 12.0, "para a boca das adegas")
	await _fechar()


func _mesma(uma: Dictionary, outra: Dictionary, o_que: String) -> void:
	for campo: String in outra:
		igual(uma.get(campo), outra[campo], "%s: %s" % [o_que, campo])


## Cada uma continua onde estava, também depois de fechar e reabrir.
func teste_trocar_entre_as_duas_a_meio() -> void:
	qual = "galeria"
	await _na_galeria()
	m.partida().merge({"sala": 2, "quedas": 1, "pagos": ["a:1"]}, true)
	var da_galeria: Dictionary = m.partida().duplicate(true)
	j._sair_da_masmorra()
	await _entrar("adegas")
	confere(m.qual == "adegas" and m.sala == 0 and m.partida() != da_galeria, "as adegas começam do princípio")
	m.partida()["pagos"] = ["b:2"]
	var das_adegas: Dictionary = m.partida().duplicate(true)
	_mesma(m.partida("galeria"), da_galeria, "a da Galeria ficou guardada")
	var salvo: Dictionary = JSON.parse_string(JSON.stringify(j.to_dict()))
	await _fechar()
	await _abrir({"salvo": salvo})
	m = j.atividades.masmorra
	confere(m.qual == "adegas" and j.frade.position.distance_to(m.frente()) < 2.0, "abre à boca da que jogava: %s" % m.qual)
	_mesma(m.partida("adegas"), das_adegas, "as adegas iguais")
	_mesma(m.partida("galeria"), da_galeria, "a Galeria igual")
	await _entrar("galeria")
	confere(m.qual == "galeria" and m.sala == 2, "continua na sala 3")
	igual(m.partida("adegas")["pagos"], ["b:2"], "e agora esperam as adegas")
	j._sair_da_masmorra()
	await _fechar()


## Um baú por fechar trava as duas, e paga-se uma vez.
func teste_um_bau_trava_as_duas() -> void:
	await _abrir()
	await vale_todo()
	m = j.atividades.masmorra
	j.heroi.masmorras["guardadas"]["galeria"] = {"qual": "galeria", "semente": 5, "regras": [], "sala": 1, "quedas": 0, "pagos": [], "bau": false}
	await _entrar("adegas")
	m._acabou()
	j._ao_vale()
	j.despojos.pendente = {}
	igual([m.vitorias("adegas"), m.vitorias("galeria")], [1, 0], "conta só para as adegas")
	for q in Masmorra.todas():
		m.escolher(q)
		confere(m.deve() and j.sem_masmorra() == "Abra primeiro o baú.", "%s espera o baú: %s" % [q, j.sem_masmorra()])
	m.firmar("")
	igual(int(j.heroi.masmorras["firmeza"]), 10, "10 pontos")
	m.firmar("")
	igual(int(j.heroi.masmorras["firmeza"]), 10, "uma vez só")
	igual([j.sem_masmorra(), int(m.partida("galeria")["sala"])], ["", 1], "e a Galeria continua onde estava")
	await _fechar()


func teste_save_da_14_e_guardadas_tortas() -> void:
	var d := Guardar.migrar(JSON.parse_string(FileAccess.get_file_as_string("res://testes/salvo_v9_2a.json")))
	d["versao"] = 14
	var h: Dictionary = (d["herois"] as Dictionary).values()[0]
	h["masmorras"] = {"vitorias": {"galeria": 2.0}, "firmeza": 10.0, "ultima_regra": "pressa", "ultima_ordem": 3.0, "partida": {"qual": "galeria", "semente": 77.0, "regras": ["pressa"], "sala": 3.0, "quedas": 1.0, "ordem": 4.0, "espelho": true, "listas": 9.0, "pagos": ["a:1"], "bau": false}}
	var antes: Dictionary = h.duplicate(true)
	var no_15: Dictionary = (Guardar.migrar(d.duplicate(true))["herois"] as Dictionary).values()[0]
	for campo: String in antes:
		confere(campo == "masmorras" or no_15[campo] == antes[campo], "%s igual" % campo)
	var mm: Dictionary = no_15["masmorras"]
	for campo: String in antes["masmorras"]["partida"]:
		igual(var_to_str(mm["partida"][campo]).trim_suffix(".0"), var_to_str(antes["masmorras"]["partida"][campo]).trim_suffix(".0"), "partida: %s" % campo)
	igual([int(mm["vitorias"]["galeria"]), int(mm["firmeza"]), mm["ultima_regra"], mm["guardadas"], mm["ultima"]], [2, 10, "pressa", {}, ""], "o resto")
	for torto: Variant in [null, 3, [1], {"galeria": 2}, {"nao_ha": {"qual": "nao_ha"}}, {"galeria": {"qual": "adegas"}}, {"galeria": {"qual": "galeria", "bau": true}}]:
		igual(Heroi._masmorras_de({"guardadas": torto})["guardadas"], {}, "guardada torta: %s" % [torto])


# --- o que se lê ---

func teste_missoes_mapa_e_entrada_dizem_qual() -> void:
	await _abrir()
	j.heroi.nivel = 8
	m = j.atividades.masmorra
	var meta := func() -> Dictionary: return Metas._masmorra(j)
	igual([meta.call()["nome"], meta.call()["leva"]], ["Vencer a Galeria da Pedreira", "masmorra"], "as duas por estrear: a primeira")
	j.heroi.masmorras["vitorias"]["galeria"] = 1
	j.heroi.masmorras["ultima"] = "galeria"
	igual([meta.call()["nome"], meta.call()["leva"], Masmorra.do_sinal(meta.call()["leva"])], ["Vencer as Adegas de Vilar", "masmorra:adegas", "adegas"], "nas Adegas a Lendária está a 1")
	j.heroi.masmorras["vitorias"]["adegas"] = 1
	j.heroi.masmorras["ultima"] = "adegas"
	igual(meta.call()["masmorra"], "galeria", "empatadas: a que não fez por último")
	j.heroi.masmorras["vitorias"]["adegas"] = 2
	igual(meta.call()["masmorra"], "adegas", "a da Lendária mais perto")
	confere(Metas.cumprida(j, {"id": "", "qual": "masmorra", "masmorra": "adegas", "alvo": 1}) and not Metas.cumprida(j, {"id": "", "qual": "masmorra", "masmorra": "galeria", "alvo": 1}), "cada meta conta as suas vitórias")
	var mapa := TextosDaMasmorra.no_mapa(m)
	igual([mapa.keys(), mapa["carvoaria_do_cepo"]["nome"], mapa["pedreira_da_ponte"]["nome"]], [["pedreira_da_ponte", "carvoaria_do_cepo"], "Adegas de Vilar", "Galeria da Pedreira"], "cada lugar com a sua")
	igual([mapa["carvoaria_do_cepo"]["linhas"][1][1], mapa["pedreira_da_ponte"]["linhas"][1][1]], ["Lendária daqui a 2 vitórias", "Lendária daqui a 3 vitórias"], "e com a conta dela")
	j.heroi.nivel = 7
	igual(TextosDaMasmorra.no_mapa(m).keys(), ["pedreira_da_ponte"], "antes do 8, só a Galeria")
	await _fechar()


# --- a planta ---

func teste_planta_das_adegas_cabe_e_liga() -> void:
	for ordem in SorteDaMasmorra.ORDENS.size():
		for espelho: bool in [false, true]:
			for listas: int in [0, 31]:
				_ver_a_planta(Galeria.cavar("adegas", Vector2(380, 240), 7 + ordem, {"ordem": ordem, "espelho": espelho, "listas": listas}))
