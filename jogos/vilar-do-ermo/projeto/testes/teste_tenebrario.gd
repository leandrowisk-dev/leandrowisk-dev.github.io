extends "res://testes/caso_de_partida.gd"
## O Tenebrário (livro/lendarios-e-ultimate.md, passo 7): conta até sete, apaga no oitavo; como cai e o que faz nas mãos da Mão Fria.

var f: Frade


func _so(nos := {}, elemento := "") -> void:
	await abrir()
	f = p.frade as Frade
	p.heroi.nivel = 9
	for id: String in nos:
		p.heroi.nos[id] = nos[id]
	var item := Itens.feita("arma", 10, "castical_de_trevas")
	if elemento != "":
		item["elemento"] = elemento
	p.heroi.equipado["arma"] = item
	p.heroi.mudou.emit()
	f.aplicar_heroi()
	p.meu.critico._borda = INF


func _gente(onde: Vector3, tipo := "cepo") -> Campones:
	var c := p.criar_campones(tipo, f.position + onde, true)
	c.vida_maxima = 9000
	c.vida = 9000
	return c


func _bater() -> void:
	await ate(func() -> bool: return not f.preso() and f._entre_golpes <= 0.0, 3.0)
	f.pedir("atacar")
	await ate(func() -> bool: return f.ator.acao == "attack", 1.0)
	await ate(func() -> bool: return not f.preso(), 3.0)


func teste_e_de_fogo_e_leva_o_modelo_proprio() -> void:
	await _so()
	igual([Itens.tipo(p.heroi.equipado["arma"]), p.heroi.elemento_da_arma(), Itens.modelo(p.heroi.equipado["arma"])], ["tenebrario", "fogo", "2"], "tipo, elemento, modelo")
	await fechar()
	await _so({}, "frio")
	igual(p.heroi.elemento_da_arma(), "frio", "o elemento da peça manda")
	await fechar()
	await _so({"mao_pesada": 1, "voto_mao_fria": 1})
	igual(p.heroi.elemento_da_arma(), "frio", "Mão Fria sem elemento na peça: frio")
	await fechar()


func teste_sete_golpes_sete_velas_e_o_oitavo_apaga_as() -> void:
	await _so()
	var a := _gente(Vector3(0, 0, -1.6))
	var atras := _gente(Vector3(0, 0, 2.2))
	var ali := f.position
	for i in 7:
		f.position = ali  # o golpe empurra-o e leva-o para a frente: cada um no seu lugar
		a.position = ali + Vector3(0, 0, -1.6)
		atras.position = ali + Vector3(0, 0, 2.2)
		await _bater()
		igual(f.velas_acesas, i + 1, "acesas depois do golpe %d" % (i + 1))
	igual(atras.vida, 9000, "até aqui, quem está atrás está inteiro")
	a.estados.limpar()
	f.position = ali
	a.position = ali + Vector3(0, 0, -1.6)
	atras.position = ali + Vector3(0, 0, 2.2)
	var soprou := [0]
	var conta := func(_q: Node3D, _r: float, _e: bool) -> void: soprou[0] += 1
	Eventos.tenebrario_soprou.connect(conta)
	var esperado := roundi(p.meu.golpe_em(null, 2.0, false, "fogo") * Estados.vezes("fogo", "cepo", "golpe_em_volta"))
	await _bater()
	Eventos.tenebrario_soprou.disconnect(conta)
	igual([f.velas_acesas, soprou[0], 9000 - atras.vida], [0, 1, esperado], "o oitavo apaga todas e fere em volta a 3 m, com o dobro")
	await fechar()


func teste_um_golpe_em_quatro_pessoas_acende_uma_so() -> void:
	await _so()
	for x: float in [-1.0, -0.3, 0.3, 1.0]:
		_gente(Vector3(x, 0, -1.8))
	await _bater()
	igual(f.velas_acesas, 1, "conta golpes, e não pessoas")
	await fechar()


func teste_falhar_nao_muda_a_conta_e_dez_segundos_parado_apagam_uma_a_uma() -> void:
	await _so()
	f.por_velas(3)
	await _bater()
	igual(f.velas_acesas, 3, "no vazio: nem mais nem menos")
	f._sem_acertar = 9.5
	await jogar(1.3)
	igual(f.velas_acesas, 3, "aos 10 s ainda as três")
	await jogar(0.4)
	igual(f.velas_acesas, 2, "depois uma")
	await jogar(2.1)
	igual(f.velas_acesas, 0, "e outra a cada segundo")
	await fechar()


func teste_as_sete_nao_se_gastam_sem_ninguem_por_perto() -> void:
	await _so()
	f.por_velas(7)
	await _bater()
	igual(f.velas_acesas, 7, "ficam à espera")
	await fechar()


func teste_trocar_de_arma_ou_cair_apaga_as() -> void:
	await _so()
	f.por_velas(4)
	p.heroi.equipado["arma"] = Itens.feita("arma", 10, "baculo")
	p.heroi.mudou.emit()
	f.aplicar_heroi()
	await passos(2)
	igual(f.velas_acesas, 0, "outra arma")
	await fechar()
	await _so()
	f.por_velas(4)
	f.apanhar(99999, null)
	igual(f.velas_acesas, 0, "caiu")
	await fechar()


func teste_com_mao_fria_o_sopro_vai_em_frente_ate_6_m() -> void:
	await _so({"mao_pesada": 1, "voto_mao_fria": 1})
	var a := _gente(Vector3(0, 0, -4.5))
	var atras := _gente(Vector3(0, 0, 5.2))
	f.olhar_para(a.global_position)
	f.por_velas(7)
	await _bater()
	igual([f.velas_acesas, a.vida < 9000, atras.vida], [0, true, 9000], "em frente, e não em volta")
	await fechar()


func teste_cera_nova_recomeca_com_velas_e_dorme_noutra_arma() -> void:
	await _so()
	p.heroi.equipado["cabeca"] = Poderes.por(Itens.feita("cabeca", 10, "couro_do_coveiro", "lendario"), "cera_nova", 1.0)
	p.heroi.mudou.emit()
	igual([p.heroi.serve_o_poder("cera_nova"), p.heroi.porque_dorme("cera_nova")], [true, ""], "acordado")
	_gente(Vector3(0, 0, -1.6))
	f.por_velas(7)
	await _bater()
	igual(f.velas_acesas, 3, "ficam três")
	p.heroi.equipado["arma"] = Itens.feita("arma", 10, "baculo")
	p.heroi.mudou.emit()
	igual(p.heroi.porque_dorme("cera_nova"), "Dorme: só com um Tenebrário na mão", "com cajado, dorme e diz porquê")
	await fechar()


func teste_so_cai_depois_da_primeira_cidade_e_a_terceira_garante_um() -> void:
	var sorte := RandomNumberGenerator.new()
	sorte.seed = 5
	var antes := 0
	var depois := 0
	for i in 400:
		antes += int(Itens.tipo(Itens.sortear(sorte, 20, "comum", "arma", 0)) == "tenebrario")
		depois += int(Itens.tipo(Itens.sortear(sorte, 20, "comum", "arma", 1)) == "tenebrario")
	igual(antes, 0, "antes da primeira cidade")
	confere(depois > 15 and depois < 110, "depois, como as outras: %d em 400" % depois)
	for semente in 12:
		sorte.seed = semente
		var h := Heroi.new()
		h.nivel = 9
		var tres := Premios.da_cidade(sorte, h, 30, 2, false)
		igual([tres.size(), tres.filter(func(i: Dictionary) -> bool: return Itens.tipo(i) == "tenebrario").size()], [3, 1], "na terceira, um dos três")
		confere(tres.all(func(i: Dictionary) -> bool: return Poderes.cabe(Poderes.da_peca(i), i["encaixe"])), "e cada poder no seu lado")
		h.armas_vistas = ["tenebrario"]
		confere(Premios.da_cidade(sorte, h, 30, 2, false).filter(func(i: Dictionary) -> bool: return Itens.tipo(i) == "tenebrario").size() <= 1, "já o viu: sem garantia")
	var h2 := Heroi.new()
	confere(not h2.abre_o_poder("cera_nova"), "Cera nova só depois de ele ter visto um")
	h2.guardar(Itens.feita("arma", 10, "castical_de_trevas"))
	h2.ligar_poderes()
	confere(h2.abre_o_poder("cera_nova"), "e daí em diante, sim")
	var volta := Heroi.new()
	h2.bolsa.clear()
	volta.from_dict(JSON.parse_string(JSON.stringify(h2.to_dict())))
	confere(volta.ja_viu_arma("tenebrario"), "e o jogo salvo lembra-se")
