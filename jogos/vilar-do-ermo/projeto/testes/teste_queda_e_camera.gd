extends CasoDeTeste
## A luz e o som de cada raridade, a câmera que abre com muita gente e o mapa de sombra pequeno.


func teste_cada_raridade_tem_som_proprio_e_mais_forte() -> void:
	var ja := {}
	var antes := -INF
	for r: String in ["comum", "magico", "raro", "lendario"]:
		var s: Array = SonsDoJogo.DA_QUEDA[r]
		confere(FileAccess.file_exists("res://sons/%s.wav" % s[0]) or ResourceLoader.exists("res://sons/%s.wav" % s[0]), "falta o som %s" % s[0])
		confere(not ja.has(s[0]), "%s repete o som" % r)
		confere(float(s[1]) > antes, "%s não soa mais forte que a anterior" % r)
		ja[s[0]] = true
		antes = s[1]


func teste_a_peca_salta_e_so_depois_a_luz_sobe() -> void:
	var p := PecaNoChao.new("lendario", Itens.feita("arma", 5, Itens.familias("arma").keys()[0], "lendario"))
	get_tree().root.add_child(p)
	p._process(0.2)
	confere(p._foto.position.y > 0.8, "está no ar: %.2f" % p._foto.position.y)
	confere(p._luz.scale.y < 0.1, "ainda sem luz")
	p._process(2.0)
	igual(p._foto.position.y, 0.0, "assentou")
	confere(absf(p._luz.scale.y - 1.0) < 0.01, "luz inteira")
	p.free()


func teste_a_camera_abre_com_muita_gente_sem_ir_e_vir() -> void:
	var alvo := Node3D.new()
	var c := CameraJogo.new()
	c.alvo = alvo
	get_tree().root.add_child(alvo)
	get_tree().root.add_child(c)
	c.enquadrar_pelas_regras()
	c.saltar()
	var h: Dictionary = Dados.tabela("regras")["camera"]["horda"]
	c._process(0.01)
	var perto := c.global_position.length()
	c.contar_a_volta(int(h["com"]) - 1)
	c._process(5.0)
	igual(c._aberta, 0.0, "com menos gente não mexe")
	c.contar_a_volta(int(h["com"]))
	c._process(0.25)
	confere(c._aberta > 0.0 and c._aberta < 0.2, "abre devagar: %.2f" % c._aberta)
	for i in 100:
		c._process(0.05)
	confere(c.global_position.length() > perto * 1.08, "ficou mais longe")
	confere(c.v_offset < -1.0, "e ele mais acima na tela")
	c.contar_a_volta(int(h["ate"]))
	c._process(9.0)
	igual(c._aberta, 1.0, "entre os dois números fica como está")
	c.contar_a_volta(int(h["ate"]) - 1)
	c._process(9.0)
	igual(c._aberta, 0.0, "acalmou, volta")
	c.free()
	alvo.free()


func teste_o_mapa_de_sombra_cabe_na_memoria() -> void:
	# 4096, o padrão da Godot na web, são 32 MB dos 125
	igual(int(ProjectSettings.get_setting("rendering/lights_and_shadows/directional_shadow/size")), 2048, "lado do mapa de sombra")
