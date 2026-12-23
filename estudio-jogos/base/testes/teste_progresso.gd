extends CasoDeTeste


func teste_salva_e_le_de_volta() -> void:
	var antes := Dados.progresso.duplicate(true)
	Dados.progresso["prova"] = 42
	Dados.salvar_progresso()
	Dados.progresso = {}
	Dados.carregar_progresso()
	igual(int(Dados.progresso.get("prova", 0)), 42, "valor salvo")
	Dados.progresso = antes
	Dados.salvar_progresso()
