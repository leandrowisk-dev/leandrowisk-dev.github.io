extends CasoDeJornada
## As 12 vozes: o aviso de perigo toca até ao fim, haja o que houver por cima.


func _antes() -> void:
	Som.calar()


func teste_aviso_de_perigo_nao_e_cortado_por_muitos_golpes() -> void:
	_antes()
	Som.tocar("alerta")
	var aviso := _que_tocam("alerta")
	igual(aviso.size(), 1, "o aviso toca")
	for i in 40:
		Som.tocar("golpe")
	igual(_que_tocam("alerta"), aviso, "e continua, na mesma voz")
	igual(_que_tocam("golpe").size(), Som.IGUAIS, "40 golpes não enchem as vozes")
	Som.calar()


func teste_com_avisos_em_todas_as_vozes_nenhum_se_perde() -> void:
	_antes()
	for i in Som.VOZES + 2:
		Som.tocar("alerta")
	igual(_que_tocam("alerta").size(), Som.VOZES + 2, "todos os avisos")
	Som.tocar("golpe")
	igual(_que_tocam("golpe").size(), 0, "o golpe é que se cala")
	Som.calar()


func _que_tocam(nome: String) -> Array:
	return Som._vozes.filter(func(v: AudioStreamPlayer) -> bool: return v.playing and Som._toca.get(v, "") == nome)


func teste_o_mesmo_golpe_nao_soa_duas_vezes_seguidas() -> void:
	_antes()
	var antes := ""
	var ja := {}
	for i in 30:
		var agora: String = Som.call("_uma_de", "golpe")
		confere(agora != antes, "repetiu %s" % agora)
		antes = agora
		ja[agora] = true
	igual(ja.size(), 3, "as três gravações")
	igual(Som.call("_uma_de", "alerta"), "alerta", "quem só tem uma")


## Um golpe em muita gente é uma pancada, e quem bate sem parar ouve cada uma mais baixo.
func teste_muita_gente_num_golpe_e_uma_pancada_so() -> void:
	_antes()
	var s := SonsDoJogo.new()
	add_child(s)
	var ele := Lutador.new()
	var gente := Lutador.new()
	s.frade = ele
	for i in 40:
		Eventos.golpe_acertou.emit(ele, gente, 5)
	await get_tree().process_frame
	igual(_que_tocam("golpe").size(), 1, "40 num golpe")
	var forte := (_que_tocam("golpe")[0] as AudioStreamPlayer).volume_db
	for i in 12:
		OS.delay_msec(60)
		Eventos.golpe_acertou.emit(ele, gente, 5)
		await get_tree().process_frame
	confere(_que_tocam("golpe").all(func(v: AudioStreamPlayer) -> bool: return v.volume_db < forte - 3.0), "não abrandou")
	Eventos.golpe_acertou.emit(gente, ele, 5)
	igual(_que_tocam("dano").size(), 1, "o que ele leva é outro som")
	s.frade = null
	s.queue_free()
	for quem: Lutador in [ele, gente]:
		if quem.ator:
			quem.ator.free()  # nunca entrou em cena: não sai com o dono
		quem.free()
	Som.calar()


func teste_as_vozes_a_mais_soltam_se() -> void:
	_antes()
	for i in Som.VOZES + 5:
		Som.tocar("alerta")
	Som.calar()
	Som.tocar("golpe")
	igual(Som._vozes.size(), Som.VOZES, "vozes depois do aperto")
	Som.calar()


## Refazer a cena (hoje só os testes e o robô o fazem) deixava 51 ouvintes do som para trás, e o seguinte tocava por cima.
func teste_quem_sai_de_cena_deixa_de_ouvir() -> void:
	var antes := _ouvintes()
	for i in 3:
		var s := SonsDoJogo.new()
		add_child(s)
		confere(_ouvintes() > antes, "ninguém ouve")
		s.queue_free()
		await get_tree().process_frame
		await get_tree().process_frame
	igual(_ouvintes(), antes, "ouvintes depois de sair")


func _ouvintes() -> int:
	var n := 0
	for sinal: Dictionary in Eventos.get_signal_list():
		n += Eventos.get_signal_connection_list(sinal["name"]).size()
	return n


## Com a sala cheia, o som comum entra mais baixo; o aviso e o que se pediu inteiro entram como sempre, e ninguém os corta.
func teste_sala_cheia_baixa_os_comuns_e_poupa_os_avisos() -> void:
	_antes()
	Som.tocar("lenha", -2.0)
	igual((_que_tocam("lenha")[0] as AudioStreamPlayer).volume_db, -2.0, "sozinho, como se pediu")
	for n: String in ["lenha", "pa", "bau", "ferro", "trincos", "evento", "tomado", "nivel"]:
		Som.tocar(n)
	Som.tocar("malho", -2.0)
	confere((_que_tocam("malho")[0] as AudioStreamPlayer).volume_db <= -7.0, "o décimo entra baixo: %.1f" % (_que_tocam("malho")[0] as AudioStreamPlayer).volume_db)
	Som.tocar("mare_avisa")
	igual((_que_tocam("mare_avisa")[0] as AudioStreamPlayer).volume_db, 0.0, "o aviso entra inteiro")
	Som.nao_cortar("vitoria")
	Som.tocar("vitoria")
	var voz := _que_tocam("vitoria")
	for i in 30:
		Som.tocar(["golpe", "queda_corpo", "flecha", "critico"][i % 4])
	igual(_que_tocam("vitoria"), voz, "o que se pediu inteiro continua")
	igual(_que_tocam("mare_avisa").size(), 1, "e o aviso também")
	Som._inteiros.erase("vitoria")
	Som.calar()
