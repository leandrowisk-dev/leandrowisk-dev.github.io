class_name TextosDaMasmorra
extends RefCounted
## O que a entrada da masmorra diz.


## "Pedra solta: cai pedra onde você está, e ela fere também os outros." Uma linha por regra; sem nenhuma, nada.
static func das_regras(m: Masmorra) -> Array[String]:
	var saida: Array[String] = []
	for id: String in m.regras():
		var r := m.da_regra(id)
		saida.append("%s: %s, %s." % [r["nome"], r["aperta"], r["ajuda"]])
	return saida


## O que o mapa mostra da masmorra: {id, nome, sala, linhas, regras}. Vazio = ainda não se abriu.
static func no_mapa(m: Masmorra) -> Dictionary:
	if not m.aberta():
		return {}
	var faltam := m.faltam_para_a_lendaria()
	return {"id": m.local["id"], "nome": m.dela()["nome"], "sala": int(m.partida().get("sala", 0)), "regras": das_regras(m),
		"linhas": [["sobe", "Um poder seu sobe %d pontos" % int(m.premio()["firmar"].get(m.luta.dificuldade, 10))], ["suprema", "1 Lendária, à escolha entre 3" if faltam == 1 else "Lendária daqui a %d vitórias" % faltam]]}


static func da_entrada(m: Masmorra, falta: String) -> Array[String]:
	var saida: Array[String] = ["%s. No fim: %s." % [Dificuldade.nome(m.luta.dificuldade), m.dela()["chefe"]]]
	if int(m.partida().get("sala", 0)) > 0:
		saida.append("Você parou na sala %d de %d." % [int(m.partida()["sala"]) + 1, m.quantas()])
	saida.append_array(das_regras(m))
	if falta != "":
		saida.append(falta)
		return saida
	saida.append("Prêmio: um poder seu sobe %d pontos." % int(m.premio()["firmar"].get(m.luta.dificuldade, 10)))
	var faltam := m.faltam_para_a_lendaria()
	saida.append("E uma Lendária: %s." % m.dela()["da"] if faltam == 1 else "Lendária daqui a %d vitórias." % faltam)
	return saida
