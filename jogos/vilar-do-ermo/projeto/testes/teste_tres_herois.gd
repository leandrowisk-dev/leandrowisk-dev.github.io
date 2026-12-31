extends CasoDeJornada
## Três heróis no mesmo save: o jogo de quem já jogava é o primeiro, inteiro; cada um tem o seu mundo; e um código leva qualquer deles.

const ANTIGOS: Array[String] = ["salvo_v2_no_meio", "salvo_v2_vale_zerado", "salvo_v4_nivel_8", "salvo_v8_vale_lendaria", "salvo_v9_2a", "salvo_v9_tregua"]


func _limpar() -> void:
	Guardar.apagar()


## O texto do save como se o tivesse deixado outra versão; e abre-o.
func _abrir_antigo(nome: String) -> Dictionary:
	_limpar()
	var a := FileAccess.open(Dados.tabela("rpg")["salvar"]["arquivo"], FileAccess.WRITE)
	a.store_string(FileAccess.get_file_as_string("res://testes/%s.json" % nome))
	a.close()
	return Guardar.ler()


## A partida em texto. O nome é novo: o save de antes não o tinha.
static func _t(v: Variant) -> String:
	var d: Dictionary = JSON.parse_string(JSON.stringify(v))
	if d.has("heroi"):
		d["heroi"].erase("nome")
	return JSON.stringify(d, "", true)


func teste_o_save_de_antes_e_o_primeiro_heroi_sem_perder_nada() -> void:
	for nome in ANTIGOS:
		var salvo := _abrir_antigo(nome)
		confere(not salvo.is_empty(), "%s: não abriu" % nome)
		igual(Guardar.atual(), "h1", "%s: lugar" % nome)
		var r := Guardar.resumos()
		igual(r.keys(), ["h1"], "%s: quem há" % nome)
		igual([r["h1"]["nome"], float(r["h1"]["nivel"])], ["Venâncio", float(salvo["heroi"]["nivel"])], "%s: nome e nível" % nome)
		Guardar.gravar(salvo)
		var depois := Guardar.ler()
		depois = JSON.parse_string(JSON.stringify(depois))
		salvo = JSON.parse_string(JSON.stringify(salvo))
		for campo: String in salvo:  # campos que ele não tinha nascem com o valor de sempre
			igual(JSON.stringify(salvo[campo] if campo != "heroi" else salvo["heroi"].merged({"nome": "Venâncio"}), "", true), JSON.stringify(depois[campo], "", true), "%s: %s, gravar e abrir" % [nome, campo])
	_limpar()


func teste_o_segundo_heroi_nao_mexe_no_primeiro() -> void:
	var primeiro := _t(_abrir_antigo("salvo_v8_vale_lendaria"))
	igual(Guardar.trocar_para("h2"), {}, "o segundo lugar está livre")
	await _abrir()
	j.heroi.ouro = 77
	Guardar.gravar(j.to_dict())
	Guardar.ler()
	igual(Guardar.atual(), "h2", "fica escolhido o último jogado")
	igual([Guardar.resumos().keys(), Guardar.resumos()["h2"]["nome"]], [["h1", "h2"], "Frei Mudo"], "os dois")
	igual(int(Guardar.trocar_para("h2")["heroi"]["ouro"]), 77, "o segundo")
	igual(_t(Guardar.trocar_para("h1")), primeiro, "o primeiro está igual")
	Guardar.apagar_heroi("h2")
	Guardar.ler()
	igual([Guardar.resumos().keys(), Guardar.atual()], [["h1"], "h1"], "só o segundo saiu")
	igual(_t(Guardar.trocar_para("h1")), primeiro, "e o primeiro continua igual")
	Guardar.apagar_heroi("h1")
	igual([Guardar.resumos(), Guardar.ler()], [{}, {}], "sem ninguém")
	await _fechar()
	_limpar()


## Copiar num aparelho e colar noutro, vazio ou com outro herói: tem de voltar tudo.
func teste_o_codigo_leva_o_heroi_inteiro() -> void:
	for nome in ANTIGOS:
		Guardar.gravar(_abrir_antigo(nome))
		var era := _t(Guardar.ler())
		var codigo := Guardar.codigo_de("h1")
		confere(codigo.length() < 60000, "%s: código de %d letras" % [nome, codigo.length()])
		_limpar()
		igual(Guardar.ler(), {}, "o outro aparelho está vazio")
		var partido := " %s\n%s \r\n" % [codigo.left(500), codigo.substr(500)]  # uma mensagem pode partir as linhas
		igual(Guardar.trazer(partido, "h2"), "", "%s: colar" % nome)
		Guardar.ler()
		igual(Guardar.atual(), "h2", "fica escolhido")
		var veio := Guardar.trocar_para("h2")
		Guardar.gravar(veio)
		igual(_t(Guardar.ler()), era, "%s: igual ao que era" % nome)
		igual(Guardar.resumos()["h2"]["nome"], "Venâncio", "leva o nome dele")
		confere(Guardar.trazer(codigo, "h2").contains("já tem"), "não se escreve por cima de ninguém")
	_limpar()


func teste_codigo_estragado_diz_porque_e_nao_muda_nada() -> void:
	var era := _t(_abrir_antigo("salvo_v8_vale_lendaria"))
	var codigo := Guardar.codigo_de("h1")
	var de_amanha := Marshalls.raw_to_base64(JSON.stringify({"versao": 99}).to_utf8_buffer().compress(FileAccess.COMPRESSION_GZIP))
	var sem_ninguem := Marshalls.raw_to_base64(JSON.stringify({"versao": 10}).to_utf8_buffer().compress(FileAccess.COMPRESSION_GZIP))
	for caso: Array in [["", "Copie primeiro"], ["bom dia", "inteiro"], [codigo.left(-9), "inteiro"], [codigo.replace(codigo.substr(200, 4), "AAAA"), "inteiro"], [codigo.substr(9), "inteiro"],
			[Guardar.DO_CODIGO + de_amanha + "-" + de_amanha.md5_text().left(6), "mais novo"], [Guardar.DO_CODIGO + sem_ninguem + "-" + sem_ninguem.md5_text().left(6), "conheça"]]:
		confere(Guardar.trazer(caso[0], "h3").contains(caso[1]), "'%s…': %s" % [String(caso[0]).left(12), Guardar.trazer(caso[0], "h3")])
	igual([Guardar.resumos().keys(), _t(Guardar.ler())], [["h1"], era], "nada mudou")
	_limpar()


## Pelos botões: escolher o lugar livre, colar, apagar com certeza.
func teste_a_tela_de_inicio_pelos_botoes() -> void:
	_abrir_antigo("salvo_v8_vale_lendaria")
	var codigo := Guardar.codigo_de("h1")
	var hud := Hud.new()
	add_child(hud)
	var t := hud.inicio
	var pedidos := []
	var trocados := []
	t.jogar.connect(func(id: String, novo: bool, d: String) -> void: pedidos.append([id, novo, d]))
	t.trocou.connect(func(id: String) -> void: trocados.append(id))
	t.abrir()
	await get_tree().process_frame
	igual([t._qual, t._ir.text, t._apagar.visible], ["h1", "Continuar", true], "já no último jogado")
	_tocar(t, "Jogar")
	_tocar(t, "Herói 3")
	igual([t._sala.visible, t._sala._ir.text, t._sala._codigo.is_visible_in_tree(), t._apagar.visible], [true, "Começar", true, false], "lugar livre: a sala dos pendões")
	_tocar(t, "Dificuldade Difícil")
	_tocar(t, "Jogar")
	t.por_codigo(codigo)
	igual([t._ir.text, t._dialogo.visible], ["Continuar", true], "o herói chegou")
	_tocar(t, "Jogar")
	igual(pedidos, [["h1", false, "normal"], ["h3", true, "dificil"]], "o que se pediu; com um diálogo aberto não se joga")
	_tocar(t, "Pronto")
	_tocar(t, "Apagar")
	igual(Guardar.resumos().size(), 2, "um toque não apaga")
	_tocar(t, "Ficar com ele")
	igual(Guardar.resumos().size(), 2, "ficou")
	_tocar(t, "Apagar")
	_tocar(t, "Apagar mesmo")
	igual([Guardar.resumos().keys(), trocados], [["h1"], ["h3", "h3"]], "só saiu o terceiro")
	hud.queue_free()
	await get_tree().process_frame
	_limpar()


func _tocar(t: Control, qual: String) -> void:
	for b: BotaoToque in t.find_children("*", "BotaoToque", true, false):
		if b.is_visible_in_tree() and (b.name == qual or b.text == qual):
			b.tocado.emit()
			return
	confere(false, "não há '%s' para tocar" % qual)
