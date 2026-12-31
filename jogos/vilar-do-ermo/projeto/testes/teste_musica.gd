extends CasoDeJornada
## Que música toca quando, a mistura, a volta do laço e os dois volumes. O teste mede; ninguém ouve.

const E := MusicaDoJogo.Estado
const D := 1.0 / 60.0

var m: MusicaDoJogo


func _novo() -> void:
	Som.calar()
	m = MusicaDoJogo.new()  # fora da cena: o teste dá os passos


func _por(segundos: float, quer: MusicaDoJogo.Estado) -> void:
	for i in roundi(segundos / D):
		m.passo(D, quer)
		Som._process(D)


func _soa(nome: String) -> float:
	return Som.forca_da_musica("musica_" + nome)


func teste_entra_depressa_e_sai_devagar() -> void:
	_novo()
	_por(6.0, E.CALMA)
	confere(_soa("calma") > 0.5 and _soa("luta") == 0.0, "no vale só a calma: %.2f e %.2f" % [_soa("calma"), _soa("luta")])
	_por(1.0, E.LUTA)
	igual(m.estado, E.LUTA, "estado 1 s depois de acordarem")
	confere(is_equal_approx(_soa("luta"), db_to_linear(-6.0)), "a luta entra inteira em menos de 1 s: %.2f" % _soa("luta"))
	igual(_soa("calma"), 0.0, "a calma cala-se debaixo dela")
	_por(20.0, E.LUTA)
	_por(4.0, E.CALMA)
	igual(m.estado, E.LUTA, "4 s sem ninguém ainda não é sossego")
	_por(3.0, E.CALMA)
	igual(m.estado, E.CALMA, "7 s sem ninguém")
	confere(_soa("luta") > 0.2, "sai devagar: %.2f ao fim de 2 s" % _soa("luta"))
	_por(6.0, E.CALMA)
	igual(_soa("luta"), 0.0, "a luta calou-se")
	igual(Som.onde_vai("musica_luta"), -1.0, "calada, não gasta leitura")
	m.free()


func teste_luta_curta_nao_pisca() -> void:
	_novo()
	_por(3.0, E.CALMA)
	_por(0.1, E.LUTA)
	_por(1.0, E.CALMA)
	igual(m.estado, E.CALMA, "um susto de 0,1 s não muda nada")
	var mudou := 0
	var antes := m.estado
	for i in 10:  # 10 lutas de 2 s, com 3 s entre elas
		_por(2.0, E.LUTA)
		mudou += 1 if m.estado != antes else 0
		antes = m.estado
		_por(3.0, E.CALMA)
		mudou += 1 if m.estado != antes else 0
		antes = m.estado
	igual(mudou, 1, "trocas em 10 lutas seguidas de 2 s")
	m.free()


func teste_chefe_toma_o_lugar_e_devolve() -> void:
	_novo()
	_por(3.0, E.CALMA)
	_por(5.0, E.LUTA)
	_por(2.0, E.CHEFE)
	confere(_soa("chefe") > 0.5 and _soa("luta") == 0.0 and _soa("calma") == 0.0, "o chefe toca sozinho")
	_por(20.0, E.CHEFE)
	_por(6.0, E.LUTA)
	igual(m.estado, E.LUTA, "caiu o chefe, ficou gente")
	var parou := float(Som._musicas["musica_calma"]["parou"])
	confere(parou > 0.0, "a calma lembra onde parou: %.1f s" % parou)
	m.free()


## A camada das Ondas é do tamanho de uma parte da luta: as duas têm de bater no mesmo instante, entre quando entrar.
func teste_as_ondas_batem_com_a_luta() -> void:
	for quanto: float in [0.0, 5.3]:
		_novo()
		_por(3.0, E.CALMA)
		_por(quanto, E.LUTA)
		_por(3.0, E.ONDAS)
		igual(m.estado, E.ONDAS, "estado")
		confere(is_equal_approx(_soa("ondas"), db_to_linear(-6.0)) and is_equal_approx(_soa("luta"), db_to_linear(-6.0)), "soam as duas")
		await esperar(0.3)
		var fora := fposmod(Som.onde_vai("musica_luta") - Som.onde_vai("musica_ondas") + 1.0, MusicaDoJogo.PARTE_S) - 1.0
		print("  ondas e luta desacertadas %.1f ms" % (fora * 1000.0))
		confere(absf(fora) < 0.012, "desacertadas %.4f s" % fora)
		_por(2.0, E.CHEFE)
		confere(_soa("chefe") > 0.5 and _soa("luta") == 0.0 and _soa("ondas") == 0.0, "com chefe, só a dele")
		m.free()
	Som.calar()


## A volta do laço, amostra por amostra, como a Godot a toca: a entrada do arquivo é o fim do laço.
func teste_laco_volta_ao_sitio_certo() -> void:
	for nome: String in Som.LACOS:
		var som := Som._buscar(nome) as AudioStreamOggVorbis
		confere(som.loop, "%s não repete" % nome)
		var taxa := AudioServer.get_mix_rate()
		var volta := int(float(Som.LACOS[nome]) * taxa)
		confere(som.loop_offset > 1.0 and som.loop_offset < 1.6, "%s: entrada de %.3f s" % [nome, som.loop_offset])
		# 1 s antes do fim, e o mesmo ponto uma volta atrás
		var perto: Array[PackedVector2Array] = []
		for de: float in [som.get_length() - 0.5 + Som.MEIA_AMOSTRA, som.loop_offset - 0.5]:
			var toca := som.instantiate_playback()
			toca.start(de)
			var quadros := toca.mix_audio(1.0, int(taxa))
			perto.append(quadros)
		var pior := 0.0
		var degrau := 0.0
		var maior := 0.0
		for i in range(64, int(taxa)):
			pior = maxf(pior, (perto[0][i] - perto[1][i]).length())
			var d := (perto[0][i] - perto[0][i - 1]).length()
			maior = maxf(maior, d)
			if absi(i - int(taxa * 0.5)) < 64:
				degrau = maxf(degrau, d)
		print("  %s: laço de %d amostras; a volta difere da passagem direta %.4f; degrau na emenda %.4f, o maior por perto %.4f" % [nome, volta, pior, degrau, maior])
		confere(maior > 0.001, "%s: a emenda está muda" % nome)
		confere(pior < 0.02, "%s: a volta difere %.4f da passagem direta" % [nome, pior])


func teste_volumes_separados() -> void:
	var mus := AudioServer.get_bus_index("Musica")
	var efe := AudioServer.get_bus_index("Efeitos")
	confere(mus > 0 and efe > 0 and mus != efe, "faltam barramentos")
	Som.volume_da_musica(0.0)
	Som.volume_dos_efeitos(0.5)
	confere(AudioServer.is_bus_mute(mus) and not AudioServer.is_bus_mute(efe), "0 cala só a música")
	confere(AudioServer.get_bus_volume_db(efe) < -6.0, "a meio os efeitos baixam")
	Som.volume_da_musica(1.0)
	Som.volume_dos_efeitos(1.0)
	confere(not AudioServer.is_bus_mute(mus) and is_equal_approx(AudioServer.get_bus_volume_db(mus), Som.FOLGA_DB), "1 = volume cheio")
	Som.tocar("recusa")
	igual((Som._vozes[0] as AudioStreamPlayer).bus, &"Efeitos", "barramento dos efeitos")
	Som.musica("musica_calma", -4.0, 0.1)
	igual((Som._musicas["musica_calma"]["voz"] as AudioStreamPlayer).bus, &"Musica", "barramento da música")
	Som.calar()


## No jogo de verdade: quem está a dormir não chama a luta; desperto perto chama; quem manda chama o chefe; morto, calma.
func teste_o_vale_pede_a_musica_certa() -> void:
	await _abrir()
	_exercito(0)
	_sem_gente()
	for c: Campones in j.camponeses:
		c.position = j.frade.position + Vector3(200, 0, 0)
	igual(MusicaDoJogo.pede(j.frade), E.CALMA, "vale sem ninguém por perto")
	var c := _boneco("restolha", j.frade.position + Vector3(0, 0, -6))
	igual(MusicaDoJogo.pede(j.frade), E.LUTA, "gente desperta a 6 m")
	c.estado = Campones.Estado.DORME
	igual(MusicaDoJogo.pede(j.frade), E.CALMA, "a dormir")
	var chefe := _boneco("domingos", j.frade.position + Vector3(0, 0, -8))
	igual(MusicaDoJogo.pede(j.frade), E.CHEFE, "o Domingos desperto")
	chefe.position = j.frade.position + Vector3(0, 0, -60)
	igual(MusicaDoJogo.pede(j.frade), E.CALMA, "o Domingos ficou para trás")
	await _fechar()
