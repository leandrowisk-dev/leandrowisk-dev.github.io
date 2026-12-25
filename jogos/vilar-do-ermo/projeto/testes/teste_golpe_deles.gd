extends "res://testes/caso_de_partida.gd"
## O dano deles no mundo: 1,5 na força 0 e 2 dali em diante; nenhum golpe passa de 45% da vida, e o que passa de 25% avisa.


func _tipos() -> Array[String]:
	var saida: Array[String] = []
	for onde: Dictionary in [Dados.tabela("regras")["inimigos"], Dados.tabela("rpg")["inimigos"]]:
		for t: String in onde:
			if not t.begins_with("_") and t not in saida and Campones.ficha_de(t).has("dano"):
				saida.append(t)
	return saida


func teste_quanto_o_dano_cresce() -> void:
	var base := float(Campones.ficha_de("vizinha")["dano"])
	igual(Campones.com_forca(Campones.ficha_de("vizinha").duplicate(), 0)["dano"], base * 1.5, "no Casal")
	igual(snappedf(Campones.com_forca(Campones.ficha_de("vizinha").duplicate(), 2)["dano"], 0.01), snappedf(base * 2.0 * (1.0 + 0.36 * 2), 0.01), "em Vilar")


func teste_nenhum_golpe_passa_do_teto_e_o_forte_avisa() -> void:
	await abrir()
	confere(_tipos().size() >= 12, "só %d tipos" % _tipos().size())
	for t in _tipos():
		for n in 10:
			var c := Campones.novo(p, t, Vector3(3, 0, 0), n)
			for peso: float in [1.0, 1.8]:
				if peso > 1.0:
					c.pesar(1.0, peso)
				var pior := maxf(c.dano, float(c.ficha.get("dano_segundo", 0.0)))
				var vida := Campones.vida_prevista(n)
				confere(pior <= vida * 0.45 + 0.5, "%s, força %d: %.0f de %.0f" % [t, n, pior, vida])
				confere(pior <= vida * 0.25 or c.ficha.get("aviso", false) or c.ficha.has("tiro") or c.ficha.has("estocada"), "%s, força %d: %.0f de %.0f sem aviso" % [t, n, pior, vida])
			c.ator.free()
			c.free()
	await fechar()
