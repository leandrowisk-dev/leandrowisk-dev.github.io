extends CasoDeJornada
## O save: progresso antigo nunca recomeça do zero, e nada que o jogo não entende some.

const NO_MEIO := "res://testes/salvo_v2_no_meio.json"
const ZERADO := "res://testes/salvo_v2_vale_zerado.json"

## Pontos na mão depois de abrir: os que havia mais os gastos em graus e treinos.
const VOLTAM := {NO_MEIO: 5, ZERADO: 6}

var _r: Dictionary = Dados.tabela("rpg")["salvar"]


func _limpar() -> void:
	Guardar.apagar()
	for c: String in [_r["copia_do_ilegivel"], String(_r["copia_da_versao"]) % 2]:
		if FileAccess.file_exists(c):
			DirAccess.remove_absolute(c)


func _por(texto: String, em := "arquivo") -> void:
	var a := FileAccess.open(_r[em], FileAccess.WRITE)
	a.store_string(texto)
	a.close()


func _json(caminho: String) -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string(caminho))


func _numeros(h: Heroi) -> Array:
	return [h.nivel, h.xp, h.pontos, h.contas(), h.dano(), h.vida_maxima(), h.nos, h.espacos, h.equipado.size(), h.bolsa.size()]


func teste_salvo_versao_2_abre_inteiro_e_fica_copia() -> void:
	for caminho: String in [NO_MEIO, ZERADO]:
		_limpar()
		var texto := FileAccess.get_file_as_string(caminho)
		var antes := _json(caminho)
		_por(texto)
		var lido := Guardar.ler()
		igual(Guardar.situacao, Guardar.Situacao.MIGRADO, "situação")
		igual(FileAccess.get_file_as_string(String(_r["copia_da_versao"]) % 2), texto, "cópia do save antigo")
		await _abrir({"salvo": lido, "semente": 3})
		var h := j.heroi
		igual([h.nivel, h.xp, h.pontos, h.nos], [int(antes["heroi"]["nivel"]), int(antes["heroi"]["xp"]), VOLTAM[caminho], {}], "nível, experiência, todos os pontos na mão e página em branco")
		igual([h.bolsa.size(), h.equipado.size()], [antes["heroi"]["bolsa"].size(), antes["heroi"]["equipado"].size()], "peças")
		igual([h.contas_ganhas, h.ja_tomou.size(), j.mundo.conquistas(), j.mundo.quantos_dele()], [int(antes["heroi"]["conquistas"]), int(antes["heroi"]["conquistas"]),
			int(antes["heroi"]["conquistas"]), int(antes["heroi"]["conquistas"])], "contas, já tomou, no mundo, dele agora")
		igual([j.lacaios.size(), j.ultimo_marco, roundi(j.tempo), j.mortes], [int(antes["lacaios"]), antes["marco"], roundi(antes["tempo"]), int(antes["mortes"])], "exército, marco, tempo, mortes")
		igual([lido["venceu"], lido["conselhos"]], [antes["venceu"], antes["conselhos"]], "vitória e conselhos")
		var numeros := _numeros(h)
		var d := j.to_dict()
		d.merge({"conselhos": lido["conselhos"], "venceu": lido["venceu"]})
		await _fechar()
		Guardar.gravar(d)
		var cru := _json(_r["arquivo"])
		igual(int(cru["versao"]), 9, "versão gravada")
		await _abrir({"salvo": Guardar.ler()})
		igual(Guardar.situacao, Guardar.Situacao.ABERTO, "na segunda vez já é do formato novo")
		igual(_numeros(j.heroi), numeros, "o mesmo herói na segunda vez")
		await _fechar()
	_limpar()


## O jogo da ponte gravava em outro arquivo: quem tomou a ponte leva o hábito de couro, e o arquivo dele fica.
func teste_salvo_versao_1_leva_a_peca_ganha() -> void:
	_limpar()
	var antes := Dados.progresso.duplicate(true)
	Dados.progresso = _json("res://testes/progresso_v1_ponte_tomada.json")
	igual(Guardar.ler(), {}, "não há save do mundo")
	igual(Guardar.situacao, Guardar.Situacao.VAZIO, "situação")
	await _abrir({"cenario": true, "salvo": {}})
	igual([j.heroi.poder_vestido("peito"), j.heroi.poder_vestido("arma")], [10, 0], "peito de couro, e só ele")
	Guardar.gravar(j.to_dict())
	await _fechar()
	Dados.progresso = {"versao": 1}
	await _abrir({"salvo": Guardar.ler()})
	igual(j.heroi.poder_vestido("peito"), 10, "continua depois de salvo no formato novo")
	await _fechar()
	Dados.progresso = antes
	_limpar()


func teste_salvo_heroi_e_mundo_ficam_separados_e_ha_lugar_para_o_que_vem() -> void:
	var d := Guardar.migrar(_json(NO_MEIO))
	var h: Dictionary = d["herois"][d["heroi"]]
	var m: Dictionary = d["mundos"][d["heroi"]]
	igual([h.get("classe", "necromante"), m["regiao"], m["dificuldade"]], ["necromante", "vale_do_ermo", ""], "classe, região, dificuldade (vazia: a Jornada abre em Normal)")
	for campo: String in _r["reservado"]["heroi"]:
		confere(h.has(campo), "herói sem lugar para %s" % campo)
	for campo: String in _r["reservado"]["mundo"]:
		confere(m.has(campo), "mundo sem lugar para %s" % campo)
	for campo: String in ["nivel", "bolsa", "contas_ganhas", "ja_tomou", "exercito", "vale_tomado"]:
		confere(h.has(campo), "%s devia andar com o herói" % campo)
	for campo: String in ["mundo", "conquistas", "tributos", "coluna", "guerra", "semente"]:
		confere(m["regioes"]["vale_do_ermo"].has(campo), "%s devia ficar na região" % campo)
	confere(not JSON.stringify(m).contains("\"bolsa\""), "peça guardada no mundo")


func teste_salvo_estragado_volta_ao_de_instantes_antes() -> void:
	_limpar()
	var bom := Guardar.entender(_json(NO_MEIO))
	Guardar.gravar(bom)
	bom["tempo"] = 5000.0
	Guardar.gravar(bom)
	_por("{cortado no mei")
	var d := Guardar.ler()
	igual(Guardar.situacao, Guardar.Situacao.RECUPERADO, "situação")
	igual(int(d["heroi"]["nivel"]), int(_json(NO_MEIO)["heroi"]["nivel"]), "nível do anterior")
	igual(FileAccess.get_file_as_string(_r["copia_do_ilegivel"]), "{cortado no mei", "o estragado virou cópia")
	Guardar.gravar(d)
	Guardar.ler()
	igual(Guardar.situacao, Guardar.Situacao.ABERTO, "depois de gravar, tudo normal")
	_limpar()


func teste_salvo_de_jogo_mais_novo_nao_e_apagado_nem_coberto() -> void:
	_limpar()
	var texto := "{\"versao\": 99, \"heroi\": \"h1\", \"coisa\": 1}"
	_por(texto)
	igual(Guardar.ler(), {}, "não abre")
	igual(Guardar.situacao, Guardar.Situacao.MAIS_NOVO, "situação")
	Guardar.gravar(Guardar.entender(_json(NO_MEIO)))
	igual(FileAccess.get_file_as_string(_r["arquivo"]), texto, "arquivo intocado")
	Guardar.apagar()
	Guardar.gravar(Guardar.entender(_json(NO_MEIO)))
	confere(not Guardar.ler().is_empty(), "depois de Jogo novo volta a gravar")
	_limpar()


func teste_salvo_campo_desconhecido_volta_para_o_arquivo() -> void:
	_limpar()
	var d := Guardar.migrar(_json(NO_MEIO))
	d["novidade"] = {"a": 1}
	d["herois"]["h2"] = {"classe": "capitao", "nivel": 4}
	d["mundos"]["h2"] = {"regiao": "charneca", "regioes": {}}
	d["herois"]["h1"]["montaria"] = "mula"
	d["herois"]["h1"]["nos"] = {"osso_1": 2}
	d["mundos"]["h1"]["regioes"]["charneca"] = {"mundo": {}}
	d["mundos"]["h1"]["regioes"]["vale_do_ermo"]["mundo"]["poco"] = 7
	d["mundos"]["h1"]["regioes"]["vale_do_ermo"]["conquistas"]["pedralva"]["rancor"] = 3
	var tinha := int(d["herois"]["h1"]["pontos"])
	_por(JSON.stringify(d))
	await _abrir({"salvo": Guardar.ler()})
	Guardar.gravar(j.to_dict())
	await _fechar()
	var e := _json(_r["arquivo"])
	igual([e.get("novidade"), e["herois"].get("h2"), e["mundos"].get("h2"), e["herois"]["h1"].get("montaria"), e["herois"]["h1"]["nos"], int(e["herois"]["h1"]["pontos"])],
		[{"a": 1.0}, {"classe": "capitao", "nivel": 4.0}, {"regiao": "charneca", "regioes": {}}, "mula", {}, tinha + 2], "no topo e no herói; o nó que não existe devolve os pontos")
	var r: Dictionary = e["mundos"]["h1"]["regioes"]
	igual([r.has("charneca"), r["vale_do_ermo"]["mundo"].get("poco"), r["vale_do_ermo"]["conquistas"]["pedralva"].get("rancor")], [true, 7.0, 3.0], "no mundo")
	_limpar()


func teste_salvo_peca_e_ponto_de_nome_desconhecido_nao_se_perdem() -> void:
	var h := Heroi.new()
	var de := {"nivel": 6, "pontos": 1, "nos": {"avancar": 3, "danca": 3, "ossos_fortes": 99, "voto_pira": 1, "voto_procissao": 1, "carga": 1, "cerco": 1},
		"equipado": {"arma": Itens.feita("arma", 90, "baculo"), "anel": Itens.feita("pes", 20, "aco_do_copista").merged({"encaixe": "anel"}, true)},
		"bolsa": [Itens.feita("pes", 10, "aco_do_copista", "mitica"), "lixo", Itens.feita("pes", 10, "aco_do_copista", "comum", {"brilho": 4})]}
	h.from_dict(de)
	igual([h.nos, h.pontos], [{"avancar": 3, "ossos_fortes": 2, "voto_pira": 1, "carga": 1}, 1 + 3 + 97 + 1 + 1], "o que fica, e os pontos do que não existe, do que passa e do segundo Caminho")
	igual([h.equipado.size(), h.bolsa.size(), h.guardadas.size()], [0, 1, 4], "vestidas, na bolsa, guardadas")
	confere(not Itens.linhas(h.bolsa[0]).is_empty(), "peça com atributo desconhecido se lê")
	var outro := Heroi.new()
	outro.from_dict(JSON.parse_string(JSON.stringify(h.to_dict())))
	igual([outro.guardadas.size(), outro.pontos], [4, h.pontos], "continuam guardadas, e o ponto não volta duas vezes")
	outro.guardadas[0]["poder"] = 30
	var terceiro := Heroi.new()
	terceiro.from_dict(outro.to_dict())
	igual([terceiro.bolsa.size(), terceiro.guardadas.size()], [2, 3], "a que o jogo passou a conhecer volta para a bolsa")


## Todo campo conhecido trocado por lixo de outro tipo: o jogo abre, com o padrão no lugar.
func teste_salvo_com_campo_de_tipo_errado_abre() -> void:
	var regiao := Regiao.criar()
	var bom := Guardar.migrar(_json(NO_MEIO))
	for onde: Array in [["herois", "h1"], ["mundos", "h1", "regioes", "vale_do_ermo"], ["mundos", "h1", "regioes", "vale_do_ermo", "mundo"]]:
		var alvo: Variant = bom
		for passo: String in onde:
			alvo = alvo[passo]
		var ruim := bom.duplicate(true)
		var estraga: Variant = ruim
		for passo: String in onde:
			estraga = estraga[passo]
		for campo: String in alvo:
			if campo != "mundo":
				estraga[campo] = "lixo" if not alvo[campo] is String else 5
		var d := Guardar.entender(ruim)
		confere(not d.is_empty(), "%s: recusou o save inteiro" % [onde])
		await _abrir({"salvo": d, "regiao": regiao})
		confere(j.frade.vivo(), "%s: não abriu" % [onde])
		await _fechar()


# contas ganhas / já tomou / é dele agora

func teste_salvo_cidade_perdida_nao_leva_a_conta_nem_paga_duas_vezes() -> void:
	await _abrir()
	_tomar("casal_do_souto")
	var contas := j.heroi.contas()
	var n := j.mundo.conquistas()
	j.mundo.perder("casal_do_souto", 2)
	igual([j.mundo.tomado("casal_do_souto"), j.mundo.dono_de("casal_do_souto"), j.mundo.dono_de("pedralva")], [false, "retomada", "livre"], "de quem é")
	igual([j.heroi.contas(), j.mundo.conquistas(), j.mundo.quantos_dele()], [contas, n, 0], "a conta e o que já caiu ficam")
	var d: Dictionary = JSON.parse_string(JSON.stringify(j.to_dict()))
	await _fechar()
	await _abrir({"salvo": d})
	igual([j.mundo.tomado("casal_do_souto"), j.mundo.conquistas(), j.heroi.contas()], [false, n, contas], "depois de salvar")
	j.heroi.ganhar_conta_de("casal_do_souto")
	igual(j.heroi.contas(), contas, "tomar de novo a mesma não paga outra conta")
	j.heroi.ganhar_conta_de("pedralva")
	igual(j.heroi.contas(), contas + 1, "cidade nova paga")
	await _fechar()


## O save da entrega passada, com graus comprados e treinos: tudo volta em pontos e a página abre em branco.
func teste_salvo_versao_3_devolve_graus_e_treinos() -> void:
	_limpar()
	var d := Guardar.migrar(_json(NO_MEIO))
	var h: Dictionary = d["herois"][d["heroi"]]
	d["versao"] = 3
	h.erase("nos")
	h["pontos"] = 2
	h["graus"] = {"avancar": 3, "estalar": 1, "cortejo": 2}
	h["treinos"] = {"calor": 2, "dano": 1}
	_por(JSON.stringify(d))
	var lido := Guardar.ler()
	igual(Guardar.situacao, Guardar.Situacao.MIGRADO, "situação")
	await _abrir({"salvo": lido})
	igual([j.heroi.pontos, j.heroi.nos], [2 + 2 + 1 + 3, {}], "pontos de volta")
	await _fechar()
	if FileAccess.file_exists(String(_r["copia_da_versao"]) % 3):
		DirAccess.remove_absolute(String(_r["copia_da_versao"]) % 3)
	_limpar()


## Um save de verdade da entrega passada (calor, brasa, dízimo): abre com os mesmos números, sob os nomes novos.
## Critério 12 das Lendárias: um save da B3 de verdade (salvo_v8_*.json saíram do jogo da B3, jogados pelo piloto) abre com as mesmas peças
## e uma escolha de Lendária por cidade tomada, à espera no mosteiro.
func teste_salvo_versao_8_abre_igual_e_deve_uma_lendaria_por_cidade() -> void:
	for qual: String in ["vale_lendaria", "casal"]:
		_limpar()
		var cru := FileAccess.get_file_as_string("res://testes/salvo_v8_%s.json" % qual)
		var antes: Dictionary = JSON.parse_string(cru)["herois"]["h1"]
		_por(cru)
		var lido := Guardar.ler()
		igual(Guardar.situacao, Guardar.Situacao.MIGRADO, "situação")
		await _abrir({"salvo": lido})
		var h := j.heroi
		igual([JSON.stringify(h.equipado), h.bolsa.size(), h.ouro, h.ferro, h.nivel], [JSON.stringify(antes["equipado"]), (antes["bolsa"] as Array).size(), int(antes["ouro"]), int(antes["ferro"]), int(antes["nivel"])], "%s: as mesmas peças" % qual)
		igual([h.a_escolher, h.livro], [Array(antes["ja_tomou"], TYPE_STRING, "", null), {}], "%s: uma por cidade, e o Livro vazio" % qual)
		if qual == "vale_lendaria":
			igual([h.equipado["pes"]["raridade"], Poderes.da_peca(h.equipado["pes"])], ["lendario", ""], "a Lendária antiga fica sem poder")
			confere(Oficina.aceita_poder(h.equipado["pes"]), "e aceita Gravar")
		while not j.despojos.pendente.is_empty():  # o prêmio que estava à espera é o de então
			if j.despojos.pendente.has("itens"):
				j.despojos.ficar_com(0)
			else:
				j.decidir(false)
		j.frade.position = j.terreno.limitar(Regiao.em3(j.regiao.inicio), Regiao.em3(j.regiao.inicio) + Vector3(3.6, 0, -2.8), 0.3)
		j.sem_luta = 50.0
		var mais_forte := 0
		for i: Dictionary in h.equipado.values():
			mais_forte = maxi(mais_forte, int(i["poder"]))
		var cidades := h.a_escolher.size()
		for n in cidades:
			confere("lendaria" in j.no_santuario(), "%s: o Santuário oferece a %d" % [qual, n + 1])
			j.fazer_no_santuario("lendaria")
			var tres: Array = j.despojos.pendente["itens"]
			igual(tres.map(func(i: Dictionary) -> Array: return [i["raridade"], int(i["poder"])]), [["lendario", mais_forte], ["lendario", mais_forte], ["lendario", mais_forte]], "Lendárias no Poder da mais forte que ele veste")
			if n == 0:
				igual(tres.map(func(i: Dictionary) -> String: return Poderes.da_peca(i)), ["estouro_em_cadeia", "mao_que_marca", "dois_de_uma_vez"], "a primeira é a do Casal")
			j.despojos.ficar_com(n % 3)
			confere(j.despojos.pendente.is_empty(), "escolheu e acabou")
		confere("lendaria" not in j.no_santuario() and h.a_escolher.is_empty(), "nada mais a dever")
		var d := j.to_dict()
		await _fechar()
		await _abrir({"salvo": Guardar.entender(Guardar.arrumar(d, {}))})
		igual(j.heroi.a_escolher.size(), 0, "e não volta a dever ao reabrir")
		await _fechar()
		DirAccess.remove_absolute(String(_r["copia_da_versao"]) % 8)
	_limpar()


func teste_salvo_versao_4_vira_vida_e_mana_com_os_mesmos_numeros() -> void:
	_limpar()
	var cru := FileAccess.get_file_as_string("res://testes/salvo_v4_nivel_8.json")
	_por(cru)
	var lido := Guardar.ler()
	igual(Guardar.situacao, Guardar.Situacao.MIGRADO, "situação")
	igual(FileAccess.get_file_as_string(String(_r["copia_da_versao"]) % 4), cru, "cópia do save antigo")
	await _abrir({"salvo": lido})
	var h := j.heroi
	igual([h.nivel, h.xp, h.pontos, h.contas(), h.dano(), h.vida_maxima()], [8, 516, 3, 7, 23, 203], "nível, experiência, pontos, limite de lacaios, dano e vida")
	igual([h.gastos(), h.equipado.size(), h.bolsa.size(), h.vida_fixa], [6, 2, 4, 10], "árvore, peças e vida ganha na ermida")
	igual([h.soma("roubo_de_vida_pct") > 0.0, h.soma("mana_do_corpo_pct") >= 20.0], [true, true], "extras das peças")
	igual(h.espacos, ["estilhaco", "avancar", "estalar", "cortejo"] as Array[String], "a barra ganha o Estilhaço")
	igual(roundi((j.frade as Frade).escudo), 40, "a brasa vira escudo, com o teto dele")
	igual([(j.frade as Frade).pocoes, (j.frade as Frade).mana], [4, 100.0], "poções e mana cheias")
	var d := j.to_dict()
	await _fechar()
	confere(not JSON.stringify(d).contains("calor") and not JSON.stringify(d).contains("dizimo_calor"), "sobrou nome antigo")
	DirAccess.remove_absolute(String(_r["copia_da_versao"]) % 4)
	_limpar()


## Um save da entrega passada (2a), jogado pelo piloto naquele jogo: a versão é a mesma, e os números, os nós, a barra e os poderes também.
func teste_salvo_da_2a_abre_com_os_mesmos_numeros() -> void:
	_limpar()
	var cru := FileAccess.get_file_as_string("res://testes/salvo_v9_2a.json")
	_por(cru)
	await _abrir({"salvo": Guardar.ler()})
	igual(Guardar.situacao, Guardar.Situacao.ABERTO, "situação")
	var h := j.heroi
	igual([h.nivel, h.vida_maxima(), h.mana_maxima(), h.dano(), h.contas(), h.ouro, h.pontos, h.gastos()], [10, 204, 100, 27, 7, 2604, 0, 9], "os números que o jogo da 2a dava")
	igual([h.abertas(), h.elemento_da_arma(), h.bolsa.size()], [["estalar", "estilhaco", "cortejo", "cova_antiga"], "fogo", 22], "barra, elemento, bolsa")
	igual(h.poderes_vestidos().keys(), ["mao_que_marca", "estouro_em_cadeia", "osso_que_volta"], "poderes")
	h.pontos = 3
	confere(h.escrever("sopro") and h.escrever("vela_posta") and h.escrever("apagar"), "e as habilidades novas abrem-se nele")
	await _fechar()
	_limpar()


## O castiçal que na 2a era um báculo com outro nome é agora o Tenebrário: fica com ele, com o mesmo Poder e as mesmas linhas.
func teste_castical_de_antes_vira_tenebrario_sem_perder_nada() -> void:
	_limpar()
	var d := _json("res://testes/salvo_v9_2a.json")
	var arma: Dictionary = d["herois"]["h1"]["equipado"]["arma"]
	arma["familia"] = "castical_de_trevas"
	_por(JSON.stringify(d))
	await _abrir({"salvo": Guardar.ler()})
	var tem: Dictionary = j.heroi.equipado["arma"]
	igual([Itens.tipo(tem), int(tem["poder"]), tem["fixa"], j.heroi.elemento_da_arma()], ["tenebrario", int(arma["poder"]), arma["fixa"], "fogo"], "tipo, Poder, linhas, elemento")
	await _fechar()
	_limpar()
