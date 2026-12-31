class_name TelaDasOndas
extends Control
## As telas das Ondas, na mesma mesa do mapa e das missões: a entrada (o que se vai jogar), as três ofertas entre as ondas e os quatro
## baús do fim. Só mostra e devolve o toque; quem decide é a regra (`Ondas`) e a `Jornada`.

signal jogar
signal voltar
signal aceitou(qual: int)
signal abriu(qual: String)
signal acabar
signal outra_vez

enum Modo { ENTRADA, OFERTAS, BAUS }

## O meio da base de cada baú na pintura (`interface/nova/motor/baus.py`), nas medidas da tela de 1280 x 592, e o pedaço que é dele.
const ONDE := {"ouro": Vector2(240, 228), "ferro": Vector2(654, 228), "pecas": Vector2(240, 490), "lendario": Vector2(654, 490)}
const DO_BAU := Rect2(-190, -176, 380, 250)
## O que se recorta da pintura dos abertos: vai até ao baú vizinho, com a sombra da tampa.
const RECORTE := Rect2(-190, -176, 414, 262)
## A parte da mesa que vem em `baus_abertos.jpg`, em frações dela (`levar_baus.py`): a pintura inteira gastava 10 MB de vídeo.
const ABERTOS := Rect2(44.0 / 1280.0, 230.0 / 960.0, 840.0 / 1280.0, 536.0 / 960.0)
const PERIGO_NA_FOLHA := Color("7a1407")
const ALMA := Estilo.LUZ
const ENTRADA: Array[Array] = [["s_relogio", "Cinco ondas e um chefe", "Aguente 45 segundos em cada onda"], ["s_balanca", "Entre as ondas, uma oferta", "Dá Almas ou ajuda, e traz um perigo"], ["s_bau", "No fim, os baús", "As Almas compram ouro, ferro e peças"]]

var modo := Modo.ENTRADA
var _ondas: Ondas
var _heroi: Heroi
var _impede := ""
var _marcado := -1
var _aberto_em := 0
var _mesa := Control.new()
var _veu := Control.new()
## O que se lê por cima da mesa, já fora da sombra do alto.
var _alto := Control.new()
var _toques: Array[BotaoToque] = []
var _coluna := VBoxContainer.new()
var _forte := FichaDoHeroi.botao("Jogar", 40, Vector2(372, 104), true)
var _esquerdo := FichaDoHeroi.botao("Voltar", 27, Vector2(180, 78))
var _direito := FichaDoHeroi.botao("Outra vez", 27, Vector2(180, 78))
var _e := 1.0
var _canto := Vector2.ZERO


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
	_coluna.add_theme_constant_override("separation", 5)
	_coluna.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_coluna)
	for b: BotaoToque in [_forte, _esquerdo, _direito]:
		b.clip_text = true
		b.resized.connect(Estilo.caber.bind(b))
		add_child(b)
	_forte.name = "Forte"
	_forte.tocado.connect(_confirmar)
	_esquerdo.tocado.connect(func() -> void:
		if not _cedo():
			(voltar if modo == Modo.ENTRADA else acabar).emit())
	_direito.tocado.connect(func() -> void:
		if not _cedo():
			outra_vez.emit())
	resized.connect(_arrumar)
	hide()


## `impede` = por que não se pode jogar agora ("" = pode).
func abrir_entrada(o: Ondas, h: Heroi, impede: String) -> void:
	_impede = impede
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


func _marcar(i: int) -> void:
	if modo == Modo.ENTRADA or _cedo() or modo == Modo.OFERTAS and i >= _ondas.na_mesa.size():
		return
	Som.tocar("toque", -8.0)
	_marcado = i
	_escrever_a_coluna()


func _confirmar() -> void:
	if _cedo() or _forte.disabled:
		return
	match modo:
		Modo.ENTRADA:
			jogar.emit()
		Modo.OFERTAS:
			aceitou.emit(_marcado)
		Modo.BAUS:
			abriu.emit(ONDE.keys()[_marcado])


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
	Estilo.crescer(_coluna, minf(Estilo.letra, 1.1))
	for b: BotaoToque in [_forte, _esquerdo, _direito]:
		Estilo.caber(b)
	_mesa.queue_redraw()
	_alto.queue_redraw()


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
		_coluna.add_child(Cartao.linha("suprema", "Recorde: %d Almas" % recorde, Estilo.OURO))
	_coluna.add_child(Cartao.linha("cranio", "Chefe: %s" % _chefe(), Cartao.BRASA))
	_coluna.add_child(Cartao.linha("cova", "Quem cai leva metade das Almas e não perde mais nada", Estilo.VERDE))
	if _impede != "":
		_coluna.add_child(Cartao.linha("cadeado", _impede, Estilo.PIOR, 24, Estilo.PIOR))
	_forte.text = "Jogar"
	_forte.disabled = _impede != ""
	_esquerdo.text = "Voltar"


func _da_oferta() -> void:
	var qual: Dictionary = _oferta(_marcado) if _marcado >= 0 else {}
	if qual.is_empty():
		_titulo("Escolha uma oferta", Estilo.TEXTO, "Vale até o fim da partida")
	else:
		_titulo(qual["nome"], NoDaArvore.PODE, "Vale até o fim da partida")
		_coluna.add_child(Cartao.linha("mais", qual["ganha"], Estilo.VERDE, 25, Estilo.VERDE.lightened(0.35)))
		_coluna.add_child(Cartao.linha("cranio", qual["perigo"], Cartao.BRASA, 25, Estilo.CALOR.lightened(0.3)))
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
	_coluna.add_child(Cartao.linha("fogo", "Custa %d Almas" % int(b["almas"]) if falta == "" else falta, ALMA if falta == "" else Estilo.PIOR, 24, Estilo.TEXTO if falta == "" else Estilo.PIOR))
	_forte.text = "Abrir"
	_forte.disabled = falta != ""
	_esquerdo.text = "Acabar"
	_direito.text = "Outra vez"


## O que cada baú dá, dito antes de pagar.
func _dentro(id: String, b: Dictionary) -> Array[Array]:
	match id:
		"ouro":
			return [["moeda", "%d de ouro" % roundi(Precos.da_queda("evento", int(_ondas.regra()["forca"]), _ondas.luta.medida(), _heroi) * float(b["eventos"])), Estilo.OURO]]
		"ferro":
			return [["ferro", "%d de Ferro" % int(b["ferro"]), Estilo.FERRO]]
		"pecas":
			return [["bau", "Uma peça Rara, no lugar que você escolher", Estilo.RARIDADES["raro"]], ["bau", "Outra, Mágica ou melhor", Estilo.RARIDADES["magico"]]]
	return [["suprema", "Uma peça Lendária: escolha 1 de 3", Estilo.LENDARIO_ESCRITO]]


## O nome por que o vale o conhece.
func _chefe() -> String:
	var quem: Array = _ondas.regra()["chefe"]["quem"]
	if quem.size() > 1:
		return "um dos %d" % quem.size()
	var nome: String = Campones.ficha_de(quem[0])["nome"]
	return nome.left(1).to_upper() + nome.substr(1)


# --- a pintura ---

## O anel de ferro com o sinal da oferta dentro. Os sinais lisos levam a cor do osso.
static func icone(em: CanvasItem, qual: String, centro: Vector2, lado: float, cor := Color("e8dcc0")) -> void:
	Folhas.no_meio(em, "luta", "redondo", centro, lado)
	Folhas.no_meio(em, "luta", qual, centro, lado * (0.5 if qual.begins_with("s_") else 0.66), cor if qual.begins_with("s_") else Color.WHITE)


## Quantas Almas, com o lume delas. Devolve a largura.
static func das_almas(em: CanvasItem, quantas: int, onde: Vector2, tam: int, cor := ALMA) -> float:
	Folhas.no_meio(em, "luta", "s_fogo", onde + Vector2(tam * 0.42, -tam * 0.36), tam * 1.05, cor)
	var texto := str(quantas)
	em.draw_string_outline(Estilo.numero(), onde + Vector2(tam * 1.0, 0), texto, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, 8, Color(0.02, 0.03, 0.03, 0.9))
	em.draw_string(Estilo.numero(), onde + Vector2(tam * 1.0, 0), texto, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, cor.lightened(0.45))
	return tam + Estilo.numero().get_string_size(texto, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x


func _folhas() -> Rect2:
	return Rect2(_canto + TelaDasMissoes.PRIMEIRA * _e, Vector2(TelaDasMissoes.TIRA.x, TelaDasMissoes.PASSO * 2.0 + TelaDasMissoes.TIRA.y) * _e)


func _tira(i: int) -> Rect2:
	return Rect2(_canto + (TelaDasMissoes.PRIMEIRA + Vector2(0, TelaDasMissoes.PASSO * i)) * _e, TelaDasMissoes.TIRA * _e)


func _bau(i: int) -> Rect2:
	return Rect2(_canto + ((ONDE.values()[i] as Vector2) + DO_BAU.position) * _e, DO_BAU.size * _e)


func _desenhar() -> void:
	var toda := Rect2(_canto + FolhaDoMapa.PINTURA.position * _e, FolhaDoMapa.PINTURA.size * _e)
	_mesa.draw_texture_rect(Folhas.imagem("baus.jpg" if modo == Modo.BAUS else "missoes.jpg"), toda, false)
	if _ondas == null:
		return
	match modo:
		Modo.ENTRADA:
			for i in 3:
				_na_folha(i, ENTRADA[i][0], ENTRADA[i][1], [[ENTRADA[i][2], FolhaDoMapa.ESCRITO]])
		Modo.OFERTAS:
			for i in _ondas.na_mesa.size():
				var o := _oferta(i)
				_na_folha(i, o["icone"], o["nome"], [[o["ganha"], FolhaDoMapa.ESCRITO_VERDE], [o["perigo"], PERIGO_NA_FOLHA]])
			if _marcado >= 0:
				Estilo.moldura("cantos").por(_mesa.get_canvas_item(), _tira(_marcado).grow(3))
		Modo.BAUS:
			_desenhar_os_baus(toda)


func _desenhar_o_alto() -> void:
	if _ondas == null or modo == Modo.ENTRADA:
		return
	var onde := _folhas().position + Vector2(6.0, -34.0 * maxf(_e, 0.8))
	var texto := "Onda %d vencida" % _ondas.onda
	if modo == Modo.BAUS:
		texto = "Vencida" if _ondas.venceu() else ("Até a onda %d" % _ondas.onda if _ondas.onda <= _ondas.quantas() else "Até o chefe")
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
	var m := clampf(_e, 0.72, 1.3)
	var pequena := _e < 0.9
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
	var pequena := _e < 0.9
	for i in ONDE.size():
		var id: String = ONDE.keys()[i]
		var r := _bau(i)
		if id in abertos:
			var q := Rect2(_canto + ((ONDE[id] as Vector2) + RECORTE.position) * _e, RECORTE.size * _e)
			_mesa.draw_texture_rect_region(folha, q, Rect2(((q.position - toda.position) / toda.size - ABERTOS.position) / ABERTOS.size * folha.get_size(), q.size / toda.size / ABERTOS.size * folha.get_size()))
		var b: Dictionary = _ondas.regra()["baus"][id]
		var falta := _ondas.falta_para_o_bau(id)
		if falta != "" and id not in abertos:  # fora do alcance: fica na sombra
			Folhas.por(_mesa, "telas", "halo", r.grow(20.0 * _e), Color(0, 0, 0, 0.75))
		if i == _marcado:
			Estilo.moldura("cantos").por(_mesa.get_canvas_item(), r.grow(-4.0 * _e))
		var tam := 26 if not pequena else 22
		var y := r.end.y - 6.0 * _e
		var nome: String = b["nome"]
		var larg := Estilo.titulo().get_string_size(nome, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x
		var todo := larg + 14.0 + tam + Estilo.numero().get_string_size(str(int(b["almas"])), HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x
		var x := r.get_center().x - todo / 2.0
		_de_osso(_mesa, nome, Vector2(x, y), tam, -1, Estilo.LENDARIO_ESCRITO if id == "lendario" else Estilo.TEXTO)
		das_almas(_mesa, int(b["almas"]), Vector2(x + larg + 14.0, y), tam, ALMA if falta == "" else Estilo.APAGADO)


func _arrumar() -> void:
	if size.x < 10.0:
		return
	var em_pe := size.y > size.x
	if em_pe:
		_e = size.x / (TelaDasMissoes.TIRA.x + 24.0)
		_canto = Vector2(12.0 - TelaDasMissoes.PRIMEIRA.x, 0) * _e + Vector2(0, size.y * 0.14 - TelaDasMissoes.PRIMEIRA.y * _e)
	else:
		var p := FolhaDoMapa.PINTURA
		_e = maxf(size.x / p.size.x, size.y / p.size.y)
		_canto = Vector2(0, clampf((size.y - 592.0 * _e) / 2.0, size.y - p.end.y * _e, -p.position.y * _e))
	for i in 4:
		_toques[i].visible = modo == Modo.BAUS or modo == Modo.OFERTAS and i < 3
		var r := _bau(i) if modo == Modo.BAUS else _tira(mini(i, 2))
		_toques[i].position = r.position
		_toques[i].size = r.size
	var larg := size.x - 44.0 if em_pe else Mapa.LADO + 10.0
	var x := 22.0 if em_pe else size.x - larg - 20.0
	var fim := size.y - (30.0 if em_pe else 14.0)
	_esquerdo.visible = modo != Modo.OFERTAS
	_direito.visible = modo == Modo.BAUS
	var baixo := fim
	if _esquerdo.visible:
		baixo = fim - 78.0
		var meio := (larg - 12.0) / 2.0
		_esquerdo.position = Vector2(x, baixo)
		_esquerdo.size = Vector2(meio if _direito.visible else larg, 78)
		_direito.position = Vector2(x + meio + 12.0, baixo)
		_direito.size = Vector2(meio, 78)
		baixo -= 10.0
	_forte.size = Vector2(minf(larg, 420.0), 104)
	_forte.position = Vector2(x + (larg - _forte.size.x) / 2.0, baixo - 104.0)
	var de := (_bau(3).end.y if modo == Modo.BAUS else _folhas().end.y) + 28.0 if em_pe else Mapa.onde_se_le(_folhas())
	_coluna.position = Vector2(x, de)
	_coluna.size = Vector2(larg, _forte.position.y - de - 10.0)
	_mesa.queue_redraw()
	_alto.queue_redraw()
	_veu.queue_redraw()
