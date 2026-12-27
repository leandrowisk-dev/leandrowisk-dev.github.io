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
		Som.tocar("golpe_acerto")
	igual(_que_tocam("alerta"), aviso, "e continua, na mesma voz")
	igual(_que_tocam("golpe_acerto").size(), Som.VOZES - 1, "os golpes ficam com as outras")
	Som.calar()


func teste_com_avisos_em_todas_as_vozes_nenhum_se_perde() -> void:
	_antes()
	for i in Som.VOZES + 2:
		Som.tocar("alerta")
	igual(_que_tocam("alerta").size(), Som.VOZES + 2, "todos os avisos")
	Som.tocar("golpe_acerto")
	igual(_que_tocam("golpe_acerto").size(), 0, "o golpe é que se cala")
	Som.calar()


func _que_tocam(nome: String) -> Array:
	var som: AudioStream = Som.call("_buscar", nome)
	return Som._vozes.filter(func(v: AudioStreamPlayer) -> bool: return v.playing and v.stream == som)


func teste_as_vozes_a_mais_soltam_se() -> void:
	_antes()
	for i in Som.VOZES + 5:
		Som.tocar("alerta")
	Som.calar()
	Som.tocar("golpe_acerto")
	igual(Som._vozes.size(), Som.VOZES, "vozes depois do aperto")
	Som.calar()
