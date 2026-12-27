class_name TelaDoRui
extends TelaDoPatio
## A bancada do Ferreiro: desmanchar, melhorar, trocar uma linha e gravar um poder do Livro.

const DESMANCHAR := "Desmanchar"
const MELHORAR := "Melhorar"
const TROCAR := "Trocar linha"
const GRAVAR := "Gravar"
const GRAVADO := "Está gravado. O poder continua no Livro, para outra peça."
const LIVRO_VAZIO := "O Livro está vazio. Desmanche uma Lendária."

var _vestidas := MonteDeCelas.new("Vestida", 6, Itens.ENCAIXES)
var _bolsa := MonteDeCelas.new("Peça", int(Dados.tabela("ouro")["bolsa"]))
var _todas := FichaDoHeroi.botao("Desmanchar até Mágicos", 24, Vector2(100, 74))
var _linha := ""
## Gravar: o poder tocado, no Livro ou para esta peça.
var _do_livro := ""
## Aberta já em Gravar, da primeira vez: a fala muda quando ele grava.
var _guiado := false


func _init() -> void:
	super("Rui", [DESMANCHAR, MELHORAR, TROCAR, GRAVAR] as Array[String])


func _montar() -> void:
	for m: MonteDeCelas in [_vestidas, _bolsa]:
		_esquerda.add_child(m)
		m.tocou.connect(func(i: Dictionary, _q: int) -> void:
			_linha = ""
			_do_livro = ""
			escolher({} if aba == GRAVAR and is_same(i, escolhida) else i))  # tocar outra vez larga a peça: volta o Livro
	_todas.clip_text = true
	_todas.resized.connect(Estilo.caber.bind(_todas))
	_todas.tocado.connect(func() -> void:
		if not _todas.disabled:
			_desmanchar_muitas())
	_esquerda.add_child(_todas)


func _medir_montes(em_pe: bool, _largo: float) -> void:
	_vestidas.medir(6, 105.0 if em_pe else 80.0)
	_bolsa.medir(6 if em_pe else 8, 105.0 if em_pe else 80.0)


func abrir(de_quem: Heroi, do_mosteiro: Mosteiro, fala: String) -> void:
	_guiado = false
	super(de_quem, do_mosteiro, fala)
	for item: Dictionary in heroi.equipado.values() + heroi.bolsa:  # pagou e saiu antes de escolher: as três ainda esperam
		if not Oficina.a_escolher(item).is_empty():
			mostrar_aba(TROCAR)
			escolhida = item
			atualizar()
			return


## Abre já em Gravar, com a peça e o poder escolhidos: só falta o toque.
func guiar(peca: Dictionary, poder: String) -> void:
	mostrar_aba(GRAVAR)
	escolhida = peca
	_do_livro = poder
	_guiado = true
	atualizar()


func mostrar_aba(qual: String) -> void:
	_linha = ""
	_do_livro = ""
	var item := escolhida
	super(qual)
	if not item.is_empty() and (qual != DESMANCHAR or not heroi.vestida(item)):  # a peça da bancada continua lá
		escolhida = item
		atualizar()


func _por_montes() -> void:
	var nota := func(i: Dictionary) -> Array:
		match aba:
			DESMANCHAR:
				return ["" if Itens.trancada(i) or heroi.vestida(i) else str(Precos.desmancha(i)), Estilo.FERRO]
			MELHORAR:
				return ["%d/%d" % [int(i.get("melhorias", 0)), int(Dados.tabela("ouro")["melhorar"]["vezes"])], Estilo.VERDE if Oficina.pode_melhorar(heroi, i) else Estilo.TEXTO_FRACO]
			GRAVAR:
				return ["", Estilo.OURO]
		return ["!" if not Oficina.a_escolher(i).is_empty() else "", Estilo.VERDE]
	var serve := Oficina.aceita_poder if aba == GRAVAR else Callable()
	_vestidas.por("No corpo", Itens.ENCAIXES.map(func(e: String) -> Dictionary: return heroi.equipado.get(e, {})), escolhida, nota, serve)
	_bolsa.por("Na bolsa: %d de %d" % [heroi.bolsa.size(), int(Dados.tabela("ouro")["bolsa"])], heroi.bolsa, escolhida, nota, serve)
	_todas.visible = aba == DESMANCHAR
	_todas.disabled = heroi.soltas_ate("magico").is_empty()


func _sem_peca() -> String:
	return {DESMANCHAR: "Toque na que quer desmanchar", MELHORAR: "Toque na que quer melhorar", TROCAR: "Toque na peça da linha a trocar", GRAVAR: "O Livro de poderes: %d de %d" % [heroi.livro.size(), Poderes.itens().size()]}.get(aba, "")


func _por_a_peca() -> void:
	if escolhida.is_empty():
		if aba == GRAVAR:
			_por_o_livro()
		return
	match aba:
		DESMANCHAR:
			var guarda := TextoDaPeca.do_livro(heroi, escolhida)
			if guarda != "":
				_dizer_no_pe(guarda, Estilo.VERDE)
			_botao("Desmanchar: %d de Ferro" % Precos.desmancha(escolhida), "Está vestida" if heroi.vestida(escolhida) else ("Trancada: destranque para desmanchar" if Itens.trancada(escolhida) else ""))
		MELHORAR:
			_por_a_melhoria()
		TROCAR:
			_por_a_troca()
		GRAVAR:
			_por_a_gravura()


# --- o Livro e gravar ---

## Sem peça escolhida: todos os poderes. Os que faltam, em cinza. Tocar num lê-o.
func _por_o_livro() -> void:
	_por_os_poderes(Poderes.itens().keys())
	if _do_livro != "":
		_ler(_do_livro)
	else:
		_dizer_no_pe(LIVRO_VAZIO if heroi.livro.is_empty() else "Toque num poder para ler, ou na peça que quer gravar.", Estilo.TEXTO)


## Com peça: os do Livro que vão nela, o número e o preço.
func _por_a_gravura() -> void:
	_texto.hide()
	_muda.hide()
	_junto.hide()
	if not Oficina.aceita_poder(escolhida):
		_botao("Gravar", Oficina.porque_nao_grava(heroi, escolhida, ""))
		return
	var podem := Oficina.do_livro_para(heroi, escolhida)
	if podem.is_empty():
		_botao("Gravar", LIVRO_VAZIO if heroi.livro.is_empty() else "Nenhum poder do Livro vai nesta peça")
		return
	if _do_livro not in podem:
		_do_livro = podem[0] if podem.size() == 1 else ""
	_por_os_poderes(podem)
	var falta := "Toque no poder que quer gravar"
	if _do_livro != "":
		_ler(_do_livro)
		falta = Oficina.porque_nao_grava(heroi, escolhida, _do_livro)
	var p := Precos.gravar(escolhida)
	_pe.add_child(_preco(p))
	_botao("Gravar", falta if falta != "" else falta_para_pagar(p.x, p.y))


## Um botão por poder, em duas colunas.
func _por_os_poderes(quais: Array) -> void:
	var grade := GridContainer.new()
	grade.columns = 2
	grade.add_theme_constant_override("h_separation", 8)
	grade.add_theme_constant_override("v_separation", 6)
	_miolo.add_child(grade)
	for id: String in quais:
		var b := FichaDoHeroi.botao(Poderes.nome(id), 23, Vector2(100, 62), id == _do_livro)
		b.name = "Poder " + Poderes.nome(id)
		b.clip_text = true
		b.resized.connect(Estilo.caber.bind(b))
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.add_theme_color_override("font_color", TextoDaPeca.DO_PODER if heroi.livro.has(id) else TextoDaPeca.DORME)
		b.tocado.connect(func() -> void:
			_do_livro = id
			Som.tocar("toque", -10.0)
			atualizar())
		grade.add_child(b)


func _ler(id: String) -> void:
	var tem := heroi.livro.has(id)
	if tem:
		_dizer_no_pe(Poderes.texto(id, float(heroi.livro[id]), true) + ".", TextoDaPeca.DO_PODER)
	else:
		_dizer_no_pe(String(Poderes.de(id)["texto"]) + ".", Estilo.TEXTO_FRACO)
	if escolhida.is_empty():
		var nomes := (Dados.tabela("poderes")["vai_em"][Poderes.de(id)["vai_em"]] as Array).map(func(e: String) -> String: return (FichaDoHeroi.NOMES_DE_ENCAIXE[e] as String).to_lower())
		var onde := "%s, %s e %s" % nomes
		var dorme := "" if not tem or heroi.serve_o_poder(id) else " " + heroi.porque_dorme(id) + "."
		_dizer_no_pe(("" if tem else "Ainda não está no Livro. ") + "Vai em %s.%s" % [onde, dorme], Estilo.TEXTO_FRACO)


func _dizer_no_pe(texto: String, cor: Color) -> void:
	var l := Estilo.rotulo(texto, 25, cor)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_pe.add_child(l)


# --- melhorar ---

func _por_a_melhoria() -> void:
	_texto.hide()
	_muda.hide()
	_junto.hide()
	var pronta := Oficina.parada(escolhida)
	var nova := Oficina.melhorada(escolhida) if pronta == "" else escolhida
	_miolo.add_child(_pontos())
	var titulo := "Poder %d" % int(escolhida["poder"])
	_miolo.add_child(Estilo.rotulo(titulo if pronta != "" else "%s → %d" % [titulo, int(nova["poder"])], 32))
	var linhas := VBoxContainer.new()
	linhas.add_theme_constant_override("separation", 0)
	_miolo.add_child(linhas)
	for monte: String in ["fixa", "extras"]:
		for campo: String in escolhida[monte]:
			var era := float(escolhida[monte][campo])
			var fica := float(nova[monte][campo])
			var l := Estilo.rotulo(Itens.linha(campo, era) + ("" if era == fica else " → %s" % Itens.numero(fica)), 24, Estilo.TEXTO_FRACO if era == fica else Estilo.VERDE)
			l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			linhas.add_child(l)
	if pronta != "":
		_botao("Melhorar", pronta)
		return
	var p := Precos.melhorar(escolhida)
	_pe.add_child(_preco(p))
	_botao("Melhorar", falta_para_pagar(p.x, p.y))


## Cinco quadrados: cheios os passos já dados.
func _pontos() -> Control:
	var c := Control.new()
	var vezes := int(Dados.tabela("ouro")["melhorar"]["vezes"])
	var feitas := int(escolhida.get("melhorias", 0))
	c.custom_minimum_size = Vector2(vezes * 36.0, 28)
	c.draw.connect(func() -> void:
		for i in vezes:
			var r := Rect2(i * 36.0 + 2.0, 2.0, 24.0, 24.0)
			c.draw_rect(r, Estilo.VERDE if i < feitas else Color(0.1, 0.1, 0.11))
			c.draw_rect(r, Estilo.BORDA, false, 3.0))
	return c


## O preço com a moeda e a barra desenhadas; vermelho no que não chega.
func _preco(p: Vector2i) -> Control:
	var c := HBoxContainer.new()
	c.add_theme_constant_override("separation", 8)
	for par: Array in [[p.x, Moedas.moeda, cor_do_preco(p.x)], [p.y, Moedas.barra, cor_do_preco(0, p.y, Estilo.FERRO)]]:
		var icone := Control.new()
		icone.custom_minimum_size = Vector2(32, 32)
		icone.draw.connect(func() -> void: (par[1] as Callable).call(icone, icone.size / 2.0, 13.0))
		c.add_child(icone)
		var l := Estilo.rotulo(str(par[0]), 30, par[2])
		l.custom_minimum_size.x = 80
		c.add_child(l)
	return c


# --- trocar linha ---

func _por_a_troca() -> void:
	_texto.hide()
	_muda.hide()
	_junto.hide()
	if not Oficina.a_escolher(escolhida).is_empty():
		_por_as_tres()
		return
	var pode := Oficina.trocaveis(escolhida)
	if pode.is_empty():
		_botao("Trocar", "Só as linhas sorteadas se trocam, e esta não tem nenhuma")
		return
	if _linha not in pode:
		_linha = pode[0] if pode.size() == 1 else ""
	for campo: String in escolhida["extras"]:
		var b := _botao_de_linha(Itens.linha(campo, float(escolhida["extras"][campo])), campo == _linha)
		b.name = "Linha " + campo
		b.disabled = campo not in pode
		b.tocado.connect(func() -> void:
			if not b.disabled:
				_linha = campo
				Som.tocar("toque", -10.0)
				atualizar())
		_miolo.add_child(b)
	var p := Precos.trocar(escolhida)
	_pe.add_child(_preco(p))
	if int(escolhida.get("trocas", 0)) == 0:
		var aviso := Estilo.rotulo("Depois da primeira troca, nesta peça só se troca essa linha.", 22, Estilo.TEXTO_FRACO)
		aviso.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		_pe.add_child(aviso)
	_botao("Trocar", "Toque na linha que quer trocar" if _linha == "" else falta_para_pagar(p.x, p.y))


## A antiga e as três novas lado a lado: um toque escolhe.
func _por_as_tres() -> void:
	_fazer.hide()
	_trancar.hide()
	var velha: String = escolhida["linha_trocada"]
	_miolo.add_child(Estilo.rotulo("Com qual fica?", 28))
	var grade := GridContainer.new()
	grade.columns = 2
	grade.add_theme_constant_override("h_separation", 10)
	grade.add_theme_constant_override("v_separation", 10)
	_miolo.add_child(grade)
	var tres := Oficina.a_escolher(escolhida)
	for i in range(-1, tres.size()):
		var campo: String = velha if i < 0 else tres[i][0]
		var v := float(escolhida["extras"][velha]) if i < 0 else Oficina.valor_agora(escolhida, tres[i])
		var b := _botao_de_linha(("A de antes\n" if i < 0 else "Nova\n") + Itens.linha(campo, v), i < 0, 150.0)
		b.name = "Fica %d" % (i + 1)
		b.tocado.connect(func() -> void:
			Oficina.escolher(heroi, escolhida, i)
			Som.tocar("malho", -2.0)
			mexeu.emit()
			atualizar())
		grade.add_child(b)


## Um botão com texto que quebra linha.
func _botao_de_linha(texto: String, forte: bool, alto := 66.0) -> BotaoToque:
	var b := FichaDoHeroi.botao(texto, 24, Vector2(100, alto), forte)
	b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return b


# --- o que o botão faz ---

func _fazer_com_a_peca() -> void:
	var item := escolhida
	match aba:
		DESMANCHAR:
			if item["raridade"] in TelaDaAldara.BOAS:
				perguntar("Desmanchar %s, Poder %d, por %d de Ferro?\n%s" % [Itens.nome(item), int(item["poder"]), Precos.desmancha(item), "Não volta." if TextoDaPeca.do_livro(heroi, item) == "" else TextoDaPeca.do_livro(heroi, item) + "."], "Desmanchar", func() -> void: _feito(Oficina.desmanchar(heroi, item) > 0, true))
			else:
				_feito(Oficina.desmanchar(heroi, item) > 0, true)
		MELHORAR:
			_feito(Oficina.melhorar(heroi, item))
		TROCAR:
			_feito(Oficina.pagar_troca(heroi, item, _linha, mosteiro.acaso()))
		GRAVAR:
			var foi := Oficina.gravar(heroi, item, _do_livro)
			if foi and _guiado:
				_guiado = false
				_fala.text = GRAVADO
			_feito(foi)


func _desmanchar_muitas() -> void:
	var quais := heroi.soltas_ate("magico")
	var rende := 0
	for i in quais:
		rende += Precos.desmancha(i)
	perguntar("Desmanchar %d %s até Mágicas por %d de Ferro?\nAs trancadas e as vestidas ficam." % [quais.size(), "peça" if quais.size() == 1 else "peças", rende], "Desmanchar", func() -> void: _feito(Oficina.desmanchar_ate(heroi, "magico") > 0, true))


## `sai`: a peça já não existe. Salva-se antes de mostrar, para ninguém fechar e sortear outra vez.
func _feito(sim: bool, sai := false) -> void:
	if sai:
		escolhida = {}
	if sim:
		mexeu.emit()
	Som.tocar("malho" if sim else "recusa", -2.0)
	atualizar()
