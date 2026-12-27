extends CasoDeJornada
## Um golpe em vinte: os números de um em um, um sorteio só, e a conta do herói feita uma vez.


func _roda(n: int, vida := 5000) -> Array[Campones]:
	var gente: Array[Campones] = []
	for i in n:
		var c := _boneco(["cepo", "restolha", "vara", "vizinha"][i % 4], j.frade.position + Vector3(0, 0, 2.0).rotated(Vector3.UP, i * TAU / n))
		c.vida_maxima = vida
		c.vida = vida
		gente.append(c)
	return gente


func teste_vinte_levam_o_mesmo_que_um_de_cada_vez() -> void:
	await _abrir()
	_sem_gente()
	var f := j.frade as Frade
	var c := f.comando
	var gente := _roda(20)
	gente[3].estados.por("vulneravel")
	for elemento: String in ["", "fogo", "frio"]:
		var espera: Array[int] = []
		for g in gente:
			g.vida = 5000
			var quanto := c.habilidade_em(g, 2.0, true, elemento)
			espera.append(5000 - (maxi(roundi(quanto * Estados.vezes(elemento, g.tipo, "teste")), 1) if elemento != "" else quanto))
		var sorteios := [0]
		f.ferir_a_todos(gente, func(g: Campones, saiu: bool) -> int:
			sorteios[0] += int(saiu)
			return c.habilidade_em(g, 2.0, saiu, elemento), elemento, "teste", true)
		igual(gente.map(func(g: Campones) -> int: return g.vida), espera, "as contas com '%s'" % elemento)
		igual(sorteios[0], 20, "um sorteio vale para todos")
		for g in gente:
			g.estados.limpar()
			g._cravada = {}
		gente[3].estados.por("vulneravel")
	igual([Conta._abertas, Conta._feitas.size()], [0, 0], "acabado o golpe, nada fica guardado")
	await _fechar()


## A conta guardada é a do nível de antes: quem sobe a meio do golpe bate com o novo nos que faltam.
func teste_subir_de_nivel_a_meio_do_golpe() -> void:
	await _abrir()
	_sem_gente()
	var f := j.frade as Frade
	var h := f.comando.heroi
	Conta.abrir()
	var antes := h.vida_maxima()
	h.ganhar_xp(h.xp_para_subir() + 1.0)
	confere(h.vida_maxima() > antes, "vida de %d para %d" % [antes, h.vida_maxima()])
	Conta.largar()
	await _fechar()


## Cada queda dava experiência, e isso vestia o herói e os lacaios outra vez: 0,3 ms por pessoa no computador.
func teste_a_queda_nao_veste_o_heroi_outra_vez() -> void:
	await _abrir()
	_sem_gente()
	var mudou := [0]
	var ouvir := func() -> void: mudou[0] += 1
	Eventos.heroi_mudou.connect(ouvir)
	var xp := j.heroi.xp
	_roda(1, 1)[0].apanhar(99, j.frade)
	confere(j.heroi.xp > xp and j.heroi.nivel == 1, "a experiência entrou")
	igual(mudou[0], 0, "vezes que se vestiu")
	j.heroi.ganhar_xp(j.heroi.xp_para_subir())
	igual(mudou[0], 1, "ao subir de nível, sim")
	Eventos.heroi_mudou.disconnect(ouvir)
	await _fechar()


func teste_quem_ja_caiu_nao_apanha_outra_vez() -> void:
	await _abrir()
	_sem_gente()
	var f := j.frade as Frade
	var gente := _roda(4, 1)
	var caiu := [0]
	for g in gente:
		g.caiu.connect(func(_q: Lutador) -> void:
			caiu[0] += 1
			gente[-1].apanhar(99, f))
	f.ferir_a_todos(gente, func(_g: Campones, _s: bool) -> int: return 99, "", "teste", false)
	igual(caiu[0], 4, "cada um cai uma vez")
	await _fechar()
