class_name Aquecimento
extends CanvasLayer
## Tela de carregamento: usa uma vez, por baixo de um pano, tudo o que o jogo ainda vai mostrar ou tocar.
##
## Por que desenhar: na web o sombreador só é montado quando o material é desenhado pela primeira vez, e isso
## segura o quadro de 50 ms a mais de 1 s. Aqui cada material é desenhado de verdade, na câmera e na luz do jogo.
## A lista sai dos dados (`lista()`): inimigo, peça, raridade ou som novo entra sozinho. Efeito novo entra em
## `Efeitos.ensaiar()`; se alguém esquecer, `sem_aquecer()` acusa nos roteiros do robô.

signal acabou

## Quanto trabalho junta num quadro só, em microssegundos.
const FATIA_US := 12000
## O relógio quase para no ensaio: um quadro demorado não pode apagar o efeito antes de ele ser desenhado.
const DEVAGAR := 0.01
const COM_SOMBRA := " com sombra"

## Sem esperar os quadros (robô e testes de regra: lá não se desenha enquanto carrega).
static var depressa := false

var partida: Jornada
var efeitos: Efeitos
var hud: Hud
var mapa: Mapa
## O que já foi desenhado: {assinatura: material}. Guardar o material é o que segura o sombreador montado; sem as imagens dele, que pesam.
var vistos: Dictionary = {}
## Nomes dos passos feitos.
var feitos: Array[String] = []
var _palco: Palco
var _barra := ColorRect.new()
var _trilho := ColorRect.new()
var _fundo := ColorRect.new()


func _ready() -> void:
	layer = 100
	process_mode = Node.PROCESS_MODE_ALWAYS
	_fundo.color = Color(0.07, 0.08, 0.12)  # a mesma cor da página que baixa o jogo
	_fundo.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(_fundo)
	_fundo.add_child(Estilo.veludo())
	var janela := Control.new()
	janela.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	janela.draw.connect(func() -> void:
		var h := minf(janela.size.y * 0.52, 430.0)
		var r := Rect2(janela.size.x / 2.0 - h * 0.34, janela.size.y * 0.44 - h * 0.56, h * 0.68, h)
		Folhas.por(janela, "luta", "halo", r, Color(0.12, 0.68, 0.54, 0.6))
		janela.draw_texture_rect(Folhas.imagem("amendoa.png"), r, false)
		Folhas.no_meio(janela, "luta", "cranio", r.get_center(), h * 0.36))
	_fundo.add_child(janela)
	for par: Array in [[Estilo.nome("Vilar do Ermo", 54), 0.75], [Estilo.rotulo("Acordando os mortos…", 24, Estilo.TEXTO_FRACO), 0.94]]:
		var l: Label = par[0]
		_fundo.add_child(l)
		l.set_anchors_and_offsets_preset(Control.PRESET_HCENTER_WIDE)
		l.anchor_top = par[1]
		l.anchor_bottom = par[1]
		l.offset_top = -30.0
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_trilho.color = Color("0a0d0d")
	_barra.color = Estilo.VERDE
	_fundo.add_child(_trilho)
	_trilho.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	_trilho.anchor_top = 0.85
	_trilho.anchor_bottom = 0.85
	_trilho.offset_left = -180.0
	_trilho.offset_right = 180.0
	_trilho.offset_top = -10.0
	_trilho.offset_bottom = 0.0
	_trilho.add_child(_barra)
	_barra.size = Vector2(0, 10)


## Tudo o que tem de passar por aqui: [{nome, faz, quadros}]. `quadros` = quantos o passo quer só para ele; 0 = divide um com os vizinhos.
func lista() -> Array[Dictionary]:
	var l: Array[Dictionary] = []
	for som in Som.nomes():
		l.append({"nome": "som:" + som, "faz": Som.aquecer.bind(som), "quadros": 0})
	for tinta: String in partida.blocos.tintas():
		l.append({"nome": "mundo:" + tinta, "faz": func() -> void: _palco.add_child(partida.blocos.amostra(tinta, _lugar(0, 1))), "quadros": 0})
	l.append({"nome": "mundo:tranqueira", "faz": _tranqueira, "quadros": 0})
	l.append({"nome": "mundo:sinais_da_defesa", "faz": _sinais, "quadros": 0})
	l.append({"nome": "mundo:sinais_dos_lugares", "faz": func() -> void: _palco.add_child(SinaisDosLugares.amostra(_lugar(-1, 1))), "quadros": 0})
	for tipo in inimigos():
		l.append({"nome": "inimigo:" + tipo, "faz": _inimigo.bind(tipo), "quadros": 0})
	for slug: String in Dados.tabela("elenco"):
		var soltos: Dictionary = Dados.ficha(slug).get("soltos", {})
		for nome: String in soltos:
			l.append({"nome": "solto:" + nome, "faz": func() -> void: _palco.add_child(_no_lugar(Flecha.desenho("%s/%s" % [slug, nome]), 0, 1)), "quadros": 0})
	for elite: bool in [false, true]:
		l.append({"nome": "lacaio:" + ("elite" if elite else "comum"), "faz": _lacaio.bind(elite), "quadros": 0})
	l.append({"nome": "besta", "faz": _besta, "quadros": 0})
	var dele: Dictionary = Dados.tabela("regras")["lacaio"]
	for malha: String in (dele["malhas"] as Array) + (dele["malhas_guardadas"] as Dictionary).keys():
		l.append({"nome": "malha:" + malha, "faz": _malha.bind(dele["slug"], malha), "quadros": 0})
	for quem: String in Dados.tabela("gente")["quem"]:
		l.append({"nome": "gente:" + quem, "faz": _gente.bind(quem), "quadros": 0})
	for r: String in Dados.tabela("pecas")["raridades"]:
		l.append({"nome": "raridade:" + r, "faz": func() -> void: _palco.add_child(_no_lugar(partida.despojos.desenhar(r), 1, 0)), "quadros": 0})
	for k in kits():
		l.append({"nome": "peca:%s:%s" % k, "faz": _peca.bind(k[0], k[1]), "quadros": 0})
	l.append({"nome": "seta", "faz": func() -> void: _palco.add_child(_no_lugar(SetaDoCaminho.new(), 0, 1)), "quadros": 0})
	l.append({"nome": "efeitos", "faz": _efeitos, "quadros": 4})
	for tela: String in hud.telas():
		l.append({"nome": "tela:" + tela, "faz": hud.ensaiar.bind(tela), "quadros": 1})
	l.append({"nome": "tela:mapa", "faz": _mapa, "quadros": 1})
	return l


## Os modelos que o vale usa, por id. Outra região há de ter a sua lista, e a troca solta o que só esta pedia.
## Peças de kit não: passam pelo ensaio uma a uma e só ficam na memória enquanto vestidas (`Dados.peca`).
static func modelos() -> Array[String]:
	var ids: Array[String] = []
	for slug: String in Dados.tabela("elenco"):
		ids.append_array(Dados.modelos_de(slug).filter(func(id: String) -> bool: return id.count("/") < 2 and not (id == slug and Assado.so_em_multidao(slug))))
	return ids


static func inimigos() -> Array[String]:
	var saida: Array[String] = []
	for tabela: String in ["regras", "rpg"]:
		for tipo: String in Dados.tabela(tabela)["inimigos"]:
			if not tipo.begins_with("_") and tipo not in saida:
				saida.append(tipo)
	return saida


## [encaixe, qual] de toda peça que tem modelo.
static func kits() -> Array[Array]:
	var saida: Array[Array] = []
	var todos: Dictionary = Dados.ficha(Classe.atual()["slug"])["kits"]
	for encaixe: String in todos:
		for n: String in todos[encaixe]:
			saida.append([encaixe, n])
	return saida


func rodar() -> void:
	var comeco := Time.get_ticks_msec()
	_avisar_pagina(true)
	Dados.precisar("vale", modelos())
	var todos := lista()
	var modo := efeitos.process_mode
	efeitos.process_mode = Node.PROCESS_MODE_ALWAYS
	_montar_palco()
	var desde := Time.get_ticks_usec()
	for i in todos.size():
		var passo := todos[i]
		if passo["quadros"] > 0 and Engine.time_scale != DEVAGAR:
			Engine.time_scale = DEVAGAR
			if not depressa:
				await get_tree().process_frame  # o relógio novo só vale no quadro seguinte
		(passo["faz"] as Callable).call()
		feitos.append(passo["nome"])
		_barra.size.x = _trilho.size.x * (i + 1) / todos.size()
		var quadros: int = passo["quadros"]
		if quadros == 0 and i < todos.size() - 1 and Time.get_ticks_usec() - desde < FATIA_US:
			continue  # ainda cabe mais coisa neste quadro
		if not depressa:
			for q in maxi(quadros, 1):
				await get_tree().process_frame
		# só depois da espera: o que sumiu antes de ser desenhado não conta
		_anotar(_palco)
		_anotar(efeitos)
		_limpar()
		desde = Time.get_ticks_usec()
	Engine.time_scale = 1.0
	_anotar(partida)
	efeitos.process_mode = modo
	_palco.queue_free()
	_palco = null
	mapa.hide()
	mapa.folha.evento = {}
	if not depressa:
		await get_tree().process_frame
		print("AQUECEU %d coisas em %d ms" % [todos.size(), Time.get_ticks_msec() - comeco])
	hide()
	_avisar_pagina(false)
	acabou.emit()


## Marca na página, para quem confere a exportação saber quando já dá para jogar (estudio-jogos/web/conferir.js).
func _avisar_pagina(carregando: bool) -> void:
	if OS.has_feature("web"):
		JavaScriptBridge.eval("document.body.dataset.carregando = '1'" if carregando else "delete document.body.dataset.carregando")


# --- o ensaio ---

## Um palco à parte, parado: gente de ensaio não entra na partida nem gasta o sorteio dela.
func _montar_palco() -> void:
	_palco = Palco.new()
	_palco.name = "Ensaio"
	_palco.process_mode = Node.PROCESS_MODE_DISABLED
	get_parent().add_child(_palco)


func _limpar() -> void:
	efeitos.descansar()
	hud.descansar()
	mapa.hide()
	for no in _palco.get_children():
		_palco.remove_child(no)
		no.queue_free()


## Perto do Venâncio, dentro do quadro.
func _lugar(x: float, z: float) -> Vector3:
	return partida.frade.position + Vector3(x, 0, z)


func _no_lugar(no: Node3D, x: float, z: float) -> Node3D:
	no.position = _lugar(x, z) + Vector3(0, 0.4, 0)
	no.ready.connect(no.show)
	return no


func _inimigo(tipo: String) -> void:
	var c := Campones.novo(_palco, tipo, _lugar(1.0, 1.0))
	_palco.add_child(c)
	SombraSimples.vestir(c)
	var corpo := Corpo.de(c, tipo)
	corpo.elite = c.de_elite()
	_palco.add_child(corpo)


func _lacaio(elite: bool) -> void:
	var l := Lacaio.novo(_palco, _lugar(-1.0, 1.0), elite)
	_palco.add_child(l)
	SombraSimples.vestir(l)
	l.ator.levantar()  # senão ficaria debaixo da terra


func _besta() -> void:
	var b := Besta.nova(_palco, (partida.frade as Frade).regra_de("ossario_aberto"), partida.meu, _lugar(-1.5, 1.5))
	_palco.add_child(b)
	SombraSimples.vestir(b)
	b.ator.tocador.seek(1.4, true)  # senão ficaria debaixo da terra


func _malha(slug: String, malha: String) -> void:
	var a := Ator.new()
	a.position = _lugar(-1.0, 0.0)
	_palco.add_child(a)
	a.carregar(slug)
	a.so_malha(malha)
	for m in a.malhas:
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func _gente(quem: String) -> void:
	var a := GenteDoMosteiro.novo(quem)
	a.position = _lugar(1.0, 1.0)
	_palco.add_child(a)
	GenteDoMosteiro.vestir(a, quem)


func _peca(encaixe: String, qual: String) -> void:
	var a := Ator.new()
	a.position = _lugar(1.0, 0.0)
	_palco.add_child(a)
	a.vestir_so(partida.frade.ator.slug, encaixe, qual)


func _tranqueira() -> void:
	var t := Tranqueira.new()
	t.position = _lugar(0.0, 1.5)
	_palco.add_child(t)
	t.remove_from_group("tranqueiras")


func _sinais() -> void:
	_palco.add_child(_no_lugar(CarroDeMao.new(), 0.0, 1.5))
	_palco.add_child(_no_lugar(SinaisDoEvento.new(), 0.0, 0.5))
	_palco.add_child(SinaisDaDefesa.luzes([{"c": Vector2(_lugar(1, 1).x, _lugar(1, 1).z), "giro": 0.6}], true))


## Com um evento de ensaio.
func _mapa() -> void:
	var c := partida.regiao.inicio
	mapa.folha.evento = {"c": c, "caixa": Rect2(c, Vector2.ZERO).grow(40.0), "nome": "A Maré dos mortos", "relogio": "0123456789:", "tinta": Color.WHITE}
	mapa.abrir(partida.frade.position, Vector3.FORWARD, "")


func _efeitos() -> void:
	var de_corpo := inimigos().filter(func(t: String) -> bool: return Campones.ficha_de(t).get("chefe", false))
	var c := Campones.novo(_palco, de_corpo[0], _lugar(1.0, 1.0))
	_palco.add_child(c)
	SombraSimples.vestir(c)
	efeitos.ensaiar(c)


# --- conferir ---

## Guarda o material de tudo o que está à mostra debaixo de `raiz`.
func _anotar(raiz: Node) -> void:
	for par: Array in _a_mostra(raiz):
		if vistos.has(par[0]):
			continue
		var m := _sem_imagens(par[1])
		vistos[par[0]] = m
		vistos[(par[0] as String).replace(COM_SOMBRA, "")] = m  # quem faz sombra também foi desenhado sem ela


## O mesmo material com imagens de um ponto: pede o mesmo sombreador e não segura as de verdade.
static func _sem_imagens(m: Material) -> Material:
	if m is not StandardMaterial3D:
		return m
	var molde: StandardMaterial3D = null
	for i in BaseMaterial3D.TEXTURE_MAX:
		if (m as StandardMaterial3D).get_texture(i) != null:
			if molde == null:
				molde = m.duplicate()
			if _ponto == null:
				_ponto = ImageTexture.create_from_image(Image.create_empty(1, 1, false, Image.FORMAT_RGB8))
			molde.set_texture(i, _ponto)
	return molde if molde else m


## O que está à mostra na partida sem ter passado pelo aquecimento. Vazio = nada vai travar por isso.
func sem_aquecer() -> Array[String]:
	var faltam: Array[String] = []
	for raiz: Node in [partida, efeitos]:
		for par: Array in _a_mostra(raiz):
			if not vistos.has(par[0]) and par[0] not in _faltou:
				_faltou[par[0]] = "%s em %s" % [par[0], par[2]]
			if _faltou.has(par[0]) and _faltou[par[0]] not in faltam:
				faltam.append(_faltou[par[0]])
	for nome in Som.atrasados + Dados.atrasados:
		faltam.append("lido no meio do jogo: " + nome)
	return faltam


static func _a_mostra(raiz: Node) -> Array[Array]:
	var saida: Array[Array] = []
	for no: GeometryInstance3D in raiz.find_children("*", "GeometryInstance3D", true, false):
		if not no.is_visible_in_tree():
			continue
		for m: Material in materiais_de(no):
			saida.append([assinatura(no, m), m, no.name])
	return saida


static func materiais_de(no: GeometryInstance3D) -> Array[Material]:
	var saida: Array[Material] = []
	var malha: Mesh = no.get("mesh")
	if no.material_override:
		saida.append(no.material_override)
	elif malha:
		for i in malha.get_surface_count():
			saida.append((no as MeshInstance3D).get_active_material(i) if no is MeshInstance3D else malha.surface_get_material(i))
	if no.material_overlay:
		saida.append(no.material_overlay)
	return saida


static var _ponto: ImageTexture
var _faltou := {}  # {assinatura: assinatura e nome do primeiro nó}
static var _campos: PackedStringArray


## O que decide qual sombreador a placa precisa montar: o tipo de nó e as opções do material, não as cores.
static func assinatura(no: GeometryInstance3D, m: Material) -> String:
	var tipo := no.get_class()
	if no is MeshInstance3D and (no as MeshInstance3D).skin != null:
		tipo += " com ossos"
	if no.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:
		tipo += COM_SOMBRA
	if m == null:
		return tipo + ": sem material"
	if m is ShaderMaterial:
		return "%s: %s %d" % [tipo, (m as ShaderMaterial).shader.resource_path, (m as ShaderMaterial).shader.code.hash()]
	if _campos.is_empty():
		for p in StandardMaterial3D.new().get_property_list():
			if p["usage"] & PROPERTY_USAGE_STORAGE and p["type"] in [TYPE_BOOL, TYPE_INT, TYPE_OBJECT] and p["name"] not in ["render_priority", "resource_local_to_scene", "script", "next_pass"]:
				_campos.append(p["name"])
	var opcoes := PackedStringArray()
	for campo in _campos:
		var v: Variant = m.get(campo)
		if v is Object:
			opcoes.append(campo)
		elif v:
			opcoes.append("%s=%d" % [campo, int(v)])
	return "%s: %s" % [tipo, ", ".join(opcoes)]
