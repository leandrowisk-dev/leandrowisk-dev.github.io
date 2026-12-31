extends CasoDeTeste
## O que se solta quando uma tela tapa o mundo, e que volta tudo como estava.


func teste_uma_tela_que_tapa_tudo_solta_o_mundo_e_ele_volta_igual() -> void:
	var v := get_viewport()
	v.scaling_3d_scale = 0.85
	MundoCoberto.cobrir(v)
	igual(v.disable_3d, true, "o mundo não se desenha")
	confere(v.scaling_3d_scale < 0.2, "as memórias dele são soltas: nitidez %.2f" % v.scaling_3d_scale)
	MundoCoberto.descobrir(v, 0.85)
	igual(v.disable_3d, false, "volta")
	confere(is_equal_approx(v.scaling_3d_scale, 0.85), "com a nitidez que tinha")
	MundoCoberto.descobrir(v)


## As abas do Livro juntavam a pintura umas das outras: 172 MB nas Opções, com o teto em 155.
func teste_virar_a_pagina_larga_a_pintura_da_outra() -> void:
	for nome: String in ["luta", "itens", "telas", "muro.jpg", "mapa.jpg"]:
		Folhas.imagem(nome)
	Folhas.virar()
	confere("muro.jpg" not in Folhas.lidas() and "mapa.jpg" not in Folhas.lidas(), "ficou uma pintura: %s" % [Folhas.lidas()])
	confere("telas" in Folhas.lidas() and "itens" in Folhas.lidas(), "o que todas usam fica")
	Folhas.soltar()


func teste_nas_medidas_do_robo_o_ritmo_nao_mexe() -> void:
	var d: Dictionary = Dados.tabela("horda")
	var r := RitmoDaHorda.new(d["ritmo_automatico"], d["tetos"]["degraus"], 40)
	RitmoDaHorda.travado = true
	for i in 400:
		r.quadro(100000, 40)  # dez quadros por segundo
	r.entre_bandos()
	RitmoDaHorda.travado = false
	igual([r.teto(), r.escala()], [40, 1.0], "a máquina carregada não baixa o que se mede")
	for i in 400:
		r.quadro(100000, 40)
	confere(r.escala() < 1.0, "solto, baixa")
