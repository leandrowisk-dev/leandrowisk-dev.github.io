extends CasoDeJornada
## Sombras e anéis num desenho só: quantos forem, e quem sai leva o seu.


func teste_uma_sombra_e_um_anel_para_todos() -> void:
	await _abrir()
	_sem_gente()
	for i in 6:
		var c := _boneco("restolha", j.frade.position + Vector3(i - 2.5, 0, 3.0))
		SombraSimples.vestir(c)
		if i < 4:
			c.apanhar(9999, j.frade)
	confere(await _ate(func() -> bool: return j.corpos.size() == 4, 6.0), "corpos")
	await get_tree().process_frame
	var aneis := j.get_node("Aneis") as Juntos
	igual([j.find_children("*", "Juntos", true, false).filter(func(n: Node) -> bool: return n.name.begins_with("Aneis")).size(), aneis.multimesh.visible_instance_count], [1, 4], "um desenho, quatro anéis")
	igual((j.get_node("Sombras") as Juntos).multimesh.visible_instance_count >= 6, true, "as sombras no mesmo")
	j.corpos[0].afundar(0.05)
	await _passos(20)
	await get_tree().process_frame
	confere(j.corpos.size() < 4, "um saiu")
	igual(aneis.multimesh.visible_instance_count, j.corpos.filter(func(c: Corpo) -> bool: return not c.gasto).size(), "o que se foi levou o dele")
	await _fechar()
