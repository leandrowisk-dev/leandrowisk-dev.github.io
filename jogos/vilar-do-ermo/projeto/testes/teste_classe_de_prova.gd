extends CasoDeTeste
## Uma classe nova é uma ficha, uma folha de peças e uma peça do meio: as telas são as mesmas. Veste-se um Cavaleiro a fingir e abrem-se
## todas; nenhuma pode ficar com a luz, a peça ou a palavra do Necromante.


func teste_as_telas_servem_a_outra_classe() -> void:
	var dele := Classe.atual()
	var luz := Estilo.luz()
	ClasseDeProva.vestir()
	confere(Estilo.luz() != luz and Estilo.luz() == Color("7a4cff"), "a luz é a dele: %s" % Estilo.luz())
	igual(Folhas.da_classe(), "classe_cavaleiro", "a folha")
	for p: String in ["ponta", "coroa", "emblema", "conta"]:
		confere(Folhas.tem("classe_cavaleiro", p) and Folhas.tem(Folhas.da_classe(dele), p), "as duas folhas têm " + p)
	var hud := Hud.new()
	add_child(hud)
	hud.heroi = Heroi.new()
	await get_tree().process_frame
	var meio := hud.find_children("Meio", "", true, false)
	confere(meio.size() == 1 and meio[0] is PecaDoMeio and not meio[0] is MeioDosLacaios, "o meio é a peça dele")
	igual(Ficha.nome("exercito"), "Batidas", "o nome da gente dele")
	igual(Guardar.nome_de("h2"), "Cavaleiro", "quem nasce")
	igual(Conselhos.texto("erguer"), [], "o conselho do Necromante não aparece")
	confere(not Conselhos.texto("rezadeira").is_empty(), "o de todos fica")
	hud.inicio.abrir()
	await get_tree().process_frame
	var sala := hud.inicio.find_children("Pendões", "", true, false)[0] as SalaDosPendoes
	igual([sala.qual, sala.fechada()], ["cavaleiro", false], "a sala abre no pendão dele")
	var escrito := " ".join(sala.find_children("*", "Label", true, false).map(func(l: Label) -> String: return l.text))
	confere(escrito.contains("Fúria") and escrito.contains("Montante") and not escrito.contains("Mana"), "a sala diz o que ele é: " + escrito)
	hud.queue_free()
	await get_tree().process_frame
	ClasseDeProva.despir()
	igual([Estilo.luz(), Classe.atual() == dele], [luz, true], "volta o Necromante")


func teste_a_sala_diz_em_breve_de_quem_ainda_nao_ha() -> void:
	var sala := SalaDosPendoes.new()
	add_child(sala)
	sala.abrir(false, "normal")
	igual([sala.qual, sala.fechada()], ["necromante", false], "o que já existe")
	var ha := 0
	for q: Dictionary in Dados.tabela("pendoes")["quem"]:
		sala._tocar(q["id"])
		igual(sala.fechada(), not Classe.existe(q["id"]), "%s" % q["id"])
		ha += int(not sala.fechada())
	igual(ha, 1, "só o Necromante se escolhe")
	sala.queue_free()
