extends CasoDeTeste
## As builds que o jogador guarda: começa vazio, cabem quatro, troca tudo de uma vez fora da luta, e a peça que já não existe fica de fora.


func _heroi(nivel := 12) -> Heroi:
	var h := Heroi.new()
	h.nivel = nivel
	h.pontos = Arvore.pontos_no(nivel)
	return h


func _peca(encaixe: String, poder: int) -> Dictionary:
	return Itens.feita(encaixe, poder, "baculo" if encaixe == "arma" else "aco_do_copista", "raro")


## Uma build de Estalar com uma arma e um peito; outra de Corrente com outra arma.
func _com_duas(h: Heroi) -> void:
	h.equipado["arma"] = _peca("arma", 20)
	h.equipado["peito"] = _peca("peito", 20)
	h.escrever("estalar")
	h.escrever("estouro_largo")
	h.escrever("voto_pira")
	h.levar("estalar", 0)
	Builds.guardar(h, "Fogo")
	h.raspar()
	h.escrever("corrente")
	h.bolsa.append(_peca("arma", 24))
	h.vestir(0)
	Builds.guardar(h, "Osso")


func teste_comeca_vazio_e_cabem_quatro() -> void:
	var h := _heroi()
	igual([h.builds.size(), h.build_de_agora], [0, -1], "nenhuma pronta")
	for i in 4:
		igual(Builds.guardar(h), i, "guardar a %d" % (i + 1))
	igual(Builds.guardar(h), -1, "a quinta não cabe")
	igual(h.builds.map(func(b: Dictionary) -> String: return b["nome"]), ["Build 1", "Build 2", "Build 3", "Build 4"], "nomes de quem não escreveu nenhum")
	Builds.apagar(h, 1)
	igual([h.builds.size(), h.build_de_agora, Builds.nome_certo(h, "")], [3, 2, "Build 2"], "apagar a segunda")


func teste_o_nome_limpa_se_e_tem_tamanho() -> void:
	var h := _heroi()
	Builds.guardar(h, "  Muro   de\nossos enorme demais ")
	igual(h.builds[0]["nome"], "Muro de ossos", "limpo e cortado")
	Builds.dar_nome(h, 0, "   ")
	igual(h.builds[0]["nome"], "Build 1", "sem nome")


func teste_trocar_leva_a_arvore_a_barra_e_as_pecas() -> void:
	var h := _heroi()
	_com_duas(h)
	var tinha := h.pontos + h.gastos()
	var bolsa := h.bolsa.size()
	igual(Builds.usar(h, 0), {"trocou": true, "faltam": [] as Array[Dictionary]}, "nada ficou de fora")
	igual([h.tem("estouro_largo"), h.tem("voto_pira"), h.grau("corrente"), h.espacos[0]], [true, true, 0, "estalar"], "a árvore e a barra")
	igual([h.poder_vestido("arma"), h.poder_vestido("peito"), h.bolsa.size()], [20, 20, bolsa], "as peças, e a bolsa não cresce")
	igual(h.pontos + h.gastos(), tinha, "nem mais nem menos pontos")
	confere(Builds.igual_a(h, 0) and not Builds.igual_a(h, 1), "a de agora é a primeira")
	Builds.usar(h, 1)
	igual([h.poder_vestido("arma"), h.grau("corrente"), h.grau("estalar"), h.pontos + h.gastos()], [24, 1, 0, tinha], "e a volta")


func teste_em_luta_nao_troca() -> void:
	var h := _heroi()
	_com_duas(h)
	igual(Builds.usar(h, 0, false)["trocou"], false, "em luta")
	igual([h.build_de_agora, h.poder_vestido("arma")], [1, 24], "nada mudou")


func teste_vai_buscar_ao_bau_mesmo_com_tudo_cheio() -> void:
	var h := _heroi()
	_com_duas(h)
	h.mudar_de_monte(h.bolsa[0])
	while h.cabe_na_bolsa():
		h.bolsa.append(_peca("pes", 5))
	while h.cabe_no_bau():
		h.bau.append(_peca("pes", 5))
	var antes := [h.bolsa.size(), h.bau.size()]
	igual(Builds.usar(h, 0)["faltam"].size(), 0, "estava no baú")
	igual([h.poder_vestido("arma"), h.bolsa.size(), h.bau.size()], [20, antes[0], antes[1]], "a outra ficou no lugar dela")


func teste_peca_que_ja_nao_existe_fica_de_fora_e_diz_se() -> void:
	var h := _heroi()
	_com_duas(h)
	h.bolsa.clear()  # vendida a arma da primeira
	igual(Builds.faltam(h, 0), 1, "falta uma")
	var foi := Builds.usar(h, 0)
	igual([foi["trocou"], foi["faltam"].size(), foi["faltam"][0]["encaixe"]], [true, 1, "arma"], "troca o resto e diz qual")
	igual([foi["faltam"][0]["fica"] != "", h.poder_vestido("arma"), h.grau("estalar")], [true, 24, 1], "fica com a que vestia")
	confere(Builds.igual_a(h, 0), "o que se podia pôr está posto")
	Builds.guardar(h, "", 0)
	igual([Builds.faltam(h, 0), h.builds[0]["nome"]], [0, "Fogo"], "guardar por cima acerta-a, com o mesmo nome")


func teste_a_marca_nao_se_repete_e_segue_a_peca_melhorada() -> void:
	var h := _heroi()
	_com_duas(h)
	h.bolsa.clear()
	Builds.apagar(h, 0)
	h.equipado["pes"] = _peca("pes", 9)
	Builds.guardar(h, "Nova")
	var marcas := h.equipado.values().map(Builds.marca_de)
	confere(marcas.count(marcas.max()) == 1 and int(marcas.max()) == 4, "marcas %s" % [marcas])
	h.ouro = 99999
	h.ferro = 99999
	Oficina.melhorar(h, h.equipado["pes"])
	igual(Builds.faltam(h, 1), 0, "melhorada é a mesma")


func teste_a_peca_de_uma_build_nao_vai_com_as_outras() -> void:
	var h := _heroi()
	h.equipado["pes"] = Itens.feita("pes", 5, "aco_do_copista")
	Builds.guardar(h, "Pés")
	h.bolsa.append(Itens.feita("pes", 6, "aco_do_copista"))
	h.vestir(0)
	h.bolsa.append(Itens.feita("pes", 4, "aco_do_copista"))
	igual(h.soltas_ate("comum", true).size(), 1, "só a que nenhuma build usa")
	igual(TextoDaPeca.da_build(h, h.bolsa[0]), "É da sua build Pés.", "e diz-se antes de a perder")


func teste_o_save_guarda_e_o_antigo_abre() -> void:
	var h := _heroi()
	_com_duas(h)
	var outro := Heroi.new()
	outro.from_dict(JSON.parse_string(JSON.stringify(h.to_dict())))
	igual([outro.builds, outro.build_de_agora, outro.marca_mais_alta], [h.builds, 1, 3], "como estavam")
	confere(Builds.igual_a(outro, 1), "a de agora continua a ser a de agora")
	igual(Builds.usar(outro, 0)["faltam"].size(), 0, "e troca depois de lido")
	var velho := h.to_dict()
	for campo: String in ["builds", "build_de_agora", "marca_mais_alta"]:
		velho.erase(campo)
	outro = Heroi.new()
	outro.from_dict(velho)
	igual([outro.builds.size(), outro.build_de_agora, outro.nos], [0, -1, h.nos], "save de antes")


func teste_build_torta_no_save_nao_estraga_o_resto() -> void:
	var h := _heroi()
	_com_duas(h)
	var d := h.to_dict()
	d["builds"] = [7, {"nome": "Sem mais nada"}, {"nome": "Boa", "nos": {"estalar": 1.0, "nao_existe": 2.0, "corrente": "x"}, "espacos": ["nao_existe", 3], "pecas": {"arma": {"marca": 99, "nome": "Sumida"}, "rabo": {}}}]
	d["build_de_agora"] = 40
	var outro := Heroi.new()
	outro.from_dict(d)
	igual([outro.builds.size(), outro.build_de_agora], [1, 0], "fica a boa")
	var tinha := outro.pontos + outro.gastos()
	igual(Builds.usar(outro, 0)["faltam"].size(), 1, "a peça sumida")
	igual([outro.nos.keys(), outro.pontos + outro.gastos()], [["estalar"], tinha], "só o que existe")


## Guardada no nível 12 e lida num herói de nível 4 (por um código velho): o que não cabe volta em pontos.
func teste_o_que_o_nivel_nao_abre_volta_em_pontos() -> void:
	var h := _heroi()
	_com_duas(h)
	var novo := _heroi(4)
	novo.builds = h.builds.duplicate(true)
	Builds.usar(novo, 0)
	igual([novo.tem("voto_pira"), novo.pontos + novo.gastos()], [false, Arvore.pontos_no(4)], "sem pontos inventados")
