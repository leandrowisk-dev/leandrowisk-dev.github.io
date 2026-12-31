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


func _tomar(id: String) -> void:
	var c := _vencer_ate_o_dobre(id)
	c.etapa = Conquista.Etapa.TOMADA
	c.dobre_completo.emit(c)
	while j.despojos.pendente.has("itens"):  # na primeira cidade há uma segunda escolha
		j.despojos.ficar_com(0)


## O vale todo dele e nenhum prêmio por escolher, com um herói deste nível: a árvore de um piloto, seis Raras deste Poder,
## três delas (ou `com_poder`) com um poder que lhe serve, e os lacaios que lhe cabem.
func vale_todo(nivel := 10, arvore := {}, poder := 30, com_poder := 0) -> void:
	for id in LUGARES:
		_tomar(id)
	j.despojos.pendente = {}
	var h := j.heroi
	h.nivel = nivel
	h.xp = 0
	h.livro_ensinado = true
	h.pontos = maxi(Arvore.pontos_no(nivel) - h.gastos(), 0)
	if not arvore.is_empty():
		ArvoreDePiloto.seguir(h, arvore)
	for e in Itens.ENCAIXES:
		h.equipado[e] = Itens.de_raridade(j.sorte, e, poder, "raro")
	var servem: Array = Poderes.itens().keys().filter(h.serve_o_poder)
	for e in Itens.ENCAIXES:
		for id: String in servem:
			if h.poderes_vestidos().size() < (com_poder if com_poder > 0 else 3) and Poderes.cabe(id, e) and id not in h.poderes_vestidos():
				h.equipado[e] = Poderes.por(h.equipado[e], id, 0.5)
				break
	h.mudou.emit()
	j.frade.vida = j.frade.vida_maxima
	_exercito(maxi(j.contas_maximas - j.contas(), 0))
	j.sem_luta = 50.0
	await _passos(2)
