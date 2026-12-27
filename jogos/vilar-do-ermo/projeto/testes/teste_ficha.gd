extends "res://testes/caso_de_partida.gd"
## A ficha diz os números que a luta usa, a comparação promete exatamente o que muda, e cada linha de peça faz o que diz.


func _veste(encaixe: String, extras: Dictionary, familia := "", poder := 10) -> void:
	p.heroi.equipado[encaixe] = Itens.feita(encaixe, poder, familia if familia != "" else ("baculo" if encaixe == "arma" else "couro_do_coveiro"), "lendario", extras)
	p.heroi.mudou.emit()
	(p.frade as Frade).aplicar_heroi()


## O exemplo escrito em livro/atributos.md.
func teste_o_exemplo_do_livro() -> void:
	var h := Heroi.new()
	h.equipado["arma"] = Itens.feita("arma", 10, "baculo")
	var n := Ficha.numeros(h)
	igual([n["dano"], n["vida"], n["resistir"], n["exercito"]], [22.0, 100.0, 100.0, 15.0], "nível 1, Cajado da Campainha de Poder 10")
	igual([Ficha.escrito("dano_pct", 12.0), Ficha.escrito("recarga_pct", 3.5), Ficha.escrito("critico_chance_pct", 7.2)], ["+12%", "3,5%", "7,2%"], "como se lê")


## Critério 8.
func teste_vestir_muda_a_ficha_no_que_a_comparacao_prometeu() -> void:
	var sorte := RandomNumberGenerator.new()
	sorte.seed = 8
	var mudou := {}
	for i in 600:
		var h := Heroi.new()
		h.nivel = sorte.randi_range(1, 10)
		for e in Itens.ENCAIXES:
			if sorte.randf() < 0.7:
				h.equipado[e] = Itens.sortear(sorte, sorte.randi_range(10, 60), ["comum", "magico", "raro", "lendario"][sorte.randi() % 4], e)
		h.guardar(Itens.sortear(sorte, sorte.randi_range(10, 60), "raro"))
		var antes := Ficha.numeros(h)
		var vestido := JSON.stringify(h.equipado)
		var promessa := Ficha.mudancas(h, h.bolsa[0])
		igual(JSON.stringify(h.equipado), vestido, "comparar não veste")
		h.vestir(0)
		var depois := Ficha.numeros(h)
		for m in promessa:
			igual([antes[m["id"]], depois[m["id"]]], [m["era"], m["fica"]], m["id"])
			antes.erase(m["id"])
			mudou[m["id"]] = true
		for id: String in antes:
			igual(antes[id], depois[id], "%s mudou sem a comparação dizer" % id)
	for id: String in Dados.tabela("pecas")["linhas"]:
		confere(mudou.has(id) or id in ["reducao_dano_pct", "mana_do_corpo_pct"], "%s nunca mudou nada" % id)


## A ficha não tem conta própria: é o que a luta usa.
func teste_a_ficha_diz_o_que_a_luta_usa() -> void:
	await abrir()
	_veste("arma", {"critico_chance_pct": 2.6, "mana_por_abate": 3.0}, "duas_penas", 30)
	_veste("cabeca", {"mana_maxima": 9, "custo_menor_pct": 4.0, "vida_maxima": 12}, "", 30)
	_veste("peito", {"armadura": 10}, "", 30)
	_veste("pernas", {}, "", 30)
	var f := p.frade as Frade
	var n := Ficha.numeros(p.heroi)
	igual([n["vida"], n["mana_maxima"]], [float(f.vida_maxima), float(f.mana_maxima)], "vida e mana")
	igual(snappedf(float(f.regra_de("estilhaco")["mana"]), 0.01), snappedf(float(p.heroi.habilidades()["estilhaco"]["mana"]) * 0.96, 0.01), "custo menor")
	f.vida = f.vida_maxima
	f.apanhar(50, null)
	igual(f.vida_maxima - f.vida, roundi(50.0 * (1.0 - p.heroi.menos_dano() / 100.0)), "menos dano")
	# armadura 24 + 10 + 12 (cabeça) + 18 (pernas) = 64; 64 / 464 = 13,8%; e 6% das Grevas
	igual(n["menos_dano"], snappedf((1.0 - (1.0 - 64.0 / 464.0) * 0.94) * 100.0, 0.1), "multiplicam entre si")
	igual(n["armadura"], 64.0, "armadura")
	f.mana = 10.0
	f.golpe_pegou(f)
	igual(snappedf(f.mana - 10.0, 0.1), n["mana_do_golpe"], "mana do golpe")
	await fechar()


func teste_menos_dano_para_em_50_com_a_guarda_dentro() -> void:
	var h := Heroi.new()
	h.equipado["peito"] = Itens.feita("peito", 60, "aco_do_copista", "lendario", {"armadura": 900})
	igual([h.menos_dano(), h.menos_dano(true), Ficha.no_teto("menos_dano", h.menos_dano())], [50.0, 50.0, true], "teto")


func teste_roubo_de_vida_e_a_unica_linha_que_cura_e_tem_teto() -> void:
	await abrir()
	_veste("arma", {"roubo_de_vida_pct": 3.0})
	var f := p.frade as Frade
	f.vida = 50
	var alvo := p.criar_campones("cepo", f.position + Vector3(0, 0, -3), true)
	alvo.vida_maxima = 5000
	alvo.vida = 5000
	f.ferir_com(alvo, 40, "", "golpe", false)
	igual(f.vida, 51, "3% de 40: 1,2")
	f.comando.novo_golpe()
	f.ferir_com(alvo, 60, "", "estilhaco", false)
	igual(f.vida, 53, "habilidade também; a fração junta-se: 1,2 e 1,8")
	f.comando.novo_golpe()
	for i in 20:
		f.ferir_com(alvo, 100, "", "golpe", false)
	igual(f.vida, 55, "um golpe não devolve mais de 2% da vida, por muitos que apanhe")
	for i in 20:
		f.comando.novo_golpe()
		f.ferir_com(alvo, 100, "", "golpe", false)
	igual(f.vida, 55, "1% da vida por segundo, na média de cinco: 5 e não mais")
	alvo.vida = 10
	await jogar(5.1)
	f.ferir_com(alvo, 1000, "", "golpe", false)
	igual(f.vida, 55, "o que sobra de quem caiu não conta: 3% de 10")
	var outro := p.criar_campones("cepo", f.position + Vector3(0, 0, -3), true)
	var l := Lacaio.novo(p, f.position + Vector3(1, 0, 0), false)
	p.add_child(l)
	outro.apanhar(50, l)
	outro.por_estado("queimadura", 50, f)
	await jogar(1.0)
	igual(f.vida, 55, "lacaio e estado não contam")
	await fechar()


func teste_as_outras_linhas_fazem_o_que_dizem() -> void:
	await abrir()
	var f := p.frade as Frade
	_veste("arma", {"velocidade_ataque_pct": 25.0})
	f.pedir("atacar")
	igual(snappedf(f._entre_golpes, 0.001), snappedf(1.0 / 1.25, 0.001), "velocidade de ataque")
	await jogar(1.2)
	_veste("pes", {"velocidade_ao_andar_pct": 10.0, "xp_e_ouro_pct": 50.0})
	f.direcao = Vector3.RIGHT
	f._pensar(0.0)
	igual(snappedf(f.velocidade, 0.001), snappedf(float(f._r["velocidade_correr"]) * 1.1, 0.001), "velocidade ao andar")
	f.direcao = Vector3.ZERO
	igual(p.heroi.ganhar_xp(10), 15, "experiência")
	_veste("pernas", {"cura_da_pocao_pct": 10.0})
	f.vida = 10
	f.beber()
	igual(f.vida - 10, roundi(f.vida_maxima * 0.35 * 1.1), "poção")
	_veste("arma", {"mana_por_abate": 3.0})
	f.mana = 20.0
	p.criar_campones("restolha", f.position + Vector3(0, 0, -8), true).apanhar(9999, f)
	igual(roundi(f.mana), 23, "mana por queda")
	_veste("arma", {"critico_dano_pct": 20.0})
	igual(p.heroi.dano_de_critico(), 70.0, "dano crítico")
	await fechar()


func teste_o_principal_sobe_com_o_nivel() -> void:
	var h := Heroi.new()
	igual(h.atributo("saber"), 10, "nível 1")
	h.nivel = 30
	igual([h.atributo("saber"), h.atributo("forca"), h.soma("habilidade_pct")], [25, 10, 9.0], "+15 no nível 30")


# --- Guarda ---

func teste_a_pa_da_guarda_e_o_cajado_nao() -> void:
	await abrir()
	var f := p.frade as Frade
	_veste("arma", {}, "pa_de_cova")
	var alvo := p.criar_campones("cepo", f.position + Vector3(0, 0, -1.3), true)
	alvo.vida_maxima = 5000
	alvo.vida = 5000
	f.pedir("atacar")
	await ate(func() -> bool: return f.em_guarda())
	confere(f.em_guarda(), "a Pá liga")
	f._imune = 0.0
	var antes := f.vida
	f.apanhar(40, null)
	igual(antes - f.vida, roundi(40.0 * (1.0 - p.heroi.menos_dano(true) / 100.0)), "15% menos")
	confere(p.heroi.menos_dano(true) >= 15.0 and p.heroi.menos_dano(true) < 20.0, "%s" % p.heroi.menos_dano(true))
	await jogar(1.0)
	f.golpe_pegou(alvo)
	await jogar(2.8)
	confere(f.em_guarda(), "outro golpe renova os 3 s")
	await jogar(0.4)
	confere(not f.em_guarda(), "e não soma")
	alvo.position = f.position + Vector3(0, 0, -4.5)
	f.golpe_pegou(alvo)
	confere(not f.em_guarda(), "a mais de 3 m não liga")
	_veste("arma", {})
	alvo.position = f.position + Vector3(0, 0, -1.0)
	f.golpe_pegou(alvo)
	f.pedir("atacar")
	await jogar(0.8)
	confere(not f.em_guarda() and not p.heroi.tem_guarda(), "nem o tiro nem o cabo")
	await fechar()
