extends CasoDeJornada
## Um texto grande de cada vez, por ordem: perigo, guerra, lugar, conselho.

var _hud: Hud
var _falas: Conselhos


func _tela() -> void:
	await _abrir()
	_hud = Hud.new()
	_falas = Conselhos.new()
	add_child(_hud)
	add_child(_falas)
	_falas.jornada = j
	_falas.hud = _hud
	_falas.set_physics_process(false)
	_hud.seguir(j)
	j.set_physics_process(false)
	j.sem_luta = 9.0


func _tirar() -> void:
	_falas.queue_free()
	_hud.queue_free()
	await _fechar()


func _a_vista() -> Array[String]:
	var saida: Array[String] = []
	if _hud._conselho.modulate.a > 0.0:
		saida.append(_hud._conselho.text)
	if _hud._anuncio.modulate.a > 0.0:
		saida.append(_hud._anuncio.text)
	if _hud.faixa.visible:
		saida.append(_hud.faixa._titulo)
	return saida


## Anota a ordem em que os textos aparecem, e confere em cada quadro que há um só.
func _ver(segundos: float) -> Array[String]:
	var ordem: Array[String] = []
	var juntos: Array[String] = []
	while segundos > 0.0:
		await get_tree().process_frame
		segundos -= get_process_delta_time()
		var agora := _a_vista()
		if agora.size() > 1:
			juntos = agora
		if agora.size() == 1 and (ordem.is_empty() or ordem[-1] != agora[0]):
			ordem.append(agora[0])
	igual(juntos, [] as Array[String], "dois textos ao mesmo tempo")
	return ordem


func teste_perigo_guerra_lugar_conselho_um_de_cada_vez() -> void:
	await _tela()
	Eventos.aviso.emit("conselho", 0.6)
	_hud.anunciar("lugar", Estilo.TEXTO, 0.6)
	_hud.recado("guerra", "linha", Color.RED, 0.8)
	Eventos.perigo.emit("perigo", 0.6)
	igual(await _ver(6.5), ["perigo", "guerra", "lugar", "conselho"] as Array[String], "a ordem")
	await _tirar()


func teste_o_perigo_interrompe_e_o_outro_volta() -> void:
	await _tela()
	_hud.recado("guerra", "linha", Color.RED, 3.0)
	await _ver(0.8)
	Eventos.perigo.emit("perigo", 0.5)
	igual(await _ver(3.0), ["guerra", "perigo", "guerra"] as Array[String], "a ordem")
	await _tirar()


## Era o que se via no celular: o conselho por cima do nome do lugar e da barra da praça.
func teste_conselho_nao_aparece_em_luta_nem_com_a_barra_aberta() -> void:
	await _tela()
	j.sem_luta = 0.0
	Eventos.aviso.emit("conselho", 0.5)
	igual(await _ver(0.8), [] as Array[String], "no meio da luta")
	j.sem_luta = 9.0
	Eventos.dobre_andou.emit(0.3, 5, 2)
	igual(await _ver(0.8), [] as Array[String], "com o dobre a andar")
	Eventos.dobre_acabou.emit(true)
	igual(await _ver(0.8), ["conselho"] as Array[String], "depois")
	await _tirar()


func teste_so_as_licoes_do_aperto_falam_no_meio_da_luta() -> void:
	await _tela()
	_falas.set_physics_process(true)
	_falas.vistos.append_array(["andar", "atacar"])
	j.sem_luta = 0.0
	_falas.dizer("ponto")
	_falas.dizer("sino")
	igual(await _ver(1.0), [Conselhos.TEXTOS["sino"][0]] as Array[String], "só a do sino")
	for qual in Conselhos.NA_LUTA:
		confere(Conselhos.TEXTOS.has(qual), "não existe: " + qual)
	await _tirar()


func teste_nome_de_lugar_atrasado_nao_aparece() -> void:
	await _tela()
	_hud.recado("guerra", "linha", Color.RED, 1.5)
	_hud.anunciar("lugar", Estilo.TEXTO, 1.0, 0.5)
	igual(await _ver(3.0), ["guerra"] as Array[String], "o nome venceu à espera")
	await _tirar()


func teste_a_barra_do_dobre_diz_o_que_falta() -> void:
	igual([TextosDaGuerra.lacaios_na_praca(1, 2), TextosDaGuerra.lacaios_na_praca(5, 2)], ["Traga lacaios à praça: 1 de 2", "Os seus seguram a praça"], "5 de 2 não se entende")


## Via-se na praça "Daqui a um minuto marcham", com eles já a tomá-la.
func teste_noticia_da_guerra_que_ja_passou_nao_aparece() -> void:
	await _tela()
	j.sem_luta = 0.0
	_hud.voz.pedir(Voz.Ordem.PERIGO, "perigo", Color.WHITE, 0.8, 2.0)
	_hud.dizer_da_guerra("marcham daqui a um minuto", 1.0)
	_hud.recado("chegaram", "linha", Color.RED, 0.8)
	igual(await _ver(1.5), ["perigo"] as Array[String], "em luta")
	j.sem_luta = 9.0
	igual(await _ver(1.5), ["chegaram"] as Array[String], "depois")
	await _tirar()


func teste_o_nivel_novo_apaga_o_que_esperava() -> void:
	var v := Voz.new()
	for n in [3, 4]:
		v.esquecer(Voz.Ordem.LUGAR, "Nível ")
		v.pedir(Voz.Ordem.LUGAR, "Nível %d" % n, Color.WHITE, 2.0, 8.0)
	igual([v.filas[Voz.Ordem.LUGAR].size(), v.passo(0.1, false, true)["texto"]], [1, "Nível 4"], "só o último")


## Sobre a névoa clara do Nevoeiro o laranja sumia.
func teste_o_texto_do_mundo_tem_contorno() -> void:
	await _tela()
	for l: Label in [_hud._onde, _hud._objetivo, _hud._marcha, _hud._anuncio, _hud._conselho]:
		confere(l.get_theme_constant("outline_size") >= 8 and l.get_theme_color("font_outline_color").a > 0.8, "%s tem contorno escuro" % l.name)
	await _tirar()


func _fraco_na_fila() -> int:
	return (await _ver(0.9)).count(Conselhos.FRACO)


## Quem começa vai ao evento com pouca vida: uma linha diz para beber antes, e só uma por evento.
func teste_conselho_da_vida_so_perto_com_pouca_vida_e_some_ao_beber() -> void:
	await _tela()
	var f := j.frade
	f.vida = int(f.vida_maxima * 0.6)
	_falas._ver_se_esta_fraco(50.0)
	igual(await _fraco_na_fila(), 0, "com mais de metade da vida")
	f.vida = int(f.vida_maxima * 0.4)
	_falas._ver_se_esta_fraco(400.0)
	igual(await _fraco_na_fila(), 0, "longe demais")
	_falas._ver_se_esta_fraco(50.0)
	igual(await _fraco_na_fila(), 1, "perto e com pouca vida")
	confere(_hud._conselho.get_theme_constant("outline_size") >= 4, "sem contorno")
	confere(not get_tree().paused, "parou o jogo")
	f.vida = f.vida_maxima
	_falas._physics_process(0.1)
	await _ver(0.8)
	igual(await _fraco_na_fila(), 0, "ficou depois de ele beber")
	await _tirar()


func teste_evento_perto_pede_o_conselho_da_vida_uma_vez() -> void:
	await _tela()
	_falas.set_physics_process(false)
	_tomar("vilar_do_ermo")
	confere(j.regente._comecar("transbordo"), "o evento não começou")
	_falas._da_vida = false
	j.frade.vida = int(j.frade.vida_maxima * 0.4)
	j.frade.position = j.regente.agora.centro() + Vector3(60, 0, 0)
	Eventos.evento_comecou.emit("transbordo")
	confere(_falas._da_vida, "o evento perto não pediu o conselho")
	_falas._da_vida = false
	Eventos.evento_andou.emit("transbordo", "onda")
	confere(not _falas._da_vida, "pediu outra vez no mesmo evento")
	await _tirar()
