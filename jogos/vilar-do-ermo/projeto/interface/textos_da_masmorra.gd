class_name TextosDaMasmorra
extends RefCounted
## O que a entrada da masmorra diz.


static func da_entrada(m: Masmorra, falta: String) -> Array[String]:
	var saida: Array[String] = ["Dificuldade: %s. Salas: %d." % [Dificuldade.nome(m.luta.dificuldade), m.quantas()]]
	if int(m.partida().get("sala", 0)) > 0:
		saida.append("Você parou na sala %d." % (int(m.partida()["sala"]) + 1))
	saida.append(falta if falta != "" else "Se cair, volta à porta da sala.")
	return saida
