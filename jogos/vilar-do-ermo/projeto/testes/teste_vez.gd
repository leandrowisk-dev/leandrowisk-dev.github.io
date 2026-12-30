extends CasoDeTeste
## A conta de quem cerca cada alvo é guardada entre perguntas: tem de dar sempre o mesmo que contar tudo de novo.


func teste_a_conta_guardada_e_a_verdadeira() -> void:
	var v := Vez.new()
	var sorte := RandomNumberGenerator.new()
	sorte.seed = 11
	var gente: Array[Lutador] = []
	for i in 14:
		gente.append(Lutador.new())
	var alvos: Array[Lutador] = [Lutador.new(), Lutador.new()]
	for a in alvos:
		a.max_atacantes = 4
	var erradas := 0
	for i in 600:
		var quem := gente[sorte.randi() % gente.size()]
		var alvo := alvos[sorte.randi() % 2]
		match sorte.randi() % 4:
			0: v.soltar(quem)
			1: v.pedir_fila("flecha", quem, alvo, 3)
			_: v.pedir(quem, alvo)
		for a in alvos:
			erradas += int(v._em(a, null) != v._contar(a))
			var sem := 0
			for g in gente:
				sem += int(g != quem and v._donos.get(g) == a) + int(g != quem and v._filas.has(g) and v._filas[g][1] == a)
			erradas += int(v._em(a, quem) != sem)
			confere(v._contar(a) <= 4 + 1, "gente a mais: %d" % v._contar(a))
	igual(erradas, 0, "contas erradas")
	for l: Lutador in gente + alvos:
		if l.ator and not l.ator.is_inside_tree():
			l.ator.free()
		l.free()
