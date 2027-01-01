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
func _limpar_a_sala(limite := 90.0) -> bool:
	var qual := m.sala
	for i in roundi(limite * 60.0):
		if not m.andando() or m.sala != qual or m.fase == Masmorra.Fase.VITORIA:
			return true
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


func teste_planta_cabe_e_liga() -> void:
	var g := Galeria.cavar("galeria", Vector2(380, 240), 7)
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
	confere(m.partida().is_empty(), "a partida acabou e não fica nada por continuar")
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
