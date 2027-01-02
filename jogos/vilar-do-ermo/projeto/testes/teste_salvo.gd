extends CasoDeJornada
## O save: progresso antigo nunca recomeça do zero, e nada que o jogo não entende some.

const NO_MEIO := "res://testes/salvo_v2_no_meio.json"
const ZERADO := "res://testes/salvo_v2_vale_zerado.json"

## Pontos na mão depois de abrir: os que havia mais os gastos em graus e treinos.
## Os pontos que o nível dá na árvore livre: um a mais do que tinham.
const VOLTAM := {NO_MEIO: 6, ZERADO: 7}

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
		igual([h.nivel, h.xp, h.pontos + h.gastos(), h.nos], [int(antes["heroi"]["nivel"]), int(antes["heroi"]["xp"]), VOLTAM[caminho], {"avancar": 1, "estalar": 1, "cortejo": 1}], "nível, experiência, todos os pontos, e a barra de antes aprendida")
		igual([h.bolsa.size(), h.equipado.size()], [antes["heroi"]["bolsa"].size(), antes["heroi"]["equipado"].size()], "peças")
		igual([h.contas(), h.ja_tomou.size(), j.mundo.conquistas()], [mini(3 + int(antes["heroi"]["conquistas"]) + int(int(antes["heroi"]["nivel"]) >= 4), 7), int(antes["heroi"]["conquistas"]),
			int(antes["heroi"]["conquistas"])], "contas, já tomou, no mundo")
		igual([j.lacaios.size(), j.ultimo_marco, roundi(j.tempo), j.mortes], [int(antes["lacaios"]), antes["marco"], roundi(antes["tempo"]), int(antes["mortes"])], "exército, marco, tempo, mortes")
		igual([lido["venceu"], lido["conselhos"]], [antes["venceu"], antes["conselhos"]], "vitória e conselhos")
		var numeros := _numeros(h)
		var d := j.to_dict()
		d.merge({"conselhos": lido["conselhos"], "venceu": lido["venceu"]})
		await _fechar()
		Guardar.gravar(d)
		var cru := _json(_r["arquivo"])
		igual(int(cru["versao"]), 15, "versão gravada")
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
	for campo: String in ["nivel", "bolsa", "contas_ganhas", "ja_tomou", "exercito", "vale_tomado"]:
		confere(h.has(campo), "%s devia andar com o herói" % campo)
	for campo: String in ["mundo", "conquistas", "semente"]:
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
	var tinha := Arvore.pontos_no(int(d["herois"]["h1"]["nivel"]))
	_por(JSON.stringify(d))
	await _abrir({"salvo": Guardar.ler()})
	Guardar.gravar(j.to_dict())
	await _fechar()
	var e := _json(_r["arquivo"])
	igual([e.get("novidade"), e["herois"].get("h2"), e["mundos"].get("h2"), e["herois"]["h1"].get("montaria"), e["herois"]["h1"]["nos"], int(e["herois"]["h1"]["pontos"])],
		[{"a": 1.0}, {"classe": "capitao", "nivel": 4.0}, {"regiao": "charneca", "regioes": {}}, "mula", {}, tinha], "no topo e no herói; o nó que não existe apaga-se, e os pontos são os do nível")
	var r: Dictionary = e["mundos"]["h1"]["regioes"]
	igual([r.has("charneca"), r["vale_do_ermo"]["mundo"].get("poco"), r["vale_do_ermo"]["conquistas"]["pedralva"].get("rancor")], [true, 7.0, 3.0], "no mundo")
	_limpar()


func teste_salvo_peca_e_ponto_de_nome_desconhecido_nao_se_perdem() -> void:
	var h := Heroi.new()
	var de := {"nivel": 6, "pontos": 1, "nos": {"avancar": 3, "danca": 3, "estalar": 99, "voto_pira": 1, "voto_procissao": 1, "estouro_largo": 1, "estouro_seco": 1},
		"equipado": {"arma": Itens.feita("arma", 90, "baculo"), "anel": Itens.feita("pes", 20, "aco_do_copista").merged({"encaixe": "anel"}, true)},
		"bolsa": [Itens.feita("pes", 10, "aco_do_copista", "mitica"), "lixo", Itens.feita("pes", 10, "aco_do_copista", "comum", {"brilho": 4})]}
	h.from_dict(de)
	igual([h.nos, h.pontos], [{"avancar": 3, "estalar": 5, "voto_pira": 1, "estouro_largo": 1}, 1 + 94 + 1], "o que fica, e os pontos do que passa e da segunda escolha do ramo")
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
	igual([j.heroi.pontos + j.heroi.gastos(), j.heroi.gastos()], [2 + 2 + 1 + 3, 3], "pontos de volta, menos os três da barra")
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
		var guardado := _guardado(JSON.parse_string(cru))
		_por(cru)
		var lido := Guardar.ler()
		igual(Guardar.situacao, Guardar.Situacao.MIGRADO, "situação")
		await _abrir({"salvo": lido})
		var h := j.heroi
		igual([JSON.stringify(h.equipado), h.bolsa.size(), h.ouro, h.ferro, h.nivel], [JSON.stringify(antes["equipado"]), (antes["bolsa"] as Array).size(), int(antes["ouro"]) + int(guardado["ouro"]), int(antes["ferro"]), int(antes["nivel"])], "%s: as mesmas peças" % qual)
		igual([h.a_escolher, h.livro], [Array(antes["ja_tomou"], TYPE_STRING, "", null), {}], "%s: uma por cidade, e o Livro vazio" % qual)
		if qual == "vale_lendaria":
			igual([h.equipado["pes"]["raridade"], Poderes.da_peca(h.equipado["pes"])], ["lendario", ""], "a Lendária antiga fica sem poder")
			confere(Oficina.aceita_poder(h.equipado["pes"]), "e aceita Gravar")
		while not j.despojos.pendente.is_empty():  # o prêmio que estava à espera é o de então
			j.despojos.ficar_com(0)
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
	igual([h.nivel, h.xp, h.pontos, h.contas(), h.dano(), h.vida_maxima()], [8, 516, 6, 7, 21, 194], "nível, experiência, pontos, limite de lacaios, dano e vida")
	igual([h.gastos(), h.equipado.size(), h.bolsa.size(), h.vida_fixa], [3, 2, 4, 10], "árvore, peças e vida ganha na ermida")
	igual([h.soma("roubo_de_vida_pct") > 0.0, h.soma("mana_do_corpo_pct") >= 20.0], [true, true], "extras das peças")
	igual(h.espacos, ["estilhaco", "avancar", "estalar", "cortejo"] as Array[String], "a barra ganha o Estilhaço")
	igual(roundi((j.frade as Frade).escudo), 40, "a brasa vira escudo, com o teto dele")
	igual([(j.frade as Frade).pocoes, (j.frade as Frade).mana], [4, 100.0], "poções e mana cheias")
	var d := j.to_dict()
	await _fechar()
	confere(not JSON.stringify(d).contains("calor") and not JSON.stringify(d).contains("dizimo_calor"), "sobrou nome antigo")
	DirAccess.remove_absolute(String(_r["copia_da_versao"]) % 4)
	_limpar()


## Um save da entrega passada (2a), jogado pelo piloto naquele jogo: os números, os nós, a barra e os poderes também.
func teste_salvo_da_2a_abre_com_os_mesmos_numeros() -> void:
	_limpar()
	var cru := FileAccess.get_file_as_string("res://testes/salvo_v9_2a.json")
	_por(cru)
	await _abrir({"salvo": Guardar.ler()})
	igual(Guardar.situacao, Guardar.Situacao.MIGRADO, "situação")
	var h := j.heroi
	igual([h.nivel, h.vida_maxima(), h.mana_maxima(), h.dano(), h.contas(), h.ouro, h.pontos, h.gastos()], [10, 204, 100, 27, 7, 2604 + 76 + 80, 7, 4], "os números que o jogo da 2a dava, e o ouro que as cidades lhe guardavam")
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


# --- a guerra acabou: a cidade que já foi dele é fortaleza vencida para sempre ---

## O que as cidades lhe guardavam no arquivo de antes: {ouro, pecas, lacaios}.
func _guardado(cru: Dictionary) -> Dictionary:
	var g := {"ouro": 0, "pecas": 0, "lacaios": 0}
	var quem: String = cru["heroi"] if cru["heroi"] is String else "h1"
	for r: Dictionary in (cru["mundos"][quem]["regioes"] as Dictionary).values() if cru.has("mundos") else []:
		for t: Dictionary in (r.get("tributos", {}) as Dictionary).values():
			g["ouro"] += int(t.get("ouro", 0))
			g["pecas"] += int(t.get("itens", 0))
		for q: Dictionary in ((r.get("guerra", {}) as Dictionary).get("guardas", {}) as Dictionary).values():
			g["lacaios"] += int(q.get("lacaios", 0))
	return g


func _ja_foram_dele(cru: Dictionary) -> Array:
	var m: Dictionary = cru["mundo"] if cru.has("mundo") else (cru["mundos"]["h1"]["regioes"] as Dictionary).values()[0]["mundo"]
	var saida: Array = (m.get("ja_tomou", m["forcas"]) as Dictionary).keys()
	saida.sort()
	return saida


## Todos os saves verdadeiros de cada versão do jogo, e três da guerra: uma cidade perdida, o vale em trégua, o vale todo com uma perdida.
const DE_ANTES: Array[String] = ["salvo_v2_no_meio", "salvo_v2_vale_zerado", "salvo_v4_nivel_8", "salvo_v5", "salvo_v8_casal", "salvo_v8_vale_lendaria", "salvo_v9_2a",
	"salvo_v9_perdida", "salvo_v9_tregua", "salvo_v9_vale_perdido"]


func teste_salvo_da_guerra_abre_com_tudo_vencido_e_ninguem_perde_nada() -> void:
	var regiao := Regiao.criar()
	for nome in DE_ANTES:
		_limpar()
		var texto := FileAccess.get_file_as_string("res://testes/%s.json" % nome)
		var cru: Dictionary = JSON.parse_string(texto)
		var h_antes: Dictionary = cru["heroi"] if cru["heroi"] is Dictionary else cru["herois"][cru["heroi"]]
		var guardado := _guardado(cru)
		_por(texto)
		var lido := Guardar.ler()
		igual(Guardar.situacao, Guardar.Situacao.MIGRADO, "%s: situação" % nome)
		await _abrir({"salvo": lido, "regiao": regiao})
		var h := j.heroi
		var dele := j.mundo.forcas_tomadas.keys()
		dele.sort()
		igual(dele, _ja_foram_dele(cru), "%s: o que já foi dele é dele" % nome)
		for id: String in dele:
			var c: Conquista = j.conquistas[id]
			igual([c.etapa, c.todos().all(func(b: Bando) -> bool: return b.fase == Bando.Fase.VENCIDO), j.mundo.tomado(id)], [Conquista.Etapa.TOMADA, true, true], "%s, %s: vencida e sem ninguém" % [nome, id])
			confere(j.regiao.lugar(id).tranqueiras.all(func(t: Dictionary) -> bool: return not j.terreno.fechadas.has(t["id"])), "%s, %s: nenhuma lenha fechada" % [nome, id])
			confere(j.mundo.destino_de_viagem(id) != Vector3.INF, "%s, %s: viaja-se para lá" % [nome, id])
		igual([h.nivel, h.contas(), h.ouro >= int(h_antes.get("ouro", h_antes.get("tinta", 0))) + int(guardado["ouro"])], [int(h_antes["nivel"]), mini(3 + int(h_antes.get("contas_ganhas", h_antes.get("conquistas", 0))) + int(int(h_antes["nivel"]) >= 4), 7), true], "%s: nível, lacaios e ouro" % nome)
		igual(h.bau.size(), (h_antes.get("bau", []) as Array).size() + int(guardado["pecas"]), "%s: as peças guardadas estão no baú" % nome)
		var exercito := int(cru.get("lacaios", (h_antes.get("exercito", {}) as Dictionary).get("lacaios", 0)))
		igual(j.lacaios.size(), mini(exercito + int(guardado["lacaios"]), j.contas_maximas), "%s: quem estava de guarda volta com ele" % nome)
		igual(j.despojos.pendente.is_empty() or j.despojos.pendente.has("itens") or j.despojos.pendente.has("evento"), true, "%s: nada por decidir que já não exista" % nome)
		var d := j.to_dict()
		d.merge({"conselhos": lido["conselhos"], "venceu": lido["venceu"]})
		var numeros := _numeros(h) + [h.ouro, h.bau.size(), h.livro.size()]
		await _fechar()
		Guardar.gravar(d)
		var gravado := FileAccess.get_file_as_string(_r["arquivo"])
		for morto: String in ["\"tributos\"", "\"guerra\"", "\"coluna\"", "guardas", "arrancados", "\"escolha\"", "baixas", "tregua", "leva"]:
			confere(not gravado.contains(morto), "%s: %s voltou para o arquivo" % [nome, morto])
		await _abrir({"salvo": Guardar.ler(), "regiao": regiao})
		igual(Guardar.situacao, Guardar.Situacao.ABERTO, "%s: na segunda vez já é do formato novo" % nome)
		igual(_numeros(j.heroi) + [j.heroi.ouro, j.heroi.bau.size(), j.heroi.livro.size()], numeros, "%s: e nada se paga duas vezes" % nome)
		await _fechar()
		for v in [2, 4, 5, 8, 9]:
			if FileAccess.file_exists(String(_r["copia_da_versao"]) % v):
				DirAccess.remove_absolute(String(_r["copia_da_versao"]) % v)
	_limpar()


## O limite da 2a: vale todo tomado, Livro vazio e nenhum prêmio por escolher. Nunca mais aprenderia os dois poderes.
func teste_salvo_com_o_vale_todo_e_sem_premio_recebe_dois_poderes() -> void:
	var cru := _json("res://testes/salvo_v9_2a.json")
	var oferta: Array = Dados.tabela("poderes")["cidade"]["primeira_oferta"]["necromante"]
	await _abrir({"salvo": Guardar.entender(cru)})
	igual([j.heroi.livro.size(), j.heroi.livro_ensinado, j.despojos.pendente], [2, true, {}], "dois poderes, e o prêmio a meio acabou")
	confere(j.heroi.livro.keys().all(func(id: String) -> bool: return id in oferta), "da primeira oferta: %s" % [j.heroi.livro.keys()])
	var d := j.to_dict()
	d.merge({"conselhos": [], "venceu": true})
	await _fechar()
	await _abrir({"salvo": Guardar.entender(JSON.parse_string(JSON.stringify(Guardar.arrumar(d, {}))))})
	igual(j.heroi.livro.size(), 2, "uma vez só")
	await _fechar()
	# com uma escolha em dívida, é ela que ensina; com cidade por tomar, o próximo prêmio
	for nome: String in ["salvo_v8_vale_lendaria", "salvo_v8_casal"]:
		await _abrir({"salvo": Guardar.entender(_json("res://testes/%s.json" % nome))})
		igual([j.heroi.livro, j.heroi.livro_ensinado], [{}, false], "%s: espera a escolha dele" % nome)
		await _fechar()


func teste_salvo_da_guerra_estragado_abre() -> void:
	for caso: Dictionary in [{"tributos": "x"}, {"tributos": {"pedralva": 3}}, {"guerra": []}, {"guerra": {"guardas": {"pedralva": "x"}}}, {"conquistas": 4}]:
		var cru := _json("res://testes/salvo_v9_vale_perdido.json")
		(cru["mundos"]["h1"]["regioes"]["vale_do_ermo"] as Dictionary).merge(caso, true)
		await _abrir({"salvo": Guardar.entender(cru)})
		igual(j.mundo.conquistas(), 3, "%s: as três" % [caso])
		await _fechar()


## Bloco B: o limite passou das cidades para o nível. Quem já tinha mais não perde nenhum, e o de nível alcança-o depois.
func teste_o_limite_de_lacaios_vem_do_nivel_e_o_save_nao_perde_nenhum() -> void:
	var h := Heroi.new()
	igual([1, 3, 4, 5, 6, 8, 10, 30].map(func(n: int) -> int:
		h.nivel = n
		return h.contas()), [3, 3, 4, 4, 5, 6, 7, 7], "3 no 1; mais um no 4, 6, 8 e 10")
	h.nivel = 1
	h.anotar_a_cidade("vilar_do_ermo")
	igual(h.contas(), 3, "a cidade já não dá lacaio")
	var d := {"versao": 10, "herois": {"h1": {"nivel": 5, "contas_ganhas": 2}}}
	Guardar._de_10_para_11(d)
	h.nivel = 5
	h.contas_ganhas = int(d["herois"]["h1"]["contas_ganhas"])
	igual([h.contas(), int(d["versao"])], [6, 11], "tinha 3 + 2 cidades + 1 do nível 4")
	h.nivel = 8
	igual(h.contas(), 6, "não soma por cima")
	h.nivel = 10
	igual(h.contas(), 7, "e o nível alcança-o")


# --- a árvore livre: 11 para 12 ---

func _heroi_de_11(com := {}) -> Dictionary:
	return {"versao": 11, "herois": {"h1": ({"nivel": 8, "pontos": 1, "nos": {"estilhaco": 3, "cova_antiga": 1, "sopro": 2, "oficio_de_trevas": 1, "voto_pira": 1, "mao_pesada": 2, "estouro_largo": 1},
		"espacos": ["estilhaco", "sopro", "estalar", "cova_antiga"], "bolsa": [], "ouro": 70, "contas_ganhas": 4} as Dictionary).merged(com, true)}}


func teste_a_arvore_nova_devolve_os_pontos_e_guarda_a_barra() -> void:
	var d := _heroi_de_11()
	Guardar._de_11_para_12(d)
	var h: Dictionary = d["herois"]["h1"]
	# 2 + 1 + 2 + 1 + 1 + 2 + 1 = 10 gastos e 1 solto: mais do que os 9 do nível 8, e ficam os 11
	igual(h["nos"], {"sopro": 1, "estalar": 1, "cova_antiga": 1, "oficio_de_trevas": 1, "voto_pira": 1}, "as da barra, a Suprema e a Especialização")
	igual([h["pontos"], h["espacos"], h["arvore_nova"], d["versao"]], [7, ["estilhaco", "sopro", "estalar", "cova_antiga"], true, 12], "11 menos os 4 de aprender")
	igual([h["ouro"], h["contas_ganhas"], h["nivel"]], [70, 4, 8], "o resto não se toca")


func teste_a_arvore_nova_com_poucos_pontos_para_na_ordem_da_barra() -> void:
	var d := _heroi_de_11({"nivel": 3, "pontos": 0, "nos": {"sopro": 1}, "espacos": ["avancar", "estalar", "cortejo", "estilhaco"]})
	Guardar._de_11_para_12(d)
	var h: Dictionary = d["herois"]["h1"]
	igual([h["nos"], h["pontos"], h["espacos"]], [{"avancar": 1, "estalar": 1}, 0, ["avancar", "estalar", "", "estilhaco"]], "dois pontos no nível 3")
	var torto := _heroi_de_11({"nos": "x", "espacos": 4, "pontos": "y", "nivel": null})
	Guardar._de_11_para_12(torto)
	var limpo := Heroi.new()
	limpo.from_dict(Guardar._so(torto["herois"]["h1"], Guardar.TIPOS_DO_HEROI))
	igual([limpo.nivel, limpo.pontos, limpo.nos], [1, 0, {}], "campo estragado não o impede de abrir")


## Todos os arquivos dos testes: abrem na versão de hoje, em cada herói, e ninguém tem menos pontos do que o nível dá.
func teste_todos_os_salvos_antigos_abrem_com_a_arvore_nova() -> void:
	for arquivo in DirAccess.get_files_at("res://testes"):
		if not arquivo.begins_with("salvo_v"):
			continue
		var cru := _json("res://testes/" + arquivo)
		var d := Guardar.migrar(cru)
		confere(not d.is_empty(), "%s não abre" % arquivo)
		d["herois"]["h2"] = (d["herois"][d["heroi"]] as Dictionary).duplicate(true)
		for id: String in d["herois"]:
			var h := Heroi.new()
			h.from_dict(d["herois"][id])
			confere(h.pontos + h.gastos() >= Arvore.pontos_no(h.nivel), "%s, %s: %d pontos no nível %d" % [arquivo, id, h.pontos + h.gastos(), h.nivel])
			confere(h.arvore_nova and "estilhaco" in h.habilidades(), "%s: o aviso" % arquivo)
			var outra := Heroi.new()
			outra.from_dict(h.to_dict())
			igual([outra.pontos, outra.nos, outra.espacos], [h.pontos, h.nos, h.espacos], "%s: guardar e abrir outra vez" % arquivo)


func teste_os_tres_herois_e_o_codigo_migram() -> void:
	var d := _heroi_de_11()
	for id: String in ["h2", "h3"]:
		d["herois"][id] = (d["herois"]["h1"] as Dictionary).duplicate(true)
	Guardar._de_11_para_12(d)
	for id: String in ["h1", "h2", "h3"]:
		igual([d["herois"][id]["pontos"], d["herois"][id]["arvore_nova"]], [7, true], id)
