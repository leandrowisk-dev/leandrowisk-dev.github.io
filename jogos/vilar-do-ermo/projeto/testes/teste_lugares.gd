extends CasoDeTeste
## As sete atividades dos lugares do campo: critérios 1 a 7 do `mundo-vivo.md` (seção 7) e os casos de borda da seção 2.

const PASSO := 1.0 / 60.0
static var _regiao: Regiao

var j: Jornada


func _abrir(lugar: String, lacaios := 0, com := {}) -> Atividade:
	if _regiao == null:
		_regiao = Regiao.criar()
	var opcoes := {"semente": 5, "cenario": false, "regiao": _regiao}
	opcoes.merge(com, true)
	j = Jornada.nova(opcoes)
	add_child(j)
	await _passos(2)
	if j._primeiro:
		j._primeiro.dormir_de_novo()
		j._primeiro = null
	j.comecou = true
	j.encontros.clear()
	j.definir_contas(7)
	var a := j.atividades.de(lugar)
	j.levar_para(_fora(a, a.raio + 3.0))
	for i in lacaios:
		j.nascer_do_marco(j.frade.position + Vector3(0.6 * (i % 3 - 1), 0, 0.6 + 0.6 * (i / 3)))
	if lacaios > 0:
		await _ate(func() -> bool: return j.lacaios.all(func(l: Lacaio) -> bool: return l.pronto), 6.0)
	return a


## Ponto livre na frente do lugar (lado do `usar`), a tantos metros do meio.
func _fora(a: Atividade, m: float) -> Vector3:
	for k in 24:
		var p := a.centro + Vector3(0, 0, m).rotated(Vector3.UP, float(a.local["giro"]) + 0.26 * (k / 2 + k % 2) * (1 if k % 2 else -1))
		if (j.terreno as TerrenoMundo).livre(p, 0.5) and (j.terreno as TerrenoMundo).em_reta(p, a.centro.lerp(p, 0.5)):
			return p
	return a.centro + Vector3(0, 0, m)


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


## Anda com o direcional, como o jogador. `forca` abaixo de 0,45 é devagar.
func _andar(ate: Vector3, forca := 1.0, chega := 0.35, limite := 25.0) -> bool:
	for i in roundi(limite * 60.0):
		var d := j.terreno.rumo(j.frade.position, ate) - j.frade.position
		if j.frade.position.distance_to(ate) <= chega:
			j.frade.direcao = Vector3.ZERO
			return true
		d.y = 0.0
		j.frade.direcao = d.normalized() * forca
		await get_tree().physics_frame
	j.frade.direcao = Vector3.ZERO
	return false


func _usar() -> void:
	(j.frade as Frade).pedir("usar")
	await _passos(3)
	await _ate(func() -> bool: return not j.frade.preso(), 5.0)


## Põe-no fora das lajes, para contar só o peso dos lacaios.
func _afastar(a: AtividadeAnta) -> void:
	j.levar_para(_fora(a, a.raio + 1.0))
	a.pisadas.clear()


func _esfriar(a: Atividade) -> void:
	j.mundo.tomar(a.local["dono"], true)


func _sozinho() -> void:
	for a in j.atividades.todas:
		for b in a.bandos():
			b.dormir_de_novo()


# --- a base ---

func teste_usar_so_depois_do_comeco_e_sempre_com_o_nome_do_que_faz() -> void:
	var a := await _abrir("covas_dos_rocadores")
	igual(j.uso_aqui(), "", "longe do cruzeiro")
	j.levar_para(a.ponto("usar"))
	igual(j.uso_aqui(), "Tocar", "no cruzeiro")
	j.comecou = false
	igual(j.uso_aqui(), "", "antes do primeiro lacaio")
	await _fechar()


func teste_sair_zera_sem_castigo_e_volta_em_20_s() -> void:
	var a := await _abrir("covas_dos_rocadores") as AtividadeCovas
	j.levar_para(a.ponto("usar"))
	await _usar()
	confere(a.andando(), "não começou")
	j.levar_para(a.centro + Vector3(0, 0, 13))
	await _passos(3)
	igual(a.estado, Atividade.Estado.FECHADA, "estado ao sair")
	confere(a.espera > 19.0 and a.espera <= 20.0, "espera %.1f" % a.espera)
	igual(j.camponeses.size(), 0, "gente chamada por sair")
	a.espera = 0.05
	await _passos(6)
	igual(a.estado, Atividade.Estado.LIVRE, "abre de novo")
	await _fechar()


func teste_so_a_primeira_vez_da_experiencia() -> void:
	var a := await _abrir("carvoaria_do_cepo") as AtividadeCarvoaria
	var antes := j.heroi.xp
	var bolsa := j.despojos.no_chao.size() + j.heroi.bolsa.size()
	a.comecar()
	a.acabar()
	igual(j.heroi.xp - antes, 25, "experiência do lugar")
	igual(j.despojos.no_chao.size() + j.heroi.bolsa.size(), bolsa + 1, "peça de quem esgota")
	igual(j.usados, ["carvoaria_do_cepo"] as Array, "feito")
	a.estado = Atividade.Estado.ANDANDO
	a.acabar()
	igual(j.heroi.xp - antes, 25, "experiência na segunda vez")
	igual(j.despojos.no_chao.size() + j.heroi.bolsa.size(), bolsa + 1, "a peça só sai uma vez")
	await _fechar()


func teste_forca_dos_guardas_sobe_com_as_conquistas() -> void:
	var a := await _abrir("covas_dos_rocadores")
	igual(a.chamar(2, 14.0).forca, 0, "sem conquista")
	_esfriar(a)
	igual(a.chamar(2, 14.0).forca, 1, "com uma")
	await _fechar()


func teste_nunca_mais_inimigos_que_o_teto() -> void:
	var a := await _abrir("carvoaria_do_cepo", 3)
	for i in 4:
		a.chamar(3, 16.0)
	a.comecar()
	var mais := 0
	for i in 600:
		await get_tree().physics_frame
		j.frade.vida = 100
		mais = maxi(mais, j.camponeses.size())
	confere(mais >= 5 and mais <= j.teto_de_vivos(), "inimigos em cena: %d" % mais)
	await _fechar()


# --- covas ---

func _pisar_na_ordem(a: AtividadeCovas) -> void:
	await _ate(func() -> bool: return a.passo_de == AtividadeCovas.Passo.PISA or not a.andando(), 8.0)
	for k in a.ordem.duplicate():
		await _andar(a.ponto("cova", k), 1.0, 0.7)
		await _passos(2)
		await _andar(a.centro + (a.ponto("cova", k) - a.centro) * 0.45, 1.0, 0.5)


func teste_covas_na_ordem_erguem_um_de_elite() -> void:
	var a := await _abrir("covas_dos_rocadores", 7) as AtividadeCovas
	j.levar_para(a.ponto("usar"))
	await _usar()
	for r in 3:
		igual(a.ordem.size(), [3, 4, 5][r], "covas na rodada %d" % r)
		var rodada := a.rodada
		await _pisar_na_ordem(a)
		await _ate(func() -> bool: return a.rodada > rodada or not a.andando(), 3.0)
	igual(a.erros, 0, "erros")
	igual(a.estado, Atividade.Estado.FEITA, "feita")
	igual(j.camponeses.size(), 0, "ninguém precisou morrer")
	await _ate(func() -> bool: return j.lacaios.any(func(l: Lacaio) -> bool: return l.elite and l.pronto), 5.0)
	igual(j.lacaios.filter(func(l: Lacaio) -> bool: return l.elite).size(), 1, "de elite")
	igual(j.contas(), 7, "contas cheias: tomou o lugar de um comum")
	await _fechar()


func teste_covas_erro_chama_dois_e_tres_fecham() -> void:
	var a := await _abrir("covas_dos_rocadores") as AtividadeCovas
	j.levar_para(a.ponto("usar"))
	await _usar()
	for e in 3:
		await _ate(func() -> bool: return a.passo_de == AtividadeCovas.Passo.PISA, 8.0)
		_sozinho()
		j.sem_luta = 9.0
		var errada := range(7).filter(func(k: int) -> bool: return k not in a.ordem)[0] as int
		j.frade.position = a.ponto("cova", errada)
		await _passos(2)
		if e < 2:
			igual(a.chamados.map(func(b: Bando) -> int: return b.membros.size()), [2], "vieram no erro %d" % (e + 1))
			j.frade.position = a.ponto("usar")
			await _passos(2)
	igual(a.estado, Atividade.Estado.FECHADA, "três erros")
	confere(absf(a.espera - 240.0) < 1.0, "fecha por %.0f s" % a.espera)
	igual(j.usados.size(), 0, "sem prêmio")
	await _fechar()


func teste_covas_na_luta_o_passo_errado_nao_conta() -> void:
	var a := await _abrir("covas_dos_rocadores") as AtividadeCovas
	j.levar_para(a.ponto("usar"))
	await _usar()
	await _ate(func() -> bool: return a.passo_de == AtividadeCovas.Passo.PISA, 8.0)
	var falta := a.relogio_s
	var errada := range(7).filter(func(k: int) -> bool: return k not in a.ordem)[0] as int
	for i in 30:
		j.sem_luta = 0.0
		j.frade.position = a.ponto("cova", errada)
		await get_tree().physics_frame
	igual(a.erros, 0, "erro durante a luta")
	igual(a.relogio_s, falta, "o relógio espera a luta")
	await _fechar()


func teste_covas_com_dois_de_elite_dao_peca() -> void:
	var a := await _abrir("covas_dos_rocadores")
	for i in 2:
		j.nascer_do_marco(j.frade.position + Vector3(i, 0, 1), true)
	var texto := j.despojos.dar(a.regra()["premio"], true)
	igual(j.lacaios.size(), 2, "não ergueu um terceiro")
	igual(j.despojos.no_chao.size() + j.heroi.bolsa.size(), 1, "peça no lugar: " + texto)
	await _fechar()


# --- carvoaria ---

func teste_forno_passa_do_maximo_e_sair_interrompe_as_ondas() -> void:
	var a := await _abrir("carvoaria_do_cepo") as AtividadeCarvoaria
	j.levar_para(a.ponto("usar"))
	igual(j.uso_aqui(), "Aquecer", "botão")
	await _usar()
	await _ate(func() -> bool: return a.tempo >= 6.0, 8.0)
	confere(absf((j.frade as Frade).escudo - 12.0) <= 2.0, "escudo %.0f aos 6 s" % (j.frade as Frade).escudo)
	igual(j.frade.vida, j.frade.vida_maxima, "o forno não cura")
	igual(a._onda, 1, "ondas em 6 s")
	j.levar_para(a.centro + Vector3(0, 0, 11))
	await _passos(100)
	confere(not a.andando(), "continuou longe do forno")
	var membros := a.chamados.reduce(func(s: int, b: Bando) -> int: return s + b.membros.size(), 0) as int
	await _passos(60 * 6)
	confere(a._onda == 1 and membros <= 2, "mais ondas depois de sair: %d, %d" % [a._onda, membros])
	confere(a.espera > 280.0, "o forno descansa: %.0f" % a.espera)
	igual(j.usados.size(), 0, "sem esgotar não há peça")
	await _fechar()


func teste_escudo_tem_teto_apanha_primeiro_e_acaba() -> void:
	var a := await _abrir("carvoaria_do_cepo")
	var f := j.frade as Frade
	var teto := float(a.regra()["escudo_maximo"])
	f.vida = 50
	for i in 200:
		f.ganhar_escudo(1.0, teto, 3.0)
	igual([f.vida, f.escudo], [50, 40.0], "teto, e a vida não mexe")
	f._imune = 0.0
	f.apanhar(30, null)
	igual([f.vida, f.escudo], [50, 10.0], "o golpe tira do escudo")
	f._imune = 0.0
	f.apanhar(30, null)
	igual([f.vida, f.escudo], [30, 0.0], "e o que passa tira da vida")
	f.ganhar_escudo(20.0, teto, 3.0)
	await _passos(60 * 3 + 5)
	igual(f.escudo, 0.0, "acabou o tempo")
	await _fechar()


func teste_forno_frio_da_metade_e_ninguem_vem() -> void:
	var a := await _abrir("carvoaria_do_cepo") as AtividadeCarvoaria
	_esfriar(a)
	j.levar_para(a.ponto("usar"))
	await _usar()
	await _ate(func() -> bool: return a.tempo >= 11.0, 14.0)
	igual(a.chamados.size(), 0, "ondas no frio")
	confere(absi(a.ganho - 11) <= 1, "ganhou %d em 11 s" % a.ganho)
	await _fechar()


# --- anta ---

func teste_anta_nao_abre_com_dois_e_abre_com_tres() -> void:
	var a := await _abrir("anta_da_moura", 3) as AtividadeAnta
	j.levar_para(a.ponto("usar"))
	igual(j.uso_aqui(), "Abrir", "na boca")
	await _usar()
	confere(not a.aberta and a.faltam() == 3, "abriu sem ninguém")
	for i in 3:
		j.levar_para(a.ponto("laje", i))
		igual(j.uso_aqui(), "Deixar", "na laje %d" % i)
		await _usar()
		_afastar(a)
		igual(a.postos.size(), i + 1, "lajes com lacaio")
		if i == 1:
			await _passos(200)
			confere(not a.aberta, "abriu com 2")
	confere(await _ate(func() -> bool: return a.aberta, 6.0), "não abriu com 3")
	igual(a.chamados.size(), 1, "veio um grupo")
	var n: int = a.chamados[0].membros.size()
	confere(n >= 3 and n <= 4, "grupo de %d" % n)
	await _fechar()


func teste_anta_fria_basta_dois() -> void:
	var a := await _abrir("anta_da_moura", 2) as AtividadeAnta
	_esfriar(a)
	for i in 2:
		j.levar_para(a.ponto("laje", i))
		await _usar()
	confere(await _ate(func() -> bool: return a.aberta, 6.0), "fria, não abriu com 2")
	await _fechar()


func teste_anta_espera_tres_segundos_e_nunca_prende() -> void:
	var a := await _abrir("anta_da_moura", 3) as AtividadeAnta
	for i in 3:
		j.levar_para(a.ponto("laje", i))
		await _usar()
	await _ate(func() -> bool: return a.aberta, 6.0)
	a.pisadas.clear()
	j.levar_para(a.ponto("usar"))
	a.postos[0].morrer()
	await _passos(120)
	confere(a.aberta, "fechou antes dos 3 s")
	await _passos(90)
	confere(not a.aberta and j.terreno.fechadas.has(a.porta()), "não fechou depois de 3 s")
	# por dentro: solta tudo e ela continua aberta
	a.abrir()
	j.frade.position = a.ponto("dentro")
	for l: Lacaio in a.postos.values():
		l.morrer()
	await _passos(300)
	confere(a.aberta and not j.terreno.fechadas.has(a.porta()), "prendeu o Venâncio dentro")
	igual(j.uso_aqui(), "Pegar", "lá dentro")
	j.levar_para(a.centro + Vector3(0, 0, 14))
	await _passos(3)
	confere(not a.aberta, "ele longe, a pedra assenta")
	await _fechar()


func teste_anta_corredor_se_atravessa_so_com_a_pedra_em_baixo() -> void:
	var a := await _abrir("anta_da_moura") as AtividadeAnta
	var andar := func() -> float:
		j.levar_para(a.ponto("usar"))
		for i in 150:
			j.frade.direcao = (a.ponto("dentro") - j.frade.position).normalized()
			await get_tree().physics_frame
		j.frade.direcao = Vector3.ZERO
		return j.frade.position.distance_to(a.ponto("dentro"))
	var fechada: float = await andar.call()
	confere(fechada > 2.5, "passou pela pedra fechada: %.1f" % fechada)
	j.terreno.abrir(a.porta())
	var aberta: float = await andar.call()
	confere(aberta < 0.6, "não entrou com ela aberta: %.1f" % aberta)
	await _fechar()


func teste_anta_vao_nos_lacaios_das_lajes_e_soltam_no_fim() -> void:
	var a := await _abrir("anta_da_moura", 4) as AtividadeAnta
	for i in 3:
		j.levar_para(a.ponto("laje", i))
		await _usar()
	await _ate(func() -> bool: return a.aberta, 6.0)
	await _ate(func() -> bool: return not j.camponeses.is_empty() and (j.camponeses[0] as Campones).prefere.size() == 3, 8.0)
	igual((j.camponeses[0] as Campones).prefere.size(), 3, "quem veio quer os das lajes")
	j.frade.position = a.ponto("dentro")
	await _usar()
	igual(a.estado, Atividade.Estado.FEITA, "pegou")
	confere(j.lacaios.all(func(l: Lacaio) -> bool: return l.posto == Vector3.INF), "alguém ficou na laje")
	confere(a.aberta, "a pedra fica aberta")
	await _fechar()


## Medido: a pedra assentou com dois lacaios no corredor; um era o da laje, e a anta nunca mais abria.
func teste_anta_nao_prende_lacaio_no_corredor() -> void:
	var a := await _abrir("anta_da_moura", 4) as AtividadeAnta
	for i in 3:
		j.levar_para(a.ponto("laje", i))
		await _usar()
	await _ate(func() -> bool: return a.aberta, 6.0)
	_sozinho()
	a.pisadas.clear()
	j.levar_para(a.ponto("usar"))
	var livre := j.lacaios.filter(func(l: Lacaio) -> bool: return l.posto == Vector3.INF)[0] as Lacaio
	livre.position = a.ponto("dentro").lerp(a.ponto("usar"), 0.55)
	(a.postos[0] as Lacaio).posto = Vector3.INF
	a.postos.erase(0)
	await _passos(30)
	livre.position = a.ponto("dentro").lerp(a.ponto("usar"), 0.55)
	confere(await _ate(func() -> bool: return not a.aberta, 12.0), "não fechou nem com o corredor vazio")
	confere(j.lacaios.all(func(l: Lacaio) -> bool: return not a.no_corredor(l.position)), "ficou lacaio atrás da pedra")
	# e quem está dentro quando o Venâncio some sai também
	a.abrir()
	livre.position = a.ponto("dentro")
	a.zerar()
	confere(not a.aberta and not a.no_corredor(livre.position), "preso depois de ele ir embora")
	await _fechar()


# --- ermida ---

func teste_ermida_lacaio_nao_entra_e_vida_para_em_um() -> void:
	var a := await _abrir("ermida_da_charneca", 7) as AtividadeErmida
	a.guarda = Bando.novo(j, "ninguem", Vector2.ZERO, 0)
	a.guarda.fase = Bando.Fase.VENCIDO
	j.frade.vida = 6
	await _andar(a.ponto("usar"))
	var menor := 99.0
	for i in 60 * 6:
		await get_tree().physics_frame
		for l in j.lacaios:
			menor = minf(menor, l.position.distance_to(a.centro))
	confere(menor >= a.raio - 0.05, "um lacaio entrou: a %.2f m do meio" % menor)
	igual(j.frade.vida, 1, "vida de quem fica lá")
	confere(j.frade.vivo(), "o lugar o matou")
	igual(j.lacaios.size(), 7, "os lacaios continuam lá fora")
	await _fechar()


func teste_ermida_fria_entra_com_todos_e_nao_perde_vida() -> void:
	var a := await _abrir("ermida_da_charneca", 3)
	_esfriar(a)
	j.frade.vida = 50
	await _andar(a.ponto("usar"))
	await _passos(120)
	igual(j.frade.vida, 50, "vida")
	confere(j.lacaios.any(func(l: Lacaio) -> bool: return l.position.distance_to(a.centro) < 7.0), "o exército ficou fora")
	await _fechar()


func teste_ermida_cinco_velas_a_tempo_dao_vida_maxima() -> void:
	var a := await _abrir("ermida_da_charneca") as AtividadeErmida
	a.guarda = Bando.novo(j, "ninguem", Vector2.ZERO, 0)
	a.guarda.fase = Bando.Fase.VENCIDO
	var antes := j.heroi.vida_maxima()
	for i in 5:
		await _andar(a.ponto("vela", i), 1.0, 1.3)
		igual(j.uso_aqui(), "Apagar", "vela %d" % i)
		await _usar()
	igual(a.estado, Atividade.Estado.FEITA, "andando de verdade dá tempo")
	igual(j.heroi.vida_maxima(), antes + 5, "vida máxima")
	await _fechar()


func teste_ermida_vela_reacende_em_12_s() -> void:
	var a := await _abrir("ermida_da_charneca") as AtividadeErmida
	j.levar_para(a.ponto("vela", 0))
	await _usar()
	igual(a.acesas(), 4, "acesas")
	a.guarda = null
	await _passos(60 * 11)
	igual(a.acesas(), 4, "aos 11 s")
	await _passos(90)
	igual(a.acesas(), 5, "aos 12,5 s")
	await _fechar()


# --- arraial ---

func teste_arraial_devagar_ninguem_acorda() -> void:
	var a := await _abrir("arraial_da_vigia", 7) as AtividadeArraial
	await _ate(func() -> bool: return a.ronda and a.ronda.fase == Bando.Fase.DORMINDO, 4.0)
	# a ronda está na outra ponta: ele entra por onde ela não olha
	a.ronda.rota = PackedVector2Array([a.ronda.rota[4], a.ronda.rota[5]])
	a.ronda._passo_da_ronda = 0
	a.ronda.vivos[0].position = Regiao.em3(a.ronda.rota[0])
	j.levar_para(Regiao.em3(Planta.para_fora(a.local, Vector2(11.5, -1.0))))
	await _andar(a.ponto("bau"), 0.3, 1.2, 60.0)
	confere(a.andando() and not a.acordou, "acordaram no caminho (ruído %.0f)" % a.ruido)
	confere(j.lacaios.all(func(l: Lacaio) -> bool: return l.position.distance_to(a.centro) >= a.raio - 0.05), "um lacaio entrou")
	igual(j.uso_aqui(), "Abrir", "no baú")
	(j.frade as Frade).pedir("usar")
	await _passos(150)
	confere(a.andando(), "o baú abre em 3 s, não antes")
	await _ate(func() -> bool: return not a.andando(), 2.0)
	igual(a.estado, Atividade.Estado.FEITA, "abriu")
	confere(not a.parados.fase == Bando.Fase.ACORDADO, "acordaram no baú")
	var peca: Dictionary = (j.heroi.bolsa + j.despojos.no_chao.map(func(n: Dictionary) -> Dictionary: return n["item"]))[0]
	confere(peca["raridade"] in ["raro", "lendario"], "peça %s" % peca["raridade"])
	await _andar(Regiao.em3(Planta.para_fora(a.local, Vector2(11.5, -1.0))), 0.3, 0.5, 60.0)  # sai por onde entrou
	confere(not a.parados or a.parados.fase != Bando.Fase.ACORDADO, "acordaram na saída")
	await _fechar()


func teste_arraial_correr_acorda_e_a_peca_vale_menos() -> void:
	var a := await _abrir("arraial_da_vigia", 7) as AtividadeArraial
	await _ate(func() -> bool: return a.parados and a.parados.fase == Bando.Fase.DORMINDO, 4.0)
	var quantos := a.parados.restam() + a.ronda.restam()
	confere(quantos >= 4 and quantos <= 5, "vigias: %d" % quantos)
	for i in 60 * 9:
		j.frade.direcao = Vector3(sin(i * 0.05), 0, cos(i * 0.05))
		if j.frade.position.distance_to(a.centro) > 6.5:
			j.frade.direcao = (a.centro - j.frade.position).normalized()
		await get_tree().physics_frame
		if a.acordou:
			break
	confere(a.acordou, "correr não acordou (ruído %.0f)" % a.ruido)
	igual(a.regra()["premio"]["raridade_minima"], "magico", "prêmio de quem acorda")
	confere(a.parados.fase == Bando.Fase.ACORDADO and a.ronda.fase == Bando.Fase.ACORDADO, "nem todos acordaram")
	await _fechar()


func teste_arraial_o_olhar_da_ronda_acorda() -> void:
	var a := await _abrir("arraial_da_vigia") as AtividadeArraial
	await _ate(func() -> bool: return a.ronda and a.ronda.fase == Bando.Fase.DORMINDO, 4.0)
	a.ronda.rota = PackedVector2Array()
	var q := a.olho()
	a.parados.acorda_a = 0.0  # aqui só o olhar conta
	q.passeio = Vector3.INF
	q.olhar_para(a.centro)
	await _passos(2)
	j.frade.position = j.terreno.limitar(q.position, q.position + q.global_basis.z * 3.0, 0.3)
	await _passos(5)
	confere(a.visto(), "3 m na frente e não viu: a %.1f m, %.2f" % [q.distancia(j.frade), (j.frade.position - q.position).normalized().dot(q.global_basis.z)])
	j.frade.position = j.terreno.limitar(q.position, q.position - q.global_basis.z * 3.0, 0.3)
	confere(not a.visto(), "viu pelas costas")
	j.frade.position = j.terreno.limitar(q.position, q.position + q.global_basis.z * 3.0, 0.3)
	a.ruido = 0.0
	await _ate(func() -> bool: return a.acordou, 3.0)
	confere(a.acordou, "olhou 3 s e não acordou")
	await _fechar()


func teste_arraial_frio_tem_dois() -> void:
	var a := await _abrir("arraial_da_vigia") as AtividadeArraial
	_esfriar(a)
	a.parados = null
	await _ate(func() -> bool: return a.parados != null, 2.0)
	igual(a.parados.membros.size(), 2, "vigias no frio")
	igual(a.ronda, null, "ronda no frio")
	await _fechar()


# --- pedreira ---

func teste_pedreira_pedra_cai_onde_ele_estava() -> void:
	var a := await _abrir("pedreira_da_ponte") as AtividadePedreira
	j.levar_para(a.ponto("usar"))
	await _passos(3)
	confere(await _ate(func() -> bool: return not a.pedra.is_empty(), 4.0), "nenhuma pedra")
	var onde: Vector3 = a.pedra["c"]
	confere(onde.distance_to(j.frade.position) < 0.1, "não mirou nele")
	j.frade.position = onde + Vector3(2.6, 0, 0)
	var antes := j.frade.vida
	await _ate(func() -> bool: return a.pedra.is_empty(), 2.0)
	igual(j.frade.vida, antes, "saiu a tempo")
	await _ate(func() -> bool: return not a.pedra.is_empty(), 4.0)
	await _ate(func() -> bool: return a.pedra.is_empty(), 2.0)
	igual(antes - j.frade.vida, 15, "ficou debaixo")
	await _fechar()


func teste_pedreira_seis_pedras_nos_veios_dao_arma() -> void:
	var a := await _abrir("pedreira_da_ponte") as AtividadePedreira
	j.levar_para(a.centro)
	await _passos(3)
	for i in 3:
		var v := a.ponto("veio", i)
		var pe := j.terreno.limitar(a.centro, v + (a.centro - v).normalized() * 1.5, 0.3)
		for k in 2:
			j.frade.position = pe
			await _ate(func() -> bool: return not a.pedra.is_empty() or not a.andando(), 5.0)
			j.frade.position = a.centro
			await _ate(func() -> bool: return a.pedra.is_empty(), 2.0)
			j.frade.vida = 100
		if i == 0:
			igual(a.restam, [0, 2, 2] as Array[int], "primeiro veio")
			igual(a.chamados.size(), 1, "guardas no primeiro veio")
	igual(a.estado, Atividade.Estado.FEITA, "três veios")
	var pecas: Array = j.heroi.bolsa + j.despojos.no_chao.map(func(n: Dictionary) -> Dictionary: return n["item"])
	confere(pecas.any(func(p: Dictionary) -> bool: return p["encaixe"] == "arma" and p["raridade"] != "comum"), "sem arma: %s" % [pecas])
	await _fechar()


func teste_pedra_fere_inimigo_e_lacaio_parado_sai_de_baixo() -> void:
	var a := await _abrir("pedreira_da_ponte", 3) as AtividadePedreira
	j.levar_para(a.ponto("usar"))
	var c := Campones.novo(j, "cepo", j.frade.position + Vector3(1.2, 0, 0))
	j.receber_campones(c)
	c.parado = true
	await _ate(func() -> bool: return not a.pedra.is_empty(), 4.0)
	await _ate(func() -> bool: return a.pedra.is_empty(), 2.0)
	igual(c.vida_maxima - c.vida, 40, "dano no inimigo")
	await _fechar()


# --- moinho ---

func _girar(a: AtividadeMoinho) -> void:
	j.levar_para(a.ponto("usar"))
	a.comecar()
	a.comporta = 0.0
	j.sem_luta = 9.0


func _bater_em(a: AtividadeMoinho, parte: float) -> void:
	await _ate(func() -> bool: return not j.frade.preso() and absf(a.volta - parte) < 0.02, 4.0)
	(j.frade as Frade)._entre_golpes = 0.0
	(j.frade as Frade).pedir("atacar")
	await _passos(3)


func teste_moinho_os_lacaios_abrem_a_comporta() -> void:
	var a := await _abrir("moinho_do_passadico", 5) as AtividadeMoinho
	j.levar_para(j.terreno.limitar(a.centro, a.ponto("comporta") + Vector3(-1.5, 0, 1.0), 0.3))
	confere(await _ate(func() -> bool: return a.girando(), 20.0), "a comporta não abriu: %.0f" % a.comporta)
	await _fechar()


func teste_moinho_tres_no_compasso_dao_o_gume() -> void:
	var a := await _abrir("moinho_do_passadico", 1) as AtividadeMoinho
	_girar(a)
	var antes: float = (j.lacaios[0] as Lacaio).dano_exato()
	for i in 3:
		igual(a.seguidas, i, "seguidas")
		await _bater_em(a, 0.0)
	igual(a.estado, Atividade.Estado.FECHADA, "repete depois")
	confere(a.espera > 299.0, "em %.0f s" % a.espera)
	confere(absf((j.lacaios[0] as Lacaio).dano_exato() - antes * 1.2) < 0.01 and j.gume_s > 179.0, "gume %.1f por %.0f s" % [j.gume_pct, j.gume_s])
	await _fechar()


func teste_moinho_erro_volta_ao_comeco_e_tres_trazem_um() -> void:
	var a := await _abrir("moinho_do_passadico") as AtividadeMoinho
	_girar(a)
	await _bater_em(a, 0.0)
	igual(a.seguidas, 1, "uma certa")
	await _bater_em(a, 0.5)
	igual(a.seguidas, 0, "errou: do começo")
	for i in 2:
		await _bater_em(a, 0.5)
	igual(a.chamados.map(func(b: Bando) -> int: return b.membros.size()), [1], "o moleiro")
	confere(a.andando(), "o erro não fecha o moinho")
	await _fechar()


# --- frio e guardar ---

## Critério 7: tomar a cidade dona muda a regra de todos.
func teste_cidade_tomada_muda_a_regra() -> void:
	await _abrir("covas_dos_rocadores")
	for a in j.atividades.todas:
		var antes := JSON.stringify(a.local["regra"])
		_esfriar(a)
		confere(a.frio() and JSON.stringify(a.regra()) != antes, "%s igual no frio" % a.id)
	await _fechar()


func teste_salva_feitos_espera_gume_escudo_e_elite() -> void:
	var a := await _abrir("ermida_da_charneca", 1)
	a.comecar()
	a.acabar()
	(j.atividades.de("anta_da_moura") as AtividadeAnta).acabar()
	var f := j.atividades.de("carvoaria_do_cepo")
	f.comecar()
	f.zerar(300.0)
	j.dar_gume(20.0, 100.0)
	j.nascer_do_marco(j.frade.position, true)
	(j.frade as Frade).mudar_vida(999)
	(j.frade as Frade).ganhar_escudo(30.0, 40.0, 60.0)
	var d: Dictionary = JSON.parse_string(JSON.stringify(j.to_dict()))
	var maximo := j.heroi.vida_maxima()
	await _fechar()
	j = Jornada.nova({"regiao": _regiao, "cenario": false, "salvo": d})
	add_child(j)
	await _passos(2)
	igual(j.atividades.de("ermida_da_charneca").estado, Atividade.Estado.FEITA, "ermida")
	confere(not j.terreno.fechadas.has("anta_da_moura_porta"), "a pedra da anta continua aberta")
	confere(absf(j.atividades.de("carvoaria_do_cepo").espera - 300.0) < 1.0, "o forno ainda descansa")
	confere(absf(j.gume_s - 100.0) < 1.0 and j.gume_pct == 20.0, "gume %.0f" % j.gume_s)
	igual(j.heroi.vida_maxima(), maximo, "vida máxima")
	igual(roundi((j.frade as Frade).escudo), 30, "escudo")
	igual(j.lacaios.filter(func(l: Lacaio) -> bool: return l.elite).size(), 1, "elite")
	await _fechar()


## Quem já tinha usado lugares na versão anterior não perde nem ganha de novo.
func teste_save_antigo_abre_com_os_lugares_feitos() -> void:
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://testes/salvo_v2_vale_zerado.json"))
	d["usados"] = ["covas_dos_rocadores", "moinho_do_passadico"]
	confere(not d.has("lugares"), "o save de teste já é novo")
	await _abrir("covas_dos_rocadores", 0, {"salvo": d})
	igual(j.atividades.de("covas_dos_rocadores").estado, Atividade.Estado.FEITA, "covas")
	igual(j.atividades.de("moinho_do_passadico").estado, Atividade.Estado.LIVRE, "o moinho repete")
	igual(j.atividades.de("arraial_da_vigia").estado, Atividade.Estado.LIVRE, "arraial por fazer")
	await _fechar()


func teste_morrer_no_lugar_poe_tudo_no_comeco() -> void:
	var a := await _abrir("ermida_da_charneca") as AtividadeErmida
	await _andar(a.ponto("vela", 0), 1.0, 1.3)
	await _usar()
	confere(a.andando(), "começou")
	j.frade.apanhar(9999, null)
	confere(await _ate(func() -> bool: return j.frade.vivo() and not j.acabou(), 5.0), "não voltou")
	igual(a.acesas(), 5, "velas")
	igual(j.camponeses.size(), 0, "guarda em cena longe dali")
	confere(not a.andando(), "atividade continuou")
	await _fechar()


# --- na tela ---

func _tela() -> Array:
	var hud := Hud.new()
	var falas := Conselhos.new()
	add_child(hud)
	add_child(falas)
	falas.jornada = j
	falas.hud = hud
	hud.convite.jornada = j
	return [hud, falas]


func _fechar_tela(t: Array) -> void:
	for no: Node in t:
		no.queue_free()
	await _fechar()


## Cada tipo com atividade tem frase, explicação e prêmio, e todas as letras passam pela tela de carregamento.
func teste_todo_lugar_tem_texto_e_as_letras_sao_ensaiadas() -> void:
	await _abrir("covas_dos_rocadores")
	igual(j.atividades.todas.size(), 7, "atividades no vale")
	var ensaiadas := "".join(Conselhos.frases())
	for a in j.atividades.todas:
		var t: Dictionary = TextosDosLugares.TEXTOS.get(a.local["tipo"], {})
		igual(t.size(), 4, "textos de %s" % a.id)
		for texto: String in [t["primeira"], t["mapa"], t["premio"]] + [a.frase(), a.local["nome"]] + (TextosDosLugares.no_mapa(a, false)["linhas"] as Array) + TextosDosLugares.ganha(a.local["tipo"]).map(func(g: Array) -> String: return g[1]):
			for i in texto.length():
				confere(ensaiadas.contains(texto[i]), "%s: a letra '%s' não foi ensaiada" % [a.id, texto[i]])
	await _fechar()


func teste_primeira_vez_explica_o_lugar_e_so_uma_vez() -> void:
	var a := await _abrir("anta_da_moura")  # sem gente à porta: em luta, conselho espera
	j.levar_para(a.centro + (j.frade.position - a.centro).normalized() * 60.0)
	var t := _tela()
	var falas := t[1] as Conselhos
	for k: String in Conselhos.TEXTOS.keys() + (Classe.atual()["cara"]["conselhos"] as Dictionary).keys():
		falas.vistos.append(k)
	await _passos(40)
	j.levar_para(_fora(a, a.raio + 2.0))
	var diz: String = TextosDosLugares.TEXTOS["anta"]["primeira"]
	confere(await _ate(func() -> bool: return (t[0] as Hud).conselho() == diz, 14.0), "na tela: '%s'" % (t[0] as Hud).conselho())
	igual(falas.vistos.count("lugar_anta"), 1, "uma vez só")
	await _fechar_tela(t)


## O conselho da lenha das cidades não serve para a comporta.
func teste_a_comporta_nao_fala_de_lenha() -> void:
	var a := await _abrir("moinho_do_passadico", 1)
	j.levar_para(j.terreno.limitar(a.centro, a.ponto("comporta") + Vector3(-1.5, 0, 1.0), 0.3))
	var t := _tela()
	await _passos(60)
	var falas := t[1] as Conselhos
	confere(not falas.vistos.has("tranqueira") and "tranqueira" not in falas._fila, "falou da lenha")
	await _fechar_tela(t)


## O mapa distingue por fazer, fechado e feito, e diz o prêmio.
func teste_o_mapa_diz_o_que_falta() -> void:
	var a := await _abrir("ermida_da_charneca")
	igual(TextosDosLugares.no_mapa(a, false)["estado"], "Por fazer", "por fazer")
	igual(TextosDosLugares.no_mapa(a, false)["ganha"][0][1], "+5 de vida para sempre", "prêmio")
	a.comecar()
	a.zerar(65.0)
	confere("Abre de novo em 1:05." in TextosDosLugares.no_mapa(a, false)["linhas"], "relógio")
	a.acabar()
	igual([TextosDosLugares.no_mapa(a, true)["estado"], TextosDosLugares.no_mapa(a, true)["ganha"]], ["Feito", []], "feito")
	await _fechar()
