class_name CasoDeJornada
extends CasoDeTeste
## Apoio dos testes de jornada: o vale sem cenário, semente fixa, e os atalhos para tomar e povoar.

const LUGARES: Array[String] = ["casal_do_souto", "vilar_do_ermo", "pedralva"]

var j: Jornada


func _abrir(com := {}) -> void:
	var opcoes := {"semente": 5, "cenario": false}
	opcoes.merge(com, true)
	j = Jornada.nova(opcoes)
	add_child(j)
	await _passos(2)


func _fechar() -> void:
	j.queue_free()
	await get_tree().process_frame
	await get_tree().process_frame


func _passos(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func _ate(condicao: Callable, limite := 6.0) -> bool:
	for i in roundi(limite * 60.0):
		if condicao.call():
			return true
		await get_tree().physics_frame
	return condicao.call()


func _exercito(n: int) -> void:
	if j._primeiro:
		j._primeiro.dormir_de_novo()
		j._primeiro = null
	j.comecou = true
	for i in n:
		j.nascer_do_marco(j.cortejo.lugar(i))


func _sem_gente() -> void:
	for id: String in j.conquistas:
		for b: Bando in (j.conquistas[id] as Conquista).todos():
			b.dormir_de_novo()
			b.fase = Bando.Fase.VENCIDO
	j.encontros.clear()


func _boneco(tipo: String, onde: Vector3, parado := true) -> Campones:
	var c := Campones.novo(j, tipo, j.terreno.limitar(j.frade.position, onde, 0.3))
	j.receber_campones(c)
	c.parado = parado
	c.lutar()
	return c


func _vencer_ate_o_dobre(id: String) -> Conquista:
	var c: Conquista = j.conquistas[id]
	for q: Array in c.quarteiroes:
		for b: Bando in q:
			if b.fase != Bando.Fase.VENCIDO:
				b.dar_por_vencido()
				b.vencido.emit(b)
	c.chefes.dar_por_vencido()
	c.chefes.vencido.emit(c.chefes)
	return c


func _tomar(id: String, arrancar := false) -> void:
	var c := _vencer_ate_o_dobre(id)
	c.etapa = Conquista.Etapa.TOMADA
	c.dobre_completo.emit(c)
	while j.despojos.pendente.has("itens"):  # na primeira cidade há uma segunda escolha
		j.despojos.ficar_com(0)
	j.decidir(arrancar)
