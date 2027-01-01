extends CasoDeJornada
## A Galeria da Pedreira (masmorras.md, fatia 1): o terreno à parte, as salas, cair, sair, continuar, e o vale igual no fim.

var m: Masmorra


## Nível 10, três cidades dele ou nenhuma, já lá dentro. O herói não cai, para se ver a regra e não a luta.
func _na_galeria(com := {}) -> void:
	await _abrir(com)
	if com.get("vale", true):
		await vale_todo()
	else:
		j.heroi.nivel = 10
		await _exercito(3)
	m = j.atividades.masmorra
	(j.frade as Frade).protegido = true
	j._entrar_na_masmorra()
	await _passos(2)


func _matar(quais: Array) -> void:
	for c: Campones in quais:
		for i in 30:
			if not is_instance_valid(c) or not c.vivo():
				break
			c.apanhar(9999999, j.frade)
			await _passos(1)


func _pisar_a_sala() -> void:
	j.frade.position = m.entra()
	await _passos(3)


## Limpa a sala em que está, matando só quem chega ao pé dele: quem fica preso atrás de uma parede nota-se.
func _limpar_a_sala(limite := 140.0) -> bool:
	var qual := m.sala
	for i in roundi(limite * 60.0):
		if not m.andando() or m.sala != qual or m.fase == Masmorra.Fase.VITORIA:
			return true
		if i % 20 == 10 and m.agora:  # o que a sala pede
			if m.agora is SalaDoPaiol:
				var q := m.tranqueira(j.frade.position, INF)
				if not q.is_empty():
					m.ferir(q["id"], 200)
			elif m.agora is SalaDasVelas and not (m.agora as SalaDasVelas).postas() == 3:
				j.frade.position = m.alvo() * Vector3(1, 0, 1) + Vector3(0, 0, 1.0)
		await _matar(j.camponeses.filter(func(c: Campones) -> bool: return c.na_luta() and c.distancia(j.frade) < (7.0 if c.tipo != "garca" else 14.0) and j.terreno.em_reta(j.frade.position, c.position)).slice(0, 3))
		if i % 60 == 0:
			j.frade.position = m.centro_da_sala()
		if i % 30 == 0:  # quem dorme percebe
			for b in m.bandos():
				if b.fase == Bando.Fase.DORMINDO:
					b.perceber(true)
		await _passos(1)
	return false


# --- o terreno ---

func teste_terreno_longe_da_origem_e_o_mesmo() -> void:
	var de := Vector2(600, -40)
	var aqui := TerrenoMundo.new(Vector2(40, 40))
	var la := TerrenoMundo.new(Vector2(40, 40), de)
	for t: Array in [[aqui, Vector2.ZERO], [la, de]]:
		(t[0] as TerrenoMundo).por_caixa((t[1] as Vector2) + Vector2(20, -20), Vector2(6, 1), 0.3)
		(t[0] as TerrenoMundo).por_redondo((t[1] as Vector2) + Vector2(10, -28), 2.0)
		(t[0] as TerrenoMundo).por_tranqueira("porta", (t[1] as Vector2) + Vector2(30, -12), Vector2(3, 0.5), 0.0)
		(t[0] as TerrenoMundo).pronto()
	confere(range(aqui.folgas.size()).all(func(i: int) -> bool: return absf(aqui.folgas[i] - la.folgas[i]) < 0.001), "as folgas são as mesmas")
	var d := Vector3(de.x, 0, de.y)
	var s := RandomNumberGenerator.new()
	s.seed = 3
	var iguais := true
	for i in 300:
		var p := Vector3(s.randf_range(-2, 42), 0, s.randf_range(-42, 2))
		var q := Vector3(s.randf_range(3, 37), 0, s.randf_range(-37, -3))
		iguais = iguais and aqui.limitar(q, p, 0.3).distance_to(la.limitar(q + d, p + d, 0.3) - d) < 0.01 and aqui.livre(p) == la.livre(p + d) \
			and aqui.em_reta(q, p) == la.em_reta(q + d, p + d) and absf(aqui.folga(p) - la.folga(p + d)) < 0.01 and aqui.rumo(q, p).distance_to(la.rumo(q + d, p + d) - d) < 0.01
	confere(iguais, "limitar, livre, em_reta, folga e rumo respondem o mesmo")
	confere(aqui.caminho(Vector3(5, 0, -5), Vector3(35, 0, -35)).size() == la.caminho(Vector3(5, 0, -5) + d, Vector3(35, 0, -35) + d).size(), "e o caminho também")
	la.fincar(1, [Vector3(5, 0, -5) + d] as Array[Vector3], 0.5)
	confere(la._tapadas.size() > 0, "a paliçada tapa células lá")


## As seis ordens, os dois lados e as duas listas: cabe-se, liga-se e ninguém nasce na parede.
func teste_planta_cabe_e_liga() -> void:
	for ordem in SorteDaMasmorra.ORDENS.size():
		for espelho: bool in [false, true]:
			_ver_a_planta(Galeria.cavar("galeria", Vector2(380, 240), 7 + ordem, {"ordem": ordem, "espelho": espelho, "listas": 31 if espelho else 0}))


func _ver_a_planta(g: Galeria) -> void:
	confere(g.origem.x >= 600.0 and is_zero_approx(fmod(g.origem.x, Regiao.BLOCO)), "longe do vale e a bater com os blocos: %s" % g.origem)
	for p in g.portas:
		if p["id"] != "sul_0":
			g.terreno.abrir(p["id"])
	var de: Vector3 = g.salas[0]["entra"]
	var marcas := g.terreno.alcance(de)
	for s in g.salas:
		confere(g.terreno.livre(s["entra"], 0.35), "à porta da sala %s cabe-se" % s["id"])
		confere(g.terreno.alcancado(marcas, s["entra"]), "chega-se à sala %s" % s["id"])
		for b: Vector3 in s["bocas"]:
			confere(g.terreno.livre(b, 0.45), "na boca da sala %s cabe gente" % s["id"])
			confere(g.terreno.alcancado(marcas, b), "da boca da sala %s chega-se a ela" % s["id"])
		var r: Rect2 = s["caixa"]
		var livres := 0
		var total := 0
		for x in range(1, int(r.size.x)):
			for y in range(1, int(r.size.y)):
				total += 1
				livres += int(g.terreno.livre(Regiao.em3(r.position + Vector2(x, y)), 0.3))
		confere(livres >= total * 0.7, "sala %s: %d%% livre" % [s["id"], 100 * livres / total])


# --- entrar, limpar, cair, sair ---

func teste_abre_no_nivel_seis() -> void:
	await _abrir()
	m = j.atividades.masmorra
	_exercito(1)
	j.heroi.nivel = 5
	confere(not m.aberta() and j.sem_masmorra() != "", "no nível 5 ainda não")
	j.heroi.nivel = 6
	j.levar_para(m.frente())
	await _passos(8)
	confere(m.na_boca() and j.uso_aqui() == m.dela()["botao"], "na boca o botão diz Galeria")
	confere(j.terreno.livre(m.frente(), 0.35), "diante da boca cabe-se")
	confere(j.jogar_masmorra(), "e entra-se")
	confere(await _ate(func() -> bool: return m.andando(), 4.0), "chegou lá dentro")
	confere(not j.viajar("mosteiro") and j.sem_viagem() != "", "lá dentro não se viaja")
	await _fechar()


func teste_entrar_limpar_e_o_vale_igual() -> void:
	await _abrir()
	await vale_todo()
	j.levar_para(j.atividades.masmorra.frente())  # chegar lá a pé levanta a névoa: isso é do caminho, não da galeria
	await _passos(4)
	var antes := j.regiao.assinatura()
	var conquistas := var_to_str(j.to_dict()["conquistas"])
	var mundo := var_to_str(j.to_dict()["mundo"])
	var postos := j.encontros.map(func(e: Dictionary) -> Array: return [(e["bando"] as Bando).posto, (e["bando"] as Bando).restam()])
	m = j.atividades.masmorra
	(j.frade as Frade).protegido = true
	var tropa := j.lacaios.size()
	j._entrar_na_masmorra()
	await _passos(2)
	confere(j.terreno != j.regiao.terreno and j.frade.terreno == j.terreno and j.cortejo.terreno == j.terreno, "o chão é o da galeria")
	confere(j.lacaios.size() == tropa and j.lacaios.all(func(l: Lacaio) -> bool: return l.terreno == j.terreno and l.position.distance_to(j.frade.position) < 12.0), "o exército veio inteiro")
	confere(j.frade.position.distance_to(m.entra()) < 1.5, "está à porta da sala 1")
	while m.andando():
		await _pisar_a_sala()
		var fora := j.camponeses.filter(func(c: Campones) -> bool: return not j.terreno.livre(c.position, 0.2))
		confere(fora.is_empty(), "ninguém dentro da parede na sala %d" % m.sala)
		if not await _limpar_a_sala():
			confere(false, "a sala %d não acabou: %s" % [m.sala, m.frase()])
			break
		if m.fase == Masmorra.Fase.VITORIA:
			await _ate(func() -> bool: return not m.andando(), 6.0)
	await _passos(4)
	confere(j.terreno == j.regiao.terreno and j.frade.terreno == j.terreno and j.lacaios.all(func(l: Lacaio) -> bool: return l.terreno == j.terreno), "voltaram todos ao chão do vale")
	confere(j.frade.position.distance_to(m.frente()) < 2.0, "à boca da galeria")
	confere(j.regiao.assinatura() == antes, "o vale tem a mesma assinatura")
	confere(var_to_str(j.to_dict()["conquistas"]) == conquistas and var_to_str(j.to_dict()["mundo"]) == mundo, "as mesmas cidades")
	confere(j.encontros.map(func(e: Dictionary) -> Array: return [(e["bando"] as Bando).posto, (e["bando"] as Bando).restam()]) == postos, "os mesmos postos, com a mesma gente")
	confere(j.camponeses.all(func(c: Campones) -> bool: return c.position.x < j.regiao.tamanho.x), "ninguém da galeria veio atrás")
	confere(m.deve() and not m.andando(), "a partida acabou e só falta o baú")
	m.firmar("")
	confere(m.partida().is_empty() and int(j.heroi.masmorras["firmeza"]) == 10, "guardou os pontos e não fica nada por continuar")
	await _fechar()


func teste_cair_volta_a_porta_em_dois_segundos() -> void:
	await _na_galeria()
	await _pisar_a_sala()
	await _matar(j.camponeses.slice(0, 4))
	var xp := j.heroi.xp
	var nivel := j.heroi.nivel
	var tropa := m.lacaios_ao_entrar
	confere(tropa > 0, "entrou com gente")
	(j.frade as Frade).protegido = false
	j.frade.position = m.centro_da_sala()
	j.frade.vida = 1
	j.frade.apanhar(999999, null)
	if j.frade.vivo():
		j.frade.morrer()
	var s := 0.0
	await _passos(2)
	while j.acabou() and s < 5.0:
		await _passos(1)
		s += 1.0 / 60.0
	confere(s < 2.0, "voltou em %.2f s" % s)
	confere(j.frade.vida == j.frade.vida_maxima and j.frade.position.distance_to(m.entra()) < 1.5, "inteiro, à porta")
	confere(j.lacaios.size() == tropa, "com os %d com que entrou: %d" % [tropa, j.lacaios.size()])
	confere(j.heroi.xp == xp and j.heroi.nivel == nivel, "sem perder experiência")
	confere(m.sala == 0 and m.quedas == 1 and j.quedas_em.is_empty(), "a sala recomeça e a queda não conta para a dificuldade")
	await _fechar()


func teste_cada_um_paga_uma_vez() -> void:
	await _na_galeria()
	var ganho := [0]
	var conta := func(q: int, _o: Vector3) -> void: ganho[0] += q
	Eventos.xp_ganha.connect(conta)
	await _pisar_a_sala()
	await _ate(func() -> bool: return j.camponeses.size() >= 12)
	var primeiros: Array = j.camponeses.slice(0, 5)
	await _matar(primeiros)
	confere(ganho[0] > 0, "a primeira vez paga")
	var antes: int = ganho[0]
	for vez in 10:
		j._voltar_a_sala()
		await _pisar_a_sala()
		await _matar(j.camponeses.filter(func(c: Campones) -> bool: return m.pagos.has("%s:%d" % [c.get_meta("do_bando"), c.get_meta("lugar_no_bando")])))
	confere(ganho[0] == antes, "dez quedas e os mesmos não pagam outra vez: %d e %d" % [antes, ganho[0]])
	Eventos.xp_ganha.disconnect(conta)
	await _fechar()


func teste_sair_guarda_a_sala_e_reabrir_continua() -> void:
	await _na_galeria()
	await _pisar_a_sala()
	var semente := int(m.partida()["semente"])
	j.sair_da_masmorra()
	confere(await _ate(func() -> bool: return not m.andando(), 2.0), "saiu")
	confere(j.terreno == j.regiao.terreno, "para o vale")
	var salvo := j.to_dict()
	await _fechar()
	await _abrir({"salvo": salvo})
	m = j.atividades.masmorra
	confere(int(m.partida().get("semente", -1)) == semente, "a partida ficou escrita")
	confere(j.frade.position.distance_to(m.frente()) < 2.0, "abre à boca da galeria")
	await _passos(4)
	confere(m.na_boca() and j.sem_masmorra() == "", "e pode continuar")
	await _fechar()


func teste_fechar_la_dentro_nao_perde_nada() -> void:
	await _na_galeria()
	await _pisar_a_sala()
	await _matar(j.camponeses.slice(0, 3))
	var salvo: Dictionary = JSON.parse_string(JSON.stringify(j.to_dict()))
	var xp := j.heroi.xp
	var tropa := j.lacaios.size()
	await _fechar()
	await _abrir({"salvo": salvo})
	m = j.atividades.masmorra
	confere(j.heroi.xp == xp and j.lacaios.size() == tropa, "a experiência e os lacaios voltam")
	confere(j.terreno == j.regiao.terreno and j.frade.position.distance_to(m.frente()) < 2.0, "está no vale, à boca")
	confere((m.partida()["pagos"] as Array).size() == 3, "quem já pagou continua pago: %s" % [m.partida()["pagos"]])
	await _fechar()


func teste_partida_torta_no_save() -> void:
	for torto: Variant in [null, 3, {"partida": 4}, {"partida": {"qual": "nao_ha"}}, {"partida": {"qual": "galeria", "sala": "x", "pagos": 2}}, {"vitorias": [1], "firmeza": "a"}]:
		var h := Heroi.new()
		var d := h.to_dict()
		d["masmorras"] = torto
		h.from_dict(d)
		confere(h.masmorras["firmeza"] == 0 and (h.masmorras["partida"].is_empty() or int(h.masmorras["partida"]["sala"]) == 0), "aguenta %s" % [torto])


func teste_tetos_do_aparelho() -> void:
	for teto: int in [40, 24, 14]:
		await _na_galeria()
		j.horda.ritmo.por_teto(teto)
		await _pisar_a_sala()
		var pico := [0]
		var olha := func() -> void: pico[0] = maxi(pico[0], j.camponeses.size())
		get_tree().physics_frame.connect(olha)
		confere(await _limpar_a_sala(), "com teto de %d a sala 1 acaba: %s" % [teto, m.frase()])
		get_tree().physics_frame.disconnect(olha)
		confere(pico[0] <= mini(teto, 24), "com teto de %d houve %d de pé" % [teto, pico[0]])
		await _fechar()


# --- as salas do meio ---

## Lá dentro, à porta desta sala (a primeira é 0), com as de trás vencidas.
func _na_sala(n: int, com := {}) -> void:
	await _abrir(com)
	await vale_todo()
	m = j.atividades.masmorra
	(j.frade as Frade).protegido = true
	m.cavar()
	m.partida().merge({"sala": n, "ordem": 0, "espelho": false, "listas": 0}.merged(com.get("partida", {}), true), true)
	j._entrar_na_masmorra()
	await _passos(2)


func _ao_pe_de(p: Vector3) -> void:
	j.frade.position = Vector3(p.x, 0, p.z)
	await _passos(3)


func teste_a_seta_leva_ate_a_sala_comecar() -> void:
	for n in 4:
		await _na_sala(n)
		m.fase = Masmorra.Fase.PASSAGEM
		j.frade.position = m.alvo() + Vector3(0, 0, 0.9)  # quem a segue para um pouco antes
		await _passos(2)
		confere(m.fase == Masmorra.Fase.SALA, "sala %d começa ao chegar onde a seta aponta" % n)
		await _fechar()


func teste_montes_partem_se_e_cortam_a_fila() -> void:
	await _na_sala(1)
	var s := m.agora as SalaDoPaiol
	await _passos(3)
	confere(s.montes.size() == 3 and s.montes.all(func(q: Dictionary) -> bool: return not j.terreno.livre(Regiao.em3(q["c"]), 0.1)), "três montes, e tapam o chão")
	var q := s.montes[0]
	var ao_lado := Regiao.em3(q["c"]) + Vector3(0, 0, 1.0)
	j.golpe_no_vazio(ao_lado)
	confere(int(q["vida"]) < int(q["toda"]), "o golpe parte-o")
	var antes := int(q["vida"])
	j.abalar(ao_lado, 2.5, 20.0, j.comando_de(j.frade))
	confere(int(q["vida"]) < antes, "a habilidade também")
	confere(j.tranqueira_perto(ao_lado, 8.0).get("id", "") == q["id"], "e um lacaio dá por ele")
	j.ferir_tranqueira(q["id"], 99999)
	confere(s.de_pe() == 2 and j.terreno.livre(Regiao.em3(q["c"]), 0.1), "partido, passa-se por cima")
	s._falta = 0.01
	await _passos(2)
	confere(s.chamados == 2 * int(s.regra["montes"]["chama"]), "os dois de pé chamam: %d" % s.chamados)
	for i in 6:
		s._falta = 0.01
		await _passos(2)
	confere(s.chamados == int(s.regra["montes"]["ao_todo"]), "e nunca mais do que ao todo: %d" % s.chamados)
	j._voltar_a_sala()
	confere((m.agora as SalaDoPaiol).de_pe() == 3 and not j.terreno.livre(Regiao.em3(q["c"]), 0.1), "caiu: os montes estão inteiros outra vez")
	await _fechar()


func teste_vagas_entram_uma_a_uma_e_a_sala_espera_por_todas() -> void:
	await _na_sala(0)
	var s := m.agora
	m.fase = Masmorra.Fase.SALA
	var por_vir := s.por_vir()
	confere(s.fila.size() == 4 and por_vir == 48, "quatro vagas, 48 pessoas: %d" % por_vir)
	confere(s.frase().ends_with(str(s.restam() + por_vir)), "e a frase conta-as: %s" % s.frase())
	for b in s.grupos.duplicate():
		b.dar_por_vencido()
	confere(not s.feita(), "os do começo caíram, mas falta quem venha")
	s.passo(0.016, 0.0)
	confere(s.fila.size() == 3 and s.restam() == 12, "entra a primeira")
	for i in 3:
		s.passo(0.016, 0.0)
	confere(s.fila.size() == 2 and s.restam() == 24, "a segunda vem atrás; a terceira espera que sobrem 15: %d" % s.restam())
	confere(not j.terreno.fechadas.has("norte_0"), "vêm pela porta do fundo")
	await _fechar()


func teste_atirar_da_porta_comeca_a_sala() -> void:
	await _na_sala(4)
	j.frade.position = m.entra() + Vector3(0, 0, 4.0)  # ainda na passagem
	m.fase = Masmorra.Fase.PASSAGEM
	await _passos(2)
	confere(m.fase == Masmorra.Fase.PASSAGEM, "na passagem ainda não começou")
	(m.agora as SalaDaForja).chefe().apanhar(5, j.frade)
	await _passos(3)
	confere(m.fase == Masmorra.Fase.SALA, "ferido o chefe, a luta conta e a pedra cai")
	await _fechar()


func teste_la_dentro_atacam_mais() -> void:
	await _abrir()
	await vale_todo()
	confere(j.atacam_a_mais() == 0, "no vale, a regra de sempre")
	j._entrar_na_masmorra()
	await _passos(2)
	confere(j.atacam_a_mais() == int(j.atividades.masmorra.regra()["atacam_a_mais"]["normal"]) and j.frade.max_atacantes >= j.atacam_a_mais(), "lá dentro, mais: %d" % j.frade.max_atacantes)
	await _fechar()


func teste_velas_uma_de_cada_vez() -> void:
	await _na_sala(2)
	var s := m.agora as SalaDasVelas
	await _passos(2)
	await _ao_pe_de(s.velas[0]["onde"])
	confere(s.pegas == 1 and s.velas[0]["como"] == SalaDasVelas.Vela.NA_MAO, "pegou ao passar por cima")
	await _ao_pe_de(s.velas[1]["onde"])
	confere(s.pegas == 1, "só leva uma")
	await _ao_pe_de(s.bases[0]["c"] + Vector3(0, 0, 1.0))
	confere(s.postas() == 1 and s.velas[0]["como"] == SalaDasVelas.Vela.NA_BASE, "pousou ao chegar")
	for i: int in [1, 2]:
		await _ao_pe_de(s.velas[i]["onde"])
		await _ao_pe_de(s.bases[i]["c"] + Vector3(0, 0, 1.0))
	confere(s.postas() == 3 and not s.feita(), "três postas, mas falta a gente que acordou")
	confere(s.grupos.any(func(b: Bando) -> bool: return b.membros.any(func(q: Dictionary) -> bool: return q.has("elite"))), "um dos grupos traz a elite")
	await _fechar()


func teste_poco_fecha_aguenta_e_abre() -> void:
	await _na_sala(3)
	var s := m.agora as SalaDoPoco
	await _passos(3)
	confere(j.terreno.fechadas.has("sul_3") and j.terreno.fechadas.has("norte_3"), "as portas fecham")
	confere(j.lacaios.all(func(l: Lacaio) -> bool: return l.position.z < Regiao.em3(m.galeria.salas[3]["sul"]).z), "com os dele do lado de dentro")
	var pico := 0
	for i in 60 * 20:
		await _passos(1)
		pico = maxi(pico, j.camponeses.size())
	confere(pico > 10 and pico <= 24, "entra gente, até 24: %d" % pico)
	confere(s.ainda_paga(129) and not s.ainda_paga(130), "só 130 pagam")
	s.resta = 0.02
	await _passos(4)
	confere(m.fase != Masmorra.Fase.SALA and j.camponeses.all(func(c: Campones) -> bool: return not c.na_luta()), "no fim param e fogem")
	await _fechar()


func teste_no_maximo_duas_a_atirar() -> void:
	for semente in 4:
		await _na_sala(1, {"semente": semente})
		var atiram := 0
		for b in m.bandos():
			atiram += b.membros.filter(func(q: Dictionary) -> bool: return q["tipo"] == "garca").size()
		confere(atiram <= 2, "semente %d: %d arqueiras" % [semente, atiram])
		await _fechar()


# --- a ordem, o lado, as listas e a regra da vez ---

func teste_ordem_lado_e_listas() -> void:
	var dela: Dictionary = Dados.tabela("masmorras")["galeria"]
	var antes := var_to_str(dela)
	var natural := SorteDaMasmorra.arrumar(dela, {})
	confere(natural.map(func(r: Dictionary) -> String: return r["id"]) == ["boca", "paiol", "velas", "poco", "forja"], "sem nada dito, a ordem da planta")
	var outra := SorteDaMasmorra.arrumar(dela, {"ordem": 5, "espelho": true, "listas": 2})
	confere(outra.map(func(r: Dictionary) -> String: return r["id"]) == ["boca", "poco", "velas", "paiol", "forja"], "a sexta: %s" % [outra.map(func(r: Dictionary) -> String: return r["id"])])
	for n in 4:
		confere(outra[n]["norte"] == outra[n + 1]["sul"], "a porta norte da sala %d dá na sul da seguinte" % n)
	confere(outra[0]["norte"] == -6.0 and outra[0]["grupos"][0][2] == 6.5, "ao espelho, a porta e a gente da Boca trocam de lado")
	confere(outra[3]["grupos"][0][0] == "romaria" and outra[2]["grupos"][0][0] == "romaria" and outra[1]["poco"]["receitas"] == ["milicia", "carroca"], "só o Paiol traz a lista B")
	confere(outra[3]["montes"]["ao_todo"] == natural[1]["montes"]["ao_todo"], "e o que a lista não diz fica igual")
	confere(var_to_str(dela) == antes, "a tabela não muda")


func teste_nunca_a_mesma_ordem_nem_a_mesma_regra() -> void:
	var s := RandomNumberGenerator.new()
	s.seed = 4
	for quantas: int in [1, 2]:
		var dele := Heroi.masmorras_de_novo()
		confere(SorteDaMasmorra.regras_da_vez("galeria", dele, 5, quantas).is_empty(), "na primeira visita não há regra")
		var ordens := {}
		var saiu := {}
		for v in range(1, 80):
			dele["vitorias"]["galeria"] = v
			var antes: int = dele["ultima_ordem"]
			var regras := SorteDaMasmorra.regras_da_vez("galeria", dele, 5, quantas)
			confere(regras == SorteDaMasmorra.regras_da_vez("galeria", dele, 5, quantas), "a entrada diz a que vai sair")
			confere(regras.size() == quantas and regras[0] != regras[-1] or quantas == 1, "%d, diferentes: %s" % [quantas, regras])
			if quantas == 1:
				confere(regras[0] != dele["ultima_regra"], "não repete a regra")
			else:
				confere(regras[0] not in (dele["ultima_regra"] as String).split("+"), "uma é sempre nova")
			var p := SorteDaMasmorra.nova("galeria", dele, regras, s)
			confere(int(p["ordem"]) != antes, "não repete a ordem")
			ordens[p["ordem"]] = true
			saiu[regras[0]] = true
			dele["ultima_regra"] = "+".join(PackedStringArray(regras))
		confere(ordens.size() == 6 and saiu.size() == 3, "saem as seis ordens e as três regras")


func teste_pedra_solta() -> void:
	await _na_sala(0, {"partida": {"regras": ["pedra_solta"]}})
	await _passos(3)
	confere(m.pedra().is_empty(), "sem luta não cai nada")
	_acordar_a_sala()
	await _ate(func() -> bool: return not m.pedra().is_empty(), 6.0)
	confere(not m.pedra().is_empty() and m.pedra()["c"].distance_to(j.frade.position * Vector3(1, 0, 1)) < 1.0, "em luta cai onde ele está")
	confere(not j.perigo.is_empty(), "e avisa no chão")
	var c: Campones = j.camponeses.filter(func(q: Campones) -> bool: return q.vivo())[0]
	var vida := c.vida
	m.agora.pedra = {"c": c.position, "t": 1.19}
	await _passos(2)
	confere(not is_instance_valid(c) or c.vida < vida, "fere também os outros")
	await _fechar()
	await _na_sala(4, {"partida": {"regras": ["pedra_solta"]}})
	confere(float(m.agora.da_pedra()["a_cada_s"]) == 4.0 and float(m.agora.da_pedra()["dano"]) == float(m.agora.regra["pedra"]["dano"]), "na Forja é a mesma pedra, a cada 4 s")
	await _fechar()


func _acordar_a_sala() -> void:
	m.fase = Masmorra.Fase.SALA
	for b in m.bandos():
		b.perceber(true)


func teste_gente_de_mando_e_pressa() -> void:
	await _na_sala(0, {"partida": {"regras": []}})
	var sem := m.elites_em(0)
	var passo := j.camponeses.map(func(c: Campones) -> float: return c.velocidade)
	var volta := (j.frade as Frade).volta_da_pocao()
	confere(sem == 0 and _elites_na_sala() == 0, "a Boca não tem elite")
	await _fechar()
	await _na_sala(0, {"partida": {"regras": ["gente_de_mando", "pressa"]}})
	confere(m.elites_em(0) == 1 and _elites_na_sala() == 1, "com gente de mando tem uma: %d" % _elites_na_sala())
	var agora := j.camponeses.map(func(c: Campones) -> float: return c.velocidade)
	confere(passo.size() == agora.size() and range(passo.size()).all(func(i: int) -> bool: return is_equal_approx(agora[i], passo[i] * 1.15)), "com pressa andam 15% mais")
	confere(is_equal_approx((j.frade as Frade).volta_da_pocao(), volta * 0.5), "e a poção volta em metade do tempo")
	j._sair_da_masmorra()
	confere(is_equal_approx((j.frade as Frade).volta_da_pocao(), volta), "cá fora, como sempre")
	await _fechar()


## Os montes fecham o chão antes de a gente tomar os postos: ninguém dorme dentro de um.
func teste_ninguem_dorme_dentro_de_um_monte() -> void:
	var dentro := 0
	for semente in range(1, 9):
		await _na_sala(1, {"semente": semente})
		for vez in 12:
			var s := SalaDaMasmorra.de(m, 1)
			s.preparar()
			for b in s.grupos:
				for q: Dictionary in b.membros:
					if not j.terreno.livre(Vector3(q["c"].x, 0, q["c"].y), 0.1):
						dentro += 1
			for q in (s as SalaDoPaiol).montes:
				j.terreno.abrir(q["id"])
			m.semente += 1
		await _fechar()
	igual(dentro, 0, "dentro de um monte")


## Com uma elite a mais, todas têm um poder só, mesmo onde teriam dois.
func teste_com_gente_de_mando_cada_elite_tem_um_poder() -> void:
	await _na_sala(0, {"partida": {"regras": ["gente_de_mando"]}})
	var s: SalaDaMasmorra = m.agora
	m.regra()["poderes_da_elite"]["normal"] = 2
	var medir := func(faltam: int) -> int:
		s._faltam_elites = faltam
		var b := s.novo_grupo("prova%d" % faltam, "milicia", 8, Vector2.ZERO)
		for q: Dictionary in b.membros:
			if q.has("elite"):
				return (q["elite"] as Array).size()
		return 0
	igual([medir.call(2), medir.call(1)], [1, 1], "com a regra, uma por poder")
	m.partida()["regras"] = []
	igual(medir.call(3), 2, "sem ela, os dois poderes do Tormento")
	m.partida()["ofereceu"] = true
	igual(medir.call(4), 1, "largada por estar difícil, continua um")
	m.regra()["poderes_da_elite"]["normal"] = 1
	await _fechar()


func _elites_na_sala() -> int:
	return m.bandos().reduce(func(t: int, b: Bando) -> int: return t + b.membros.filter(func(q: Dictionary) -> bool: return q.has("elite")).size(), 0)


func teste_tres_quedas_oferecem_uma_vez() -> void:
	await _na_sala(1, {"partida": {"regras": ["pressa"]}})
	var ofertas := [0]
	var conta := func() -> void: ofertas[0] += 1
	Eventos.masmorra_oferece.connect(conta)
	for i in 2:
		j._voltar_a_sala()
	confere(ofertas[0] == 0, "às duas ainda não")
	j._voltar_a_sala()
	confere(ofertas[0] == 1, "à terceira pergunta")
	m.largar_a_regra()
	confere(m.regras().is_empty() and m.vezes("andam_vezes") == 1.0 and m.sala == 1, "segue na mesma sala, sem a regra")
	for i in 4:
		j._voltar_a_sala()
	confere(ofertas[0] == 1, "e não volta a perguntar")
	Eventos.masmorra_oferece.disconnect(conta)
	await _fechar()


func teste_reabrir_em_cada_sala_da_a_mesma_partida() -> void:
	for n in 5:
		await _na_sala(n, {"partida": {"ordem": 4, "espelho": true, "listas": 21, "regras": ["pressa", "pedra_solta"]}})
		await _passos(3)
		var era := m.galeria.salas.map(func(s: Dictionary) -> Array: return [s["id"], s["sul"], s["regra"]["grupos"]])
		await _matar(j.camponeses.slice(0, 2))
		var pagos := m.pagos.size()
		var xp := j.heroi.xp
		var nivel := j.heroi.nivel
		var salvo: Dictionary = JSON.parse_string(JSON.stringify(j.to_dict()))
		await _fechar()
		await _abrir({"salvo": salvo})
		m = j.atividades.masmorra
		confere(j.frade.position.distance_to(m.frente()) < 2.0 and j.terreno == j.regiao.terreno, "sala %d: abre no vale, à boca" % n)
		confere(j.heroi.xp == xp and j.heroi.nivel == nivel, "sala %d: com a mesma experiência" % n)
		(j.frade as Frade).protegido = true
		j._entrar_na_masmorra()
		await _passos(2)
		confere(m.sala == n and m.pagos.size() == pagos, "sala %d: continua nela, com %d pagos: sala %d, %d" % [n, pagos, m.sala, m.pagos.size()])
		confere(m.galeria.salas.map(func(s: Dictionary) -> Array: return [s["id"], s["sul"], s["regra"]["grupos"]]) == era, "sala %d: a mesma ordem, o mesmo lado e a mesma gente" % n)
		confere(m.regras() == ["pressa", "pedra_solta"], "sala %d: as mesmas regras" % n)
		await _fechar()


## Da 13 para a 14 só entra um campo; uma partida a meio, escrita na 13, continua.
func teste_save_da_13_abre_na_14() -> void:
	for nome: String in ["salvo_v2_no_meio", "salvo_v4_nivel_8", "salvo_v5", "salvo_v8_vale_lendaria", "salvo_v9_2a"]:
		var lido := Guardar.migrar(JSON.parse_string(FileAccess.get_file_as_string("res://testes/%s.json" % nome)))
		confere(int(lido["versao"]) == 14, "%s chega à 14" % nome)
		for h: Dictionary in (lido["herois"] as Dictionary).values():
			confere(h["masmorras"] == Heroi.masmorras_de_novo(), "%s: sem vitórias e sem partida" % nome)
	var d := Guardar.migrar(JSON.parse_string(FileAccess.get_file_as_string("res://testes/salvo_v9_2a.json")))
	d["versao"] = 13
	var h1: Dictionary = (d["herois"] as Dictionary).values()[0]
	h1["masmorras"] = {"vitorias": {"galeria": 2.0}, "firmeza": 10.0, "ultima_regra": "", "partida": {"qual": "galeria", "semente": 77.0, "regras": [], "sala": 3.0, "quedas": 1.0, "pagos": ["a:1"], "bau": false}}
	var antes: Dictionary = h1.duplicate(true)
	var no_14 := Guardar.migrar(d.duplicate(true))
	var h2: Dictionary = (no_14["herois"] as Dictionary).values()[0]
	for campo: String in antes:
		confere(campo == "masmorras" or h2[campo] == antes[campo], "%s igual" % campo)
	h2 = h2["masmorras"]
	confere(int(h2["vitorias"]["galeria"]) == 2 and int(h2["firmeza"]) == 10 and int(h2["partida"]["sala"]) == 3 and int(h2["partida"]["semente"]) == 77 and h2["partida"]["pagos"] == ["a:1"], "a partida a meio continua: %s" % h2)


# --- o chefe e o baú ---

func teste_pedra_abre_o_chefe() -> void:
	await _na_sala(4)
	var s := m.agora as SalaDaForja
	await _passos(3)
	var c := s.chefe()
	confere(c != null and c.vida_maxima > 330 * 5.9, "o Cravo tem 6 vezes a vida: %d" % (c.vida_maxima if c else 0))
	j.frade.position = m.galeria.salas[4]["centro"]
	s.pedra = {"c": c.position, "t": 1.19}
	await _passos(2)
	confere(c.exposto() and s.acertos == 1, "a pedra abriu-o")
	confere(m.marcas().size() == 1, "e vê-se no chão")
	c.cobertura = 1.0
	var em_dobro := c._medir_solto(50)
	confere(em_dobro == 100, "leva o dobro: %d" % em_dobro)
	s.pedra = {"c": c.position, "t": 1.19}
	await _passos(2)
	confere(s.acertos == 1, "outra logo a seguir não conta")
	await _passos(185)
	confere(not c.exposto(), "três segundos depois fechou")
	s._descanso = 0.0
	s.pedra = {"c": c.position + Vector3(5, 0, 0), "t": 1.19}
	await _passos(2)
	confere(s.acertos == 1, "ao lado não pega")
	await _fechar()


func teste_chefe_chama_duas_vezes() -> void:
	await _na_sala(4)
	var s := m.agora as SalaDaForja
	await _passos(3)
	var c := s.chefe()
	j.frade.position = m.galeria.salas[4]["centro"]
	c.percebeu.emit()
	await _passos(10)
	for parte: float in [0.6, 0.3]:
		c.vida = roundi(c.vida_maxima * parte)
		c.apanhar(1, j.frade)
		await _ate(func() -> bool: return s._levas == (1 if parte > 0.5 else 2), 12.0)
	confere(s._levas == 2, "chama aos 66%% e aos 33%%: %d" % s._levas)
	await _fechar()


func teste_vencer_paga_uma_vez_e_firma() -> void:
	await _na_sala(4)
	j.heroi.livro = {"estouro_em_cadeia": 0.5}
	var ferro := j.heroi.ferro
	await _passos(3)
	for c: Campones in j.camponeses.duplicate():
		await _matar([c])
	await _limpar_a_sala()
	confere(await _ate(func() -> bool: return not m.andando(), 6.0), "acabou: %s" % m.frase())
	confere(m.vitorias() == 1 and m.deve(), "uma vitória, e o baú por fechar")
	confere(j.heroi.ferro == ferro + 8, "8 de ferro")
	var tres: Array = j.despojos.pendente.get("itens", [])
	confere(tres.size() == 3 and tres.all(func(i: Dictionary) -> bool: return i["encaixe"] in ["arma", "cabeca", "bracos"] and Poderes.da_peca(i) != ""), "três Lendárias de ataque, na primeira vitória")
	confere(j.sem_masmorra() != "", "não se entra outra vez com o baú por fechar")
	var salvo: Dictionary = JSON.parse_string(JSON.stringify(j.to_dict()))
	await _fechar()
	await _abrir({"salvo": salvo})
	m = j.atividades.masmorra
	confere(m.deve() and m.pontos() == 10 and j.heroi.ferro == ferro + 8 and m.vitorias() == 1, "reabriu: o baú espera e nada se paga outra vez")
	confere((j.despojos.pendente.get("itens", []) as Array).size() == 3, "e as três também esperam")
	j.despojos.ficar_com(0)
	m.firmar("estouro_em_cadeia")
	confere(is_equal_approx(float(j.heroi.livro["estouro_em_cadeia"]), 0.6), "subiu 10 no Livro: %s" % j.heroi.livro)
	m.firmar("estouro_em_cadeia")
	confere(is_equal_approx(float(j.heroi.livro["estouro_em_cadeia"]), 0.6) and not m.deve(), "uma vez só")
	confere(j.sem_masmorra() == "", "e pode jogar outra")
	await _fechar()


func teste_lendaria_certa_a_cada_tres() -> void:
	await _abrir()
	m = j.atividades.masmorra
	var certas: Array[int] = []
	for v in 8:
		confere(m.faltam_para_a_lendaria() >= 1, "faltam sempre uma ou mais")
		if m.faltam_para_a_lendaria() == 1:
			certas.append(v + 1)
		j.heroi.masmorras["vitorias"]["galeria"] = v + 1
		confere(((v) % 3 == 0) == (v + 1 in certas), "a vitória %d diz o mesmo que paga" % (v + 1))
	confere(certas == [1, 4, 7], "na primeira e depois a cada três: %s" % [certas])
	await _fechar()


func teste_firmar_casos_de_borda() -> void:
	var h := Heroi.new()
	confere(Firmar.lista(h).is_empty() and Firmar.firmar(h, "estouro_em_cadeia", 10) == 10 and h.livro.is_empty(), "sem poder nenhum os pontos ficam")
	confere(not Firmar.tudo_cheio(h), "e sem nenhum não está tudo cheio")
	var id: String = Poderes.itens().keys()[0]
	var encaixe: String = ["arma", "cabeca", "bracos", "peito", "pernas", "pes"].filter(func(e: String) -> bool: return Poderes.cabe(id, e))[-1]
	h.equipado[encaixe] = Poderes.por(Itens.de_raridade(RandomNumberGenerator.new(), encaixe, 10, "lendario"), id, 0.4)
	h.livro[id] = 0.7
	confere(Firmar.firmar(h, id, 10) == 0, "coube tudo")
	confere(is_equal_approx(Poderes.sorte_da_peca(h.equipado[encaixe]), 0.8) and is_equal_approx(float(h.livro[id]), 0.8), "conta o maior, e peça e Livro ficam iguais")
	confere(Firmar.firmar(h, id, 25) == 5 and is_equal_approx(float(h.livro[id]), 1.0), "para aos 100 e devolve o que sobra")
	confere(Firmar.tudo_cheio(h), "tudo cheio")
