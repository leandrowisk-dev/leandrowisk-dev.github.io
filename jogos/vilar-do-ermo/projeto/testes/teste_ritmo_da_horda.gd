extends CasoDeTeste
## O teto automático: desce sem folga, sobe com ela, só entre bandos, e um celular preso a 30 também volta a subir.

var _r: RitmoDaHorda


func _novo(comeca := 24) -> void:
	var h := Dados.tabela("horda")
	_r = RitmoDaHorda.new(h["ritmo_automatico"], h["tetos"]["degraus"], comeca)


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
