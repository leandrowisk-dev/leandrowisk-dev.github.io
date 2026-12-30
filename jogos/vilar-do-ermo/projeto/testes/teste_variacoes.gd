extends CasoDeJornada
## O passo 8 (livro/lendarios-e-ultimate.md): variações novas do Estilhaço, do Estalar, do Avançar e do Cortejo, os poderes da 2ª leva,
## as linhas novas das peças e as passivas que mexem em lacaio e em quem bate nele.

const ONDE := {"gume": "bracos", "pano": "pernas"}

var f: Frade


func _so(nos := {}, id := "", arma := "baculo", sorte := 1.0) -> void:
	await _abrir()
	_exercito(0)
	_sem_gente()
	f = j.frade as Frade
	f.comando.bebe_sozinho = 0
	j.heroi.nivel = 9
	for n: String in nos:
		j.heroi.nos[n] = nos[n]
	j.heroi.equipado = {"arma": Itens.feita("arma", 10, arma)}
	if id != "":
		var e: String = ONDE[Poderes.de(id)["vai_em"]]
		j.heroi.equipado[e] = Poderes.por(Itens.feita(e, 10, "couro_do_coveiro", "lendario"), id, sorte)
	j.heroi.mudou.emit()
	f.position = Regiao.em3(j.regiao.inicio) + Vector3(2.5, 0, 0)
	f.habilidades = ["estilhaco", "estalar", "avancar", "cortejo", "cova_antiga", "sopro", "apagar", "vela_posta"]
	f.mana = 100.0
	f.comando.critico._borda = INF
	f.comando.critico_dos_lacaios._borda = INF


func _a(d: Vector3, tipo := "cepo", vida := 5000) -> Campones:
	var c := _boneco(tipo, f.position + d)
	c.position = f.position + d
	c.vida_maxima = vida
	c.vida = vida
	return c


func _um_lacaio(d: Vector3) -> Lacaio:
	j.nascer_do_marco(f.position + d)
	var l: Lacaio = j.lacaios[-1]
	await _ate(func() -> bool: return l.pronto)
	l.position = f.position + d
	return l


## Um corpo que ninguém ergue: o exército está cheio.
func _um_corpo(onde: Vector3) -> Corpo:
	f.comando.contas_maximas = 0
	return j._corpo_antigo(f.position + onde, f.comando)


# --- Estilhaço ---

func teste_leque_sao_tres_lascas_de_46_por_cento_e_cada_uma_atravessa_tres() -> void:
	await _so()
	var a := _a(Vector3(0, 0, 3))
	j.lancar_estilhaco(f, f.regra_de("estilhaco"), false)
	f.olhar_para(a.global_position)
	await _passos(2)
	var inteiro := roundi(f.comando.habilidade_em(null, float(f.comando.heroi.da_classe()["dano_base"]) * 1.7, false))
	await _so({"estilhaco": 1, "estilhaco_em_leque": 1})
	a = _a(Vector3(0, 0, 3))
	var dir := _a(Vector3(1.45, 0, 4))
	var esq := _a(Vector3(-1.45, 0, 4))
	f.olhar_para(a.global_position)
	igual(int(f.regra_de("estilhaco")["atravessa"]), 3, "cada uma atravessa")
	f._comecar_habilidade("estilhaco")
	await _ate(func() -> bool: return dir.vida < 5000 and esq.vida < 5000, 2.0)
	for c: Campones in [a, dir, esq]:
		confere(absi(5000 - c.vida - roundi(inteiro * 0.46)) <= 2, "cada lasca 46%%: %d de %d" % [5000 - c.vida, inteiro])
	await _fechar()


func teste_vai_e_volta_fere_outra_vez_com_15_por_cento() -> void:
	await _so({"estilhaco": 1, "estilhaco_que_volta": 1})
	var a := _a(Vector3(0, 0, 3))
	f.olhar_para(a.global_position)
	j.lancar_estilhaco(f, f.regra_de("estilhaco"), false)
	await _ate(func() -> bool: return a.vida < 5000, 2.0)
	var na_ida := 5000 - a.vida
	a.estados.limpar()
	var la := a.vida
	await _ate(func() -> bool: return a.vida < la, 3.0)
	confere(absi(la - a.vida - roundi(na_ida * 0.15)) <= 1, "ida %d, volta %d" % [na_ida, la - a.vida])
	a.estados.limpar()
	la = a.vida
	await _passos(90)
	igual(a.vida, la, "volta uma vez só")
	await _fechar()


func teste_crava_e_o_estalar_arranca_a_lasca() -> void:
	await _so({"estilhaco": 1, "estilhaco_que_crava": 1})
	var a := _a(Vector3(0, 0, 3))
	f.olhar_para(a.global_position)
	j.lancar_estilhaco(f, f.regra_de("estilhaco"), false)
	await _ate(func() -> bool: return a.vida < 5000, 2.0)
	var dela := 5000 - a.vida
	confere(a.tem_lasca(), "ficou cravada")
	a.estados.limpar()
	f.ferir_com(a, 10, "", "golpe", false)
	confere(a.tem_lasca(), "um golpe comum não a tira")
	var antes := a.vida
	f.ferir_com(a, 10, "", "golpe", true)
	igual([a.tem_lasca(), antes - a.vida], [false, 10 + roundi(dela * 0.3)], "um crítico, sim: mais 30%")
	a.cravar(20, 6.0)
	await _passos(6 * 60 + 5)
	confere(not a.tem_lasca(), "cai ao fim de 6 s")
	await _fechar()


# --- Estalar, Avançar, Cortejo ---

func teste_estouro_que_prende_um_quarto_menos_e_atordoa() -> void:
	await _so({"estalar": 1, "estouro_que_prende": 1})
	_um_corpo(Vector3(0, 0, 3))
	var a := _a(Vector3(0, 0, 4))
	var h := f.regra_de("estalar")
	igual([float(h["dano"]), float(h["prende_s"])], [12.0, 1.5], "três quartos")
	j.estalar_corpo(h, f)
	confere(absf(a.estados.resta("atordoamento") - 1.5) < 0.03, "preso por 1,5 s")
	await _fechar()


func teste_roda_cerca_o_e_ampara_os_lacaios() -> void:
	await _so({"avancar": 1, "roda": 1})
	var ls: Array[Lacaio] = []
	for x: float in [-5.0, 5.0, 0.0]:
		ls.append(await _um_lacaio(Vector3(x, 0, 5)))
	var a := _a(Vector3(0, 0, 2.2))
	var longe := _a(Vector3(0, 0, 9))
	var h := f.regra_de("avancar")
	igual([float(h["dura_s"]), float(h["dano_pct"])], [3.0, 56.0], "3 s, metade do bônus")
	j.mandar_avancar(a.position, a, h, f)
	await _passos(3)
	igual([a.estados.esta("lentidao"), longe.estados.esta("lentidao")], [true, false], "quem entra na roda fica lento")
	ls[0].vida = ls[0].vida_maxima
	ls[0].apanhar(20, a)
	confere(ls[0].vida_maxima - ls[0].vida <= 10, "metade do dano: %d" % (ls[0].vida_maxima - ls[0].vida))
	a.vida = 0
	a.morrer()
	await _passos(100)
	confere(ls.all(func(l: Lacaio) -> bool: return l.distancia(f) < 3.2), "vieram para a volta dele: %s" % [ls.map(func(l: Lacaio) -> float: return snappedf(l.distancia(f), 0.1))])
	await _passos(100)
	confere(not j.avancando(), "acabou")
	await _fechar()


func teste_despedida_os_a_mais_estouram_no_fim() -> void:
	await _so({"cortejo": 1, "despedida": 1})
	while j.contas() < j.contas_maximas:
		j.nascer_do_marco(f.position + Vector3(0, 0, -2))
	await _passos(90)
	j._corpo_antigo(f.position + Vector3(0, 0, 3), j.meu)
	j.erguer_cortejo(f.regra_de("cortejo"), f)
	var a_mais: Array = j.lacaios.filter(func(l: Lacaio) -> bool: return l.dura < 100.0)
	confere(not a_mais.is_empty(), "vieram a mais")
	var l: Lacaio = a_mais[0]
	await _ate(func() -> bool: return l.pronto)
	igual(l.despede["dano_parte"], 0.6, "traz a despedida")
	var a := _a(Vector3(0, 0, 6))
	for outro: Lacaio in j.lacaios.duplicate():
		if outro != l:
			outro.position = f.position + Vector3(0, 0, -20)
			outro.dura = 100.0
	l.position = a.position + Vector3(1.0, 0, 0)
	var antes := a.vida
	l.dura = 0.01
	await _passos(3)
	confere(not is_instance_valid(l) or not l.vivo(), "estourou")
	var quer := roundi(f.comando.habilidade_em(null, float(f.regra_de("estalar")["dano"]) * 0.6, false))
	confere(antes - a.vida >= quer, "60%% de um Estalar (%d): %d" % [quer, antes - a.vida])
	await _fechar()


# --- poderes ---

func teste_geada_que_passa() -> void:
	for id: String in ["", "geada_que_passa"]:
		await _so({"sopro": 1}, id)
		j.heroi.espacos[0] = "sopro"
		j.heroi.mudou.emit()
		var a := _a(Vector3(0, 0, 3), "restolha")
		var viz := _a(Vector3(2.5, 0, 3))
		a.por_estado("lentidao", 0, f)
		a.apanhar(99999, f)
		igual(viz.estados.esta("lentidao"), id != "", "%s: o vizinho" % id)
		await _fechar()


func teste_vento_de_volta_puxa_sem_encostar() -> void:
	for id: String in ["", "vento_de_volta"]:
		await _so({"sopro": 1}, id)
		j.heroi.espacos[0] = "sopro"
		j.heroi.mudou.emit()
		f.habilidades = ["sopro"]
		var a := _a(Vector3(0, 0, 4.2), "restolha")
		f.olhar_para(a.global_position)
		f._comecar_habilidade("sopro")
		await _ate(func() -> bool: return a.vida < 5000, 2.0)
		await _passos(30)
		confere(a.distancia(f) < 3.0 if id != "" else a.distancia(f) > 3.9, "%s: a %.1f m" % [id, a.distancia(f)])
		confere(a.distancia(f) > 1.0, "sem encostar")
		await _fechar()


func teste_ultimo_pavio_so_com_quatro() -> void:
	for quantos: int in [3, 4]:
		await _so({"apagar": 1}, "ultimo_pavio")
		j.heroi.espacos[0] = "apagar"
		j.heroi.mudou.emit()
		f.habilidades = ["apagar"]
		for i in quantos:
			_a(Vector3(i - 1.5, 0, 3)).por_estado("queimadura", 50, f)
		f._comecar_habilidade("apagar")
		await _ate(func() -> bool: return float(f.recargas.get("apagar", 0.0)) > 0.0, 2.0)
		var toda := float(f.regra_de("apagar")["recarga_s"])
		confere(absf(float(f.recargas["apagar"]) - toda * (0.5 if quantos == 4 else 1.0)) < 0.1, "%d apagados: faltam %.1f" % [quantos, f.recargas["apagar"]])
		await _fechar()


func teste_brasa_funda_o_chao_arde_4_s() -> void:
	await _so({}, "brasa_funda")
	var corpo := _um_corpo(Vector3(0, 0, 3))
	f._comecar_habilidade("estalar")
	await _ate(func() -> bool: return corpo.gasto, 2.0)
	await _passos(2)
	igual(j.meu.brasas.size(), 1, "o chão ficou aceso")
	var a := _a(Vector3(0, 0, 3.5))
	await _passos(65)
	confere(a.vida < 5000 and a.estados.esta("queimadura"), "quem está lá arde")
	await _passos(200)
	igual(j.meu.brasas.size(), 0, "por 4 s")
	await _fechar()


func teste_cinza_quente_e_a_frente_deles() -> void:
	await _so({}, "cinza_quente")
	var corpo := _um_corpo(Vector3(0, 0, 3))
	f._comecar_habilidade("estalar")
	await _ate(func() -> bool: return corpo.gasto, 2.0)
	await _passos(2)
	igual([f.comando.animo_pct, f.comando.animo_s > 4.5], [25.0, true], "25% por 5 s")
	await _fechar()
	await _so({}, "a_frente_deles")
	var parado := [f.comando.golpe_em(null, 10.0, false), j.heroi.vezes("velocidade_ao_andar_pct")]
	await _um_lacaio(Vector3(0, 0, 3))
	j.mandar_avancar(f.position + Vector3(0, 0, 5), null, f.regra_de("avancar"), f)
	await _passos(2)
	confere(absf(f.comando.golpe_em(null, 10.0, false) / float(parado[0]) - 1.25) < 0.01, "bate 25% mais")
	confere(absf(j.heroi.vezes("velocidade_ao_andar_pct") - float(parado[1]) - 0.15) < 0.001, "anda 15%% mais depressa: %.3f, %.3f" % [parado[1], j.heroi.vezes("velocidade_ao_andar_pct")])
	await _fechar()


func teste_ordem_que_rende_e_ninguem_cai_sozinho() -> void:
	await _so({}, "ordem_que_rende")
	await _um_lacaio(Vector3(0, 0, 3))
	j.mandar_avancar(f.position + Vector3(0, 0, 5), null, f.regra_de("avancar"), f)
	await _passos(2)
	f.recargas["avancar"] = 10.0
	for i in 3:
		_a(Vector3(i, 0, 4), "restolha").apanhar(99999, f)
	confere(absf(float(f.recargas["avancar"]) - (10.0 - float(f.regra_de("avancar")["recarga_s"]) * 0.6)) < 0.1, "60%% da recarga de volta: %.1f" % f.recargas["avancar"])
	await _fechar()
	await _so({}, "ninguem_cai_sozinho")
	var viz := _a(Vector3(1.5, 0, 2), "restolha")
	_a(Vector3(0, 0, 2), "restolha").apanhar(99999, f, "", "golpe")
	await _passos(2)
	igual(viz.estado, Campones.Estado.TROPECA, "o vizinho tropeça")
	await _fechar()


func teste_cova_funda_da_um_de_elite_por_um_tempo() -> void:
	await _so({"cova_antiga": 1}, "cova_funda")
	j.heroi.espacos[0] = "cova_antiga"
	j.heroi.mudou.emit()
	j.abrir_cova(f.position + Vector3(0, 0, 2), f.regra_de("cova_antiga"), f)
	await _ate(func() -> bool: return not j.lacaios.is_empty(), 4.0)
	await _ate(func() -> bool: return j.lacaios[0].pronto, 3.0)
	var l: Lacaio = j.lacaios[0]
	confere(l.elite, "de elite")
	var forte := l.vida_maxima
	l._elite_s = 0.05
	await _passos(6)
	confere(not l.elite and l.vida_maxima < forte and l.vivo(), "e volta a ser como os outros")
	await _fechar()


func teste_erguer_andando_olho_de_copista_e_pavio_curto() -> void:
	for id: String in ["", "erguer_andando"]:
		await _so({}, id)
		j._corpo_antigo(f.position + Vector3(0, 0, 9), j.meu)
		f.comando.esperas["ergue"] = 0.0
		j._passo_dos_corpos(j.meu)
		igual(j.lacaios.size(), 1 if id != "" else 0, "%s: a 9 m" % id)
		await _fechar()
	await _so({}, "olho_de_copista")
	var a := _a(Vector3(0, 0, 1.5))
	var antes := f.comando.dano_de_critico()
	for i in 5:
		f.ferir_com(a, 5, "", "golpe", true)
	igual(snappedf(f.comando.dano_de_critico() - antes, 0.1), 24.0, "8% por crítico, até três")
	await _passos(5 * 60 + 5)
	igual(f.comando.dano_de_critico(), antes, "por 5 s")
	await _fechar()
	for id: String in ["", "pavio_curto"]:
		await _so({"vela_posta": 1}, id)
		j.heroi.espacos[0] = "vela_posta"
		j.heroi.mudou.emit()
		_a(Vector3(0, 0, 3))
		var corpo := j._corpo_antigo(f.position + Vector3(8, 0, 0), j.meu)
		corpo.position = f.position + Vector3(2, 0, 0)
		corpo.em_uso = true
		corpo.em_uso = false
		r_modo("botao")
		j.por_vela(f.position, f.regra_de("vela_posta"), f)
		var tiros := [0]
		var conta := func(_d: Vector3, _e: Vector3, _q: String) -> void: tiros[0] += 1
		Eventos.vela_atirou.connect(conta)
		await _passos(roundi(4.2 * 60))
		Eventos.vela_atirou.disconnect(conta)
		r_modo("sozinho")
		igual(tiros[0], 6 if id != "" else 4, "%s: em 4 s" % id)
		await _fechar()


func r_modo(qual: String) -> void:
	Dados.tabela("regras")["erguer"]["modo"] = qual


# --- linhas e passivas ---

func teste_linhas_novas_contam_onde_dizem() -> void:
	await _so()
	var a := _a(Vector3(0, 0, 2))
	var h := j.heroi
	var antes := [f.comando.golpe_em(a, 10.0, false, "fogo"), f.comando.golpe_em(a, 10.0, false, "frio"), float(f.regra_de("sopro")["alcance"]), float(f.regra_de("estalar")["raio"]), float(f.regra_de("vela_posta")["dura_s"])]
	h.equipado["bracos"] = Itens.feita("bracos", 10, "couro_do_coveiro", "raro", {"dano_de_fogo_pct": 10.0, "area_pct": 10.0, "em_vulneravel_pct": 20.0})
	h.equipado["pes"] = Itens.feita("pes", 10, "couro_do_coveiro", "raro", {"duracao_pct": 10.0})
	h.mudou.emit()
	confere(f.comando.golpe_em(a, 10.0, false, "fogo") > int(antes[0]), "dano de fogo no fogo")
	igual(f.comando.golpe_em(a, 10.0, false, "frio"), antes[1], "e não no frio")
	confere(absf(float(f.regra_de("estalar")["raio"]) / float(antes[3]) - 1.1) < 0.001, "Área no Estalar")
	confere(absf(float(f.regra_de("vela_posta")["dura_s"]) / float(antes[4]) - 1.1) < 0.001, "Duração na Vela")
	a.por_estado("vulneravel", 0, f)
	confere(absf(a.estados.resta("vulneravel") / float(Dados.tabela("elementos")["estados"]["vulneravel"]["dura_s"]) - 1.1) < 0.02, "Duração nos estados")
	var com := f.comando.golpe_em(a, 10.0, false)
	h.equipado["bracos"]["extras"].erase("em_vulneravel_pct")
	confere(com > f.comando.golpe_em(a, 10.0, false), "mais em quem está Vulnerável")
	confere(float(f.regra_de("oficio_de_trevas")["raio_m"]) <= float(h.habilidades()["oficio_de_trevas"]["raio_m"]), "a Ultimate não cresce com Área")
	await _fechar()


func teste_rocadoura_larga_e_frio_na_mao() -> void:
	await _so({"avancar": 1, "rocadoura_larga": 2})
	var l := await _um_lacaio(Vector3(0, 0, 4))
	var a := _a(Vector3(0, 0, 5))
	var b := _a(Vector3(1.1, 0, 4))
	l.olhar_para(a.global_position)
	l._golpe_no_ponto()
	confere(absf((5000 - b.vida) / float(5000 - a.vida) - 0.5) < 0.12, "2º grau: metade no vizinho (%d e %d)" % [5000 - a.vida, 5000 - b.vida])
	await _fechar()
	await _so({"sopro": 1, "frio_na_mao": 1})
	a = _a(Vector3(0, 0, 1.2))
	f._imune = 0.0
	f.apanhar(5, a)
	confere(a.estados.esta("lentidao"), "quem lhe bate de perto fica lento")
	a.estados.limpar()
	f._imune = 0.0
	f.apanhar(5, a)
	confere(not a.estados.esta("lentidao"), "uma vez a cada 6 s")
	await _fechar()
