extends CasoDeTeste
## O Livro: quatro abas sempre no mesmo lugar, e a seta do golpe que um botão tapa.


func teste_as_quatro_abas_nunca_mudam_de_lugar() -> void:
	var livro := Livro.new()
	add_child(livro)
	var h := Heroi.new()
	var pedidos: Array[String] = []
	livro.pediu.connect(func(o_que: String) -> void: pedidos.append(o_que))
	for tela: Vector2 in [Vector2(1280, 592), Vector2(1280, 720), Vector2(731, 1581)]:
		var onde := {}
		for aba: String in Livro.ABAS:
			livro.set_anchors_preset(Control.PRESET_TOP_LEFT)
			livro.size = tela
			livro.abrir(aba, h)
			var agora := livro.get_children().filter(func(c: Node) -> bool: return c is Button).map(func(b: Button) -> Array: return [String(b.name), b.get_rect()])
			igual(agora.size(), 6, "%s: quatro abas, engrenagem e fechar" % tela)
			if onde.is_empty():
				onde = {"lista": agora}
			igual(agora, onde["lista"], "%s: a barra mudou na aba %s" % [tela, aba])
			for par: Array in agora:
				var r: Rect2 = par[1]
				confere(Rect2(Vector2.ZERO, tela).encloses(r) and r.end.y <= Livro.alto(tela), "%s: %s sai da barra: %s" % [tela, par[0], r])
				confere(minf(r.size.x, r.size.y) >= 60.0, "%s: %s é pequeno para o dedo: %s" % [tela, par[0], r])
	(livro.get_node("Aba Missões") as BotaoToque).tocado.emit()
	(livro.get_node("Fechar") as BotaoToque).tocado.emit()
	igual(pedidos, ["fechar"] as Array[String], "a aba aberta não se pede outra vez; o fechar pede-se")
	(livro.get_node("Aba Mapa") as BotaoToque).tocado.emit()
	igual(pedidos.back(), "mapa", "outra aba")


func teste_golpe_avisado_acaba_sozinho_e_nao_segura_quem_caiu() -> void:
	var g := GolpeEscondido.new()
	add_child(g)
	var quem := Node3D.new()
	add_child(quem)
	Eventos.golpe_anunciado.emit(quem, 2.0, 90.0, 0.5)
	igual(g._quem.size(), 1, "guardou quem prepara")
	quem.free()
	igual(g.setas(), [] as Array[Array], "quem já não existe não tem seta")
	await esperar(0.7)
	igual(g._quem.size(), 0, "o aviso acaba com o golpe")
