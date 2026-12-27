extends CasoDeJornada
## Bloco B: grupos maiores de gente fraca, com o mesmo prêmio, e a mira que procura quem tem gente à volta.

const CASAL := "casal_do_souto"


func teste_o_enxame_cresce_e_o_premio_e_o_mesmo() -> void:
	await _abrir()
	var c: Conquista = j.conquistas[CASAL]
	var cheios := 0
	for q: Array in c.quarteiroes:
		for b: Bando in q:
			confere(b.membros.size() <= j.teto_de_vivos(), "grupo de %d" % b.membros.size())
			var premio := 0.0
			var fracos := 0
			for m in b.membros:
				if m.has("premio_vezes"):
					premio += float(m["premio_vezes"])
					fracos += 1
			if fracos > 0:
				cheios += 1
				confere(is_equal_approx(premio, roundf(premio)) and premio < fracos, "%d fracos valem por %s" % [fracos, premio])
	confere(cheios >= 2, "grupos que cresceram: %d" % cheios)
	await _fechar()


func teste_a_mira_da_area_escolhe_quem_tem_gente_a_volta() -> void:
	await _abrir()
	_sem_gente()
	var f := j.frade as Frade
	var aqui := f.position
	var so := _boneco("restolha", aqui + Vector3(3.0, 0, 0))
	var meio := _boneco("restolha", aqui + Vector3(-4.0, 0, 0))
	for k in 3:
		_boneco("restolha", aqui + Vector3(-4.6, 0, k - 1.0))
	igual(f._mirar_golpe(9.0), so, "sem área, o mais perto")
	var escolhido := f._mirar_golpe(9.0, false, {"raio": 2.4})
	confere(escolhido != so and escolhido.distancia(meio) <= 2.0, "com área, o do grupo")
	await _fechar()
