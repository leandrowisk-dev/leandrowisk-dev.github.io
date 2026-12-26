extends "res://testes/caso_de_partida.gd"
## Sopro frio, Congelamento e Sangramento (livro/lendarios-e-ultimate.md, passo 4): quem para, por quanto tempo, como o gelo parte e como a ferida corre.

var f: Frade


func _so(nos := {}) -> void:
	await abrir()
	f = p.frade as Frade
	p.heroi.nivel = 9
	for id: String in nos:
		p.heroi.nos[id] = nos[id]
	f.aplicar_heroi()
	f.habilidades = ["sopro", "estalar", "estilhaco"]
	f.mana = 100.0
	_sem_critico()


func _sem_critico() -> void:
	p.meu.critico._borda = INF
	p.meu.critico_dos_lacaios._borda = INF


func _gente(onde: Vector3, tipo := "cepo") -> Campones:
	var c := p.criar_campones(tipo, f.position + onde, true)
	c.vida_maxima = 5000
	c.vida = 5000
	return c


func _soprar() -> void:
	f.recargas.erase("sopro")
	f.mana = 100.0
	f.pedir("sopro")
	await ate(func() -> bool: return float(f.recargas.get("sopro", 0.0)) > 0.0, 2.0)


func teste_o_sopro_pega_o_cone_e_poe_lentidao() -> void:
	await _so()
	var a := _gente(Vector3(0, 0, -3))
	var lado := _gente(Vector3(3.5, 0, -0.2))
	var longe := _gente(Vector3(0, 0, -6.2))
	f.olhar_para(a.global_position)
	await _soprar()
	igual([a.vida < 5000, lado.vida < 5000, longe.vida < 5000], [true, false, false], "só quem está no cone de 5 m")
	igual(5000 - a.vida, maxi(roundi(p.meu.habilidade_em(null, 22.0, false, "frio") * Estados.vezes("frio", "cepo", "sopro")), 1), "22 de dano, sem o preço do elemento")
	igual([a.estados.esta("lentidao"), a.estados.esta("congelamento")], [true, false], "da primeira vez, lento")
	confere(absf(a.estados.passo_vezes() - 0.7) < 0.001, "30%% mais devagar: %.2f" % a.estados.passo_vezes())
	confere(absf(a.estados.resta("lentidao") - 3.0) < 0.1, "por 3 s: %.2f" % a.estados.resta("lentidao"))
	igual([roundi(f.mana), roundi(float(f.recargas["sopro"]))], [70, 10], "30 de mana e 10 s de recarga")
	await fechar()


func teste_o_grau_aumenta_dano_e_lentidao() -> void:
	await _so({"sopro": 3})
	igual([f.regra_de("sopro")["dano"], f.regra_de("sopro")["lentidao_pct"]], [38.0, 50.0], "3º grau")
	var a := _gente(Vector3(0, 0, -3))
	f.olhar_para(a.global_position)
	p.soprar(f.regra_de("sopro"), f)
	confere(absf(a.estados.passo_vezes() - 0.5) < 0.001, "metade")
	# um frio mais fraco por cima não o solta
	a.por_estado("lentidao", 0, f)
	confere(absf(a.estados.passo_vezes() - 0.5) < 0.001, "fica o mais forte")
	await fechar()


func teste_sopro_em_quem_ja_esta_lento_congela_por_um_segundo() -> void:
	await _so()
	var a := _gente(Vector3(0, 0, -2.5))
	f.olhar_para(a.global_position)
	a.por_estado("lentidao", 0, f)
	p.soprar(f.regra_de("sopro"), f)
	igual([a.congelado(), a.estados.esta("vulneravel"), a.estados.esta("lentidao")], [true, true, false], "no gelo, e leva mais")
	igual(a.estado, Campones.Estado.TROPECA, "parou")
	await jogar(0.3)
	var mao := a.ator.esqueleto.find_bone("mixamorig_LeftHand")
	var pose := a.ator.esqueleto.get_bone_global_pose(mao).origin
	await jogar(0.4)
	confere(a.congelado(), "ainda aos 0,7 s")
	var andou := a.ator.esqueleto.get_bone_global_pose(mao).origin.distance_to(pose)
	confere(andou < 0.01, "a pose para: %.3f" % andou)
	confere(await ate(func() -> bool: return not a.congelado(), 0.6), "acaba ao fim de 1 s")
	# descansa 6 s: outro sopro só o atrasa
	a.por_estado("lentidao", 0, f)
	p.soprar(f.regra_de("sopro"), f)
	igual([a.congelado(), a.estados.esta("lentidao")], [false, true], "não para duas vezes seguidas")
	await fechar()


func teste_geada_congela_logo_e_gelo_grosso_dura_mais() -> void:
	await _so({"sopro": 1, "geada": 1})
	var a := _gente(Vector3(0, 0, -2.5))
	f.olhar_para(a.global_position)
	p.soprar(f.regra_de("sopro"), f)
	confere(absf(a.estados.resta("congelamento") - 1.2) < 0.03, "1,2 s: %.2f" % a.estados.resta("congelamento"))
	confere(not a.estados.esta("lentidao"), "em vez de Lentidão")
	await fechar()
	await _so({"sopro": 1, "geada": 1, "gelo_grosso": 2})
	a = _gente(Vector3(0, 0, -2.5))
	f.olhar_para(a.global_position)
	p.soprar(f.regra_de("sopro"), f)
	confere(absf(a.estados.resta("congelamento") - 1.8) < 0.03, "mais 0,3 s por grau: %.2f" % a.estados.resta("congelamento"))
	await fechar()


func teste_golpe_de_frio_em_quem_esta_lento_tambem_congela() -> void:
	await _so()
	var a := _gente(Vector3(0, 0, -1.5))
	a.por_estado("lentidao", 0, f)
	f.ferir_com(a, 10, "frio", "golpe", false)
	confere(not a.congelado(), "o 1º golpe ainda não")
	f.ferir_com(a, 10, "frio", "golpe", false)
	confere(a.congelado(), "o 2º, sim")
	await fechar()


func teste_no_chefe_o_gelo_enche_a_barra_e_nao_o_prende() -> void:
	await _so()
	var a := _gente(Vector3(0, 0, -2.0), "capataz")
	a.estados = Estados.new(true)
	a.por_estado("congelamento", 0, f)
	igual([a.congelado(), a.estados.barra > 0.0], [false, true], "barra, e não gelo")
	await fechar()


func teste_fogo_derrete_o_gelo_e_ele_volta_a_andar() -> void:
	await _so()
	var a := _gente(Vector3(0, 0, -2.0))
	a.por_estado("congelamento", 0, f)
	confere(a.congelado(), "no gelo")
	a.por_estado("queimadura", 20, f)
	igual([a.congelado(), a.estado == Campones.Estado.TROPECA, a.estados.molhado > 0.0], [false, false, true], "derreteu, solta-se e fica molhado")
	await fechar()


func teste_estalar_ao_lado_parte_o_gelo_e_fere_os_vizinhos() -> void:
	await _so()
	var a := _gente(Vector3(0, 0, -4.0))
	var viz := _gente(Vector3(1.6, 0, -4.0))
	var fora := _gente(Vector3(3.2, 0, -4.0))
	a.por_estado("congelamento", 0, f)
	var viu := [0]
	var conta := func(_o: Vector3, _r: float) -> void: viu[0] += 1
	Eventos.gelo_partiu.connect(conta)
	var antes := a.antes_do_golpe()
	a.apanhar(100, f, "", "estalar")
	var tirou := 5000 - a.vida
	p.depois_do_golpe(a, antes, p.meu, f, "", "estalar", false)
	igual([a.congelado(), 5000 - viz.vida, 5000 - fora.vida, viu[0]], [false, roundi(tirou * 0.4), 0, 1], "partiu: 40% a quem está a 2 m")
	confere(a.estados.esta("vulneravel"), "e continua a levar mais")
	# dentro de 6 s o mesmo não volta a dar cacos
	a.estados._desde_parar = INF
	a.por_estado("congelamento", 0, f)
	antes = a.antes_do_golpe()
	a.apanhar(100, f, "", "estalar")
	p.depois_do_golpe(a, antes, p.meu, f, "", "estalar", false)
	igual(viu[0], 1, "uma vez a cada 6 s")
	Eventos.gelo_partiu.disconnect(conta)
	await fechar()


func teste_o_golpe_comum_nao_parte_o_gelo_mas_o_critico_parte() -> void:
	await _so()
	var a := _gente(Vector3(0, 0, -1.5))
	a.por_estado("congelamento", 0, f)
	f.ferir_com(a, 20, "", "golpe", false)
	confere(a.congelado(), "um golpe de cajado, não")
	f.ferir_com(a, 20, "", "golpe", true)
	confere(not a.congelado(), "um crítico, sim")
	await fechar()


func teste_quem_cai_no_gelo_ainda_da_os_cacos() -> void:
	await _so()
	var a := _gente(Vector3(0, 0, -2.0))
	var viz := _gente(Vector3(1.2, 0, -2.0))
	a.vida = 10
	a.por_estado("congelamento", 0, f)
	f.ferir_com(a, 200, "", "estilhaco", true)
	confere(not a.vivo() and viz.vida < 5000, "caiu, e o gelo partiu")
	await fechar()


func teste_critico_certo_no_gelo_vale_50_e_uma_vez_a_cada_4_s() -> void:
	await _so()
	var a := _gente(Vector3(0, 0, -2.0))
	confere(not p.meu.critico_em(a, false, "estilhaco"), "de pé firme, não")
	a.por_estado("congelamento", 0, f)
	var normal := p.meu.golpe_em(a, 1.0, false)
	confere(p.meu.critico_em(a, false, "estilhaco"), "no gelo, certo")
	confere(absf(p.meu.golpe_em(a, 1.0, true) / float(normal) - 1.5) < 0.05, "vale mais 50%, e não o dano crítico dele")
	confere(not p.meu.critico_em(a, false, "estilhaco"), "e não outra vez já")
	await fechar()


# --- Sangramento ---

func teste_critico_de_osso_abre_uma_ferida_e_o_de_fogo_nao() -> void:
	await _so()
	var a := _gente(Vector3(0, 0, -1.5))
	f.ferir_com(a, 100, "", "golpe", false)
	confere(not a.estados.esta("sangramento"), "sem crítico, não")
	f.ferir_com(a, 100, "", "golpe", true)
	igual([a.estados.esta("sangramento"), a.estados.feridas()], [true, 1], "crítico de osso, sim")
	var b := _gente(Vector3(2, 0, -1.5))
	f.ferir_com(b, 100, "fogo", "golpe", true)
	confere(not b.estados.esta("sangramento"), "crítico de fogo, não")
	f.ferir_com(b, 100, "", "estilhaco", false)
	confere(b.estados.esta("sangramento"), "o Estilhaço, sempre")
	await fechar()


func teste_a_ferida_tira_20_por_cento_em_4_s_e_o_dobro_a_correr() -> void:
	var e := Estados.new()
	e.por("sangramento", 100)
	var parado := 0
	for i in 60 * 5:
		parado += e.passo(PASSO)
	confere(absi(parado - 20) <= 1, "parado: %d" % parado)
	e.por("sangramento", 100)
	var corre := 0
	for i in 60 * 5:
		corre += e.passo(PASSO, true)
	confere(absi(corre - 40) <= 1, "a correr: %d" % corre)


func teste_feridas_somam_ate_tres_e_lasca_fina_da_quatro() -> void:
	var e := Estados.new()
	for i in 5:
		e.por("sangramento", 100)
	igual(e.feridas(), 3, "três")
	await _so({"estalar": 1, "lasca_fina": 2})
	var a := _gente(Vector3(0, 0, -1.5))
	for i in 5:
		a.por_estado("sangramento", 100, f)
	igual(a.estados.feridas(), 4, "com Lasca fina, quatro")
	var antes := a.vida
	a.vida_maxima = 5000
	await jogar(4.6)
	var tirou := antes - a.vida
	confere(absi(tirou - roundi(4 * 20 * 1.2)) <= 4, "e cada uma tira 20%% mais: %d" % tirou)
	await fechar()


func teste_quem_morre_a_sangrar_conta_como_queda_dele() -> void:
	await _so()
	var a := _gente(Vector3(0, 0, -1.5))
	a.vida = 3
	a.por_estado("sangramento", 100, f)
	confere(await ate(func() -> bool: return not a.vivo(), 4.0), "caiu")
	igual([a.ultimo_golpe_de, a.ultimo_com], [f, "sangue"], "e foi ele")
	await fechar()


func teste_os_tres_estados_tem_icone_e_som() -> void:
	for e: String in Dados.tabela("elementos")["estados"]:
		confere(Caras.DOS_ESTADOS.has(e), "%s sem ícone" % e)
		confere(SonsDoJogo.DO_ESTADO.has(e) and FileAccess.file_exists("res://sons/%s.wav" % SonsDoJogo.DO_ESTADO[e]), "%s sem som" % e)


# --- quem está sem arma ---

func teste_quem_foge_sem_arma_passa_pelo_sopro_sem_nada() -> void:
	await _so()
	var a := _gente(Vector3(0, 0, -2.0))
	a.estado = Campones.Estado.FOGE
	f.olhar_para(a.global_position)
	p.soprar(f.regra_de("sopro"), f)
	igual([a.vida, a.estados.vazio()], [5000, true], "vida inteira e sem estado")
	await fechar()


func teste_sopro_que_recolhe_da_4_de_mana_por_corpo_no_cone() -> void:
	await _so({"sopro": 1, "sopro_que_colhe": 1})
	for z: float in [-2.0, -3.0]:
		p._corpo_antigo(f.position + Vector3(0, 0, z), p.meu)
	p._corpo_antigo(f.position + Vector3(0, 0, 3.0), p.meu)
	await passos(3)
	f.olhar_para(f.global_position + Vector3(0, 0, -3))
	f.mana = 10.0
	p.meu.mana_devolvida = Torneira.new(5.0)
	p.soprar(f.regra_de("sopro"), f)
	igual(roundi(f.mana), 18, "dois corpos à frente; o de trás fica")
	await fechar()


func teste_sopro_longo_vira_faixa_de_8_m() -> void:
	await _so({"sopro": 1, "sopro_longo": 1})
	var h := f.regra_de("sopro")
	igual([float(h["alcance"]), float(h["cone"]), snappedf(float(h["dano"]), 0.1)], [8.0, 0.9, 28.6], "8 m, estreito, 30% mais")
	await fechar()


## Quem fugia, via cair um vizinho e recuava voltava a bater fora do grupo de quem luta: ninguém o podia ferir, e a luta não acabava.
func teste_quem_foge_nao_volta_a_luta_por_ver_uma_queda() -> void:
	await _so()
	var a := _gente(Vector3(0, 0, -2.0))
	a.por_estado("queimadura", 50, f)
	a.parado = false
	a.fugir(20.0)
	igual(a.estados.vazio(), true, "ao fugir, a chama fica para trás")
	var b := _gente(Vector3(1.0, 0, -2.0))
	b.apanhar(99999, f)
	await passos(5)
	igual(Campones.Estado.keys()[a.estado], "FOGE", "continua a fugir")
	a.levar_a_carga()
	a.partir_o_gelo()
	igual([a.apanhar(50, f), a.vida, Campones.Estado.keys()[a.estado]], [false, 5000, "FOGE"], "e nada o atinge")
	await fechar()
