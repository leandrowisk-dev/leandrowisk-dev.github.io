extends CasoDeTeste
## Primeiro a nitidez, que muda logo; depois o teto automático: desce sem folga, sobe com ela, só entre bandos, e um celular preso a 30 também volta a subir.

var _r: RitmoDaHorda


## `nitidez` escolhida = só o teto anda, como antes de haver nitidez.
func _novo(comeca := 24, nitidez := 1.0) -> void:
	var h := Dados.tabela("horda")
	_r = RitmoDaHorda.new(h["ritmo_automatico"], h["tetos"]["degraus"], comeca)
	_r.escala_escolhida = nitidez


## `por_s` quadros por segundo durante tantos segundos, com a cena cheia.
func _correr(por_s: float, segundos: float, vivos := -1) -> void:
	for i in roundi(por_s * segundos):
		_r.quadro(roundi(1e6 / por_s), _r.teto() if vivos < 0 else vivos)


func teste_desce_so_entre_bandos() -> void:
	_novo(40)
	_correr(20, 8)
	igual(_r.teto(), 40, "mudou a meio da luta")
	confere(_r.entre_bandos(), "não mudou")
	igual(_r.teto(), 24, "um degrau")


func teste_sobe_com_folga_e_a_cena_cheia() -> void:
	_novo()
	_correr(60, 20, 3)
	confere(not _r.entre_bandos(), "subiu com a cena quase vazia")
	_correr(60, 12)
	_r.entre_bandos()
	igual(_r.teto(), 40, "com folga")


func teste_celular_preso_a_trinta_volta_a_subir() -> void:
	_novo(40)
	_correr(20, 6)
	_r.entre_bandos()
	igual(_r.teto(), 24, "desceu")
	_correr(30, 60)
	_r.entre_bandos()
	igual(_r.teto(), 40, "preso a 30 e sem descer: tenta subir")


func teste_preso_a_trinta_que_falha_espera_cada_vez_mais() -> void:
	_novo()
	var mudou := 0
	for s in 600:  # aos 24 anda a 30, aos 40 cai para 22
		_correr(30.0 if _r.teto() < 40 else 22.0, 1.0)
		if s % 10 == 0:
			mudou += int(_r.entre_bandos())
	confere(mudou >= 2 and mudou <= 12, "%d mudanças em 10 minutos" % mudou)


func teste_devagar_e_sem_folga_fica_no_degrau_de_baixo() -> void:
	_novo(14)
	_correr(36, 120)
	_r.entre_bandos()
	igual(_r.teto(), 14, "a 36 por segundo não há folga, nem está preso")


func teste_trocar_de_aba_nao_conta() -> void:
	_novo()
	for i in 10:
		_r.quadro(5_000_000, 24)
	confere(not _r.quer_mudar(), "contou a pausa")


func teste_a_nitidez_desce_antes_dos_inimigos_e_a_meio_da_luta() -> void:
	_novo(40, 0.0)
	_correr(20, 6)
	igual([_r.escala(), _r.teto()], [0.85, 40], "primeiro degrau, sem esperar pelo fim da luta")
	confere(not _r.quer_mudar(), "e ninguém a menos")
	_correr(20, 5)
	igual(_r.escala(), 0.7, "segundo")
	_correr(20, 6)
	_r.entre_bandos()
	igual([_r.escala(), _r.teto()], [0.7, 24], "só depois saem inimigos")


func teste_a_subir_voltam_primeiro_os_inimigos() -> void:
	_novo(40, 0.0)
	_correr(20, 11)
	_r.por_teto(24)
	_correr(60, 40)
	igual(_r.escala(), 0.7, "com inimigos por voltar a nitidez espera")
	_r.entre_bandos()
	igual(_r.teto(), 40, "inimigos")
	_correr(60, 40)
	igual(_r.escala(), 1.0, "e a nitidez inteira")


func teste_a_nitidez_que_nao_aguenta_nao_vai_e_volta() -> void:
	_novo(40, 0.0)
	var mudou := 0
	var antes := _r.escala()
	for s in 600:
		_correr({1.0: 25.0, 0.85: 50.0, 0.7: 60.0}[_r.escala()], 1.0)
		mudou += int(_r.escala() != antes)
		antes = _r.escala()
	confere(mudou >= 3 and mudou <= 14, "%d mudanças em 10 minutos" % mudou)


func teste_escolhida_nas_opcoes_a_nitidez_nao_mexe() -> void:
	_novo(40, 0.7)
	_correr(20, 6)
	igual(_r.escala(), 0.7, "a dele")
	confere(_r.quer_mudar(), "e os inimigos é que descem")


func teste_num_ecra_denso_o_mundo_nao_passa_dos_pontos() -> void:
	_novo(24, 0.0)
	_r.por_ecra(Vector2i(1280, 592))
	confere(is_equal_approx(_r.escala(), 1.0), "ecrã normal: nitidez inteira")
	_r.por_ecra(Vector2i(2868, 1320))
	var e := _r.escala()
	confere(e > 0.75 and 2868.0 * e * 1320.0 * e <= 2400001.0, "ecrã denso: %.2f da largura" % e)
	_correr(10, 8)
	e = _r.escala()
	confere(e > 0.6 and 2868.0 * e * 1320.0 * e >= 1399999.0, "a sofrer, ainda se vê bem: %.2f" % e)
	_r.escala_escolhida = 1.0
	_r.por_ecra(Vector2i(2400, 1080))
	confere(is_equal_approx(_r.escala(), 1.0), "Máxima nas Opções é mesmo máxima")
