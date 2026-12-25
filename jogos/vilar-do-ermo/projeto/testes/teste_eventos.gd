extends CasoDeJornada
## Os eventos do mundo (eventos.md, 2 a 8 e critérios 3 a 7): canais e cores, o Regente, o Transbordo, o Nevoeiro e os Lumes.

const CASAL := "casal_do_souto"
const VILAR := "vilar_do_ermo"

static var _regiao: Regiao
var r: Regente
var _avisos: Array = []
var _soltos := 0
var _d: Dictionary = Dados.tabela("eventos")


func _vale(com := {}) -> void:
	if _regiao == null:
		_regiao = Regiao.criar()
	await _abrir({"regiao": _regiao}.merged(com))
	if j._primeiro:
		j._primeiro.dormir_de_novo()
		j._primeiro = null
	j.comecou = true
	j.encontros.clear()
	j.frade.vida_maxima = 99999
	j.frade.vida = 99999
	r = j.regente
	_avisos.clear()
	_soltos = 0
	if not Eventos.evento_avisou.is_connected(_avisou):
		Eventos.evento_avisou.connect(_avisou)
		Eventos.trama_comecou.connect(_trama)
		Eventos.nomes_soltos.connect(_soltou)
	await _passos(1)


func _sair() -> void:
	Eventos.evento_avisou.disconnect(_avisou)
	Eventos.trama_comecou.disconnect(_trama)
	Eventos.nomes_soltos.disconnect(_soltou)
	await _fechar()


func _avisou(_id: String) -> void:
	_avisos.append([r.tempo, j.guerra.recado.grande])


func _trama(_c: String, _n: int) -> void:
	_avisos.append([r.tempo, j.guerra.recado.grande])


func _soltou(_o: Vector3, n: int) -> void:
	_soltos += n


## `s` segundos de sossego, sem esperar por eles.
func _correr(s: float, preso := false, sem_luta := 99.0) -> void:
	for i in roundi(s * 5.0):
		j.guerra.recado.passo(0.2)
		r.passo(0.2, sem_luta, preso)


## Um Transbordo já a correr à volta de Vilar, sem ninguém a vir.
func _transbordo() -> Transbordo:
	_tomar(VILAR)
	_sem_gente()
	confere(r._comecar("transbordo"), "o Transbordo começa")
	var ev := r.agora as Transbordo
	ev.passo(float(ev.regra["aviso_s"]) + 0.1, 0.0, false)
	return ev


func _na_cova(ev: Transbordo, i: int) -> void:
	j.levar_para(j.terreno.limitar(Regiao.em3(ev.covas[i]["c"]), Regiao.em3(ev.covas[i]["c"]) + Vector3(0, 0, 1.2), 0.4))


func _canal(qual: int) -> float:
	var maior := 0.0
	for y in range(0, j.corrupcao._foto.get_height(), 1):
		for x in range(0, j.corrupcao._foto.get_width(), 1):
			maior = maxf(maior, j.corrupcao._foto.get_pixel(x, y)[qual])
	return maior


## Até a tinta acabar, e mais 6 s: o que cresce ou some leva 4.
func _pronto_a_pintar(cores: CoresDoEvento) -> void:
	var parado := 0
	for i in 1500:
		cores._passo(0.1)
		await get_tree().process_frame
		parado = 0 if j.corrupcao.pintando() else parado + 1
		if parado > 120:
			return


# --- critérios 3 e 4 ---

func teste_o_transbordo_pinta_a_terra_o_rasto_fica_e_tudo_volta_como_era() -> void:
	await _vale({"cenario": true})
	_tomar(VILAR)
	_sem_gente()
	for i in 3000:
		await get_tree().process_frame
		if not j.corrupcao.crescendo():
			break
	confere(not j.corrupcao.crescendo(), "a tomada acabou de se espalhar")
	var antes: PackedByteArray = j.corrupcao._foto.get_data()
	var cores := j.cores
	igual(cores._postos["ev_chao"], Vector4.ZERO, "sem evento, a paleta está a zero")
	confere(r._comecar("transbordo"), "começa")
	await _pronto_a_pintar(cores)
	igual([(cores._postos["ev_chao"] as Vector4).w, (cores._postos["ev_brilho"] as Vector4).w > 0.0], [0.0, true], "no aviso só há veios")
	confere(_canal(Corrupcao.EVENTO) > 0.9, "o canal do evento está pintado")
	r.agora.falta = 0.0
	await _pronto_a_pintar(cores)
	confere((cores._postos["ev_chao"] as Vector4).w > 0.8, "a cor tomou a terra")
	igual((cores._postos["ev_cresce"] as Vector4).x, 1.0, "chegou à borda")
	r.agora.acabar("passou")
	igual(r.rasto["cidade"], VILAR, "deixa rasto")
	await _pronto_a_pintar(cores)
	igual([_canal(Corrupcao.EVENTO), cores._postos["ev_chao"], cores._postos["ra_mancha"]], [0.0, Vector4.ZERO, 1.0], "acabado, só o rasto fica")
	r.rasto = {}
	await _pronto_a_pintar(cores)
	igual([cores._postos["ra_mancha"], cores._postos["ev_mais"], cores._ceu], [0.0, Vector4.ZERO, 0.0], "nem cor nem céu")
	confere(j.corrupcao._foto.get_data() == antes, "a terra é byte a byte a de antes")
	await _sair()


# --- critério 5: o Regente ---

func teste_um_de_cada_vez_e_noventa_segundos_entre_recados() -> void:
	await _vale()
	for id in LUGARES:
		_tomar(id)
	_sem_gente()
	j.guerra.vale = true
	r.conheceu = true
	var ids := {}
	for i in 5400:  # uma hora e meia de sossego com a guerra a correr ao lado
		for k in 5:
			r.passo(0.2, 99.0, false)
			j.guerra.passo(0.2, 99.0, false)
		if r.agora:
			ids[r.agora.id] = true
	confere(_avisos.size() > 5, "houve recados: %d" % _avisos.size())
	confere(ids.has("transbordo"), "houve Transbordo")
	var ultimo := -INF
	for a: Array in _avisos:
		if a[1]:
			confere(a[0] - ultimo >= 89.0, "dois cartazes com %.0f s entre eles" % (a[0] - ultimo))
			ultimo = a[0]
	await _sair()


func teste_nada_comeca_preso_em_luta_nem_com_eles_a_marchar() -> void:
	await _vale()
	_tomar(CASAL)
	_tomar(VILAR)
	_sem_gente()
	j.levar_para(Vector3(180, 0, -60))
	r.falta_grande = 0.0
	r.falta_pequeno = 0.0
	_correr(30.0, true)
	igual(r.agora, null, "em chefe, dobre ou atividade")
	_correr(30.0, false, 0.2)
	igual(r.agora, null, "no meio de uma luta")
	j.guerra.fase = Guerra.Fase.MARCHAM
	_correr(30.0)
	igual(r.agora, null, "com eles a marchar")
	j.guerra.fase = Guerra.Fase.QUIETA
	_correr(8.0)
	igual(r.agora.id if r.agora else "", "transbordo", "o primeiro que ensina, com duas cidades")
	confere(not r._comecar("nevoeiro"), "dois ao mesmo tempo não")
	await _sair()


func teste_preso_o_relogio_do_evento_espera() -> void:
	await _vale()
	var ev := await _transbordo()
	var antes := ev.falta
	_correr(20.0, true)
	igual(ev.falta, antes, "o tempo parou")
	await _sair()


func teste_duas_mortes_dao_alivio() -> void:
	await _vale()
	r.falta_grande = 100.0
	r.ele_morreu(10.0)
	igual(r.falta_grande, 100.0, "uma não muda nada")
	r.ele_morreu(300.0)
	igual(r.falta_grande, 100.0 + float(_d["regente"]["alivio"]["espera_s"]), "à segunda em 10 min, o grande espera mais")
	r.ele_morreu(1200.0)
	igual(r.falta_grande, 100.0 + float(_d["regente"]["alivio"]["espera_s"]), "longe uma da outra não contam")
	await _sair()


# --- critério 7: o Transbordo ---

func teste_as_covas_ficam_no_campo_e_chega_se_la() -> void:
	await _vale()
	for id in LUGARES:
		_tomar(id)
	for id in LUGARES:
		var ev := Transbordo.new(j, j.guerra, "transbordo")
		ev.cidade = id
		confere(ev.procurar(), "%s tem cinco covas" % id)
		for q in ev.covas:
			var p := Regiao.em3(q["c"])
			confere(ev.dentro(p) and not j.terreno.caminho(Regiao.em3(j.regiao.lugar(id).praca["c"]), p).is_empty(), "%s: cova dentro da zona e com caminho" % id)
	await _sair()


func teste_a_peca_sai_do_encaixe_escolhido() -> void:
	await _vale()
	var ev := await _transbordo()
	_na_cova(ev, 4)
	igual(ev.rotulo(), "", "sem nomes não há o que dar")
	ev._ganhar(60, j.frade.position)
	igual(ev.rotulo(), "Dar 60", "a de 60")
	for e in Itens.ENCAIXES:
		var tinha := j.heroi.bolsa.size()
		ev.nomes = 60
		ev.covas[4]["usada"] = false
		ev.valer()
		igual([ev.nomes, ev.covas[4]["usada"], j.despojos.pendente.get("evento", "")], [0, true, "transbordo"], "%s: paga e fica por escolher" % e)
		j.despojos.escolher_encaixe(e)
		igual([j.heroi.bolsa.size(), j.heroi.bolsa[-1]["encaixe"], j.heroi.bolsa[-1]["raridade"], j.despojos.pendente], [tinha + 1, e, "lavrado", {}], "%s: a peça é daquele encaixe" % e)
		j.heroi.bolsa.pop_back()
	await _sair()


func teste_quem_cai_solta_nomes_e_nao_enche_a_fome() -> void:
	await _vale()
	var ev := await _transbordo()
	var c := j.regiao.lugar(VILAR).retangulo().get_center()
	r.queda(Regiao.em3(c), true)
	igual([ev.nomes, _soltos, j.heroi.fome], [3, 3, 0], "na zona: nomes")
	r.queda(Regiao.em3(j.regiao.lugar(CASAL).centro), false)
	igual([ev.nomes, j.heroi.fome], [3, 1], "longe: Fome")
	await _sair()


func teste_morrer_larga_metade_e_nada_mais() -> void:
	await _vale()
	var ev := await _transbordo()
	ev._ganhar(31, j.frade.position)
	var antes := [j.heroi.nivel, j.heroi.xp, j.heroi.bolsa.size(), j.heroi.equipado.size(), ev.falta, ev.espanto, r.agora]
	r.ele_morreu(1.0)
	igual(ev.nomes, 16, "metade para baixo é o que larga")
	igual([j.heroi.nivel, j.heroi.xp, j.heroi.bolsa.size(), j.heroi.equipado.size(), ev.falta, ev.espanto, r.agora], antes, "mais nada muda")
	await _sair()


func teste_o_espanto_traz_ondas_e_por_fim_a_cacada() -> void:
	await _vale()
	var ev := await _transbordo()
	j.levar_para(j.terreno.limitar(Vector3.ZERO, Vector3(226, 0, -121), 0.4))
	var c := j.frade.position
	for i in 20:
		r.queda(c, true)
	igual([ev.quanto_espanto(), ev._devem], [1.0, 2], "cheio, com as duas ondas pedidas")
	ev._calma = 99.0
	ev.passo(0.1, 99.0, false)
	confere(ev.cacada_em_cena(), "vem a caçada")
	igual(ev.chamados[0].de_pe(), _d["eventos"]["transbordo"]["cacada"] as Array, "os quatro de sempre")
	var tinha := ev.nomes
	confere(await _ate(func() -> bool:
		for b in ev.chamados:
			for v in b.vivos.duplicate():
				v.apanhar(99999, j.frade)
		return not ev.cacada_em_cena(), 30.0), "a caçada cai")
	confere(ev.nomes >= tinha + 30 and ev.espanto == 0, "paga 30 nomes e o Espanto volta a zero")
	await _sair()


func teste_ninguem_passa_de_oito_nem_vem_para_a_beira_de_uma_cova_que_se_paga() -> void:
	await _vale()
	var ev := await _transbordo()
	_na_cova(ev, 0)
	ev._ganhar(20, j.frade.position)
	ev._calma = 99.0
	ev.passo(0.1, 99.0, false)
	igual(ev.chamados.size(), 0, "sossego para dar os nomes")
	ev.nomes = 0
	ev._calma = 99.0
	ev.passo(0.1, 99.0, false)
	igual(ev.chamados.size(), 1, "sem nomes, vêm")
	for i in 240:
		await get_tree().physics_frame
		if j.camponeses.size() > int(j.regras["limites"]["inimigos_vivos"]):
			confere(false, "passou do teto: %d" % j.camponeses.size())
			break
	await _sair()


# --- a Fome ---

func teste_a_fome_cheia_solta_o_transbordo_num_marco() -> void:
	await _vale()
	_tomar(CASAL)
	_sem_gente()
	for i in 45:
		r.queda(Vector3(400, 0, -200), false)
	igual(j.heroi.fome, 40, "enche e para")
	confere(not r.pode_soltar(j.frade), "antes de ver o primeiro, não sabe")
	r.conheceu = true
	confere(r.pode_soltar(j.frade), "agora sabe")
	r.soltar(j.frade)
	igual([j.heroi.fome, r.pedido], [0, "transbordo"], "gastou-a e a terra ouviu")
	r.falta_grande = 400.0
	_correr(8.0)
	igual([r.agora.id if r.agora else "", r.agora.soltou if r.agora else false], ["transbordo", true], "vem na próxima vez, sem esperar a volta")
	await _sair()


# --- os dois pequenos ---

func teste_o_nevoeiro_da_um_lacaio_maior_ou_uma_peca() -> void:
	await _vale()
	_tomar(CASAL)
	_sem_gente()
	j.levar_para(j.terreno.limitar(Vector3(90, 0, -105), Vector3(90, 0, -105), 0.4))
	confere(r._comecar("nevoeiro"), "cabe no campo")
	var ev := r.agora as NevoeiroDosRocadores
	for i in 3:
		igual(ev.achou, i, "batida %d" % i)
		confere(ev.toque.distance_to(ev.centro()) < 30.0, "a batida fica na zona")
		j.levar_para(ev.toque)
		ev.passo(0.1, 0.0, false)
	igual(r.agora, null, "à terceira acaba")
	igual(j.lacaios.filter(func(l: Lacaio) -> bool: return l.elite).size(), 1, "um lacaio de elite")
	await _sair()


func teste_perdida_a_batida_o_nevoeiro_vai_se() -> void:
	await _vale()
	_tomar(CASAL)
	_sem_gente()
	j.levar_para(j.terreno.limitar(Vector3(90, 0, -105), Vector3(90, 0, -105), 0.4))
	r._comecar("nevoeiro")
	_correr(19.0, false, 0.0)
	confere(r.agora != null, "em luta ele não perde a batida")
	_correr(22.0)
	igual([r.agora, j.lacaios.size()], [null, 0], "sem sinal dele, cala-se e não dá nada")
	await _sair()


func teste_apagar_as_cinco_janelas_da_a_pista_e_deixar_arder_solta_a_raiz() -> void:
	await _vale()
	_tomar(CASAL)
	_sem_gente()
	j.levar_para(Regiao.em3(j.regiao.lugar(CASAL).quarteiroes[0]["c"]))
	j.guerra.guarda(CASAL).raiz = 2
	confere(r._comecar("lumes"), "cabe numa cidade com tributo")
	var ev := r.agora as LumesAJanela
	igual(ev.acesas(), 5, "cinco janelas")
	var xp := [j.heroi.nivel, j.heroi.xp]
	for i in 5:
		j.levar_para(ev.alvo())
		igual(ev.rotulo(), "Apagar", "à porta pode apagar")
		ev.valer()
	igual(r.agora, null, "todas apagadas, acaba")
	confere([j.heroi.nivel, j.heroi.xp] != xp, "ensina")
	confere(j.guerra.pista() != "" or j.guerra.fogo.aceso(), "e conta onde se juntam a seguir")
	igual(j.guerra.guarda(CASAL).raiz, 2, "a raiz fica")
	confere(r._comecar("lumes"), "outra vez")
	confere(not r.agora.inteiro, "repetido cedo paga menos")
	r.agora.acabar("passou")
	igual(j.guerra.guarda(CASAL).raiz, 0, "deixou arder: a raiz solta-se")
	await _sair()


# --- guardar ---

func teste_o_evento_volta_do_save_com_nomes_e_covas() -> void:
	await _vale()
	var ev := await _transbordo()
	ev._ganhar(27, j.frade.position)
	ev.covas[2]["usada"] = true
	ev.falta = 100.0
	j.heroi.fome = 12
	r.falta_pequeno = 77.0
	r.rasto = {"id": "transbordo", "cidade": VILAR, "falta": 50.0}
	var salvo: Dictionary = JSON.parse_string(JSON.stringify(j.to_dict()))
	await _sair()
	await _vale({"salvo": salvo})
	var volta := r.agora as Transbordo
	confere(volta != null, "o evento voltou")
	if volta:
		igual([volta.cidade, volta.nomes, volta.fase, volta.falta > 98.0, volta.covas[2]["usada"], volta.covas[0]["usada"]], [VILAR, 27, EventoDoMapa.Fase.CORRE, true, true, false], "como estava")
	igual([j.heroi.fome, r.conheceu, r.rasto["cidade"]], [12, true, VILAR], "Fome, saco e rasto")
	await _sair()


func teste_save_estragado_abre_sem_evento() -> void:
	await _vale()
	r.from_dict({"evento": {"id": "transbordo", "cidade": "nao_ha"}, "rasto": {"id": "x"}, "saco": {"restam": ["nao_ha", "lumes"], "pedido": "nada"}})
	igual([r.agora, r.rasto, r._saco, r.pedido], [null, {}, ["lumes"], ""], "o que não se entende fica de fora")
	await _sair()


## Medir a guerra com quem fica num evento a morrer de frio mede o piloto, não o jogo.
func teste_o_piloto_com_pouco_calor_vai_primeiro_ao_marco() -> void:
	for quente: float in [0.4, 0.9]:
		await _vale()
		var ev := _transbordo()
		j.frade.vida_maxima = 100
		j.frade.vida = roundi(quente * 100.0)
		var p: Node = (load("res://testes/piloto_mundo.gd") as GDScript).new()
		p.set("perfil", "ignora")
		add_child(p)
		p.call("preparar", j, "misturar", 1)
		var c := j.conquista_aqui()
		var vai: Vector3 = p.call("_aquecer_antes", c)
		igual(vai != Vector3.INF, quente < 0.5, "com %.1f de calor, antes do evento vai aquecer-se" % quente)
		j.frade.vida = 70  # a meio de se aquecer não volta; quem estava bem não vai
		vai = p.call("_aquecer_antes", c)
		igual(vai != Vector3.INF, quente < 0.5, "com 70, só fica no marco quem lá estava")
		confere(ev.correndo(), "o evento continua a correr")
		p.queue_free()
		await _sair()
