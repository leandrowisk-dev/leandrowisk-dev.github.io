class_name Numeros
extends Control
## Números que saltam dos golpes. Tudo num Control só: uma fonte, um ou dois desenhos, por mais gente que apanhe.
## Branco: Venâncio. Dourado e grande: golpe com a lâmina presa. Cinza pequeno: lacaios (somados). Vermelho: nele. Rosa: vida que volta. Azul: mana. Amarelo com "+": ouro.

const VIDA := 0.7
const MAXIMO := 22
const LETRA := 40
## Golpes de lacaio no mesmo alvo dentro deste tempo viram um número só.
const SOMA := 0.35

const ICONE := 28.0
const ELITE := Color(1.0, 0.45, 0.15)
## De mais longe do que isto o nome só enchia a tela.
const ELITE_A := 13.0

var _soltos: Array[Dictionary] = []
## Quem tem estado, para mostrar os ícones por cima dele: {id: WeakRef}
var _marcados: Dictionary = {}
## Tranqueira apanhando: {onde, parte, t}
var _lenha: Dictionary = {}
## As elites de bando em cena: nome e vida por cima de cada uma, enquanto lutam ou se está perto.
var _elites: Array[WeakRef] = []
## Onde está agora a frase do jogo na tela (Rect2 vazio = nenhuma). Dá-o o `Hud`.
var tapado := Callable()
## O medidor das Ondas, no alto da tela (Rect2 vazio = não está).
var no_alto := Callable()
## O nome do lugar e a tarefa, no canto (Rect2 vazio = nada escrito).
var da_tarefa := Callable()


## Quanto falta de uma atividade: {onde, parte, cor, t}
var _feito: Dictionary = {}


func _ready() -> void:
	Eventos.elite_chegou.connect(func(quem: Node3D) -> void: _elites.append(weakref(quem)))
	Eventos.andamento.connect(func(onde: Vector3, parte: float, cor: Color) -> void: _feito = {"onde": onde, "parte": clampf(parte, 0.0, 1.0), "cor": cor, "t": 0.25})
	Eventos.estado_pegou.connect(func(quem: Node3D, _e: String) -> void: _marcados[quem.get_instance_id()] = weakref(quem))
	Eventos.critico.connect(_critico)
	Eventos.queimou.connect(func(alvo: Node3D, quanto: int) -> void: _somar(alvo, quanto, QUEIMA, 0.9))
	Eventos.sangrou.connect(func(alvo: Node3D, quanto: int) -> void: _somar(alvo, quanto, SANGRA, 0.9))
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	process_mode = Node.PROCESS_MODE_PAUSABLE
	Eventos.golpe_acertou.connect(_golpe)
	Eventos.golpe_na_lamina_presa.connect(func(_onde: Vector3) -> void:
		if not _soltos.is_empty():
			_soltos[-1]["cor"] = Color(1.0, 0.8, 0.25)
			_soltos[-1]["tamanho"] = 52)
	Eventos.roubou_vida.connect(func(de: Vector3, quanto: int) -> void: _por(de + Vector3(0, 0.6, 0), quanto, Estilo.VIDA.lightened(0.35), 28, null, "+"))
	Eventos.abate_deu_mana.connect(func(de: Vector3, quanto: int) -> void: _por(de + Vector3(0, 0.6, 0), quanto, Estilo.MANA.lightened(0.3), 26, null, "+"))
	Eventos.bebeu.connect(func(quem: Node3D, quanto: int) -> void: _por(quem.global_position + Vector3(0, 1.9, 0), quanto, Estilo.VIDA.lightened(0.35), 44, null, "+"))
	Eventos.corpo_recolhido.connect(func(de: Vector3, quanto: int) -> void:
		if quanto > 0:
			_por(de + Vector3(0, 0.6, 0), quanto, Estilo.MANA.lightened(0.3), 36, null, "+"))
	Eventos.xp_ganha.connect(func(quanto: int, de: Vector3) -> void:
		if quanto > 0:
			_por(de + Vector3(0, 1.0, 0), quanto, Color(0.72, 0.78, 0.95), 25, null, "+"))
	Eventos.ouro_ganho.connect(func(quanto: int, onde: Vector3, calado: bool) -> void:
		if not calado and quanto > 0:
			_por(onde + Vector3(0, 1.5, 0), quanto, Estilo.OURO, 40, null, "+"))
	Eventos.ferro_ganho.connect(func(quanto: int, onde: Vector3) -> void: _por(onde + Vector3(0, 1.5, 0), quanto, Estilo.FERRO, 40, null, "+"))
	Eventos.nomes_soltos.connect(func(de: Vector3, quantos: int) -> void: _por(de + Vector3(0, 0.3, 0), quantos, Estilo.DESTAQUE, 34, null, "+"))
	Eventos.tranqueira_ferida.connect(func(_id: String, onde: Vector3, parte: float) -> void: _lenha = {"onde": onde + Vector3(0, 1.9, 0), "parte": parte, "t": 2.5})
	Eventos.partida_comecou.connect(func(_c: int, _m: int) -> void: _soltos.clear())


## Todos os algarismos de uma vez, para a folha de letras já nascer pronta.
func ensaiar() -> void:
	_por(Vector3.ZERO, 1234567890, Color.WHITE, 25, null, "+-!")
	_soltos[-1]["fim"] = "LMFCRAPdoassreiçtlhmjbcfgnuvã e"  # os nomes das elites usam a mesma folha
	queue_redraw()


func descansar() -> void:
	_soltos.clear()
	queue_redraw()


func _golpe(quem: Node3D, alvo: Node3D, dano: int) -> void:
	var onde := alvo.global_position + Vector3(0, 1.75, 0)
	if alvo is Frade:
		_por(onde, dano, Color(1.0, 0.36, 0.28), 38, null, "-")
	elif alvo is Campones:
		if quem is Frade or quem is Lacaio and not (quem as Lacaio).vivo():  # o estouro também é ordem dele
			_por(onde, dano, Color(1, 1, 1), 36, null)
			_soltos[-1]["em"] = alvo.get_instance_id()
			return
		_somar(alvo, dano, DO_LACAIO, SOMA)


const DO_LACAIO := Color(0.72, 0.86, 0.82, 0.9)
const SANGRA := Color(0.9, 0.88, 0.8, 0.95)
const QUEIMA := Color(1.0, 0.62, 0.28, 0.95)


## Golpes pequenos e seguidos no mesmo alvo viram um número só.
func _somar(alvo: Node3D, quanto: int, cor: Color, dentro_de: float) -> void:
	for n in _soltos:
		if is_same(n["alvo"], alvo) and n["t"] < minf(dentro_de, VIDA * 0.6) and n["base"] == cor:
			n["valor"] += quanto
			return
	_por(alvo.global_position + Vector3(0, 1.75, 0), quanto, cor, 25, alvo)
	_soltos[-1]["em"] = alvo.get_instance_id()


## O número do golpe que acabou de sair fica maior e ganha um "!".
func _critico(alvo: Node3D) -> void:
	for i in range(_soltos.size() - 1, -1, -1):
		if _soltos[i].get("em", 0) == alvo.get_instance_id():
			_soltos[i]["tamanho"] = maxi(int(_soltos[i]["tamanho"]) + 18, 46)
			_soltos[i]["fim"] = "!"
			return


func _por(onde: Vector3, valor: int, cor: Color, tamanho: int, alvo: Variant, sinal := "") -> void:
	if _soltos.size() >= MAXIMO:
		_soltos.pop_front()
	_soltos.append({"onde": onde, "valor": valor, "cor": cor, "base": cor, "tamanho": tamanho, "alvo": alvo, "sinal": sinal, "t": 0.0, "lado": randf_range(-26.0, 26.0)})


func _process(delta: float) -> void:
	if not _lenha.is_empty():
		_lenha["t"] -= delta
		if _lenha["t"] <= 0.0 or _lenha["parte"] <= 0.0:
			_lenha = {}
		queue_redraw()
	if not _feito.is_empty():
		_feito["t"] -= delta
		if _feito["t"] <= 0.0:
			_feito = {}
		queue_redraw()
	if not _marcados.is_empty() or not _elites.is_empty():
		queue_redraw()
	if _soltos.is_empty():
		return
	for n in _soltos:
		n["t"] += delta
	_soltos = _soltos.filter(func(n: Dictionary) -> bool: return n["t"] < VIDA)
	queue_redraw()


func _barra(camera: Camera3D, onde: Vector3, parte: float, cor: Color) -> void:
	var c := camera.unproject_position(onde)
	draw_rect(Rect2(c - Vector2(74, 9), Vector2(148, 18)), Color(0.075, 0.07, 0.085, 0.9))
	draw_rect(Rect2(c - Vector2(70, 5), Vector2(140.0 * parte, 10)), cor)


## O nome diz os poderes: "Lenhador das Brasas". Por baixo, a vida.
func _mostrar_elites(camera: Camera3D, fonte: Font) -> void:
	var com_nome: Campones = null
	var de_quem := Vector2.ZERO
	var perto := ELITE_A
	var alto := _alto()
	var tarefa: Rect2 = da_tarefa.call() if da_tarefa.is_valid() else Rect2()
	for w: WeakRef in _elites.duplicate():
		var c: Campones = w.get_ref()
		if c == null or not c.vivo() or not c.is_inside_tree():
			_elites.erase(w)
			continue
		var onde := c.global_position + Vector3(0, 2.75, 0)
		var longe := c.distancia(c.partida.heroi_perto(c.position))
		if camera.is_position_behind(onde) or longe > ELITE_A:
			continue
		var p := camera.unproject_position(onde)
		if alto.grow(12.0).has_point(p):
			continue
		var barra := Rect2(p - Vector2(66, 4), Vector2(132, 8))
		if tarefa.intersects(barra.grow(2.0)):
			continue
		draw_rect(barra.grow(2.0), Color(0.05, 0.03, 0.03, 0.9))
		draw_rect(Rect2(barra.position, Vector2(barra.size.x * c.vida / c.vida_maxima, barra.size.y)), ELITE)
		if longe < perto:
			perto = longe
			com_nome = c
			de_quem = p
	if com_nome == null:
		return
	# só o nome da mais perto, e nunca por cima de uma frase do jogo: dois textos juntos não se leem
	var escala := 23.0 / LETRA * Estilo.letra
	var largo := fonte.get_string_size(com_nome.nome, HORIZONTAL_ALIGNMENT_LEFT, -1, LETRA).x * escala
	var do_nome := Rect2(de_quem - Vector2(largo / 2.0, 14.0 + LETRA * escala), Vector2(largo, LETRA * escala + 8.0))
	if tarefa.intersects(do_nome) or tapado.is_valid() and (tapado.call() as Rect2).intersects(do_nome):
		return
	draw_set_transform(de_quem - Vector2(0, 14), 0.0, Vector2.ONE * escala)
	draw_string_outline(fonte, Vector2(-500, 0), com_nome.nome, HORIZONTAL_ALIGNMENT_CENTER, 1000, LETRA, 8, Color(0.05, 0.03, 0.03, 0.95))
	draw_string(fonte, Vector2(-500, 0), com_nome.nome, HORIZONTAL_ALIGNMENT_CENTER, 1000, LETRA, ELITE.lightened(0.45))
	draw_set_transform(Vector2.ZERO)


func _alto() -> Rect2:
	return no_alto.call() if no_alto.is_valid() else Rect2()


## Até três ícones por cima de cada um, todos da mesma folha. No chefe, a barra que as travas enchem.
func _mostrar_estados(camera: Camera3D) -> void:
	for id: int in _marcados.keys():
		var c: Campones = (_marcados[id] as WeakRef).get_ref()
		if c == null or not c.vivo() or not c.is_inside_tree() or c.estados.vazio() and c.estados.barra <= 0.0:
			_marcados.erase(id)
			continue
		var ids := c.estados.ids()
		if c.agua_s > 0.0:  # a água já se vê nos pés dele: um floco em cada um de quarenta era só ruído
			ids.erase("lentidao")
		ids = ids.slice(0, 3)
		var onde := camera.unproject_position(c.global_position + Vector3(0, 2.05, 0)) - Vector2(ids.size() * ICONE / 2.0, ICONE)
		for i in ids.size():
			Caras.por(self, "estado-" + ids[i], Rect2(onde + Vector2(i * ICONE, 0), Vector2(ICONE, ICONE)))
			for k in c.estados.feridas() if ids[i] == "sangramento" else 0:  # um ponto por ferida aberta
				draw_rect(Rect2(onde + Vector2(i * ICONE + 5.0 + k * 7.0, -6.0), Vector2(5, 5)), Caras.DOS_ESTADOS["sangramento"])


func _draw() -> void:
	var camera := get_viewport().get_camera_3d()
	if camera == null:
		return
	var fonte := get_theme_default_font()
	if not _lenha.is_empty():
		_barra(camera, _lenha["onde"], _lenha["parte"], Color(0.85, 0.62, 0.32))
	if not _feito.is_empty():
		_barra(camera, _feito["onde"], _feito["parte"], _feito["cor"])
	_mostrar_elites(camera, fonte)
	_mostrar_estados(camera)
	# uma letra só, esticada: tamanhos diferentes criariam uma folha de letras cada um. Contornos antes, para saírem juntos
	var alto := _alto()
	for contorno: bool in [true, false]:
		for n in _soltos:
			var f: float = n["t"] / VIDA
			var escala: float = n["tamanho"] / float(LETRA) * Estilo.letra * (1.0 + 0.5 * maxf(1.0 - f * 7.0, 0.0))  # nasce maior e assenta
			var onde: Vector2 = camera.unproject_position(n["onde"]) + Vector2(n["lado"] * f, -58.0 * (1.0 - (1.0 - f) * (1.0 - f)))
			if alto.has_point(onde):
				continue
			var cor: Color = n["cor"]
			cor.a *= clampf((1.0 - f) * 3.0, 0.0, 1.0)
			var texto: String = "%s%d%s" % [n["sinal"], n["valor"], n.get("fim", "")]
			draw_set_transform(onde, 0.0, Vector2.ONE * escala)
			if contorno:
				draw_string_outline(fonte, Vector2(-60, 0), texto, HORIZONTAL_ALIGNMENT_CENTER, 120, LETRA, 8, Color(0.05, 0.03, 0.03, cor.a * 0.9))
			else:
				draw_string(fonte, Vector2(-60, 0), texto, HORIZONTAL_ALIGNMENT_CENTER, 120, LETRA, cor)
	draw_set_transform(Vector2.ZERO)
