extends CasoDeTeste
## Nível, pontos, peças, bolsa e o arquivo salvo, sem luta nenhuma.


func teste_habilidades_abrem_nos_niveis_do_arquivo_e_so_com_ponto() -> void:
	var h := Heroi.new()
	var abre: Dictionary = {}
	while h.nivel < 6:
		for q: String in ["corrente", "avancar", "cortejo", "estalar", "cova_antiga", "sopro", "oficio_de_trevas"]:
			if not abre.has(q) and h.falta_para(q) == "":
				abre[q] = h.nivel
		h.ganhar_xp(h.xp_para_subir())
	igual(abre, {"corrente": 2, "avancar": 2, "cortejo": 2, "estalar": 3, "cova_antiga": 3, "sopro": 4}, "níveis em que abrem")
	igual([h.pontos, h.abertas()], [Arvore.pontos_no(6), ["estilhaco"] as Array[String]], "sem ponto, só a de graça")


func teste_nivel_para_no_topo_e_morte_nao_tira_nivel() -> void:
	var h := Heroi.new()
	h.ganhar_xp(150)
	var n := h.nivel
	h.perder_xp_da_morte()
	igual(h.nivel, n, "nível depois da morte")
	confere(h.xp >= 0, "experiência ficou negativa")
	h.ganhar_xp(999999)
	igual(h.nivel, int(Dados.tabela("rpg")["nivel"]["maximo_fatia_2"]), "nível máximo")


func teste_ponto_so_no_que_esta_aberto() -> void:
	var h := Heroi.new()
	h.pontos = 9
	confere(not h.escrever("cortejo"), "pôs ponto em habilidade fechada")
	for i in 7:
		h.escrever("erguer")
	igual(h.grau("erguer"), 5, "cinco graus")
	igual(h.pontos, 5, "pontos que sobram")


func teste_bolsa_de_24_cheia_recusa() -> void:
	var h := Heroi.new()
	var sorte := RandomNumberGenerator.new()
	sorte.seed = 4
	var cabem := 24
	for i in cabem:
		confere(h.guardar(Itens.sortear(sorte, 10)), "a peça %d não coube" % i)
	confere(not h.guardar(Itens.sortear(sorte, 10)), "coube uma peça além da bolsa")
	confere(h.tirar(h.bolsa[0]) and h.guardar(Itens.sortear(sorte, 10)), "sai uma, entra outra")


func teste_vestir_troca_com_a_do_corpo() -> void:
	var h := Heroi.new()
	var sorte := RandomNumberGenerator.new()
	h.guardar(Itens.sortear(sorte, 10, "comum", "arma"))
	h.vestir(0)
	h.guardar(Itens.sortear(sorte, 30, "comum", "arma"))
	igual(h.novas, 1, "peça que ele ainda não viu")
	h.vestir(0)
	igual([h.poder_vestido("arma"), h.bolsa.size(), int(h.bolsa[0]["poder"])], [30, 1, 10], "vestida, na bolsa, Poder da que saiu")
	igual(h.novas, 0, "vestida, já não é nova")


func teste_salvo_estragado_vira_copia() -> void:
	var r: Dictionary = Dados.tabela("rpg")["salvar"]
	Guardar.apagar()
	for texto: String in ["{quebrado", "[1]", "{\"versao\": 2}", "{\"versao\": 3, \"heroi\": \"h1\"}"]:
		var a := FileAccess.open(r["arquivo"], FileAccess.WRITE)
		a.store_string(texto)
		a.close()
		igual(Guardar.ler(), {}, "leitura de %s" % texto)
		confere(FileAccess.file_exists(r["copia_do_ilegivel"]), "não guardou a cópia")
		confere(not Guardar.existe(), "o estragado ficou no lugar")
		DirAccess.remove_absolute(r["copia_do_ilegivel"])
