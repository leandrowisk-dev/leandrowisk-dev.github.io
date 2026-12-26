extends CasoDeTeste
## As opções: guardadas à parte do jogo, aplicadas na hora, e a letra maior sem cortar texto em nenhuma tela.

const ARQUIVO := "user://opcoes-de-teste.json"
const TELAS: Array[Vector2i] = [Vector2i(1280, 592), Vector2i(592, 1280), Vector2i(1280, 720), Vector2i(1024, 768)]


func _limpar() -> void:
	if FileAccess.file_exists(ARQUIVO):
		DirAccess.remove_absolute(ARQUIVO)


func teste_guarda_e_le_de_volta_a_parte_do_jogo() -> void:
	_limpar()
	var o := Opcoes.new(ARQUIVO)
	igual([o.valor("musica"), o.valor("lado"), o.valor("pocao_automatica")], [1.0, 1.0, -1.0], "de quem nunca mexeu")
	o.andar("musica", -1)
	o.andar("musica", -1)
	o.por("lado", -1.0)
	o.por("tremor", 0.0)
	o.por("tremor", 7.0)
	for i in 9:
		o.andar("efeitos", -1)
	Guardar.apagar()
	var p := Opcoes.new(ARQUIVO)
	igual([p.valor("musica"), p.valor("lado"), p.valor("tremor"), p.valor("efeitos")], [0.6, -1.0, 0.0, 0.0], "depois de apagar o jogo e abrir")
	_limpar()


func teste_arquivo_estragado_vale_o_de_sempre() -> void:
	for texto: String in ["", "{", "[1]", '{"musica": "alto", "lado": 3, "letra": null}']:
		var arq := FileAccess.open(ARQUIVO, FileAccess.WRITE)
		arq.store_string(texto)
		arq.close()
		var o := Opcoes.new(ARQUIVO)
		igual([o.valor("musica"), o.valor("lado"), o.valor("letra")], [1.0, 1.0, 1.0], "com '%s'" % texto)
	_limpar()


func teste_o_tremor_e_o_volume_obedecem() -> void:
	var c := CameraJogo.new()
	c.tremor_vezes = 0.5
	c.tremer(0.2)
	igual(c._tremor, 0.1, "metade do tremor")
	c._tremor = 0.0
	c.tremor_vezes = 0.0
	c.tremer(0.2)
	igual(c._tremor, 0.0, "nenhum")
	c.free()
	Som.volume_da_musica(0.0)
	confere(AudioServer.is_bus_mute(AudioServer.get_bus_index(Som.MUSICA)), "música em zero fica muda")
	confere(not AudioServer.is_bus_mute(AudioServer.get_bus_index(Som.EFEITOS)), "e os efeitos não")
	Som.volume_da_musica(1.0)


func teste_com_os_botoes_a_esquerda_o_polegar_anda_do_outro_lado() -> void:
	var hud := Hud.new()
	add_child(hud)
	hud.por_botoes(-1.0, 1.0)
	var tela := hud.get_viewport().get_visible_rect().size
	confere(hud._centro_do_ataque().x < tela.x * 0.25, "Atacar à esquerda")
	var toque := InputEventScreenTouch.new()
	toque.pressed = true
	toque.position = tela * Vector2(0.2, 0.5)
	hud._polegar._unhandled_input(toque)
	igual(hud._polegar._dedo, -1, "o lado dos botões não anda")
	toque.position = tela * Vector2(0.8, 0.5)
	hud._polegar._unhandled_input(toque)
	igual(hud._polegar._dedo, 0, "o outro anda")
	hud.por_botoes(1.0, 1.0)
	igual([hud._polegar._dedo, hud._polegar.a_direita], [-1, false], "ao trocar, o dedo solta")
	hud.queue_free()
	await get_tree().process_frame


## Cada raridade tem um desenho próprio no chão: mais pontos, mais pedras, mais alto. Um material só: um desenho cada.
func teste_a_raridade_no_chao_se_le_sem_cor() -> void:
	var luta := Luta.new()
	var d := Despojos.new(luta)
	var antes := 0.0
	for r: String in Dados.tabela("pecas")["raridades"]:
		var m := d._forma(r)
		confere(m.get_aabb().size.y > antes + 0.1, "%s não é mais alto que o anterior" % r)
		igual(m.get_surface_count(), 1, "%s: superfícies" % r)
		antes = m.get_aabb().size.y
	d.free()
	luta.free()


## Todo texto cabe na caixa dele e nada sai da tela, com a letra normal e a maior.
func teste_a_letra_maior_nao_corta_texto() -> void:
	var janela := get_window()
	var antes := janela.size
	var fator := janela.content_scale_factor
	for tela in TELAS:
		janela.size = tela
		for letra: float in [1.0, 1.2]:
			var hud := Hud.new()
			add_child(hud)
			var h := Heroi.new()
			h.nivel = 8
			h.pontos = 3
			var sorte := RandomNumberGenerator.new()
			sorte.seed = 7
			for e in Itens.ENCAIXES:
				h.guardar(Itens.sortear(sorte, 30, "lendario", e))
			hud.heroi = h
			hud.opcoes.opcoes = Opcoes.new(ARQUIVO)
			hud.por_letra(letra)
			var telas := {
				"abertura": func() -> void: hud.painel.abrir("Vilar do Ermo", Estilo.TEXTO, ["Você é Venâncio Cardo. Os mortos o seguem.", "Tome as três terras do vale."] as Array[String], ["Começar"] as Array[String], ["Opções"] as Array[String], "dificil"),
				"jogo novo": func() -> void: hud.painel.abrir("Jogo novo", Estilo.TEXTO, ["O jogo salvo se perde."] as Array[String], ["Voltar", "Apagar e começar"] as Array[String], [] as Array[String], "facil"),
				"pausa": func() -> void: hud.painel.abrir("Pausa", Estilo.TEXTO, ["Normal, nível 12.\n128 min de jogo, 14 mortes.", "O jogo se salva sozinho."] as Array[String], ["Continuar", "Jogo novo"] as Array[String], ["Opções"] as Array[String]),
				"derrota": func() -> void: hud.painel.abrir("De volta", Estilo.TEXTO, ["Arraial da Vigia Velha resiste bem.", "Se quiser, mude a dificuldade. Dá para voltar atrás nas Opções."] as Array[String], ["Continuar", "Mudar para Normal"] as Array[String]),
				"opções": func() -> void:
					hud.opcoes.abrir()
					hud.opcoes.atualizar("dificil", "facil"),
				"prêmio": func() -> void: hud.escolha.abrir_pecas("Casal do Souto", h.bolsa.slice(0, 3), h, "Eram 26. 8 estavam nas casas"),
				"destino": func() -> void: hud.escolha.abrir_destino("Vilar do Ermo", Dados.tabela("mundo")["conquista"]["escolha"]),
				"encaixe": func() -> void: hud.escolha.abrir_encaixe(h, "raro"),
				"santuário": func() -> void: hud.escolha.abrir_santuario(["descanso", "mare", "levar", "deixar"]),
				"bolsa": func() -> void:
					hud.ficha.abrir(h)
					hud.ficha._tocar_na_bolsa(0),
				"bolsa, pés": func() -> void:
					hud.ficha.abrir(h)
					hud.ficha._tocar_na_bolsa(5),
				"herói": func() -> void:
					hud.ficha.abrir(h)
					hud.ficha.mostrar_aba("Herói"),
				"árvore": func() -> void:
					hud.arvore.abrir(h, true, "Mortos")
					hud.arvore.tocar_no("avancar"),
				"tronco": func() -> void: hud.arvore.abrir(h, false, "Tronco"),
				"builds": func() -> void:
					hud.arvore.abrir(h, true, "Builds")
					hud.arvore._tocar_na_build("coveiro")}
			for nome: String in telas:
				hud.descansar()
				(telas[nome] as Callable).call()
				for i in 6:
					await get_tree().process_frame
				_conferir_textos(hud, "%s, letra %.1f, %s" % [tela, letra, nome])
			hud.queue_free()
			await get_tree().process_frame
	Estilo.letra = 1.0
	janela.size = antes
	janela.content_scale_factor = fator
	_limpar()


func _conferir_textos(hud: Hud, onde: String) -> void:
	var vista := hud.get_viewport().get_visible_rect().grow(1.0)
	for c: Control in hud.find_children("*", "Control", true, false):
		if not c.is_visible_in_tree() or c.modulate.a == 0.0:
			continue
		var r := c.get_global_rect()
		if c is Label and (c as Label).text != "":
			var l := c as Label
			confere(vista.encloses(r), "%s: '%s' sai da tela: %s" % [onde, l.text.left(30), r])
			confere(l.get_visible_line_count() >= l.get_line_count(), "%s: '%s' cortado" % [onde, l.text.left(30)])
			var pai := l.get_parent_control()
			while pai and pai != hud.ficha and pai != hud.arvore and pai != hud.escolha and pai != hud.painel and pai != hud.opcoes:
				if pai is PanelContainer or pai is Button:
					confere(pai.get_global_rect().grow(2.0).encloses(r), "%s: '%s' sai da caixa: %s de %s" % [onde, l.text.left(30), r, pai.get_global_rect()])
				pai = pai.get_parent_control()
		elif c is Button and (c as Button).text != "":
			var b := c as Button
			confere(vista.encloses(r), "%s: botão '%s' sai da tela: %s" % [onde, b.text, r])
			var larg := b.get_theme_font("font").get_multiline_string_size(b.text, HORIZONTAL_ALIGNMENT_LEFT, -1, b.get_theme_font_size("font_size")).x
			confere(larg <= b.size.x - 4.0, "%s: botão '%s' cortado: %.0f em %.0f" % [onde, b.text, larg, b.size.x])
