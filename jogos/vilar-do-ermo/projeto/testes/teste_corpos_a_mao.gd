extends CasoDeJornada
## O botão do Estalar conta corpos, que é o que ele gasta, e não lacaios.


func teste_o_botao_conta_os_corpos_ao_alcance() -> void:
	await _abrir()
	_sem_gente()
	var ditos: Array[int] = []
	var ouvir := func(n: int) -> void: ditos.append(n)
	Eventos.corpos_a_mao.connect(ouvir)
	_exercito(3)
	await _passos(5)
	igual(ditos, [] as Array[int], "lacaio novo não muda a conta")
	j._corpo_antigo(j.frade.position + Vector3(4.0, 0, 0), j.meu)
	j._corpo_antigo(j.frade.position + Vector3(30.0, 0, 0), j.meu)
	await _passos(2)
	igual(ditos, [1] as Array[int], "só o que está ao alcance, e só quando muda")
	Eventos.corpos_a_mao.disconnect(ouvir)
	await _fechar()
