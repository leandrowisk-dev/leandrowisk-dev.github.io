extends CasoDeTeste
## Critério 6: nas três telas do testar.py e nas mais compridas, nenhum botão encosta em outro nem sai da tela.

const TELAS: Array[Vector2i] = [Vector2i(1280, 720), Vector2i(1280, 592), Vector2i(1600, 720), Vector2i(592, 1280), Vector2i(720, 1280), Vector2i(1024, 768), Vector2i(1920, 1080), Vector2i(2560, 1440), Vector2i(3440, 1440), Vector2i(3840, 2160), Vector2i(2200, 1900)]


func teste_nenhum_botao_encosta_nem_sai_da_tela() -> void:
	var janela := get_window()
	var antes := janela.size
	var fator := janela.content_scale_factor
	var modo: String = Dados.tabela("regras")["erguer"]["modo"]
	for com: String in ["sozinho", "botao", "canhoto", "maiores", "menores", "canhoto e maiores"]:  # os quatro últimos: opções
		Dados.tabela("regras")["erguer"]["modo"] = "botao" if com == "botao" else "sozinho"
		for tela in TELAS:
			janela.size = tela
			var hud := Hud.new()
			add_child(hud)
			var h := Heroi.new()
			h.nivel = 5
			h.pontos = 9
			for id: String in ["avancar", "estalar", "cortejo"]:
				h.escrever(id)
			hud.heroi = h
			hud._uso.show()
			var tamanhos: Array = Opcoes.regra("tamanho")["escolhas"]
			hud.por_botoes(-1.0 if "canhoto" in com else 1.0, float(tamanhos[-1][0]) if "maiores" in com else (float(tamanhos[0][0]) if com == "menores" else 1.0))
			hud._atualizar_heroi()
			await get_tree().process_frame
			hud._arrumar()
			(hud._botoes[hud._supremas[0]] as Control).show()  # a Suprema também tem de caber; a pausa mora na engrenagem do Livro
			for nome: String in ["Mapa", "Bolsa", "Uso", "Atacar", "Esquiva", "Poção"]:
				confere(hud._jogo.has_node(NodePath(nome)) and (hud._jogo.get_node(NodePath(nome)) as Control).visible, "%s: falta %s" % [tela, nome])
			var vista := hud.get_viewport().get_visible_rect()
			confere(absf(vista.size.aspect() - Vector2(tela).aspect()) < 0.02, "a tela não mudou: %s" % vista)
			var todos: Array = hud.find_children("*", "BotaoAcao", true, false) + hud.find_children("*", "BotaoToque", true, false)
			todos = todos.filter(func(b: Control) -> bool: return b.is_visible_in_tree())
			confere(todos.size() >= 11, "%s: só %d botões à vista" % [tela, todos.size()])
			for i in todos.size():
				var a := (todos[i] as Control).get_global_rect()
				confere(vista.encloses(a), "%s %s: %s sai da tela: %s em %s" % [tela, com, todos[i].name, a, vista])
				for k in range(i + 1, todos.size()):
					var b := (todos[k] as Control).get_global_rect()
					var folga := 0.0
					if todos[i] is BotaoAcao and todos[k] is BotaoAcao:  # redondos
						folga = a.get_center().distance_to(b.get_center()) - (a.size.x + b.size.x) / 2.0
					else:
						folga = 1.0 if not a.intersects(b) else -1.0
					confere(folga > 0.0, "%s %s: %s encosta em %s (%.1f)" % [tela, com, todos[i].name, todos[k].name, folga])
				confere(not a.intersects(Rect2(hud._medidor.global_position, hud._medidor.size)), "%s: %s por cima das barras" % [tela, todos[i].name])
			hud.queue_free()
			await get_tree().process_frame
	Dados.tabela("regras")["erguer"]["modo"] = modo
	AlvoDeFora.lado_livre = 1.0
	janela.size = antes
	janela.content_scale_factor = fator


## Num monitor grande a luta não pode ficar tapada; num celular o botão tem de continuar do tamanho do dedo.
func teste_num_monitor_grande_o_que_esta_por_cima_cresce_menos() -> void:
	for t: Array in [[Vector2(1280, 720), 1.0, false, 1.0], [Vector2(2400, 1080), 3.0, true, 1.25], [Vector2(2560, 1600), 2.0, true, 1.0]]:
		confere(absf(Hud.escala_da_tela(t[0], t[1], t[2], true) - t[3]) < 0.001, "%s: celular e tablet ficam como estavam" % [t[0]])
	for t: Vector2 in [Vector2(1920, 1080), Vector2(2560, 1440), Vector2(3440, 1440), Vector2(3840, 2160)]:
		var vezes := Hud.escala_da_tela(t, 1.0, false, true)
		var esticado := minf(t.x / 1280.0, t.y / 720.0) * vezes  # o que a Godot já estica, vezes o nosso
		confere(vezes < 0.8 and esticado > 1.1, "%s: %.2f do desenho, %.2f em pontos" % [t, vezes, esticado])
		confere(20.0 * esticado >= 22.0, "%s: a letra mais pequena tem %.0f" % [t, 20.0 * esticado])
		confere(Hud.escala_da_tela(t, 1.0, false, false) == 1.0, "%s: as páginas cheias enchem a tela" % t)


func teste_na_arvore_a_barra_nao_cobre_os_numeros_nem_os_nos() -> void:
	var janela := get_window()
	var antes := janela.size
	for tela in TELAS:
		janela.size = tela
		var hud := Hud.new()
		add_child(hud)
		await get_tree().process_frame
		var h := Heroi.new()
		h.nivel = 8
		h.pontos = 12
		for ramo: String in ["", Arvore.ESPECIAL] + LugaresDaArvore.habilidades():
			hud.arvore.abrir(h, true)
			hud.arvore._abrir_ramo(ramo)
			await get_tree().process_frame
			await get_tree().process_frame
			var a := hud.arvore
			var texto := a._linha.get_global_rect()
			var fixos: Array = [a._escrever, a._provar, a._raspar, a._voltar] + a._espacos + a._sugestoes
			for b: Control in fixos:
				confere(not b.is_visible_in_tree() or not b.get_global_rect().intersects(texto), "%s: %s cobre os pontos: %s em %s" % [tela, b.name, b.get_global_rect(), texto])
				for n: Control in a._nos.values() + ([a._raiz] if a._raiz.visible else []):
					confere(not n.is_visible_in_tree() or not b.is_visible_in_tree() or not b.get_global_rect().grow(-2.0).intersects(n.get_global_rect()), "%s, ramo '%s': %s por cima de %s" % [tela, ramo, b.name, n.name])
		hud.queue_free()
		await get_tree().process_frame
	janela.size = antes
