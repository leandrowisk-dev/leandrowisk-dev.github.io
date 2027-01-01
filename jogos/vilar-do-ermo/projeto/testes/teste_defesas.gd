extends CasoDeTeste
## As três defesas próprias, o dobre dos emprestados, as notícias e o save antigo. Sem desenhar cenário.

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


## Só estes grupos existem em todo o mundo.
func _so(quais: Array) -> void:
	for id: String in j.conquistas:
		for b: Bando in _conquista(id).todos():
			if b not in quais:
				b.dar_por_vencido()
	j.encontros.clear()


func _tomadas(quantas: int) -> void:
	var ordem: Array[String] = [CASAL, VILAR]
	for i in quantas:
		_conquista(ordem[i]).etapa = Conquista.Etapa.TOMADA
		j.mundo.tomar(ordem[i])
	j._o_mundo_mudou()


func _imortal() -> void:
	j.frade.vida_maxima = 99999
	j.frade.vida = 99999


# --- dobre ---

func _ate_o_dobre(id: String) -> Conquista:
	var c := _conquista(id)
	for q: Array in c.quarteiroes:
		for b: Bando in q:
			b.dar_por_vencido()
			b.vencido.emit(b)
	c.chefes.dar_por_vencido()
	c.chefes.vencido.emit(c.chefes)
	j.encontros.clear()
	return c


func teste_o_sino_so_ouve_quem_ele_ergueu() -> void:
	await _abrir()
	var c := _ate_o_dobre(CASAL)
	j.levar_para(c.praca())
	for i in 3:
		j.nascer_do_marco(j.cortejo.lugar(i), false, true)
	await _ate(func() -> bool: return j.lacaios.all(func(l: Lacaio) -> bool: return l.pronto), 4.0)
	c.comecar_dobre()
	j.levar_para(j.terreno.limitar(c.praca(), c.praca() + Vector3(0, 0, 9), 0.4))  # fora do círculo: contam só eles
	for l: Lacaio in j.lacaios:
		l.position = c.praca()
		l.posto = c.praca()
	c._ondas_dadas = 9
	await _passos(90)
	igual(c.no_circulo, 0, "emprestados que o dobre ouviu")
	igual(c.dobre, 0.0, "dobre só com emprestados")
	j.nascer_do_marco(c.praca() + Vector3(1, 0, 0))
	var dele := j.lacaios[-1] as Lacaio
	dele.posto = c.praca() + Vector3(1, 0, 0)
	confere(await _ate(func() -> bool: return c.dobre > 0.0, 5.0), "o dobre não ouviu o lacaio dele")
	await _fechar()


func teste_a_primeira_onda_vem_no_primeiro_toque() -> void:
	await _abrir()
	var c := _ate_o_dobre(CASAL)
	j.levar_para(c.praca())
	c.comecar_dobre()
	await _passos(2)
	igual(c._ondas_dadas, 1, "ondas com a barra em zero")
	await _fechar()


func teste_erguer_com_contas_cheias_troca_o_emprestado() -> void:
	await _abrir()
	_so([])
	for i in j.contas_maximas:
		j.nascer_do_marco(j.cortejo.lugar(i), false, i > 0)
	await _ate(func() -> bool: return j.lacaios.all(func(l: Lacaio) -> bool: return l.pronto), 4.0)
	var fraco := j.lacaios[-1] as Lacaio
	fraco.vida = 1
	var c := Campones.novo(j, "vizinha", j.terreno.limitar(j.frade.position, j.frade.position + Vector3(1.2, 0, 0), 0.3))
	j.receber_campones(c)
	c.apanhar(999, j.frade)
	confere(await _ate(func() -> bool: return not is_instance_valid(fraco) or fraco not in j.lacaios and j.corpos.is_empty(), 10.0), "o emprestado mais fraco não deu lugar")
	igual(j.contas(), j.contas_maximas, "contas depois da troca")
	igual(j.lacaios.filter(func(l: Lacaio) -> bool: return not l.emprestado).size(), 2, "lacaios dele")
	for l: Lacaio in j.lacaios:
		l.emprestado = false
	confere(not j.tem_emprestado(), "sem emprestado, contas cheias recusam")
	await _fechar()


func teste_cartao_conta_todos() -> void:
	await _abrir()
	var c := _conquista(CASAL)
	var antes: Dictionary = c.contar()
	igual(antes["total"], 57, "defensores do Casal")
	var faixa := j.noticias.faixa(antes["total"])
	confere(faixa.x <= 57 and faixa.y >= 57, "a notícia mentiu: %s" % faixa)
	_ate_o_dobre(CASAL)
	j.levar_para(c.praca())
	_imortal()
	c.comecar_dobre()
	await _passos(3)
	c.dobre = 1.05
	await _passos(2)
	igual(c.etapa, Conquista.Etapa.TOMADA, "etapa")
	confere(c.cartao.begins_with("Eram 57. 8 estavam nas casas"), "cartão: %s" % c.cartao)
	confere(c.cartao.ends_with("O ferro não tocou"), "cartão: %s" % c.cartao)
	await _fechar()


# --- Casal ---

func _acordar_o_casal() -> DefesaDoCasal:
	var c := _conquista(CASAL)
	var b: Bando = c.quarteiroes[0][2]
	j.levar_para(b.posto + Vector3(6.0, 0, 0))
	_imortal()
	b.montar()
	b.perceber()
	return c.defesa as DefesaDoCasal


func teste_a_mensageira_corre_no_primeiro_alarme_e_cai_com_um_golpe() -> void:
	await _abrir()
	j.encontros.clear()
	var d := _acordar_o_casal()
	confere(await _ate(func() -> bool: return d.mensageira != null, 5.0), "ninguém correu")
	igual(d.mensageira.tipo, "vizinha", "quem corre")
	await _passos(30)
	var antes := d.mensageira.position.distance_to(d.ferro)
	await _passos(60)
	confere(d.mensageira.position.distance_to(d.ferro) < antes - 1.5, "ela não vai ao ferro")
	var dormiam := _conquista(CASAL).todos().filter(func(b: Bando) -> bool: return b.fase == Bando.Fase.ACORDADO).size()
	d.mensageira.apanhar(1, j.frade)
	await _passos(60)
	igual(d.mensageira, null, "mensageira depois do golpe")
	confere(not d.tocou, "o ferro tocou com ela morta")
	igual(_conquista(CASAL).todos().filter(func(b: Bando) -> bool: return b.fase == Bando.Fase.ACORDADO).size(), dormiam, "grupos acordados")
	await _fechar()


func teste_se_ela_chega_o_ferro_acorda_um_grupo() -> void:
	await _abrir()
	j.encontros.clear()
	var d := _acordar_o_casal()
	await _ate(func() -> bool: return d.mensageira != null, 5.0)
	var c := _conquista(CASAL)
	var acordados := func() -> int: return c.todos().filter(func(b: Bando) -> bool: return b.fase == Bando.Fase.ACORDADO).size()
	var antes: int = acordados.call()
	confere(await _ate(func() -> bool: return d.tocou, 25.0), "ela não tocou o ferro")
	igual(acordados.call(), antes + 1, "grupos que o ferro acordou")
	confere(d.surpreendeu, "a surpresa não entrou no livro")
	confere(await _ate(func() -> bool: return c.todos().filter(func(b: Bando) -> bool: return b.fase == Bando.Fase.ACORDADO and not b.vivos.is_empty()).size() >= 2, 8.0), "o grupo chamado não veio")
	await _fechar()


func teste_ela_desiste_se_ele_guarda_o_ferro_e_volta_depois_da_morte() -> void:
	await _abrir()
	j.encontros.clear()
	var d := _acordar_o_casal()
	await _ate(func() -> bool: return d.mensageira != null, 5.0)
	var quem := d.mensageira
	j.frade.position = j.terreno.limitar(d.ferro, d.ferro + Vector3(2, 0, 0), 0.4)
	await _passos(3)
	igual(d.mensageira, null, "mensageira com ele no ferro")
	confere(quem.estado != Campones.Estado.CORRE and quem.vivo(), "ela não voltou à luta")
	_conquista(CASAL).repovoar()
	await _passos(3)
	d = _acordar_o_casal()
	confere(await _ate(func() -> bool: return d.mensageira != null, 5.0), "depois da morte ninguém correu de novo")
	await _fechar()


func teste_o_exercito_vai_atras_de_quem_corre() -> void:
	await _abrir()
	j.encontros.clear()
	var d := _acordar_o_casal()
	await _ate(func() -> bool: return d.mensageira != null, 5.0)
	igual(j.mira_da_ordem(null, Vector3.ZERO)["alvo"], d.mensageira, "alvo do Avançar")
	await _fechar()


# --- Vilar ---

func _linha(com_lenha := false) -> DefesaDaPonte:
	var d := _conquista(VILAR).defesa as DefesaDaPonte
	_so([d.linhas[0].bando, d.linhas[1].bando])
	if not com_lenha:
		j.terreno.abrir(d.linhas[0].lenha)
	_imortal()
	return d


## Para no meio do arco, onde nada acende.
func _diante(d: DefesaDaPonte) -> void:
	j.levar_para(d.linhas[0].centro + Vector3(0, 0, 0.4))
	if d.linhas[0].bando.fase == Bando.Fase.LONGE:
		d.linhas[0].bando.montar()
	d.linhas[0].bando.perceber()


func teste_os_cinco_golpeiam_juntos_e_prendem_juntos() -> void:
	await _abrir()
	var d := _linha()
	_diante(d)
	var l := d.linhas[0]
	confere(await _ate(func() -> bool: return l.de_pe() == 5 and l.guardas.values().all(func(c: Campones) -> bool: return c.estado == Campones.Estado.GUARDA), 6.0), "a linha não se formou")
	var acesa := [0.0]
	var aviso := func(_f: Dictionary, s: float) -> void: acesa[0] = s
	Eventos.faixa_acesa.connect(aviso)
	await _passos(60)
	igual(acesa[0], 0.0, "golpe sem ninguém ao alcance")
	j.frade.position = l.centro + Vector3(0, 0, -1.3)
	confere(await _ate(func() -> bool: return acesa[0] > 0.0, 4.5), "o chão não acendeu")
	confere(absf(acesa[0] - 1.17) < 0.02, "do chão aceso ao acerto: %.2f s" % acesa[0])
	var golpes := [0]
	var vida := j.frade.vida
	var conta := func(_q: Node3D, alvo: Node3D, _n: int) -> void: golpes[0] += int(alvo == j.frade)
	Eventos.golpe_acertou.connect(conta)
	await _passos(roundi(acesa[0] * 60.0) - 6)
	igual(j.frade.vida, vida, "calor antes da hora do acerto")
	await _passos(12)
	igual(golpes[0], 1, "golpes que valeram contra ele")
	igual(l.guardas.values().filter(func(c: Campones) -> bool: return c.descoberto()).size(), 5, "lâminas presas ao mesmo tempo")
	var c0: Campones = l.guardas[2]
	var antes := c0.vida
	c0.apanhar(5, j.frade)
	igual(antes - c0.vida, 10, "dano na janela")
	Eventos.faixa_acesa.disconnect(aviso)
	Eventos.golpe_acertou.disconnect(conta)
	await _fechar()


func teste_com_a_lenha_de_pe_a_linha_nao_golpeia() -> void:
	await _abrir()
	var d := _linha(true)
	_diante(d)
	var acendeu := [false]
	var aviso := func(_f: Dictionary, _s: float) -> void: acendeu[0] = true
	Eventos.faixa_acesa.connect(aviso)
	await _ate(func() -> bool: return d.linhas[0].de_pe() == 5, 4.0)
	for i in 300:
		j.frade.position = d.linhas[0].centro + Vector3(0, 0, -1.3)
		await get_tree().physics_frame
	confere(not acendeu[0], "golpe junto através da lenha")
	Eventos.faixa_acesa.disconnect(aviso)
	await _fechar()


func teste_estalar_em_tres_abre_por_quatro_segundos() -> void:
	await _abrir()
	var d := _linha()
	_diante(d)
	var l := d.linhas[0]
	await _ate(func() -> bool: return l.guardas.values().size() == 5 and l.guardas.values().all(func(c: Campones) -> bool: return c.estado == Campones.Estado.GUARDA), 6.0)
	var dois: Array[Lutador] = [l.guardas[1], l.guardas[2]]
	j.estouro_pegou(dois)
	confere(l.formada(), "dois não bastam para abrir")
	dois.append(l.guardas[3])
	j.estouro_pegou(dois)
	igual(l.fase, Linha.Fase.ABERTA, "linha depois do estouro em três")
	confere(l.guardas.values().all(func(c: Campones) -> bool: return c.vaga == Vector3.INF), "alguém ficou preso à vaga")
	await _passos(roundi(4.0 * 60.0) + 5)
	confere(l.formada() and l.guardas.values().all(func(c: Campones) -> bool: return c.vaga != Vector3.INF), "a linha não se refez depois de 4 s")
	await _fechar()


## Defeito achado nas fotos: em cima da ponte ele ainda está fora da vila, e o estouro na linha não contava.
func teste_estalar_da_ponte_tambem_abre() -> void:
	await _abrir()
	var d := _linha()
	_diante(d)
	var l := d.linhas[0]
	await _ate(func() -> bool: return l.guardas.values().size() == 5 and l.guardas.values().all(func(c: Campones) -> bool: return c.estado == Campones.Estado.GUARDA), 6.0)
	j.frade.position = l.centro + Vector3(0.6, 0, 1.4)
	igual(j.conquista_aqui(), null, "cidade em que ele pisa, em cima da ponte")
	j.estouro_pegou([l.guardas[1], l.guardas[2], l.guardas[3]] as Array[Lutador])
	igual(l.fase, Linha.Fase.ABERTA, "linha depois do estouro em três")
	(l.guardas[2] as Campones).apanhar(4, j.frade)
	igual(int(_conquista(VILAR).golpes.get("golpe", 0)) >= 4, true, "o golpe dado da ponte conta")
	await _fechar()


func teste_sem_capataz_a_linha_vira_grupo_comum() -> void:
	await _abrir()
	var d := _linha()
	_diante(d)
	var l := d.linhas[0]
	await _ate(func() -> bool: return l.capatazes.size() == 1 and l.de_pe() == 5, 6.0)
	l.capatazes[0].apanhar(9999, j.frade)
	await _passos(roundi(3.5 * 60.0))
	confere(l.formada(), "desfez antes dos 4 s")
	await _passos(60)
	igual(l.fase, Linha.Fase.DESFEITA, "linha 4 s depois do Capataz")
	igual(l.abriu_por, "capataz", "por onde abriu")
	await _fechar()


func teste_pelas_costas_a_linha_se_desfaz() -> void:
	await _abrir()
	var d := _linha()
	d.linhas[1].bando.dar_por_vencido()
	var l := d.linhas[0]
	j.levar_para(l.centro + Vector3(0, 0, -11.0))
	l.bando.montar()
	confere(await _ate(func() -> bool: return l.abriu_por == "costas", 2.0), "por trás a linha não se desfez")
	confere(l.bando.vivos.all(func(c: Campones) -> bool: return c.estado == Campones.Estado.ESPANTO), "nem todos se espantaram")
	confere(l.bando.fase == Bando.Fase.ACORDADO, "o grupo continuou dormindo")
	await _fechar()


func teste_pelo_poente_se_chega_as_costas_da_linha() -> void:
	await _abrir()
	var t := j.terreno as TerrenoMundo
	var l := (_conquista(VILAR).defesa as DefesaDaPonte).linhas[0]
	var lenhas: Array = j.regiao.lugar(VILAR).tranqueiras.map(func(q: Dictionary) -> String: return q["id"]).filter(func(id: String) -> bool: return id != "vilar_do_ermo_t2")
	var caixa := j.regiao.lugar(VILAR).retangulo().grow(4.0)
	confere(t.chega(Vector3(214.5, 0, -145), l.centro + Vector3(0, 0, -8.0), lenhas, caixa), "do poente não se chega ao norte da linha")
	await _fechar()


func teste_com_dois_de_pe_eles_correm_para_a_segunda_linha() -> void:
	await _abrir()
	var d := _linha()
	_diante(d)
	var l := d.linhas[0]
	await _ate(func() -> bool: return l.de_pe() == 5, 6.0)
	for n: int in [0, 1, 4]:
		(l.guardas[n] as Campones).apanhar(9999, j.frade)
	await _passos(3)
	confere(d.recuou, "não recuaram com 2 de pé")
	igual(d.linhas[1].bando.fase, Bando.Fase.ACORDADO, "segunda linha")
	confere(await _ate(func() -> bool: return d.linhas[1].correndo.is_empty() and d.linhas[1].de_pe() >= 4, 14.0), "os dois não entraram na segunda linha (%d na vaga, %d correndo)" % [d.linhas[1].de_pe(), d.linhas[1].correndo.size()])
	confere(j.camponeses.size() <= j.teto_de_vivos(), "mais do que o teto em cena")
	_conquista(VILAR).repovoar()
	igual(l.fase, Linha.Fase.FORMADA, "a linha refeita depois da morte")
	await _fechar()


func teste_ninguem_atravessa_a_linha_de_frente() -> void:
	await _abrir()
	var d := _linha()
	_diante(d)
	var l := d.linhas[0]
	await _ate(func() -> bool: return l.guardas.values().size() == 5 and l.guardas.values().all(func(c: Campones) -> bool: return c.na_vaga()), 6.0)
	for i in 180:
		j.frade.direcao = Vector3(0.12, 0, -1).normalized()
		await get_tree().physics_frame
	confere(j.frade.position.z > l.centro.z - 2.6, "passou pela linha: avanço %.1f" % -j.frade.position.z)
	await _fechar()


# --- Pedralva ---

func _emboscada() -> Dictionary:
	var d := _conquista(FEIRA).defesa as DefesaDaFeira
	var e: Dictionary = d.trechos[0]
	_so([e["bando"]])
	_imortal()
	return e


func _no_eixo(e: Dictionary, s: float) -> Vector3:
	return Regiao.em3((e["t"]["c"] as Vector2) + (e["t"]["eixo"] as Vector2) * s)


func teste_quem_passa_do_meio_e_cercado_e_a_rua_fecha_atras() -> void:
	await _abrir()
	var e := _emboscada()
	var d := _conquista(FEIRA).defesa as DefesaDaFeira
	j.levar_para(_no_eixo(e, -9.0))
	await _passos(5)
	j.frade.position = _no_eixo(e, -3.0)
	await _passos(30)
	igual(j.camponeses.size(), 0, "gente antes do meio")
	igual(e["passo"], DefesaDaFeira.Passo.ARMADA, "a emboscada antes do meio")
	j.frade.position = _no_eixo(e, 0.0)
	await _passos(3)
	igual(e["passo"], DefesaDaFeira.Passo.AVISO, "a emboscada no meio")
	await _passos(40)
	igual(j.camponeses.size(), 0, "gente durante o aviso")
	var nasceram := 0
	var antes := 0
	for i in 90:
		await get_tree().physics_frame
		nasceram = maxi(nasceram, j.camponeses.size() - antes)
		antes = j.camponeses.size()
	igual(nasceram, 1, "figuras criadas no mesmo quadro")
	igual(j.camponeses.size(), (e["bando"] as Bando).membros.size(), "todos saíram")
	igual(d.carros.size(), 1, "carros caídos")
	var ponta: Dictionary = (e["t"]["pontas"] as Array).filter(func(p: Dictionary) -> bool: return p["id"] in d.carros)[0]
	igual(ponta["lado"], -1.0, "ponta fechada (ele entrou por -1)")
	confere((j.terreno as TerrenoMundo).chega(j.frade.position, _conquista(FEIRA).praca(), [ponta["id"]], j.regiao.lugar(FEIRA).retangulo()), "sem saída pela frente")
	d.ferir_carro(ponta["id"], 60.0)
	confere(not j.terreno.fechadas.has(ponta["id"]), "carro quebrado e a rua fechada")
	await _fechar()


func teste_os_mortos_na_frente_rendem_as_costas() -> void:
	await _abrir()
	var e := _emboscada()
	var d := _conquista(FEIRA).defesa as DefesaDaFeira
	j.levar_para(_no_eixo(e, -9.0))
	j.frade.olhar_para(_no_eixo(e, 0.0))
	var mira := j.mira_da_ordem(null, Vector3.ZERO)
	confere((mira["ponto"] as Vector3).distance_to(_no_eixo(e, 1.5)) < 0.1, "Avançar não manda passar do meio: %s" % mira["ponto"])
	j.nascer_do_marco(_no_eixo(e, -8.0))
	await _ate(func() -> bool: return (j.lacaios[0] as Lacaio).pronto, 4.0)
	j.lacaios[0].position = _no_eixo(e, 0.0)
	confere(await _ate(func() -> bool: return j.camponeses.size() >= 1, 2.0), "o lacaio não disparou a emboscada")
	var c := j.camponeses[0] as Campones
	confere(c.de_costas(), "saiu sem dar as costas")
	var antes := c.vida
	c.apanhar(5, j.frade)
	igual(antes - c.vida, 10, "dano pelas costas")
	await _passos(roundi(1.6 * 60.0))
	confere(not c.de_costas(), "as costas duram mais que 1,5 s")
	igual(d.carros.size(), 0, "carros com ele fora do trecho")
	await _fechar()


func teste_cada_conquista_arma_mais_uma_rua() -> void:
	for n in 3:
		await _abrir()
		_tomadas(n)
		var d := _conquista(FEIRA).defesa as DefesaDaFeira
		igual(d.trechos.filter(func(e: Dictionary) -> bool: return e["bando"] != null).size(), [2, 3, 4][n], "emboscadas com %d conquistas" % n)
		igual(d.trechos.filter(func(e: Dictionary) -> bool: return e["bando"] == null).size(), [0, 0, 1][n], "trechos falsos com %d conquistas" % n)
		var escondidos: Array = _conquista(FEIRA).todos().filter(func(b: Bando) -> bool: return b.escondido)
		igual(escondidos.size(), [2, 3, 4][n], "grupos escondidos, todos com sinal")
		for s in d.sinais():
			confere((s["t"]["casas"] as Array).size() >= 4 and (s["t"]["pontas"] as Array).size() == 2 and (s["t"]["portas"] as Array).size() >= 4, "trecho sem os três sinais: %s" % s["t"]["id"])
		for q: Array in _conquista(FEIRA).quarteiroes:
			for b: Bando in q:
				confere(b.membros.size() <= j.teto_de_vivos(), "grupo de %d" % b.membros.size())
		await _fechar()


func teste_vilar_e_casal_se_preparam_por_conquista() -> void:
	await _abrir()
	_tomadas(2)
	await _fechar()
	await _abrir()
	_conquista(FEIRA).etapa = Conquista.Etapa.TOMADA
	j.mundo.tomar(FEIRA)
	j._o_mundo_mudou()
	var c := _conquista(CASAL)
	confere(c.contar()["total"] >= 26 + 1 + 2, "Casal com 1 conquista tem %d" % c.contar()["total"])
	confere(c.todos().any(func(b: Bando) -> bool: return b.membros.any(func(m: Dictionary) -> bool: return m["tipo"] == "capataz")), "Casal sem Capataz na eira")
	confere(j.terreno.fechadas.has("casal_do_souto_carro"), "o carro não fecha o nascente")
	var v := _conquista(VILAR)
	igual((v.quarteiroes[2] as Array).size(), 4, "grupos no quarteirão do poente")
	var l := (v.defesa as DefesaDaPonte).linhas[0]
	igual(l.bando.membros.filter(func(m: Dictionary) -> bool: return m["tipo"] == "miliciano").size(), 1, "milicianos na linha")
	c.etapa = Conquista.Etapa.TOMADA
	j.mundo.tomar(CASAL)
	j._o_mundo_mudou()
	igual(v.tranqueiras["vilar_do_ermo_t2"], 200.0, "lenha do poente com 2 conquistas")
	await _fechar()


# --- a seta parava num posto vazio (a jornada que travou) ---

## Dois grupos dormindo à vista seguravam as vagas; o do posto onde ele estava nunca saía, e não havia em quem bater.
func teste_grupo_a_vista_sai_mesmo_com_gente_dormindo_em_cena() -> void:
	await _abrir()
	var c := _conquista(FEIRA)
	var aqui: Bando = c.quarteiroes[1][0]
	var ali: Bando = c.quarteiroes[1][1]
	aqui.escondido = false
	ali.escondido = false
	_so([aqui, ali])
	ali.posto = j.terreno.limitar(aqui.posto, aqui.posto + Vector3(0, 0, 12.0), 0.4)
	for m in ali.membros:
		m["de_casa"] = false
		m["c"] = Vector2(ali.posto.x, ali.posto.z)
	_imortal()
	j.levar_para(aqui.posto)
	ali.montar()
	ali.acorda_a = 0.0
	while j.camponeses.size() < j.teto_de_vivos():
		ali.por("vizinha", Vector2(ali.posto.x, ali.posto.z))
		ali._por_em_cena(ali.membros.size() - 1, ali.posto)
	igual(j.camponeses.size(), j.teto_de_vivos(), "gente dormindo em cena")
	confere(await _ate(func() -> bool: return aqui.vivos.size() > 0, 6.0), "o grupo do posto não saiu: a jornada trava aqui")
	confere(j.camponeses.size() <= j.teto_de_vivos(), "%d em cena" % j.camponeses.size())
	await _fechar()


# --- notícias ---

func teste_toda_interrogacao_pode_ser_respondida() -> void:
	await _abrir()
	var n := j.noticias
	igual(n.no_mapa(CASAL).filter(func(t: String) -> bool: return t.ends_with("?")).size(), 3, "perguntas no começo")
	confere(n.contar("primeiro", Vector3.ZERO).contains("Casal do Souto tem entre 45 e 70"), "a primeira notícia não é do Casal")
	var ditas := 1
	for i in 30:
		if n.contar("encontro_%d" % (i % 6 + 1), Vector3.ZERO) != "":
			ditas += 1
	igual(ditas, 9, "notícias no vale: 3 fatos de 3 lugares")
	for id: String in [CASAL, VILAR, FEIRA]:
		igual(n.no_mapa(id).filter(func(t: String) -> bool: return t.ends_with("?")).size(), 0, "perguntas sem resposta em %s" % id)
	await _fechar()


# --- salvar ---

func teste_emprestados_e_livro_voltam_do_save() -> void:
	await _abrir()
	_so([])
	for i in 3:
		j.nascer_do_marco(j.cortejo.lugar(i), false, i > 0)
	j.noticias.contar("primeiro", Vector3.ZERO)
	_conquista(FEIRA).defesa.surpreendeu = true
	var d: Dictionary = JSON.parse_string(JSON.stringify(j.to_dict()))
	await _fechar()
	await _abrir({"salvo": d})
	igual(j.lacaios.size(), 3, "lacaios")
	igual(j.lacaios.filter(func(l: Lacaio) -> bool: return l.emprestado).size(), 2, "emprestados")
	igual(j.noticias.sabidos.get(CASAL), 1.0, "fatos do Casal")
	confere(_conquista(FEIRA).defesa.surpreendeu, "a surpresa sumiu do livro")
	await _fechar()


## Vale zerado na versão anterior: nenhum campo novo existe no arquivo.
func teste_save_da_versao_anterior_com_o_vale_zerado() -> void:
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://testes/salvo_v2_vale_zerado.json"))
	confere(not d.has("noticias") and not d.has("emprestados"), "este não é o save antigo")
	await _abrir({"salvo": d})
	igual(j.mundo.conquistas(), 3, "conquistas")
	igual(j.lacaios.size(), int(d["lacaios"]), "lacaios")
	igual(j.lacaios.filter(func(l: Lacaio) -> bool: return l.emprestado).size(), 0, "emprestados num save que não sabia deles")
	for id: String in j.conquistas:
		igual(_conquista(id).etapa, Conquista.Etapa.TOMADA, "etapa de %s" % id)
		igual(j.noticias.no_mapa(id).size(), 0, "linhas novas no mapa de %s" % id)
	igual(j.terreno.fechadas.keys().filter(func(id: String) -> bool: return id.contains("carro") or id.contains("trecho")).size(), 0, "carros no caminho")
	j.levar_para(_conquista(CASAL).praca())
	await _passos(120)
	igual(j.camponeses.size(), 0, "gente em lugar tomado")
	var de_novo: Dictionary = JSON.parse_string(JSON.stringify(j.to_dict()))
	confere(de_novo.has("noticias"), "salvar de novo não gravou o formato novo")
	await _fechar()


## Defeito achado na medida: quem saía da cena com a vez na mão ficava na conta, e a próxima pergunta dava erro.
func teste_vez_esquece_quem_saiu_da_cena() -> void:
	await _abrir()
	_so([])
	j.frade.max_atacantes = 1
	var sumiu := Campones.novo(j, "ajudante", j.frade.position + Vector3(9, 0, 0), 0)
	var fica := Campones.novo(j, "ajudante", j.frade.position + Vector3(9, 0, 1), 0)
	j.add_child(sumiu)
	j.add_child(fica)
	igual(j.vez.pedir(sumiu, j.frade), true, "o primeiro pega a vez")
	igual(j.vez.livre(j.frade, fica), false, "só um por vez")
	sumiu.free()
	await _passos(1)  # a conta é uma por passo
	igual(j.vez.pedir(fica, j.frade), true, "a vez de quem sumiu volta")
	fica.free()
	await _fechar()


## Defeito achado nas fotos: guardado a 50 m de fundura, o carro contava como longe para sempre e o sinal nunca voltava.
func teste_carro_encostado_aparece_para_quem_chega_de_longe() -> void:
	await _abrir({"cenario": true})
	var sinais: SinaisDaDefesa = j.find_children("*", "SinaisDaDefesa", true, false)[0]
	var feira := _conquista(FEIRA).defesa as DefesaDaFeira
	var onde := Regiao.em3(feira.trechos[0]["t"]["c"])
	await _passos(20)
	j.levar_para(onde + Vector3(0, 0, 12))
	await _passos(20)
	var perto := sinais.get_children().filter(func(no: Node) -> bool:
		return no is CarroDeMao and Vector2((no as Node3D).position.x - onde.x, (no as Node3D).position.z - onde.z).length() < 8.0)
	igual(perto.size(), 2, "carros nas pontas do trecho")
	for c: CarroDeMao in perto:
		igual(c.position.y, 0.0, "altura do carro com ele por perto")
	await _fechar()


## Defeito achado nas fotos: ela saía da tela e nada dizia para que lado.
func teste_quem_corre_fora_da_tela_ganha_uma_ponta() -> void:
	var camera := Camera3D.new()
	var frade := Node3D.new()
	var ela := Node3D.new()
	var ponta := AlvoDeFora.new()
	camera.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF  # como a do jogo
	for no: Node in [camera, frade, ela, ponta]:
		add_child(no)
	camera.position = Vector3(0, 18, 12)
	camera.look_at(Vector3.ZERO)
	camera.make_current()
	ponta.frade = frade
	ela.position = Vector3(1, 0, 1)
	Eventos.mensageira_correu.emit(ela)
	await get_tree().process_frame
	await get_tree().process_frame
	igual(ponta.visible, false, "ponta com ela à vista")
	igual(ponta.size.x > 100.0, true, "a ponta mede a tela inteira")
	ela.position = Vector3(-60, 0, 0)
	await get_tree().process_frame
	await get_tree().process_frame
	igual(ponta.visible, true, "ponta com ela fora da vista")
	igual(ponta._aonde.x < -0.8, true, "aponta para a esquerda")
	Eventos.mensageira_parou.emit(true)
	await get_tree().process_frame
	await get_tree().process_frame
	igual(ponta.visible, false, "ponta depois que ela cai")
	for no: Node in [camera, frade, ela, ponta]:
		no.queue_free()
	await get_tree().process_frame


## Medido: com refugiados, o iniciante que ia do Casal direto à Feira caía 4 em 5 vezes no primeiro quarteirão que encontra.
func teste_refugiado_nao_vai_ao_quarto_quarteirao_antes_da_segunda_conquista() -> void:
	var de_casa := func() -> int:
		var soma := 0
		for b: Bando in _conquista(FEIRA).quarteiroes[3]:
			soma += b.membros.filter(func(m: Dictionary) -> bool: return m["de_casa"]).size()
		return soma
	await _abrir()
	var antes: int = de_casa.call()
	_tomadas(1)
	igual(de_casa.call(), antes, "gente nas casas do 4º quarteirão com 1 conquista")
	_tomadas(2)
	confere(de_casa.call() > antes, "com 2 conquistas os refugiados chegam também ali")
	await _fechar()


## Defeito visto nas fotos: a luz da porta era uma chapa que ficava a flutuar quando a câmera cortava a casa.
func teste_luz_da_porta_sabe_de_que_casa_e() -> void:
	var formas := func(giro: float) -> Dictionary:
		var no := SinaisDaDefesa.luzes([{"c": Vector2.ZERO, "giro": giro, "quem": 7}], true)
		var saida := {}
		for v: Vector2 in no.mesh.surface_get_arrays(0)[Mesh.ARRAY_TEX_UV2]:
			saida[int(v.x)] = v.y
		no.free()
		return saida
	igual(formas.call(PI / 4.0), {Claridade.PORTA: 7.0, Claridade.OMBREIRA: 7.0, Claridade.SOALHO: 7.0}, "porta de frente")
	igual(formas.call(PI * 1.25), {Claridade.SOALHO: 7.0}, "porta de costas: só o clarão na rua")
	await _abrir()
	for e in (_conquista(FEIRA).defesa as DefesaDaFeira).trechos:
		for p: Dictionary in e["t"]["portas"]:
			confere(int(p["quem"]) in e["t"]["casas"], "porta sem casa")
	await _fechar()


## Defeito visto nas fotos: a pedra que cai mostrava uma fatia cheia, os dois lados de uma roda que não tem lados.
func teste_aviso_em_roda_nao_tem_lados() -> void:
	for par: Array in [[PI, 0.0], [1.0, -2.0]]:
		var uv2: PackedVector2Array = AvisoNoChao._fatia(2.0, par[0]).surface_get_arrays(0)[Mesh.ARRAY_TEX_UV2]
		igual(uv2[0], Vector2(2.0, par[1]), "metros da fatia")
