extends CasoDeTeste
## As opções: guardadas à parte do jogo, aplicadas na hora, e a letra maior sem cortar texto em nenhuma tela.

const ARQUIVO := "user://opcoes-de-teste.json"
const TELAS: Array[Vector2i] = [Vector2i(1280, 592), Vector2i(592, 1280), Vector2i(1280, 720), Vector2i(1024, 768)]

var _jornada: Jornada
var _mosteiro: Mosteiro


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


## Cada raridade tem um desenho próprio no chão: mais luz, mais alta. Um material só: um desenho cada. E nomeia-se só a melhor quando há muitas.
func teste_a_raridade_no_chao_se_le_sem_cor() -> void:
	var antes := 0.0
	for r: String in Dados.tabela("pecas")["raridades"]:
		var p := Despojos.desenhar(r)
		if not PecaNoChao.LUZ.has(r):
			igual([r, p.get_child_count()], ["comum", 1], "só a comum não tem luz")
		else:
			var m := PecaNoChao._malha(r)
			confere(m.get_aabb().size.y > antes + 0.1, "%s não é mais alto que o anterior" % r)
			igual(m.get_surface_count(), 1, "%s: superfícies" % r)
			antes = m.get_aabb().size.y
		p.free()
	var nomes := NomesDoChao.new()
	nomes.despojos = Despojos.new(null)
	nomes.frade = Node3D.new()
	for i in 4:
		nomes.despojos.no_chao.append({"item": Itens.feita("peito", 10 + i, "couro_da_cova", "lendario" if i == 1 else "raro"), "onde": Vector3(i, 0, 0)})
	igual(nomes.quais().map(func(n: Dictionary) -> int: return int(n["item"]["poder"])), [11], "com quatro perto só se nomeia a melhor")
	nomes.despojos.no_chao[3]["onde"] = Vector3(9, 0, 0)
	igual(nomes.quais().size(), 3, "a que está longe não conta")
	nomes.despojos.free()
	nomes.frade.free()
	nomes.free()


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
				"abertura": func() -> void: hud.inicio.abrir("O seu salvo é de um jogo mais novo que este e está guardado. Feche e abra para atualizar. Se jogar agora, nada será salvo."),
				"jogo novo": func() -> void: hud.painel.abrir("Jogo novo", Estilo.TEXTO, ["O jogo salvo se perde."] as Array[String], ["Voltar", "Apagar e começar"] as Array[String], [] as Array[String], "facil"),
				"apagar": func() -> void:
					hud.inicio.abrir()
					hud.inicio._abrir_dialogo("Apagar Venâncio?", ["Nível 12, 4 h 10 min de jogo. Não volta.", "Quer guardar o código dele antes?"] as Array[String], [["Apagar mesmo", Callable(), false], ["Ver o código", Callable(), false], ["Ficar com ele", Callable(), true]] as Array[Array]),
				"versão pronta": func() -> void:
					hud.inicio.abrir()
					hud.inicio.avisar("pronta")
					hud.inicio._abrir_a_versao(),
				"versão por instalar": func() -> void:
					hud.inicio.abrir()
					hud.inicio.avisar("instalar")
					hud.inicio._abrir_a_versao(),
				"pausa": func() -> void: hud.painel.abrir("Pausa", Estilo.TEXTO, ["Normal, nível 12.\n128 min de jogo, 14 mortes.", "O jogo se salva sozinho."] as Array[String], ["Continuar", "Jogo novo"] as Array[String], ["Opções"] as Array[String]),
				"derrota": func() -> void: hud.painel.abrir("De volta", Estilo.TEXTO, ["Arraial da Vigia Velha resiste bem.", "Se quiser, mude a dificuldade. Dá para voltar atrás nas Opções."] as Array[String], ["Continuar", "Mudar para Normal"] as Array[String]),
				"opções": func() -> void:
					hud.opcoes.abrir()
					hud.opcoes.atualizar("dificil", "facil"),
				"opções com Tormentos": func() -> void:
					hud.opcoes.abrir()
					hud.opcoes.atualizar("tormento_3", "tormento_2", true, 11),
				"opções, o próximo trancado": func() -> void:
					hud.opcoes.abrir()
					hud.opcoes.atualizar("tormento_1", "", true, 5),
				"prêmio": func() -> void: hud.escolha.abrir_pecas("Casal do Souto", h.bolsa.slice(0, 3), h, "Eram 26. 8 estavam nas casas", 250, false, true),
				"encaixe": func() -> void: hud.escolha.abrir_encaixe(h, "raro"),
				"para onde": func() -> void: hud.escolha.abrir_para_onde(h),
				"do encaixe": func() -> void: hud.escolha.abrir_do_encaixe("bracos", h.bolsa.slice(0, 2), h),
				"santuário": func() -> void: hud.escolha.abrir_santuario(["lendaria", "mare"]),
				"bolsa": func() -> void:
					hud.ficha.abrir(h)
					hud.ficha._tocar_na_bolsa(0),
				"bolsa, pés": func() -> void:
					hud.ficha.abrir(h)
					hud.ficha._tocar_na_bolsa(5),
				"herói": func() -> void:
					hud.ficha.abrir(h)
					hud.ficha.mostrar_aba("Herói"),
				"comprar": func() -> void: _patio(hud, h, "aldara", "Comprar", 0),
				"comprar, sem ouro e escolhida": func() -> void: _patio(hud, h, "aldara", "Comprar", 1),
				"vender, 24 peças": func() -> void: _patio(hud, h, "aldara", "Vender", 1),
				"recomprar": func() -> void: _patio(hud, h, "aldara", "Recomprar", 1),
				"vender até Mágicos": func() -> void:
					_patio(hud, h, "aldara", "Vender", 0)
					hud.patio["aldara"]._vender_muitas("magico"),
				"desmanchar": func() -> void: _patio(hud, h, "rui", "Desmanchar", 1),
				"desmanchar a Lendária": func() -> void:
					_patio(hud, h, "rui", "Desmanchar", 1)
					hud.patio["rui"]._fazer_com_a_peca(),
				"melhorar": func() -> void: _patio(hud, h, "rui", "Melhorar", 1),
				"melhorar, já no teto": func() -> void: _patio(hud, h, "rui", "Melhorar", 2),
				"trocar linha": func() -> void: _patio(hud, h, "rui", "Trocar linha", 1),
				"as três novas": func() -> void:
					_patio(hud, h, "rui", "Trocar linha", 1)
					var t: TelaDoPatio = hud.patio["rui"]
					h.ouro = 99999
					h.ferro = 999
					Oficina.pagar_troca(h, t.escolhida, Oficina.trocaveis(t.escolhida)[0], 3)
					t.atualizar(),
				"baú": func() -> void: _patio(hud, h, "bau", "", 1),
				"árvore toda": func() -> void: hud.arvore.abrir(h, true),
				"árvore": func() -> void:
					hud.arvore.abrir(h, true)
					hud.arvore.tocar_no("avancar"),
				"uma escolha": func() -> void:
					hud.arvore.abrir(h, true)
					hud.arvore.tocar_no("estouro_largo"),
				"especializações": func() -> void:
					hud.arvore.abrir(h, true, "especial")
					hud.arvore.tocar_no("voto_pira"),
				"árvore, em luta": func() -> void: hud.arvore.abrir(h, false, "basica")}
			for nome: String in telas:
				hud.descansar()
				(telas[nome] as Callable).call()
				for i in 6:
					await get_tree().process_frame
				_conferir_textos(hud, "%s, letra %.1f, %s" % [tela, letra, nome])
			hud.queue_free()
			await get_tree().process_frame
	_mosteiro = null
	_jornada.queue_free()
	_jornada = null
	Estilo.letra = 1.0
	janela.size = antes
	janela.content_scale_factor = fator
	_limpar()


## A peça com mais que dizer de quantas podem cair: linhas, poder, nome e conjunto.
static func a_mais_comprida(encaixe: String) -> Dictionary:
	var sorte := RandomNumberGenerator.new()
	sorte.seed = 5
	var h := Heroi.new()
	var melhor := {}
	var maior := 0
	for i in 400:
		var item := Itens.sortear(sorte, 60, "lendario", encaixe)
		var podem := Poderes.itens().keys().filter(func(id: String) -> bool: return Poderes.cabe(id, encaixe))
		Poderes.por(item, podem[sorte.randi() % podem.size()], 0.77)
		var n := (TextoDaPeca.das_linhas(item) + Itens.nome(item) + String(TextoDaPeca.do_poder(h, item)[0]) + TextoDaPeca.do_conjunto(h, item)).length()
		if n > maior:
			maior = n
			melhor = item
	return melhor


## Defeito visto na bolsa do celular: numa Lendária com poder e conjunto a letra encolhia até não se ler.
## A peça mais comprida, na bolsa, no prêmio, na banca, no Ferreiro e no baú: letra inteira, e tudo se alcança.
func teste_a_peca_mais_comprida_le_se_em_todas_as_telas() -> void:
	var janela := get_window()
	var antes := janela.size
	var fator := janela.content_scale_factor
	var peito := a_mais_comprida("peito")
	var tres: Array = [peito, a_mais_comprida("cabeca"), a_mais_comprida("bracos")]
	confere(TextoDaPeca.das_linhas(peito).length() + String(TextoDaPeca.do_poder(Heroi.new(), peito)[0]).length() > 200 and Poderes.da_peca(peito) != "", "é mesmo comprida")
	for tela in TELAS:
		janela.size = tela
		for letra: float in [1.0, 1.2]:
			var hud := Hud.new()
			add_child(hud)
			var h := Heroi.new()
			h.nivel = 8
			hud.heroi = h
			hud.opcoes.opcoes = Opcoes.new(ARQUIVO)
			hud.por_letra(letra)
			for encaixe: String in ["peito", "cabeca", "bracos"]:
				h.equipado[encaixe] = Itens.feita(encaixe, 10, "aco_do_copista", "raro", {"critico_chance_pct": 2.0, "vida_maxima": 9})
			var na_bolsa := func(quem: String, aba: String) -> void:
				_patio(hud, h, quem, aba, 0)
				h.bolsa[0] = peito
				h.livro = {}
				for id: String in Poderes.itens():
					h.livro[id] = 0.5
				hud.patio[quem].escolher(peito)
			var telas := {
				"bolsa": func() -> void:
					h.bolsa.assign(tres)
					hud.ficha.abrir(h)
					hud.ficha._tocar_na_bolsa(0),
				"vestida": func() -> void:
					hud.ficha.abrir(h)
					hud.ficha._tocar_na_bolsa(0)
					hud.ficha.vestir_escolhida(),
				"prêmio": func() -> void: hud.escolha.abrir_pecas("Arraial da Vigia Velha", tres, h, "Eram 26. 8 estavam nas casas", 250, false, true),
				"prêmio, marcada": func() -> void:
					hud.escolha.abrir_pecas("Arraial da Vigia Velha", tres, h, "", 250)
					hud.escolha._marcado = 0
					hud.escolha._arrumar(),
				"vender": na_bolsa.bind("aldara", "Vender"),
				"desmanchar": na_bolsa.bind("rui", "Desmanchar"),
				"melhorar": na_bolsa.bind("rui", "Melhorar"),
				"trocar": na_bolsa.bind("rui", "Trocar linha"),
				"gravar": na_bolsa.bind("rui", "Gravar"),
				"gravar, a primeira vez": func() -> void:
					na_bolsa.call("rui", "Gravar")
					hud.patio["rui"].abrir(h, _mosteiro, Conselhos.DE_GRAVAR)
					hud.patio["rui"].guiar(peito, Poderes.itens().keys().filter(func(id: String) -> bool: return Poderes.cabe(id, "peito"))[0]),
				"baú": na_bolsa.bind("bau", "")}
			for nome: String in telas:
				hud.descansar()
				(telas[nome] as Callable).call()
				for i in 6:
					await get_tree().process_frame
				var onde := "%s, letra %.1f, %s, a mais comprida" % [tela, letra, nome]
				_conferir_textos(hud, onde)
				for r: Rolo in hud.find_children("*", "Control", true, false).filter(func(c: Node) -> bool: return c is Rolo and (c as Rolo).is_visible_in_tree()):
					for i in 12:  # o botão leva até o fim do texto
						if r.sobra() and not r._no_fim():
							r._virar()
					await get_tree().process_frame
					confere(not r.sobra() or r.dentro.get_global_rect().end.y <= r._janela.get_global_rect().end.y + 3.0, "%s: não se chega ao fim" % onde)
			hud.queue_free()
			await get_tree().process_frame
	_mosteiro = null
	_jornada.queue_free()
	_jornada = null
	Estilo.letra = 1.0
	janela.size = antes
	janela.content_scale_factor = fator
	_limpar()


## O dedo rola; levantar depois de arrastar não aperta o botão que estava debaixo dele.
func teste_o_dedo_rola_e_nao_aperta() -> void:
	var r := Rolo.new()
	add_child(r)
	r.size = Vector2(300, 200)
	var tocou := [0]
	for i in 8:
		var b := FichaDoHeroi.botao("Botão", 24, Vector2(200, 60))
		b.tocado.connect(func() -> void: tocou[0] += 1)
		r.dentro.add_child(b)
	for i in 3:
		await get_tree().process_frame
	confere(r.sobra() and r.mais.visible, "sobra")
	var toque := func(em: Vector2, aperta: bool) -> void:
		var t := InputEventScreenTouch.new()
		t.position = em
		t.pressed = aperta
		get_viewport().push_input(t, true)
	toque.call(Vector2(100, 100), true)
	toque.call(Vector2(100, 100), false)
	igual(tocou[0], 1, "um toque aperta")
	toque.call(Vector2(100, 100), true)
	var puxa := InputEventScreenDrag.new()
	puxa.position = Vector2(100, 20)
	puxa.relative = Vector2(0, -80)
	get_viewport().push_input(puxa, true)
	toque.call(Vector2(100, 20), false)
	igual(tocou[0], 1, "arrastar não aperta")
	confere(r._rolado > 60, "rolou: %d" % r._rolado)
	r.queue_free()
	await get_tree().process_frame


## Uma tela do pátio com a bolsa cheia. `peca`: 0 nenhuma, 1 a primeira (Rara de Poder 20, sem ouro que chegue), 2 a do teto.
func _patio(hud: Hud, h: Heroi, quem: String, aba: String, peca: int) -> void:
	if _jornada == null:
		_jornada = Jornada.nova({"cenario": false, "semente": 3})
		_jornada.process_mode = Node.PROCESS_MODE_DISABLED
		add_child(_jornada)
		_mosteiro = _jornada.mosteiro
		_mosteiro.renovar()
	h.bolsa.clear()
	h.bau.clear()
	h.ouro = 7
	h.ferro = 0
	var sorte := RandomNumberGenerator.new()
	sorte.seed = 11
	h.guardar(Itens.de_raridade(sorte, "peito", 20, "raro", "couro_da_cova"))
	h.guardar(Itens.de_raridade(sorte, "peito", 30, "lendario", "manto_de_finados"))
	while h.cabe_na_bolsa():
		h.guardar(Itens.sortear(sorte, 20, "comum", "", 3))
		h.bau.append(Itens.sortear(sorte, 20, "comum", "", 3))
	_mosteiro.banca.vendidas = [{"item": h.bolsa[0].duplicate(true), "preco": 120}] as Array[Dictionary]
	var t: TelaDoPatio = hud.patio[quem]
	t.abrir(h, _mosteiro, TextosDoMosteiro.FALAS[quem]["sem_nada"] if quem != "bau" else "")
	if aba != "":
		t.mostrar_aba(aba)
	if peca > 0:
		t.escolher({"Comprar": _mosteiro.banca.pecas[1], "Recomprar": _mosteiro.banca.vendidas[0]["item"]}.get(aba, h.bolsa[peca - 1]))


func _rolo_de(c: Control) -> Rolo:
	var pai := c.get_parent()
	while pai is Control and pai is not Rolo:
		pai = pai.get_parent()
	return pai as Rolo if pai is Rolo and c != (pai as Rolo).mais else null


func _conferir_textos(hud: Hud, onde: String) -> void:
	var vista := hud.get_viewport().get_visible_rect().grow(1.0)
	for c: Control in hud.find_children("*", "Control", true, false):
		if not c.is_visible_in_tree() or c.modulate.a == 0.0:
			continue
		var r := c.get_global_rect()
		for qual: String in ["font_size", "normal_font_size"]:
			if c.has_theme_font_size_override(qual):
				confere(c.get_theme_font_size(qual) >= Estilo.MENOR, "%s: letra %d em '%s'" % [onde, c.get_theme_font_size(qual), c.name])
		var rolo := _rolo_de(c)
		if rolo:  # rola: tem de caber na largura, e o lugar dele na tela
			confere(vista.encloses(rolo.get_global_rect()) and rolo.size.y >= 89.0, "%s: o que rola sai da tela: %s" % [onde, rolo.get_global_rect()])
			confere(c == rolo._janela or r.end.x <= rolo.get_global_rect().end.x + 1.0, "%s: '%s' passa da largura do rolo" % [onde, c.name])
			confere(not rolo.sobra() or rolo.mais.is_visible_in_tree(), "%s: sobra texto e não há 'Ver mais'" % onde)
			if c is Label:
				confere((c as Label).get_visible_line_count() >= (c as Label).get_line_count(), "%s: '%s' cortado" % [onde, (c as Label).text.left(30)])
			continue
		if c is Label and (c as Label).text != "":
			var l := c as Label
			confere(vista.encloses(r), "%s: '%s' sai da tela: %s" % [onde, l.text.left(30), r])
			confere(l.get_visible_line_count() >= l.get_line_count(), "%s: '%s' cortado" % [onde, l.text.left(30)])
			var pai := l.get_parent_control()
			while pai and pai != hud.ficha and pai != hud.arvore and pai != hud.escolha and pai != hud.painel and pai != hud.inicio and pai != hud.opcoes and pai is not TelaDoPatio:
				if pai is PanelContainer or pai is Button:
					confere(pai.get_global_rect().grow(2.0).encloses(r), "%s: '%s' sai da caixa: %s de %s" % [onde, l.text.left(30), r, pai.get_global_rect()])
				pai = pai.get_parent_control()
		elif c is Button and (c as Button).text != "":
			var b := c as Button
			confere(vista.encloses(r), "%s: botão '%s' sai da tela: %s" % [onde, b.text, r])
			if b.autowrap_mode != TextServer.AUTOWRAP_OFF:
				var alto := b.get_theme_font("font").get_multiline_string_size(b.text, HORIZONTAL_ALIGNMENT_LEFT, b.size.x - 16.0, b.get_theme_font_size("font_size")).y
				confere(alto <= b.size.y, "%s: botão '%s' cortado: %.0f de alto em %.0f" % [onde, b.text, alto, b.size.y])
				continue
			var larg := b.get_theme_font("font").get_multiline_string_size(b.text, HORIZONTAL_ALIGNMENT_LEFT, -1, b.get_theme_font_size("font_size")).x
			confere(larg <= b.size.x - 4.0, "%s: botão '%s' cortado: %.0f em %.0f" % [onde, b.text, larg, b.size.x])
