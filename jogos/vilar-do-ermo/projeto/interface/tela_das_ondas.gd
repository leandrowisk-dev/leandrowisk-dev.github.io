class_name TelaDasOndas
extends Control
## As telas das Ondas, na mesma mesa do mapa e das missões: a entrada (o que se vai jogar), as três ofertas entre as ondas, os quatro
## baús do fim e os Tormentos que os degraus abrem. Só mostra e devolve o toque; quem decide é a regra (`Ondas`) e a `Jornada`.

signal jogar(degrau: int)
signal voltar
signal aceitou(qual: int)
signal abriu(qual: String)
signal acabar
signal outra_vez
signal quer_tormentos
signal ligou(dificuldade: String)

enum Modo { ENTRADA, OFERTAS, BAUS, TORMENTOS }

## O meio da base de cada baú na pintura (`interface/nova/motor/baus.py`), nas medidas da tela de 1280 x 592, e o pedaço que é dele.
const ONDE := {"ouro": Vector2(240, 228), "ferro": Vector2(654, 228), "pecas": Vector2(240, 490), "lendario": Vector2(654, 490)}
const DO_BAU := Rect2(-190, -176, 380, 250)
## Em pé cada um cresce: aperta-se o vazio dos lados, e a pintura começa mais para dentro.
const DO_BAU_EM_PE := Rect2(-165, -176, 330, 250)
const OS_QUATRO := Rect2(66, 52, 762, 512)
## O que se recorta da pintura dos abertos: vai até ao baú vizinho, com a sombra da tampa.
const RECORTE := Rect2(-190, -176, 414, 262)
## A parte da mesa que vem em `baus_abertos.jpg`, em frações dela (`levar_baus.py`): a pintura inteira gastava 10 MB de vídeo.
const ABERTOS := Rect2(44.0 / 1280.0, 230.0 / 960.0, 840.0 / 1280.0, 536.0 / 960.0)
## Em pé, o que se lê reserva ao menos esta parte da altura: marcar outra folha não faz os botões saltarem.
const MENOS_QUE_ISTO := 0.13
const PERIGO_NA_FOLHA := Color("7a1407")
const ALMA := Estilo.DESTAQUE
## As duas folhas de baixo da entrada; a de cima é a do degrau.
const ENTRADA: Array[Array] = [["s_relogio", "Cinco ondas e um chefe", "Entre elas, escolha uma oferta com o seu perigo"], ["s_bau", "No fim, os baús", "As Brasas compram ouro, ferro e peças"]]

var modo := Modo.ENTRADA
var _ondas: Ondas
var _heroi: Heroi
var _impede := ""
var _marcado := -1
var _degrau := 1
var _aberto_em := 0
## A dificuldade do mundo, e a que espera o chefe cair ("" = nenhuma).
var _ligada := ""
var _pedida := ""
var _mesa := Control.new()
var _veu := Control.new()
## O que se lê por cima da mesa, já fora da sombra do alto.
var _alto := Control.new()
var _toques: Array[BotaoToque] = []
var _coluna := VBoxContainer.new()
var _forte := FichaDoHeroi.botao("Jogar", 40, Vector2(372, 104), true)
var _esquerdo := FichaDoHeroi.botao("Voltar", 27, Vector2(180, 78))
var _direito := FichaDoHeroi.botao("Outra vez", 27, Vector2(180, 78))
var _menos := BotaoToque.new("")
var _mais := BotaoToque.new("")
var _da := Mesa.new()


func _init() -> void:
	name = "Ondas"


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	clip_contents = true
	for c: Control in [_mesa, _veu, _alto]:
		c.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(c)
		c.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_mesa.draw.connect(_desenhar)
	_alto.draw.connect(_desenhar_o_alto)
	_veu.draw.connect(func() -> void: Mapa.escurecer(_veu, _folhas().grow(10)))
	for i in 4:
		var b := BotaoToque.new("")
		b.name = "Folha %d" % (i + 1)
		for e: String in ["normal", "hover", "pressed", "hover_pressed", "disabled"]:
			b.add_theme_stylebox_override(e, StyleBoxEmpty.new())
		b.tocado.connect(_marcar.bind(i))
		add_child(b)
		_toques.append(b)
	for par: Array in [[_menos, "Menos", -1], [_mais, "Mais", 1]]:
		var b: BotaoToque = par[0]
		b.name = par[1]
		for e: String in ["normal", "hover", "pressed", "hover_pressed", "disabled"]:
			b.add_theme_stylebox_override(e, StyleBoxEmpty.new())
		b.tocado.connect(_mudar_degrau.bind(par[2]))
		add_child(b)
	_coluna.add_theme_constant_override("separation", 5)
	_coluna.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_coluna)
	for b: BotaoToque in [_forte, _esquerdo, _direito]:
		b.clip_text = true
		b.resized.connect(Estilo.caber.bind(b))
		add_child(b)
	_forte.name = "Forte"
	_direito.name = "Outra vez"  # escreve-se "Degrau N" a quem venceu
	_forte.tocado.connect(_confirmar)
	_esquerdo.tocado.connect(func() -> void:
		if not _cedo():
			(acabar if modo == Modo.BAUS else voltar).emit())
	_direito.tocado.connect(func() -> void:
		if not _cedo():
			(quer_tormentos if modo == Modo.ENTRADA else outra_vez).emit())
	_coluna.minimum_size_changed.connect(func() -> void: _arrumar.call_deferred())  # o texto só sabe a altura depois de saber a largura
	resized.connect(_arrumar)
	hide()


## `impede` = por que não se pode jogar agora ("" = pode).
func abrir_entrada(o: Ondas, h: Heroi, impede: String) -> void:
	_impede = impede
	_degrau = o.degrau_aberto()
	_abrir(Modo.ENTRADA, o, h)


func abrir_ofertas(o: Ondas, h: Heroi) -> void:
	_abrir(Modo.OFERTAS, o, h)


func abrir_baus(o: Ondas, h: Heroi) -> void:
	var antes := _marcado if visible and modo == Modo.BAUS else -1
	_abrir(Modo.BAUS, o, h)
	if antes >= 0:
		_marcado = antes
	else:  # já marcado o melhor que ele pode abrir
		for i in ONDE.size():
			if o.falta_para_o_bau(ONDE.keys()[i]) == "":
				_marcado = i
	_marcado = maxi(_marcado, 0)
	_escrever_a_coluna()


## Já marcado o que está ligado; senão, o maior aberto.
func abrir_tormentos(o: Ondas, h: Heroi, ligada: String, pedida := "") -> void:
	var antes := _marcado if visible and modo == Modo.TORMENTOS else -1
	_ligada = ligada
	_pedida = pedida
	_abrir(Modo.TORMENTOS, o, h)
	var todos := Dificuldade.tormentos()
	var melhor := ligada if Dificuldade.e_tormento(ligada) else Dificuldade.maior_tormento(h.degrau_aberto())
	_marcado = antes if antes >= 0 else maxi(todos.find(melhor), 0)
	_escrever_a_coluna()


func _abrir(qual: Modo, o: Ondas, h: Heroi) -> void:
	modo = qual
	_ondas = o
	_heroi = h
	_marcado = -1
	_aberto_em = Time.get_ticks_msec()
	show()
	_arrumar()
	_escrever_a_coluna()


## O dedo que ainda lutava não escolhe nada.
func _cedo() -> bool:
	return Time.get_ticks_msec() - _aberto_em < 1000.0 * float(_ondas.regra()["guarda_do_toque_s"]) and not Robo.is_processing()


func _mudar_degrau(quanto: int) -> void:
	var novo := clampi(_degrau + quanto, 1, _ondas.degrau_aberto())
	if novo == _degrau:
		return
	Som.tocar("toque", -8.0)
	_degrau = novo
	_escrever_a_coluna()


func _marcar(i: int) -> void:
	if modo == Modo.ENTRADA or _cedo() or modo == Modo.OFERTAS and i >= _ondas.na_mesa.size() or modo == Modo.TORMENTOS and i >= Dificuldade.tormentos().size():
		return
	Som.tocar("toque", -8.0)
	_marcado = i
	_escrever_a_coluna()


func _confirmar() -> void:
	if _cedo() or _forte.disabled:
		return
	match modo:
		Modo.ENTRADA:
			jogar.emit(_degrau)
		Modo.OFERTAS:
			aceitou.emit(_marcado)
		Modo.BAUS:
			abriu.emit(ONDE.keys()[_marcado])
		Modo.TORMENTOS:  # tocar no que está ligado desliga-o
			var id: String = Dificuldade.tormentos()[_marcado]
			ligou.emit(Dificuldade.de_sempre()[-1] if id == _vale() else id)


func _oferta(i: int) -> Dictionary:
	return _ondas.regra()["ofertas"][_ondas.na_mesa[i]]


# --- o que se lê ao lado ---

func _escrever_a_coluna() -> void:
	Cartao.esvaziar(_coluna)
	_forte.disabled = false
	match modo:
		Modo.ENTRADA:
			_da_entrada()
		Modo.OFERTAS:
			_da_oferta()
		Modo.BAUS:
			_do_bau()
		Modo.TORMENTOS:
			_do_tormento()
	Estilo.crescer(_coluna, 1.2 if _em_pe() else minf(Estilo.letra, 1.1))
	for b: BotaoToque in [_forte, _esquerdo, _direito]:
		Estilo.caber(b)
	_arrumar()


func _titulo(texto: String, cor: Color, sub := "") -> void:
	var n := Cartao.quebra(Estilo.nome(texto, 34, cor))
	n.add_theme_constant_override("line_spacing", -6)
	_coluna.add_child(n)
	if sub != "":
		_coluna.add_child(Cartao.quebra(Estilo.rotulo(sub, 23, Estilo.TEXTO_FRACO)))
	_coluna.add_child(FichaDoHeroi._divisor())


func _da_entrada() -> void:
	_titulo("Ondas", NoDaArvore.PODE, "No adro da Ermida da Charneca")
	var recorde := int(_heroi.recordes.get("ondas_almas", 0))
	if recorde > 0:
		_coluna.add_child(Cartao.linha("suprema", "Recorde: %s%d Brasas" % ["degrau %d, " % int(_heroi.recordes["ondas_degrau"]) if int(_heroi.recordes.get("ondas_degrau", 0)) > 0 else "", recorde], Estilo.OURO))
	if _degrau == _ondas.degrau_aberto():
		var abre := Dificuldade.proxima(_degrau)
		_coluna.add_child(Cartao.linha("sobe", "Vencer abre o degrau %d%s" % [_degrau + 1, " e o " + Dificuldade.nome(abre) if abre != "" and Dificuldade.pede(abre) == _degrau else ""], ALMA))
		_coluna.add_child(Cartao.linha("relogio", _do_salto(), ALMA))
	else:
		_coluna.add_child(Cartao.linha("certo", "Já vencido" if _degrau <= int(_heroi.recordes.get("ondas_degrau", 0)) else "Saltado: conta como vencido", ALMA))
	_coluna.add_child(Cartao.linha("cova", "Quem cai guarda 3/4 das Brasas", Estilo.DESTAQUE))
	if _impede != "":
		_coluna.add_child(Cartao.linha("cadeado", _impede, Estilo.PIOR, 24, Estilo.PIOR))
	_forte.text = "Jogar"
	_forte.disabled = _impede != ""
	_esquerdo.text = "Voltar"
	_direito.text = "Tormentos"


## A dificuldade que o mundo tem ou vai ter.
func _vale() -> String:
	return _pedida if _pedida != "" else _ligada


func _do_tormento() -> void:
	var id: String = Dificuldade.tormentos()[_marcado]
	var aberto := Dificuldade.aberta(id, _heroi.degrau_aberto())
	var m := Dificuldade.de(id)
	_titulo(Dificuldade.nome(id), Cartao.BRASA if id == _vale() else NoDaArvore.PODE, "Muda o vale inteiro, menos as Ondas")
	if not aberto:
		_coluna.add_child(Cartao.linha("cadeado", TextosDaDificuldade.falta(id), Estilo.PIOR, 24, Estilo.PIOR))
	elif _pedida != "":
		_coluna.add_child(Cartao.linha("relogio", "Muda quando o chefe cair", Estilo.OURO))
	else:
		_coluna.add_child(Cartao.linha("martelo", "O Rui melhora até Poder %d" % Oficina.teto(_heroi), Estilo.FERRO))
	_coluna.add_child(Cartao.linha("laminas", TextosDaDificuldade.forca(id), Cartao.BRASA))
	_coluna.add_child(Cartao.linha("bau", "Peças de Poder %d a %d" % [int(m["poder"]["ao_menos"]), Dificuldade.teto_do_poder(id)], Estilo.OURO))
	_coluna.add_child(Cartao.linha("sobe", "Experiência %s, ouro %s" % [vezes(m["experiencia"]), vezes(m["ouro"])], ALMA))
	_forte.text = ("Desligar" if id == _vale() else "Ligar") if aberto else "Trancado"
	_forte.disabled = not aberto
	_esquerdo.text = "Voltar"


## "Chefe em 30 s abre 3, em 60 s, 2"
func _do_salto() -> String:
	var partes: Array[String] = []
	for q: Dictionary in _ondas.regra()["degraus"]["salto"]:
		partes.append(("Chefe em %d s abre %d" if partes.is_empty() else "em %d s, %d") % [int(q["ate_s"]), int(q["abre"])])
	return ", ".join(partes)


func _da_oferta() -> void:
	var qual: Dictionary = _oferta(_marcado) if _marcado >= 0 else {}
	if qual.is_empty():
		_titulo("Escolha uma oferta", Estilo.TEXTO, "Vale até o fim da partida")
	else:
		_titulo(qual["nome"], NoDaArvore.PODE, "Vale até o fim da partida")
		_coluna.add_child(Cartao.linha("mais", qual["ganha"], Estilo.MELHOR, 25, Estilo.MELHOR.lightened(0.35)))
		_coluna.add_child(Cartao.linha("laminas", qual["perigo"], Cartao.BRASA, 25, Estilo.CALOR.lightened(0.3)))
	if not _ondas.ofertas.is_empty():
		_coluna.add_child(FichaDoHeroi._divisor())
		_coluna.add_child(Estilo.rotulo("Já valem", 22, Estilo.TEXTO_FRACO))
		var fila := Control.new()
		fila.custom_minimum_size.y = 62.0
		fila.mouse_filter = Control.MOUSE_FILTER_IGNORE
		fila.draw.connect(func() -> void:
			for i in _ondas.ofertas.size():
				icone(fila, _ondas.regra()["ofertas"][_ondas.ofertas[i]]["icone"], Vector2(32.0 + 70.0 * i, 31), 60.0))
		_coluna.add_child(fila)
	_forte.text = "Aceitar" if _marcado >= 0 else "Toque numa folha"
	_forte.disabled = _marcado < 0


func _do_bau() -> void:
	var id: String = ONDE.keys()[_marcado]
	var b: Dictionary = _ondas.regra()["baus"][id]
	var falta := _ondas.falta_para_o_bau(id)
	_titulo("Baú: %s" % b["nome"], Estilo.LENDARIO_ESCRITO if id == "lendario" else NoDaArvore.PODE)
	for l: Array in _dentro(id, b):
		_coluna.add_child(Cartao.linha(l[0], l[1], l[2]))
	_coluna.add_child(Cartao.linha("fogo" if falta == "" or falta.begins_with("Faltam") else "cadeado", "Custa %d Brasas" % int(b["almas"]) if falta == "" else falta, ALMA if falta == "" else Estilo.PIOR, 24, Estilo.TEXTO if falta == "" else Estilo.PIOR))
	_forte.text = "Abrir" if falta == "" or falta.begins_with("Faltam") else "Trancado"
	_forte.disabled = falta != ""
	var salto := _ondas.salto()
	if not salto.is_empty():
		_coluna.add_child(FichaDoHeroi._divisor())
		_coluna.add_child(Cartao.linha("sobe", "Chefe em %d s: abriu %s" % [salto["chefe_s"], "1 degrau" if salto["abriu"] == 1 else "%d degraus" % salto["abriu"]], ALMA))
		var agora := Dificuldade.maior_tormento(_heroi.degrau_aberto())
		if agora != Dificuldade.maior_tormento(_heroi.degrau_aberto() - int(salto["abriu"])):
			_coluna.add_child(Cartao.linha(TextosDaDificuldade.sinal(agora).trim_prefix("s_"), "%s aberto" % Dificuldade.nome(agora), Cartao.BRASA))
	_esquerdo.text = "Acabar"
	_direito.text = "Outra vez" if _ondas.degrau_a_seguir() == _ondas.degrau else "Degrau %d" % _ondas.degrau_a_seguir()


## O que cada baú dá, dito antes de pagar.
func _dentro(id: String, b: Dictionary) -> Array[Array]:
	match id:
		"ouro":
			return [["moeda", "%d de ouro" % roundi(Precos.da_queda("evento", int(_ondas.regra()["forca"]), Ondas.paga_como(_ondas.degrau), _heroi) * float(b["eventos"])), Estilo.OURO]]
		"ferro":
			return [["ferro", "%d de Ferro" % int(b["ferro"]), Estilo.FERRO]]
		"pecas":
			return [["bau", "Uma peça Rara, no lugar que você escolher", Estilo.RARIDADES["raro"]], ["bau", "Outra, Mágica ou melhor", Estilo.RARIDADES["magico"]]]
	var ha := Premios.por_melhorar(_heroi, Itens.poder_do_premio(_heroi.nivel, Dificuldade.do_degrau(_ondas.degrau)), _heroi.ja_tomou.size()) != ""
	return [["suprema", "Escolha 1 de 3: uma supera a sua" if ha else "Uma peça Lendária: escolha 1 de 3", Estilo.LENDARIO_ESCRITO]]


## Quanto cresce, dito de modo curto: "+25%" ou "× 3,4".
static func vezes(v: float) -> String:
	return "+%d%%" % roundi((v - 1.0) * 100.0) if v < 2.0 else "× " + (("%.1f" % v) if v < 10.0 else str(roundi(v))).replace(".", ",")


func _do_degrau() -> String:
	if _degrau == 1:
		return "Aqui começa a escada"
	var um := Ondas.do_degrau(1)
	var d := Ondas.do_degrau(_degrau)
	return "Vida deles %s, dano %s" % [vezes(d["vida"] / um["vida"]), vezes(d["dano"] / um["dano"])]


# --- a pintura ---

## O anel de ferro com o sinal da oferta dentro. Os sinais lisos levam a cor do osso.
static func icone(em: CanvasItem, qual: String, centro: Vector2, lado: float, cor := Color("e8dcc0")) -> void:
	Folhas.no_meio(em, "luta", "redondo", centro, lado)
	Folhas.no_meio(em, "luta", qual, centro, lado * (0.5 if qual.begins_with("s_") else 0.66), cor if qual.begins_with("s_") else Color.WHITE)


## Quantas Brasas, com o lume delas. Devolve a largura.
static func das_almas(em: CanvasItem, quantas: int, onde: Vector2, tam: int, cor := ALMA) -> float:
	Folhas.no_meio(em, "luta", "s_fogo", onde + Vector2(tam * 0.42, -tam * 0.36), tam * 1.05, cor)
	var texto := str(quantas)
	em.draw_string_outline(Estilo.numero(), onde + Vector2(tam * 1.0, 0), texto, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, 8, Color(0.02, 0.03, 0.03, 0.9))
	em.draw_string(Estilo.numero(), onde + Vector2(tam * 1.0, 0), texto, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, cor.lightened(0.45))
	return tam + Estilo.numero().get_string_size(texto, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x


func _em_pe() -> bool:
	return size.y > size.x


## O que as folhas, ou os baús, ocupam.
func _folhas() -> Rect2:
	return _da.na_tela(OS_QUATRO).grow_individual(-10, 0, -10, 0) if modo == Modo.BAUS and _em_pe() else _da.folhas()


func _tira(i: int) -> Rect2:
	return _da.tira(i)


func _bau(i: int) -> Rect2:
	var dele := DO_BAU_EM_PE if _em_pe() else DO_BAU
	return _da.na_tela(Rect2((ONDE.values()[i] as Vector2) + dele.position, dele.size))


func _desenhar() -> void:
	Mesa.pintar(_mesa, "baus.jpg" if modo == Modo.BAUS else "missoes.jpg", _da.pintura(), size)
	if _ondas == null:
		return
	match modo:
		Modo.ENTRADA:
			_folha_do_degrau()
			for i in ENTRADA.size():
				_na_folha(i + 1, ENTRADA[i][0], ENTRADA[i][1], [[ENTRADA[i][2] if i == 0 or _degrau == 1 else "O chefe deste degrau dá +%d Brasas" % Ondas.almas_do_degrau(_degrau), FolhaDoMapa.ESCRITO]])
		Modo.OFERTAS:
			for i in _ondas.na_mesa.size():
				var o := _oferta(i)
				_na_folha(i, o["icone"], o["nome"], [[o["ganha"], FolhaDoMapa.ESCRITO_MELHOR], [o["perigo"], PERIGO_NA_FOLHA]])
			if _marcado >= 0:
				Estilo.moldura("cantos").por(_mesa.get_canvas_item(), _tira(_marcado).grow(3))
		Modo.TORMENTOS:
			_folhas_dos_tormentos()
		Modo.BAUS:
			_desenhar_os_baus(_da.pintura())


## Uma folha por Tormento, sempre na mesma ordem: o sinal, o nome, o perigo e, à direita, até onde vai o Poder das peças: é o número que se
## compara. O ligado arde e leva a cartela; o trancado mostra quantos degraus faltam.
func _folhas_dos_tormentos() -> void:
	var todos := Dificuldade.tormentos()
	var m := _da.da_letra()
	var pequena := m < 0.9
	for i in todos.size():
		var id: String = todos[i]
		var degrau := _heroi.degrau_aberto()
		var aberto := Dificuldade.aberta(id, degrau)
		var r := _tira(i)
		var c := Vector2(r.position.x + 84.0 * m, r.get_center().y)
		if id == _ligada:
			Folhas.no_meio(_mesa, "telas", "mare", c, 176.0 * m, Estilo.CALOR)
		icone(_mesa, TextosDaDificuldade.sinal(id), c, 118.0 * m, Cartao.BRASA if id == _ligada else (Color("e8dcc0") if aberto else Color("8a8172")))
		if not aberto:
			var k := c + Vector2(42, 40) * m
			Folhas.no_meio(_mesa, "luta", "redondo", k, 50.0 * m)
			Folhas.no_meio(_mesa, "luta", "s_cadeado", k, 28.0 * m, Color("e8dcc0"))
		var x := r.position.x + 164.0 * m
		var fim := r.end.x - 46.0 * m
		var dir_ := (156.0 if not pequena else 118.0)
		var y := r.get_center().y - (26.0 if not pequena else 32.0) * m
		var larg := Cartao.tinta(_mesa, Dificuldade.nome(id), Vector2(x, y), -1, 34 if not pequena else 27, Estilo.titulo(), FolhaDoMapa.ESCRITO, fim - x - dir_)
		if id == _vale():
			var diz := "ligado" if id == _ligada else "depois do chefe"
			var tam := Estilo.corpo(21)
			var o := Vector2(x + larg + 34.0, y - 2.0).round()
			FolhaDoMapa.por_cartela(_mesa, o, Estilo.numero().get_string_size(diz, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x, tam)
			Cartao.tinta(_mesa, diz, o, -1, 21, Estilo.numero(), PERIGO_NA_FOLHA, 200.0)
		Cartao.tinta(_mesa, TextosDaDificuldade.perigo(id), Vector2(x, y + 33.0 * maxf(m, 0.86)), -1, 24 if not pequena else 21, Estilo.numero(), PERIGO_NA_FOLHA, fim - x - dir_)
		if aberto:
			Cartao.tinta(_mesa, "Peça Lendária: %s" % TextosDaDificuldade.chance(id, "lendario"), Vector2(x, y + 64.0 * maxf(m, 0.86)), -1, 24 if not pequena else 21, Estilo.numero(), FolhaDoMapa.ESCRITO, fim - x - dir_)
		else:
			var pede := Dificuldade.pede(id)
			Cartao.tinta(_mesa, "Vença o degrau %d das Ondas" % pede, Vector2(x, y + 64.0 * maxf(m, 0.86)), -1, 24 if not pequena else 21, Estilo.numero(), FolhaDoMapa.ESCRITO, fim - x - dir_)
			TelaDasMissoes.barra(_mesa, Rect2(x, y + 78.0 * maxf(m, 0.86), fim - x - dir_ - 24.0, 12.0 * m), mini(degrau - 1, pede), pede)
		var tinta_do_numero := FolhaDoMapa.ESCRITO if aberto else Color(FolhaDoMapa.ESCRITO, 0.72)
		var meio := Vector2(fim - dir_ / 2.0 + 10.0, r.get_center().y)
		Cartao.tinta(_mesa, "Poder até", meio + Vector2(0, -22) * m, 0, 23 if not pequena else 20, Estilo.numero(), tinta_do_numero, dir_)
		var n := str(Dificuldade.teto_do_poder(id))
		var grande := 62 if not pequena else 46
		_mesa.draw_string(Estilo.numero(), (meio + Vector2(-Estilo.numero().get_string_size(n, HORIZONTAL_ALIGNMENT_LEFT, -1, grande).x / 2.0, grande * 0.62 / m) * m).round(), n, HORIZONTAL_ALIGNMENT_LEFT, -1, grande, tinta_do_numero)
	if _marcado >= 0:
		Estilo.moldura("cantos").por(_mesa.get_canvas_item(), _tira(_marcado).grow(3))


## O degrau ao meio, e um anel de cada lado para descer e subir. O de cima do último aberto está trancado.
func _folha_do_degrau() -> void:
	var r := _tira(0)
	var m := _da.da_letra()
	for lado: int in [-1, 1]:
		var c := _do_anel(lado)
		var pode := _degrau > 1 if lado < 0 else _degrau < _ondas.degrau_aberto()
		var cor := Color("e8dcc0") if pode else Color(0.45, 0.42, 0.38)
		if lado > 0:
			icone(_mesa, "s_mais" if pode else "s_cadeado", c, 112.0 * m, cor)
		else:
			Folhas.no_meio(_mesa, "luta", "redondo", c, 112.0 * m)
			Folhas.liso(_mesa, "luta", Rect2(c - Vector2(19, 5) * m, Vector2(38, 10) * m), cor)
	var cabe := r.size.x - 330.0 * m
	var c := r.get_center()
	var na_escada := _degrau <= Dificuldade.pede(Dificuldade.tormentos()[-1])
	var sobe := 26.0 * m if na_escada else 0.0
	Cartao.tinta(_mesa, "Degrau %d" % _degrau, Vector2(c.x, c.y + 4.0 * m - sobe), 0, 46 if m >= 0.9 else 34, Estilo.titulo(), FolhaDoMapa.ESCRITO, cabe)
	Cartao.tinta(_mesa, _do_degrau(), Vector2(c.x, c.y + 38.0 * m - sobe), 0, 25 if m >= 0.9 else 21, Estilo.numero(), FolhaDoMapa.ESCRITO if _degrau == 1 else PERIGO_NA_FOLHA, cabe)
	if na_escada:
		_escada(Rect2(c.x - cabe / 2.0 + 10.0, c.y + 38.0 * m, cabe - 20.0, 14.0 * m), m)


## Os degraus até ao último Tormento: cheios os vencidos, com risco por baixo o que se vai jogar, e o sinal de cada Tormento no degrau que o abre.
func _escada(r: Rect2, m: float) -> void:
	var todos := Dificuldade.tormentos()
	var n := Dificuldade.pede(todos[-1])
	var aberto := _ondas.degrau_aberto()
	var passo := (r.size.x + 6.0) / n
	TelaDasMissoes.barra(_mesa, r, aberto - 1, n)
	Folhas.liso(_mesa, "telas", Rect2(r.position.x + passo * (_degrau - 1), r.end.y + 5.0 * m, passo - 6.0, 4.0 * m), PERIGO_NA_FOLHA)
	for id: String in todos:
		var c := Vector2(r.position.x + passo * (Dificuldade.pede(id) - 0.5) - 3.0, r.get_center().y)
		Folhas.no_meio(_mesa, "luta", "redondo", c, 50.0 * m)
		Folhas.no_meio(_mesa, "luta", TextosDaDificuldade.sinal(id), c, 32.0 * m, Cartao.BRASA if Dificuldade.aberta(id, aberto) else Color("a89d8a"))


func _do_anel(lado: int) -> Vector2:
	var r := _tira(0)
	return Vector2(r.get_center().x + lado * (r.size.x / 2.0 - 84.0 * _da.da_letra()), r.get_center().y)


func _desenhar_o_alto() -> void:
	if _ondas == null or modo in [Modo.ENTRADA, Modo.TORMENTOS]:
		return
	var onde := _folhas().position + Vector2(6.0, -34.0 * maxf(_da.e.x, 0.8))
	var texto := "Degrau %d, onda %d vencida" % [_ondas.degrau, _ondas.onda]
	if modo == Modo.BAUS:
		texto = "Degrau %d %s" % [_ondas.degrau, "vencido" if _ondas.venceu() else ("até a onda %d" % _ondas.onda if _ondas.onda <= _ondas.quantas() else "até o chefe")]
	_de_osso(_alto, texto, onde, 30)
	_almas_no_alto(onde.y)


func _almas_no_alto(y: float) -> void:
	var larg := Estilo.numero().get_string_size(str(_ondas.almas), HORIZONTAL_ALIGNMENT_LEFT, -1, 36).x + 36.0
	das_almas(_alto, _ondas.almas, Vector2(_folhas().end.x - larg - 10.0, y + 2.0), 36)


func _de_osso(em: CanvasItem, texto: String, onde: Vector2, tam: int, lado := -1, cor := Estilo.TEXTO) -> void:
	var fonte := Estilo.titulo()
	var larg := fonte.get_string_size(texto, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x
	var o := onde - Vector2(larg * (lado + 1) / 2.0, 0)
	em.draw_string_outline(fonte, o, texto, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, 8, Color(0.02, 0.015, 0.012, 0.9))
	em.draw_string(fonte, o, texto, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, cor)


## Uma folha: o sinal no anel, o nome em tinta e as linhas por baixo.
func _na_folha(i: int, sinal: String, nome: String, linhas: Array) -> void:
	var r := _tira(i)
	var m := _da.da_letra()
	var pequena := m < 0.9
	icone(_mesa, sinal, Vector2(r.position.x + 84.0 * m, r.get_center().y), 118.0 * m)
	var x := r.position.x + 164.0 * m
	var cabe := r.end.x - 34.0 * m - x
	var passo := 31.0 * m if not pequena else 25.0
	var y := r.get_center().y - passo * linhas.size() / 2.0 + 8.0 * m
	Cartao.tinta(_mesa, nome, Vector2(x, y), -1, 34 if not pequena else 25, Estilo.titulo(), FolhaDoMapa.ESCRITO, cabe)
	for l: Array in linhas:
		y += passo
		Cartao.tinta(_mesa, l[0], Vector2(x, y), -1, 25 if not pequena else 21, Estilo.numero(), l[1], cabe)


func _desenhar_os_baus(toda: Rect2) -> void:
	var abertos: Array = (_heroi.ondas["partida"] as Dictionary).get("abertos", [])
	var folha := Folhas.imagem("baus_abertos.jpg")
	var pequena := _da.e.x < 0.8
	for i in ONDE.size():
		var id: String = ONDE.keys()[i]
		var r := _bau(i)
		if id in abertos:
			var q := _da.na_tela(Rect2((ONDE[id] as Vector2) + RECORTE.position, RECORTE.size))
			_mesa.draw_texture_rect_region(folha, q, Rect2(((q.position - toda.position) / toda.size - ABERTOS.position) / ABERTOS.size * folha.get_size(), q.size / toda.size / ABERTOS.size * folha.get_size()))
		var b: Dictionary = _ondas.regra()["baus"][id]
		var falta := _ondas.falta_para_o_bau(id)
		if falta != "" and id not in abertos:  # fora do alcance: fica na sombra
			Folhas.por(_mesa, "luta", "halo", r.grow(20.0 * _da.e.x), Color(0, 0, 0, 0.75))
		if i == _marcado:
			Estilo.moldura("cantos").por(_mesa.get_canvas_item(), r.grow(-4.0 * _da.e.x))
		var tam := 26 if not pequena else 22
		var y := r.end.y - 6.0 * _da.e.x
		var nome: String = b["nome"]
		var larg := Estilo.titulo().get_string_size(nome, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x
		var todo := larg + 14.0 + tam + Estilo.numero().get_string_size(str(int(b["almas"])), HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x
		var x := r.get_center().x - todo / 2.0
		_de_osso(_mesa, nome, Vector2(x, y), tam, -1, Estilo.LENDARIO_ESCRITO if id == "lendario" else Estilo.TEXTO)
		das_almas(_mesa, int(b["almas"]), Vector2(x + larg + 14.0, y), tam, ALMA if falta == "" else Estilo.APAGADO)
		if b.get("so_vencendo", false) and not _ondas.venceu():  # nem com Brasas de sobra
			icone(_mesa, "s_cadeado", _da.canto + (ONDE[id] as Vector2) * _da.e - Vector2(0, 52) * _da.e, 84.0 * _da.e.x)


func _arrumar() -> void:
	if size.x < 10.0:
		return
	var em_pe := _em_pe()
	_da = Mesa.do_pedaco(size, OS_QUATRO, size.y * 0.18) if modo == Modo.BAUS else Mesa.das_folhas(size, size.y * 0.12)
	for i in 4:
		_toques[i].visible = modo == Modo.BAUS or modo in [Modo.OFERTAS, Modo.TORMENTOS] and i < 3
		var r := _bau(i) if modo == Modo.BAUS else _tira(mini(i, 2))
		_toques[i].position = r.position
		_toques[i].size = r.size
	var larg := size.x - 44.0 if em_pe else Mapa.LADO + 10.0
	var x := 22.0 if em_pe else size.x - larg - 20.0
	_esquerdo.visible = modo != Modo.OFERTAS
	_direito.visible = modo in [Modo.BAUS, Modo.ENTRADA]
	_direito.name = "Tormentos" if modo == Modo.ENTRADA else "Outra vez"
	var dos_dois := 88.0 if _esquerdo.visible else 0.0
	var de := _folhas().end.y + 30.0 if em_pe else Mapa.onde_se_le(_folhas())
	var y := size.y - 14.0 - dos_dois - 104.0
	if em_pe:  # os botões ficam logo por baixo do que se lê
		y = minf(y - 16.0, de + maxf(_coluna.get_combined_minimum_size().y, size.y * MENOS_QUE_ISTO) + 34.0)
	_forte.size = Vector2(minf(larg, 420.0), 104)
	_forte.position = Vector2(x + (larg - _forte.size.x) / 2.0, y)
	var meio := (larg - 12.0) / 2.0
	_esquerdo.position = Vector2(x, y + 114.0)
	_esquerdo.size = Vector2(meio if _direito.visible else larg, 78)
	_direito.position = Vector2(x + meio + 12.0, y + 114.0)
	_direito.size = Vector2(meio, 78)
	_coluna.position = Vector2(x, de)
	_coluna.size = Vector2(larg, y - de - 10.0)
	for lado: int in [-1, 1]:
		var b := _menos if lado < 0 else _mais
		b.visible = modo == Modo.ENTRADA
		b.size = Vector2(maxf(132.0 * _da.da_letra(), 96.0), _tira(0).size.y)
		b.position = _do_anel(lado) - b.size / 2.0
	_mesa.queue_redraw()
	_alto.queue_redraw()
	_veu.queue_redraw()
