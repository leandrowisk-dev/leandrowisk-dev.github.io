extends CasoDeTeste
## O que aperta cada lugar fora de Pedralva, e a folga de quem cai. Os números vêm dos dados; aqui só o que não pode quebrar.
## O nome começa por "defesas" de propósito: carregado antes de `Jornada`, o ciclo dos scripts vaza ao sair.

const CASAL := "casal_do_souto"
const VILAR := "vilar_do_ermo"
const FEIRA := "pedralva"

static var _regiao: Regiao
var j: Jornada


func _abrir(com := {}) -> void:
	if _regiao == null:
		_regiao = Regiao.criar()
	var opcoes := {"semente": 5, "cenario": false, "regiao": _regiao}
	opcoes.merge(com, true)
	j = Jornada.nova(opcoes)
	add_child(j)
	if j._primeiro:
		j._primeiro.dormir_de_novo()
		j._primeiro = null
	j.comecou = true
	await _passos(2)


func _fechar() -> void:
	j.queue_free()
	await _passos(2)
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


func _conquista(id: String) -> Conquista:
	return j.conquistas[id]


func _imortal() -> void:
	j.frade.vida_maxima = 99999
	j.frade.vida = 99999


func teste_na_linha_fechada_um_cobre_o_outro() -> void:
	await _abrir()
	var d := _conquista(VILAR).defesa as DefesaDaPonte
	for id: String in j.conquistas:
		for b: Bando in _conquista(id).todos():
			if b != d.linhas[0].bando:
				b.dar_por_vencido()
	j.encontros.clear()
	j.terreno.abrir(d.linhas[0].lenha)
	_imortal()
	var l := d.linhas[0]
	j.levar_para(l.centro + Vector3(0, 0, 0.4))
	if l.bando.fase == Bando.Fase.LONGE:
		l.bando.montar()
	l.bando.perceber()
	confere(await _ate(func() -> bool: return l.guardas.size() == 5 and l.guardas.values().all(func(c: Campones) -> bool: return c.coberto()), 6.0), "a linha fechada não cobre os cinco")
	var c: Campones = l.guardas[1]
	var antes := c.vida
	c.apanhar(10, j.frade)
	igual(antes - c.vida, roundi(10 * float(Dados.tabela("defesas")["vila_de_ponte"]["coberto_vezes"])), "dano na linha fechada")
	j.estouro_pegou([l.guardas[1], l.guardas[2], l.guardas[3]] as Array[Lutador])
	confere(l.guardas.values().all(func(g: Campones) -> bool: return not g.coberto()), "aberta, a linha ainda cobre")
	antes = c.vida
	c.apanhar(5, j.frade)
	igual(antes - c.vida, 5, "dano com a linha aberta")
	await _fechar()


func teste_caiu_a_mensageira_outra_tenta_e_para_no_limite() -> void:
	await _abrir()
	j.encontros.clear()
	var c := _conquista(CASAL)
	var d := c.defesa as DefesaDoCasal
	var limite := int(Defesa.por_n(Dados.tabela("defesas")["casal"]["mensageira"]["corridas_por_n"], 0))
	_imortal()
	var correram := 0
	for b: Bando in c.quarteiroes[0]:
		if b.vivos.is_empty():
			j.levar_para(b.posto + Vector3(6.0, 0, 0))
			b.montar()
		b.perceber()
		if await _ate(func() -> bool: return d.mensageira != null, 3.0):
			correram += 1
			d.mensageira.apanhar(999, j.frade)
			await _passos(5)
		for v: Campones in b.vivos.duplicate():
			v.apanhar(99999, j.frade)
		await _passos(20)
	igual(correram, mini(limite, c.quarteiroes[0].size()), "mensageiras")
	confere(not d.tocou, "o ferro tocou com todas caídas")
	await _fechar()


func teste_a_ronda_recebe_os_de_tras_sem_passar_de_oito() -> void:
	await _abrir()
	var a_mais := int(Defesa.por_n(Dados.tabela("defesas")["aperto"]["campo"]["chegam_depois_por_n"], 0))
	var b: Bando = j.encontros[0]["bando"]
	igual(b.membros.filter(func(m: Dictionary) -> bool: return m["de_casa"]).size(), a_mais, "os de trás")
	_imortal()
	j.levar_para(b.posto + Vector3(4.0, 0, 0))
	await _ate(func() -> bool: return b.vivos.size() > 0, 6.0)
	b.perceber()
	var mais := 0
	for i in 60 * 12:
		await get_tree().physics_frame
		mais = maxi(mais, j.camponeses.size())
		if i % 120 == 119 and not b.vivos.is_empty():
			b.vivos[0].apanhar(99999, j.frade)
	confere(mais <= 8, "%d em cena" % mais)
	await _fechar()


func teste_quem_cai_encontra_menos_gente_e_o_posto_fica() -> void:
	await _abrir()
	var c := _conquista(FEIRA)
	var conta := func() -> int: return c.quarteiroes[0].map(func(b: Bando) -> int: return b.restam()).reduce(func(a: int, b: int) -> int: return a + b, 0)
	var antes: int = conta.call()
	var foram := c.venceram(0)
	confere(foram > 0, "ninguém foi para casa")
	igual(conta.call(), antes - foram, "gente depois da primeira queda")
	c.repovoar()
	igual(conta.call(), antes - foram, "quem foi para casa voltou")
	for i in 9:
		c.venceram(0)
	confere(c.quarteiroes[0].all(func(b: Bando) -> bool: return b.restam() >= 1), "um grupo sumiu inteiro: o quarteirão se tomaria sozinho")
	igual(c.derrotas[0], int(Dados.tabela("defesas")["folga"]["ate_derrotas"]), "limite da folga")
	var d := j.to_dict()
	var ficou: int = conta.call()
	await _fechar()
	await _abrir({"salvo": JSON.parse_string(JSON.stringify(d))})
	c = _conquista(FEIRA)
	igual(c.quarteiroes[0].map(func(b: Bando) -> int: return b.restam()).reduce(func(a: int, b: int) -> int: return a + b, 0), ficou, "gente depois de salvar e abrir")
	await _fechar()


func teste_o_golpe_do_chefe_pega_todos_do_aviso() -> void:
	await _abrir()
	j.encontros.clear()
	var c := _conquista(VILAR)
	_imortal()
	c._chamar_chefe()
	j.levar_para(c.chefes.posto + Vector3(0, 0, 5.0))
	c.chefes.montar()
	await _passos(3)
	var e: Campones = c.chefes.vivos.filter(func(v: Campones) -> bool: return v.tipo == "estevao")[0]
	confere(e.ficha.get("aviso", false) and e.ficha.get("varre", false), "o Estêvão varre e avisa no chão")
	e.parar()
	e.position = j.frade.position + Vector3(0, 0, -1.4)
	e.rotation.y = 0.0
	var l := j.nascer_lacaio(j.frade.position + Vector3(0.7, 0, 0.1), j.frade.position, false) as Lacaio
	await _passos(150)
	l.position = j.frade.position + Vector3(0.5, 0, 0)
	await _passos(1)
	e.position = j.frade.position + Vector3(0, 0, -1.4)
	e.rotation.y = 0.0
	var antes := [j.frade.vida, l.vida]
	e._alvo_golpe = j.frade
	e._quem_pega = Callable()
	e._golpe_no_ponto()
	confere(j.frade.vida < antes[0] and l.vida < antes[1], "só um apanhou: %s -> %s" % [antes, [j.frade.vida, l.vida]])
	await _fechar()
