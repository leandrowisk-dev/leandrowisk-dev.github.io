extends CasoDeJornada
## Ofício de trevas, a primeira Ultimate (livro/lendarios-e-ultimate.md, 19 a 24, e critérios 10 e 11).

const O := "oficio_de_trevas"

var f: Frade
var _velas: Array[int] = []
var _estrondos := 0
var _acabou: Array[bool] = []


func _so(nos := {}) -> void:
	await _abrir()
	_exercito(0)
	_sem_gente()
	f = j.frade as Frade
	f.comando.bebe_sozinho = 0
	j.heroi.nivel = 9
	j.heroi.nos = {O: 1}.merged(nos)
	j.heroi.equipado = {"arma": Itens.feita("arma", 10, "pa_de_cova")}
	j.heroi.mudou.emit()
	f.position = Regiao.em3(j.regiao.inicio) + Vector3(2.5, 0, 0)
	_velas.clear()
	_acabou.clear()
	_estrondos = 0
	Eventos.vela_apagou.connect(_ao_apagar)
	Eventos.trevas_estrondo.connect(_ao_estrondo)
	Eventos.trevas_acabaram.connect(_ao_acabar)


func _fora() -> void:
	Eventos.vela_apagou.disconnect(_ao_apagar)
	Eventos.trevas_estrondo.disconnect(_ao_estrondo)
	Eventos.trevas_acabaram.disconnect(_ao_acabar)
	await _fechar()


func _ao_apagar(_o: Vector3, restam: int, _r: float) -> void:
	_velas.append(restam)


func _ao_estrondo(_o: Vector3, _r: float) -> void:
	_estrondos += 1


func _ao_acabar(fim: bool) -> void:
	_acabou.append(fim)


func _a(longe: float, tipo := "cepo", vida := 100000) -> Campones:
	var c := _boneco(tipo, f.position + Vector3(0, 0, longe))
	c.position = f.position + Vector3(0, 0, longe)
	c.vida_maxima = vida
	c.vida = vida
	return c


## Acende sem o gesto e deixa o relógio da luta contar; `n` velas.
func _contar(n := 7) -> void:
	j.acender_trevas(f.regra_de(O), f)
	for i in n * 60 + 2:
		j._passo_das_trevas(j.meu, 1.0 / 60.0)


func teste_so_existe_no_nivel_6_e_escrito_na_arvore() -> void:
	await _so()
	confere(O in f.habilidades and f.pode_usar(O), "nível 9 e escrito")
	j.heroi.nivel = 5
	j.heroi.nos = {}
	j.heroi.mudou.emit()
	igual([O in f.habilidades, j.heroi.ultimate(), j.heroi.falta_para(O)], [false, "", "Abre no nível 6"], "nível 5: não existe")
	j.heroi.nivel = 6
	j.heroi.nos = {}
	j.heroi.pontos = 1
	j.heroi.mudou.emit()
	igual([j.heroi.ultimate(), j.heroi.falta_para(O)], ["", ""], "nível 6: falta só escrever")
	confere(j.heroi.escrever(O), "escreveu")
	igual([j.heroi.ultimate(), j.heroi.pontos, O in j.heroi.espacos], [O, 0, false], "um ponto, e não ocupa a barra")
	await _fora()


func teste_acende_aos_seis_decimos_e_ele_anda_e_bate_na_contagem() -> void:
	await _so()
	f.pedir(O)
	await _passos(30)
	confere(not f.comando.trevas.ativas(), "a meio do gesto ainda não")
	await _ate(func() -> bool: return f.comando.trevas.ativas(), 1.0)
	igual(f.comando.trevas.acesas, 7, "sete")
	await _ate(func() -> bool: return not f.preso(), 1.0)
	confere(not f.preso() and f.comando.trevas.acesas >= 6, "logo a seguir já anda")
	var antes := f.position
	f.direcao = Vector3(1, 0, 0)
	await _passos(20)
	confere(f.position.distance_to(antes) > 0.5, "anda com elas")
	f.direcao = Vector3.ZERO
	_a(1.4)
	f.pedir("atacar")
	await _passos(5)
	igual(f.ator.acao, "attack", "e bate")
	confere(not f.pode_usar(O), "uma de cada vez")
	await _fora()


func teste_fere_sete_vezes_a_ultima_longe_e_atordoa() -> void:
	await _so()
	var perto := _a(3.0)
	var meio := _a(5.5)
	var longe := _a(6.6)
	var golpes := [0]
	var conta := func(_q: Node3D, alvo: Node3D, _d: int) -> void: golpes[0] += int(alvo == perto)
	Eventos.golpe_acertou.connect(conta)
	_contar()
	Eventos.golpe_acertou.disconnect(conta)
	igual(golpes[0], 7, "sete vezes")
	igual([_velas, _estrondos, _acabou], [[6, 5, 4, 3, 2, 1] as Array[int], 1, [true] as Array[bool]], "seis velas e o estrondo")
	confere(perto.vida < meio.vida and meio.vida < 100000, "a 5,5 m só a última")
	igual(longe.vida, 100000, "a 6,6 m, nada")
	confere(perto.atordoado() and meio.atordoado(), "atordoados")
	await _fora()


func teste_quem_nao_e_forte_fica_a_arder_e_os_fortes_nao() -> void:
	await _so()
	var c := _a(2.0)
	var elite := _a(-2.0, "capataz")
	j.acender_trevas(f.regra_de(O), f)
	for i in 62:
		j._passo_das_trevas(j.meu, 1.0 / 60.0)
	igual([c.estados.esta("queimadura"), elite.estados.esta("queimadura")], [true, false], "Queimadura")
	await _fora()


func teste_silencio_de_meio_segundo_antes_da_ultima() -> void:
	await _so()
	var quando: Array[float] = []
	var t := [0.0]
	var calou := func(_s: float) -> void: quando.append(snappedf(t[0], 0.1))
	var fim := func(_o: Vector3, _r: float) -> void: quando.append(snappedf(t[0], 0.1))
	Eventos.trevas_calaram.connect(calou)
	Eventos.trevas_estrondo.connect(fim)
	j.acender_trevas(f.regra_de(O), f)
	for i in 430:
		t[0] += 1.0 / 60.0
		j._passo_das_trevas(j.meu, 1.0 / 60.0)
	Eventos.trevas_calaram.disconnect(calou)
	Eventos.trevas_estrondo.disconnect(fim)
	igual(quando, [6.5, 7.0] as Array[float], "cala e estoura")
	await _fora()


func teste_volta_60_s_depois_da_ultima_com_qualquer_peca_e_nada_encurta() -> void:
	await _so()
	j.heroi.equipado["cabeca"] = Itens.feita("cabeca", 30, "couro_do_coveiro", "raro", {"recarga_pct": 40.0, "custo_menor_pct": 20.0})
	j.heroi.mudou.emit()
	igual(f.falta_a_ultimate(), 0.0, "ainda não gasta nada")
	j.acender_trevas(f.regra_de(O), f)
	await _passos(60)
	igual(f.falta_a_ultimate(), 0.0, "não conta enquanto ardem")
	for i in 361:
		j._passo_das_trevas(j.meu, 1.0 / 60.0)
	igual(f.falta_a_ultimate(), 60.0, "depois da última")
	f.devolver_recarga(O, 0.0)
	igual(f.falta_a_ultimate(), 60.0, "nada a encurta")
	await _passos(60)
	confere(absf(f.falta_a_ultimate() - 59.0) < 0.1, "corre fora da luta: %s" % f.falta_a_ultimate())
	await _fora()


func teste_nunca_tira_mais_de_20_por_cento_de_um_chefe_nem_60_de_um_forte() -> void:
	await _so({"trevas_lentas": 1})
	j.heroi.equipado["arma"] = Itens.feita("arma", 60, "pa_de_cova", "raro", {"dano_pct": 400.0, "critico_chance_pct": 50.0})
	j.heroi.mudou.emit()
	var chefe := _a(2.0, "domingos", 400)
	var forte := _a(-2.0, "capataz", 200)
	var comum := _a(1.0, "cepo", 300)
	confere(chefe.ficha.get("chefe", false) and forte.de_elite() and not forte.ficha.get("chefe", false), "os três tipos")
	_contar(10)
	igual(400 - chefe.vida, 80, "um quinto")
	igual(200 - forte.vida, 120, "60%")
	igual([chefe.estados.esta("queimadura"), forte.estados.esta("queimadura")], [false, false], "e não ficam a arder, que passaria do teto")
	confere(not comum.vivo(), "o comum não tem teto")
	_contar(10)
	igual(400 - chefe.vida, 160, "o teto é por uso")
	await _fora()


func teste_se_ele_cai_a_contagem_acaba_sem_estrondo_e_a_recarga_corre() -> void:
	await _so()
	var c := _a(3.0)
	j.acender_trevas(f.regra_de(O), f)
	await _passos(30)
	f.apanhar(99999, null)
	igual([_acabou, _estrondos, f.comando.trevas.ativas()], [[false] as Array[bool], 0, false], "acabou ali")
	igual(c.vida, 100000, "sem ferir")
	await _ate(func() -> bool: return f.vivo() and not j.acabou(), 4.0)
	confere(f.falta_a_ultimate() > 50.0, "a recarga continua depois da volta: %s" % f.falta_a_ultimate())
	await _fora()


func teste_cidade_tomada_na_contagem_apaga_sem_ferir() -> void:
	await _so()
	await _fechar()
	await _abrir()
	_exercito(3)
	f = j.frade as Frade
	j.acender_trevas(f.regra_de(O), f)
	_tomar("casal_do_souto")
	igual([_acabou, _estrondos], [[false] as Array[bool], 0], "sem estrondo")
	igual(f.falta_a_ultimate(), 60.0, "a recarga começa")
	await _fora()


func teste_a_recarga_fica_no_save() -> void:
	await _so()
	f.repor_a_ultimate(33.0)
	var d: Dictionary = JSON.parse_string(JSON.stringify(Guardar.arrumar(j.to_dict(), {})))
	j.acender_trevas(f.regra_de(O), f)
	igual((j.to_dict()["heroi"] as Dictionary)["recarga_da_ultimate"], 60.0, "a meio da contagem, a recarga inteira")
	await _fora()
	var anuncio: Array[float] = []
	var ouve := func(q: String, falta: float) -> void:
		if q == O:
			anuncio.append(falta)
	Eventos.recarga_mudou.connect(ouve)
	await _abrir({"salvo": d})
	Eventos.recarga_mudou.disconnect(ouve)
	confere(absf((j.frade as Frade).falta_a_ultimate() - 33.0) < 0.3, "33 s ao abrir")
	igual(anuncio, [33.0] as Array[float], "e o botão sabe")
	await _fechar()


func teste_as_tres_variacoes() -> void:
	await _so({"trevas_lentas": 1})
	var c := _a(5.0)
	_contar(10)
	igual([_velas.size(), _estrondos], [9, 1], "Trevas lentas: dez velas")
	var fraca := 100000 - c.vida
	await _fora()
	await _so()
	c = _a(5.0)
	_contar()
	confere(absf(fraca - (100000 - c.vida)) <= 1.0, "a última, inteira: %d contra %d" % [fraca, 100000 - c.vida])
	var cheia := 100000 - c.vida
	await _fora()
	for quedas: int in [3, 9]:
		await _so({"trevas_por_ele": 1})
		c = _a(5.0)
		j.acender_trevas(f.regra_de(O), f)
		for i in quedas:
			_a(-9.0, "restolha", 1).apanhar(5, f, "", "golpe")
		for i in 422:
			j._passo_das_trevas(j.meu, 1.0 / 60.0)
		var quer := 1.0 + minf(quedas * 0.14, 1.26)
		confere(absf((100000 - c.vida) / float(cheia) - quer) < 0.03, "Uma por irmão, %d quedas: %d contra %d" % [quedas, 100000 - c.vida, cheia])
		await _fora()


func teste_trevas_no_livro_so_o_veem_de_perto() -> void:
	for nos: Dictionary in [{}, {"trevas_no_livro": 1}]:
		await _so(nos)
		var longe := _a(5.0)
		var perto := _a(3.0)
		var arq := _a(5.0, "garca")
		arq.position = f.position + Vector3(-5, 0, 1)
		igual([longe.nao_ve(f), longe._escolher_alvo() == f], [false, true], "antes das velas, todos o veem")
		j.acender_trevas(f.regra_de(O), f)
		igual([longe.nao_ve(f), perto.nao_ve(f), longe._escolher_alvo() == null], [not nos.is_empty(), false, not nos.is_empty()], "%s: a 5 m e a 3 m" % [nos])
		igual(arq.jeito.call("_alvo", arq, arq.ficha["tiro"]) == f, nos.is_empty(), "%s: a arqueira" % [nos])
		f.comando.trevas.largar()
		igual(longe.nao_ve(f), false, "apagadas, voltam a vê-lo")
		await _fora()


## Quem não luta (sem arma na mão, a fugir ou ainda a chegar) não leva dano nem estado (critério 11).
func teste_quem_nao_luta_acaba_com_a_vida_inteira_e_sem_estado() -> void:
	await _so()
	var foge := _a(1.5)
	foge.parado = false
	foge.fugir(20.0)
	var chega := _a(-1.5)
	chega.estado = Campones.Estado.ENTRA
	chega.set_physics_process(false)
	foge.set_physics_process(false)
	_contar()
	igual([foge.vida, foge.estados.vazio(), chega.vida, chega.estados.vazio()], [100000, true, 100000, true], "inteiros e sem estado")
	await _fora()


func teste_nenhuma_linha_nem_finados_mexe_nela() -> void:
	await _so()
	j.heroi.equipado = {"arma": Itens.feita("arma", 10, "pa_de_cova")}
	for e: String in ["cabeca", "peito", "bracos"]:
		j.heroi.equipado[e] = Itens.feita(e, 10, "manto_de_finados")
	j.heroi.mudou.emit()
	f._esquivar()
	igual([float(f.regra_de(O)["mana"]), f.regra_de(O)["recarga_s"], f.pela_metade(O)], [0.0, 60.0, false], "nem a promessa da esquiva se gasta nela")
	await _fora()


## Do toque ao fim do estrondo a tela cala os conselhos, e o que mal se leu volta depois.
func teste_os_conselhos_calam_se_na_hora_grande() -> void:
	await _so()
	var hud := Hud.new()
	add_child(hud)
	var falas := Conselhos.new()
	falas.jornada = j
	falas.hud = hud
	add_child(falas)
	falas.vistos = ["andar", "atacar"]
	falas.dizer("estilhaco")
	falas._physics_process(0.1)
	confere(hud.voz.quer(Voz.Ordem.PERIGO), "fala antes")
	f.pedir(O)
	await _passos(4)
	confere(f.faz_o_oficio() and not f.comando.trevas.ativas(), "é só o gesto")
	falas._physics_process(0.1)
	falas.dizer("sino")
	falas._physics_process(0.1)
	confere(hud.voz.calada(), "calou-se no toque")
	confere("estilhaco" in falas._fila, "o que mal se leu volta")
	f.comando.trevas.largar()
	f.ator.soltar()
	f._habilidade = ""
	Eventos.trevas_estrondo.emit(f.position, 6.0)
	falas._physics_process(0.5)
	confere(hud.voz.calada(), "o estrondo ainda arde")
	falas._physics_process(0.6)
	falas._physics_process(0.1)
	confere(not hud.voz.calada(), "volta a falar")
	falas.queue_free()
	hud.queue_free()
	await _fora()


## O estrondo cabe no desenho que já existia, mostra em quem bateu e depois desaparece.
func teste_o_estrondo_ve_se_e_acaba() -> void:
	await _so()
	var e := Efeitos.new()
	e.camera = CameraJogo.new()
	e.add_child(e.camera)
	e.frade = f
	add_child(e)
	var t := e._elementos.trevas
	_a(3.0)
	_a(5.0)
	_contar()
	igual(t._pegos.size(), 2, "os dois que a última feriu")
	var pior := 0
	var colunas := 0
	for i in 60:
		t.passo(0.05)
		pior = maxi(pior, t.pecas().size())
		colunas = maxi(colunas, t.pecas().filter(func(p: Array) -> bool: return p[2] == TrevasAVista.COLUNA).size())
	confere(colunas >= 7 + TrevasAVista.LINGUAS, "as sete colunas e a coroa: %d" % colunas)
	confere(pior <= ElementosAVista.CABEM - 20, "cabe no desenho: %d" % pior)
	for i in 20:
		t.passo(0.05)
	igual([t.mostra(), t.pecas().size()], [false, 0], "acabou")
	e.queue_free()
	await _fora()
