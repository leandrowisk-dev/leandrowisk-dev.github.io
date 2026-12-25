extends CasoDeTeste
## Quem marcha pela estrada para retomar uma cidade dele (resistencia.md): caminho, luta, bordas. Quando sai é em `teste_guerra.gd`.

const CASAL := "casal_do_souto"
const VILAR := "vilar_do_ermo"
const FEIRA := "pedralva"

static var _regiao: Regiao
var j: Jornada
var _saidas: Array = []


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
	j.encontros.clear()
	_saidas.clear()
	if not Eventos.coluna_saiu.is_connected(_anotar):
		Eventos.coluna_saiu.connect(_anotar)
	await _passos(2)


func _anotar(para: String, n: int) -> void:
	_saidas.append([para, n])


func _fechar() -> void:
	Eventos.coluna_saiu.disconnect(_anotar)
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


func _tomar(id: String, arrancar := false) -> void:
	var c := _conquista(id)
	c.etapa = Conquista.Etapa.TOMADA
	c.dobre_completo.emit(c)
	j.despojos.pendente.erase("itens")
	j.decidir(arrancar)


func _imortal() -> void:
	j.frade.vida_maxima = 99999
	j.frade.vida = 99999


## Vilar e Casal são dele, e oito marcham contra o Casal desde o Lameiro.
func _em_marcha(n := 8) -> Coluna:
	_tomar(VILAR)
	_tomar(CASAL)
	var g := j.guerra
	g.fase = Guerra.Fase.MARCHAM
	g.alvo = CASAL
	g.feitio = "lenhadores"
	g.gente = n
	g.conta["entraram"] = n
	g.coluna.sair(g.fogo.lugar_de("lameiro"), CASAL, g._armada(n), 1)
	await _passos(2)
	return j.coluna


## Ele no caminho dela, a `m` metros, e todos em cena.
func _diante(m := 15.0) -> void:
	var c := j.coluna
	c.andou = maxf(c.andou, 30.0)
	await _passos(1)
	j.levar_para(c.ponto(c.andou + m))
	await _ate(func() -> bool: return not c.bando.vivos.is_empty(), 4.0)


# --- a estrada ---

func teste_de_cada_sitio_a_cada_cidade_vao_pela_estrada_e_da_para_andar() -> void:
	await _abrir()
	var t := j.terreno as TerrenoMundo
	for ponto: String in Dados.tabela("resistencia")["localidades"]:
		var de := j.guerra.fogo.lugar_de(ponto)
		confere(t.livre(de, FogoDeReuniao.CLAREIRA), "%s: não há clareira" % ponto)
		for para: String in [CASAL, VILAR, FEIRA]:
			j.coluna.sair(de, para, ["cepo"], 0)
			var r := j.coluna.rota
			var par := "%s a %s" % [ponto, para]
			confere(r.size() > 2, "%s: sem caminho" % par)
			confere(j.regiao.lugar_em(Vector2(r[-1].x, r[-1].z)).id == para, "%s: não acaba na cidade" % par)
			var s := j.coluna.total / float(Dados.tabela("resistencia")["trama"]["passo_m_s"])
			confere(s >= 30.0 and s <= 200.0, "%s: chega em %.0f s" % [par, s])
			var q := r[0]
			var i := 0
			for passo in 60 * 60 * 4:
				if i >= r.size():
					break
				if q.distance_to(r[i]) < 1.0:
					i += 1
					continue
				q = t.limitar(q, q + (t.rumo(q, r[i]) - q).normalized() * 0.05, 0.35)
			igual(i, r.size(), "%s: pontos alcançados a pé" % par)
	await _fechar()


func teste_longe_ela_anda_no_mapa_e_perto_vira_gente() -> void:
	await _abrir()
	var c: Coluna = await _em_marcha()
	var antes := c.onde()
	await _passos(300)
	igual(j.camponeses.size(), 0, "gente longe dele")
	confere(c.onde().distance_to(antes) > 3.0, "o ponto não andou")
	await _diante()
	igual(c.bando.vivos.size(), 8, "em cena")
	confere(c.bando.fase == Bando.Fase.DORMINDO, "já nasceu lutando")
	var de := c.bando.vivos[0].position
	var ia := c.andou
	await _passos(90)
	var andou := c.bando.vivos[0].position.distance_to(de)
	confere(c.bando.fase == Bando.Fase.ACORDADO or absf(andou - (c.andou - ia)) < 0.6, "em cena andaram %.1f m, na conta %.1f" % [andou, c.andou - ia])
	for q in c.bando.vivos:
		confere(q.position.distance_to(c.onde()) < 8.0, "alguém ficou para trás")
	_imortal()
	confere(await _ate(func() -> bool: return c.bando.fase == Bando.Fase.ACORDADO, 12.0), "não perceberam o frade no caminho")
	await _fechar()


func teste_o_destino_marcado_leva_ao_encontro_dela() -> void:
	await _abrir()
	var c: Coluna = await _em_marcha()
	j.levar_para(j.lugar_do_marco("vilar_do_ermo/0"))
	igual(j.o_que_importa(), FEIRA, "sem destino marcado, ir ou não à trama é com ele")
	j.destino = FEIRA
	igual(j.proximo_destino() == j.onde_fica(Coluna.ID), false, "destino marcado por ele manda na seta")
	j.destino = Coluna.ID
	var p := j.proximo_destino()
	confere(p != Vector3.INF and p.distance_to(c.onde()) > 5.0, "a seta aponta onde ela está, não onde estará")
	c.debandar(1.0)
	await _passos(2)
	igual(j.destino, "", "destino depois que ela acaba")
	confere(j.proximo_destino() != Vector3.INF, "a seta sumiu")
	await _fechar()


# --- cortar ---

func teste_cortar_da_duas_pecas_e_experiencia_e_meia() -> void:
	await _abrir()
	var c: Coluna = await _em_marcha()
	await _diante()
	_imortal()
	var q := c.bando.vivos[0]
	var na_estrada := q.xp()
	q.xp_vezes = 1.0
	confere(absf(na_estrada - 1.5 * q.xp()) < 0.01, "experiência na estrada: %.1f, comum %.1f" % [na_estrada, q.xp()])
	Dados.tabela("rpg")["quedas"]["chance_inimigo"] = 0.0
	Dados.tabela("rpg")["quedas"]["chance_elite"] = 0.0
	var pecas := [0]
	var conta := func(_i: Dictionary, _o: Vector3) -> void: pecas[0] += 1
	Eventos.item_caiu.connect(conta)
	for p in c.bando.vivos.duplicate():
		p.apanhar(9999, j.frade)
	await _passos(3)
	igual(pecas[0], 2, "peças por cortar a coluna")
	Eventos.item_caiu.disconnect(conta)
	Dados.tabela("rpg")["quedas"]["chance_inimigo"] = 0.06
	Dados.tabela("rpg")["quedas"]["chance_elite"] = 0.35
	await _fechar()


func teste_sobraram_alguns_seguem_viagem_se_ele_vai_embora() -> void:
	await _abrir()
	var c: Coluna = await _em_marcha()
	await _diante()
	_imortal()
	for i in 3:
		c.bando.vivos[0].apanhar(9999, j.frade)
	await _passos(2)
	var onde := c.andou
	j.levar_para(Regiao.em3(j.regiao.inicio))
	await _passos(120)
	igual(c.restam(), 5, "quantos sobraram")
	confere(c.marcha() and c.andou > onde, "pararam na estrada")
	c.andou = c.total
	await _passos(2)
	igual([j.guerra.conta["estrada"], j.guerra.gente], [3, 5], "a conta de quem caiu")
	igual([c.fase, c.restam()], [Coluna.Fase.CHEGOU, 5], "os que chegam")
	await _fechar()


func teste_morrer_deixa_a_coluna_onde_estava_com_quem_sobrou() -> void:
	await _abrir()
	var c: Coluna = await _em_marcha()
	await _diante()
	for i in 2:
		c.bando.vivos[0].apanhar(9999, j.frade)
	await _passos(2)
	var onde := c.andou
	j.frade.apanhar(99999, c.bando.vivos[0])
	confere(await _ate(func() -> bool: return j.mortes == 1 and not j.acabou(), 4.0), "não voltou da morte")
	igual([c.restam(), c.marcha()], [6, true], "quem sobrou, em marcha")
	confere(absf(c.andou - onde) < 3.0, "a coluna pulou de lugar")
	igual(j.camponeses.size(), 0, "gente em volta dele")
	await _fechar()


# --- limites ---

func teste_com_gente_dormindo_por_perto_ela_entra_inteira_e_nao_passa_de_oito() -> void:
	await _abrir()
	var c: Coluna = await _em_marcha()
	c.andou = 30.0
	await _passos(1)
	var ele := c.ponto(c.andou + 21.0)
	j.levar_para(ele)
	var b := Bando.novo(j, "vizinhos", Vector2(ele.x + 12.0, ele.z), 0)
	for i in 4:
		b.por("vizinha", Vector2(ele.x + 12.0, ele.z + i))
	j.encontros.append({"dados": {}, "tipo": {"bau": false}, "volta": 0.0, "bando": b})
	b.montar()
	var pico := 0
	for i in 60 * 6:
		await get_tree().physics_frame
		pico = maxi(pico, j.camponeses.size())
	igual(c.bando.vivos.size(), 8, "a coluna em cena")
	confere(pico <= 8, "%d em cena" % pico)
	j.encontros.clear()
	await _fechar()


# --- salvar ---

func teste_a_coluna_volta_do_save() -> void:
	await _abrir()
	var c: Coluna = await _em_marcha()
	await _diante()
	for i in 3:
		c.bando.vivos[0].apanhar(9999, j.frade)
	await _passos(2)
	j.destino = Coluna.ID
	var tipos := c.bando.vivos.map(func(q: Campones) -> String: return q.tipo)
	var d: Dictionary = JSON.parse_string(JSON.stringify(j.to_dict()))
	var andou := c.andou
	await _fechar()
	await _abrir({"salvo": d})
	c = j.coluna
	igual([c.fase, c.destino, c.restam(), j.guerra.fase, j.guerra.alvo], [Coluna.Fase.MARCHA, CASAL, 5, Guerra.Fase.MARCHAM, CASAL], "coluna")
	igual(c.bando.membros.map(func(m: Dictionary) -> String: return m["tipo"]), tipos, "quem sobrou")
	confere(absf(c.andou - andou) < 1.0, "tempo andado")
	igual([j.guerra.conta["estrada"], j.destino], [3, Coluna.ID], "baixas e destino")
	j.levar_para(Regiao.em3(j.regiao.inicio))
	c.andou = c.total
	await _passos(3)
	d = JSON.parse_string(JSON.stringify(j.to_dict()))
	await _fechar()
	await _abrir({"salvo": d})
	igual([j.coluna.fase, j.guerra.ocupa(CASAL), j.coluna.restam()], [Coluna.Fase.CHEGOU, true, 5], "parada na praça depois de abrir")
	await _fechar()


## O recado grande fica sozinho: o que chega com ele na tela espera, e ele sai da frente se começa uma luta.
func teste_o_recado_da_coluna_nao_disputa_com_outro_texto() -> void:
	await _abrir()
	var hud := Hud.new()
	var falas := Conselhos.new()
	add_child(hud)
	add_child(falas)
	falas.jornada = j
	falas.hud = hud
	hud.seguir(j)
	hud.anunciar("Você tomou")
	await _em_marcha()
	await get_tree().create_timer(0.8).timeout
	confere(hud.faixa.texto().contains("8 marcham para Casal do Souto") and hud.faixa.texto().contains("A guarda aguenta até 2: cai."), "na tela: '%s'" % hud.faixa.texto())
	Eventos.aviso.emit("conselho qualquer", 4.0)
	hud.anunciar("lugar qualquer")
	await get_tree().create_timer(0.5).timeout
	igual([hud._conselho.modulate.a, hud._anuncio.modulate.a], [0.0, 0.0], "outro texto por cima dele")
	hud.faixa._resta = 6.0
	j.em_paz = true
	for i in 90:
		j.sem_luta = 0.0
		await get_tree().process_frame
	confere(not hud.faixa.na_tela() and hud.faixa.ocupada(), "ficou na frente da luta")
	igual(hud._conselho.modulate.a, 0.0, "conselho no meio da luta")
	hud.voz.calar()
	j.sem_luta = 5.0
	await get_tree().create_timer(1.2).timeout
	confere(hud.faixa.na_tela(), "não voltou depois da luta")
	falas.queue_free()
	hud.queue_free()
	await _fechar()


# --- a ponta na tela e o piloto ---

## Defeito achado aqui: atrás da câmera a projeção sai ao contrário, e a ponta mandava para o lado errado.
func teste_a_ponta_acerta_o_lado_de_quem_esta_atras_da_camera() -> void:
	var camera := Camera3D.new()
	var frade := Node3D.new()
	var ponta := AlvoDeFora.new()
	for no: Node in [camera, frade, ponta]:
		add_child(no)
	camera.position = Vector3(0, 12, 12)
	camera.look_at(Vector3.ZERO)
	camera.make_current()
	ponta.frade = frade
	for caso: Array in [[Vector3(0, 0, 60), Vector2.DOWN], [Vector3(0, 0, -60), Vector2.UP], [Vector3(60, 0, 0), Vector2.RIGHT]]:
		igual(ponta._achar(caso[0]), true, "%s fora da vista" % caso[0])
		confere(ponta._aonde.dot(caso[1]) > 0.95, "%s: aponta para %s" % [caso[0], ponta._aonde])
	for no: Node in [camera, frade, ponta]:
		no.queue_free()
	await get_tree().process_frame


func teste_o_piloto_corta_a_coluna_quando_decide() -> void:
	for corta: float in [1.0, 0.0]:
		await _abrir()
		var p: Node = (load("res://testes/piloto_mundo.gd") as GDScript).new()
		p.set("ordem", [FEIRA])
		p.set("corta", corta)
		add_child(p)
		p.call("preparar", j, "misturar", 1)
		for i in 5:
			j.nascer_do_marco(j.cortejo.lugar(i))
		_imortal()
		j.levar_para(Vector3(104, 0, -108))
		var c: Coluna = await _em_marcha()
		var foi := await _ate(func() -> bool: return j.destino == Coluna.ID, 10.0)
		igual(foi, corta > 0.0, "piloto com corta %.0f foi à coluna" % corta)
		if corta > 0.0:
			confere(await _ate(func() -> bool: return c.bando.fase == Bando.Fase.ACORDADO, 45.0), "não a alcançou")
		p.queue_free()
		await _fechar()
