class_name Blocos
extends Node3D
## Põe em cena só o pedaço do mundo que a câmera pode ver, em blocos de 20 m, e solta o que ficou longe.
## Montar um bloco é repartido em fatias de tempo, sem tela de espera. Também baixa a casa que tapa alguém.

## Distância do bloco ao foco para começar a montar e para largar. A câmera vê até uns 18 m.
const MONTA_A := 29.0
const LARGA_A := 40.0
## Quanto do quadro montar pode gastar, em microssegundos.
const FATIA_US := 2200
## A menos disto do foco, um bloco que falta tem pressa: um quadro mais longo nota-se menos do que um buraco no cenário.
const PRESSA_A := 25.0
const PRESSA_VEZES := 2.5
const AGUA_Y := -0.95
const FOTO := Vector2i(64, 64)
## Longe do Venâncio, lacaio atrás de casa não a derruba: senão a vila inteira viveria baixada.
const VIGIA_A := 4.0
const SOLTA_S := 0.25
## Os materiais que sabem da corrupção, do evento e da cor do sítio (cada um lê só o que tem).
const DO_MUNDO: Array[String] = ["casario", "chao", "folhagem", "ar", "agua", "agua_parada"]

enum Fase { PECAS, CHAO, PELE, RENTE, MALHAS }

var regiao: Regiao
var corrupcao: Corrupcao
## Quem o jogador precisa enxergar: o primeiro é o Venâncio, conferido mais vezes.
var observados: Array[Node3D] = []
var foco: Node3D
var _casario: CasarioNovo
var _pele := PeleDoChao.new()
## Bloco -> a camada da pele que ele gasta.
var _peles: Dictionary = {}
var _chao: Chao
var _prontos: Dictionary = {}
var _fila: Array[Vector2i] = []
var _obra: Dictionary = {}
var _tinta: Dictionary = {}
var _tranqueiras: Dictionary = {}
# casas baixadas
var _baixas := Image.create(FOTO.x, FOTO.y, false, Image.FORMAT_RG8)  # vermelho: quanto está baixada; verde: janelas apagadas
var _foto_baixas: ImageTexture
var _altas_por_bloco: Dictionary = {}
var _cobrindo: Dictionary = {}  # peça -> tempo até soltar
var _quanto: Dictionary = {}  # peça -> 0 a 1
var _baixa_s: float = Dados.tabela("mundo")["camera"]["casa_na_frente_s"]
var _vez := 0
## Folhas, pó e bruma que andam com ele.
var _ar: ArDoLugar
## A claridade pintada da galeria onde se está (nula no vale).
var _dentro: LuzDaGaleria


func _init(da_regiao: Regiao, a_mancha: Corrupcao) -> void:
	name = "Blocos"
	regiao = da_regiao
	corrupcao = a_mancha
	_foto_baixas = ImageTexture.create_from_image(_baixas)
	_ler_regiao()
	var relevo := Relevo.camadas()
	for nome: String in ["casario", "chao", "folhagem", "vau", "ar", "agua_parada"]:
		var m := ShaderMaterial.new()
		m.shader = load("res://mundo/sombreadores/%s.gdshader" % nome)
		m.set_shader_parameter("relevo", relevo)
		m.set_shader_parameter("misturas", load(Relevo.PASTA + "misturas.png"))
		m.set_shader_parameter("mancha", corrupcao.textura)
		m.set_shader_parameter("mundo", corrupcao.janela())
		m.set_shader_parameter("baixas", _foto_baixas)
		m.set_shader_parameter("altura_baixa", float(Dados.tabela("mundo")["camera"]["casa_na_frente_baixa_para_m"]))
		_tinta[nome] = m
	(_tinta["folhagem"] as ShaderMaterial).set_shader_parameter("recorte", load("res://arte/texturas/recorte.png"))
	(_tinta["folhagem"] as ShaderMaterial).set_shader_parameter("mato", load(Relevo.PASTA + "mato.png"))
	(_tinta["chao"] as ShaderMaterial).set_shader_parameter("peles", _pele.textura)
	(_tinta["ar"] as ShaderMaterial).render_priority = -1  # por baixo dos avisos de golpe e dos anéis
	_ar = ArDoLugar.do_vale()
	_ar.material_override = _tinta["ar"]
	add_child(_ar)
	var agua := ShaderMaterial.new()
	agua.shader = load("res://arte/agua.gdshader")
	_tinta["agua"] = agua
	for nome: String in ["agua", "vau"]:
		(_tinta[nome] as ShaderMaterial).set_shader_parameter("onda", load("res://arte/texturas/terra.png"))


func _ler_regiao() -> void:
	_casario = CasarioNovo.new(regiao)
	_chao = Chao.new(regiao)
	_chao.pele = _pele
	_altas_por_bloco.clear()
	for p in regiao.altas:
		var b := Regiao.bloco_de(p["c"])
		if not _altas_por_bloco.has(b):
			_altas_por_bloco[b] = [] as Array[Dictionary]
		(_altas_por_bloco[b] as Array[Dictionary]).append(p)


## Outro terreno no lugar deste (entrar numa masmorra, sair dela). O que estava montado sai antes de o outro entrar: nunca há os dois na
## placa. Com a tela escura.
func mudar_de_regiao(outra: Regiao, a_mancha: Corrupcao) -> void:
	if _obra.has("no"):
		(_obra["no"] as Node3D).free()
	if not _obra.is_empty() and _obra["fase"] != Fase.PECAS and _chao.camada_da_pele >= 0 and not _peles.has(_obra["bloco"]):
		_pele.largar(_chao.camada_da_pele)
	_obra = {}
	_fila.clear()
	for b: Vector2i in _prontos:
		(_prontos[b] as Node3D).free()
	_prontos.clear()
	for b: Vector2i in _peles:
		_pele.largar(_peles[b])
	_peles.clear()
	_tranqueiras.clear()
	_cobrindo.clear()
	_quanto.clear()
	_baixas.fill(Color(0, 0, 0))
	_foto_baixas.update(_baixas)
	regiao = outra
	corrupcao = a_mancha
	_ler_regiao()
	_dentro = LuzDaGaleria.de(regiao as Galeria) if regiao is Galeria else null
	for nome in DO_MUNDO:
		(_tinta[nome] as ShaderMaterial).set_shader_parameter("galeria", _dentro.textura if _dentro else null)
		(_tinta[nome] as ShaderMaterial).set_shader_parameter("galeria_janela", _dentro.janela if _dentro else Vector4.ZERO)
	for nome: String in _tinta:
		if nome != "agua":
			(_tinta[nome] as ShaderMaterial).set_shader_parameter("mancha", corrupcao.textura)
			(_tinta[nome] as ShaderMaterial).set_shader_parameter("mundo", corrupcao.janela())


# --- montar e largar ---

func quantos() -> int:
	return _prontos.size()


## Tudo em volta deste ponto, já (começo de jogo, viagem rápida).
func preparar(onde: Vector3) -> void:
	_escolher(onde)
	while not _fila.is_empty() or not _obra.is_empty():
		_trabalhar(1_000_000)


## Uma área inteira de uma vez (fotos de cima).
func preparar_caixa(caixa: Rect2) -> void:
	for y in range(floori(-caixa.end.y / Regiao.BLOCO), floori(-caixa.position.y / Regiao.BLOCO) + 1):
		for x in range(floori(caixa.position.x / Regiao.BLOCO), floori(caixa.end.x / Regiao.BLOCO) + 1):
			_fila.append(Vector2i(x, y))
	while not _fila.is_empty() or not _obra.is_empty():
		_trabalhar(1_000_000)


## Falta montar alguma coisa que a câmera já pode ver?
func atrasado(onde: Vector3) -> bool:
	for b in _perto(onde, 19.0):
		if not _prontos.has(b):
			return true
	return false


func _exit_tree() -> void:
	if _obra.has("no"):  # saiu com um bloco pela metade
		(_obra["no"] as Node3D).free()
	_obra = {}


func _process(delta: float) -> void:
	if foco == null:
		return
	_vez += 1
	if _vez % 10 == 0:
		_escolher(foco.global_position)
	_trabalhar(_fatia(delta))
	_mover_casas(delta)


## A 20 quadros por segundo há um terço das fatias: cada uma cresce, para montar o mesmo por segundo.
func _fatia(delta: float) -> int:
	var falta: Vector2i = _obra["bloco"] if not _obra.is_empty() else _fila[0] if not _fila.is_empty() else Vector2i.MAX
	if falta == Vector2i.MAX:
		return FATIA_US
	var f := FATIA_US * clampf(delta * 60.0, 1.0, 3.0)
	return int(f * PRESSA_VEZES if _distancia(falta, Vector2(foco.global_position.x, foco.global_position.z)) < PRESSA_A else f)


func _physics_process(_delta: float) -> void:
	if observados.is_empty():
		return
	# o Venâncio a cada 3 passos; os outros, um por passo
	var q := Engine.get_physics_frames()
	var i := 0 if q % 3 == 0 else int(q) % observados.size()
	if is_instance_valid(observados[i]) and (i == 0 or observados[i].global_position.distance_to(observados[0].global_position) < VIGIA_A):
		_procurar_tapando(observados[i].global_position)


static func _distancia(b: Vector2i, c: Vector2) -> float:
	var r := Rect2(b.x * Regiao.BLOCO, -(b.y + 1) * Regiao.BLOCO, Regiao.BLOCO, Regiao.BLOCO)
	return c.distance_to(c.clamp(r.position, r.end))


func _perto(onde: Vector3, raio: float) -> Array[Vector2i]:
	var c := Vector2(onde.x, onde.z)
	var saida: Array[Vector2i] = []
	var meio := Regiao.bloco_de(c)
	var de := Regiao.bloco_de(regiao.origem)
	var n := ceili(raio / Regiao.BLOCO)
	for y in range(-n, n + 1):
		for x in range(-n, n + 1):
			var b := meio + Vector2i(x, y)
			if _distancia(b, c) <= raio and b.x >= de.x - 2 and b.y >= de.y - 2 and b.x * Regiao.BLOCO < regiao.origem.x + regiao.tamanho.x + Regiao.FRANJA + 8.0 and b.y * Regiao.BLOCO < -regiao.origem.y + regiao.tamanho.y + Regiao.FRANJA + 8.0:
				saida.append(b)
	saida.sort_custom(func(a: Vector2i, d: Vector2i) -> bool: return _distancia(a, c) < _distancia(d, c))
	return saida


func _escolher(onde: Vector3) -> void:
	var c := Vector2(onde.x, onde.z)
	for b: Vector2i in _prontos.keys():
		if _distancia(b, c) > LARGA_A:
			(_prontos[b] as Node3D).queue_free()
			_prontos.erase(b)
			if _peles.has(b):
				_pele.largar(_peles[b])
				_peles.erase(b)
	_fila = _perto(onde, MONTA_A).filter(func(b: Vector2i) -> bool: return not _prontos.has(b) and _obra.get("bloco") != b)


func _trabalhar(fatia: int) -> void:
	var fim := Time.get_ticks_usec() + fatia
	while Time.get_ticks_usec() < fim:
		if _obra.is_empty():
			if _fila.is_empty():
				return
			var b: Vector2i = _fila.pop_front()
			_obra = {"bloco": b, "p": PedreiroMundo.new(b.x * 31 + b.y), "pecas": regiao.por_bloco.get(b, []), "i": 0, "fase": Fase.PECAS}
		var p: PedreiroMundo = _obra["p"]
		match _obra["fase"]:
			Fase.PECAS:
				var i: int = _obra["i"]
				if i < (_obra["pecas"] as Array).size():
					_casario.fazer(p, _obra["pecas"][i])
					_obra["i"] = i + 1
				else:
					_chao.comecar(_obra["bloco"])
					_obra["fase"] = Fase.CHAO
			Fase.CHAO:
				if _chao.linha():
					_obra["fase"] = Fase.PELE
			Fase.PELE:
				if _chao.passo_da_pele():
					if _chao.camada_da_pele >= 0:
						_peles[_obra["bloco"]] = _chao.camada_da_pele
					_obra["fase"] = Fase.RENTE
			Fase.RENTE:
				if _chao.rente(p, _obra["bloco"]):
					_obra["fase"] = Fase.MALHAS
			Fase.MALHAS:
				if _entregar(p):
					_obra = {}


## Uma malha por vez: mandar as três juntas para a placa de vídeo seria um tranco. Verdadeiro no fim.
func _entregar(p: PedreiroMundo) -> bool:
	var b: Vector2i = _obra["bloco"]
	if not _obra.has("no"):
		_obra["no"] = Node3D.new()
		_pendurar(_obra["no"], p.pedra.malha(), "casario", true)
		return false
	var no: Node3D = _obra["no"]
	if no.name != "Bloco_%d_%d" % [b.x, b.y]:
		no.name = "Bloco_%d_%d" % [b.x, b.y]
		_pendurar(no, p.folha.malha(), "folhagem", false)
		return false
	_pendurar(no, _chao.malha(), "chao", false)
	var x := b.x * Regiao.BLOCO
	var meio := regiao.rio_em(x + Regiao.BLOCO / 2.0)
	if meio != INF and Regiao.bloco_de(Vector2(x + 1.0, meio)) == b:
		_pendurar(no, _agua(x), "agua", false)
		var rasa := _agua_rasa(x)
		if rasa:
			_pendurar(no, rasa, "vau", false)
	for l in regiao.locais.lista:
		if Regiao.bloco_de(l["c"]) == b:
			_por_ar(no, ArDoLugar.novo(l, regiao))
	for l in regiao.lugares:
		if l.retangulo().intersects(Rect2(b.x * Regiao.BLOCO, -(b.y + 1) * Regiao.BLOCO, Regiao.BLOCO, Regiao.BLOCO)):
			_por_ar(no, ArDoLugar.das_portas(regiao.por_bloco.get(b, [])))
		for t in l.tranqueiras:
			if Regiao.bloco_de(t["c"]) == b and regiao.terreno.fechadas.has(t["id"]):
				no.add_child(_tranqueira(t))
	for t in regiao.portas:
		if Regiao.bloco_de(t["c"]) == b and regiao.terreno.fechadas.has(t["id"]):
			no.add_child(_tranqueira(t))
	add_child(no)
	_prontos[b] = no
	return true


func _por_ar(pai: Node3D, ar: ArDoLugar) -> void:
	if ar.mesh == null:
		ar.free()
		return
	ar.material_override = _tinta["ar"]
	pai.add_child(ar)


func _pendurar(pai: Node3D, malha: Mesh, tinta: String, sombra: bool) -> void:
	if malha == null:
		return
	var m := MeshInstance3D.new()
	m.name = tinta.capitalize()
	m.mesh = malha
	m.material_override = _tinta[tinta]
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if sombra else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	pai.add_child(m)


## Os materiais do mundo, e um retalho de cada para a tela de carregamento.
func tintas() -> Array:
	return _tinta.keys()


## Um número da paleta do evento ou do sítio, em todos os materiais do mundo.
func tingir(qual: String, valor: Variant) -> void:
	for nome in DO_MUNDO:
		(_tinta[nome] as ShaderMaterial).set_shader_parameter(qual, valor)


## Os que recebem a luz dos efeitos (`LumesNoMundo`).
func com_luz() -> Array[ShaderMaterial]:
	var saida: Array[ShaderMaterial] = []
	for nome: String in ["chao", "casario", "folhagem", "agua_parada"]:
		saida.append(_tinta[nome])
	return saida


## A dos tanques da Cisterna: quem a desenha é `AguaAVista`, mas a luz e a cor do sítio vêm daqui.
func tinta_da_agua() -> ShaderMaterial:
	return _tinta["agua_parada"]


func amostra(tinta: String, onde: Vector3) -> Node3D:
	var m := PedreiroMundo.Massa.new()
	for v: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 0), Vector2(1, 1), Vector2(0, 1)]:
		m.pontos.append(onde + Vector3(v.x, 0.5, v.y))
		m.normais.append(Vector3.UP)
		m.cores.append(Color.WHITE)
		m.uv.append(v)
		m.uv2.append(Vector2.ZERO)
	var no := Node3D.new()
	_pendurar(no, m.malha() if tinta != "chao" else _amostra_do_chao(m), tinta, tinta == "casario")
	return no


## O chão leva dois atributos a mais por ponto: a amostra tem de os ter, ou aquece outro programa.
static func _amostra_do_chao(m: PedreiroMundo.Massa) -> ArrayMesh:
	var c := Chao.new(null)
	c.massa = m
	c._custom0.resize(m.pontos.size() * 4)
	c._custom1.resize(m.pontos.size() * 2)
	return c.malha()


# --- rio ---

func _agua(x: float) -> ArrayMesh:
	var m := PedreiroMundo.Massa.new()
	for i in 4:
		_lamina(m, x + i * 5.0, x + (i + 1) * 5.0, regiao.rio_largura / 2.0 + 0.2, AGUA_Y, 1.0)
	return m.malha()


## Água de um palmo por cima do cascalho do vau, sumindo nas beiras.
func _agua_rasa(x: float) -> ArrayMesh:
	var m := PedreiroMundo.Massa.new()
	for t: Dictionary in regiao.dados["travessias"]:
		if t["tipo"] != "vau" or t["id"] == "passadico":
			continue
		var de := maxf(x, float(t["x"]) - float(t["largura"]) / 2.0 - 1.5)
		var ate := minf(x + Regiao.BLOCO, float(t["x"]) + float(t["largura"]) / 2.0 + 1.5)
		if ate > de:
			_lamina(m, de, ate, regiao.rio_largura / 2.0 - 0.5, 0.035, 0.75)
	return m.malha()


func _lamina(m: PedreiroMundo.Massa, x0: float, x1: float, meia: float, y: float, forca: float) -> void:
	var a := regiao.rio_em(x0)
	var b := regiao.rio_em(x1)
	for v: Vector2 in [Vector2(x0, a + meia), Vector2(x0, a - meia), Vector2(x1, b - meia), Vector2(x0, a + meia), Vector2(x1, b - meia), Vector2(x1, b + meia)]:
		m.pontos.append(Vector3(v.x, y, v.y))
		m.normais.append(Vector3.UP)
		m.cores.append(Color(1, 1, 1, forca))
		m.uv.append(v)
		m.uv2.append(Vector2(v.y - (regiao.rio_em(v.x) - meia), meia * 2.0))  # até à margem de cá, e a largura toda


# --- tranqueiras ---

func _tranqueira(t: Dictionary) -> Tranqueira:
	var no := Tranqueira.new()
	no.position = Regiao.em3(t["c"])
	no.rotation.y = t["giro"]
	no.scale = Vector3(float(t["larg"]) / 5.0, 1.0, 1.0)
	no.remove_from_group("tranqueiras")
	_tranqueiras[t["id"]] = no
	return no


## Abre a passagem e rola a lenha para os lados.
func abrir_tranqueira(id: String) -> void:
	if not regiao.terreno.fechadas.has(id):
		return
	regiao.terreno.abrir(id)
	if _tranqueiras.has(id) and is_instance_valid(_tranqueiras[id]):
		(_tranqueiras[id] as Tranqueira).abrir()
	_tranqueiras.erase(id)


## Fecha outra vez uma porta da região de agora (o terreno já a fechou).
func fechar_tranqueira(id: String) -> void:
	for t in regiao.portas:
		if t["id"] == id and not _tranqueiras.has(id):
			var b := Regiao.bloco_de(t["c"])
			if _prontos.has(b):
				(_prontos[b] as Node3D).add_child(_tranqueira(t))


## Só estas casas ficam com as janelas apagadas (trechos de emboscada).
func apagar_janelas(quais: Array[int]) -> void:
	for y in FOTO.y:
		for x in FOTO.x:
			_baixas.set_pixel(x, y, Color(_baixas.get_pixel(x, y).r, 1.0 if y * FOTO.x + x in quais else 0.0, 0))
	_foto_baixas.update(_baixas)


# --- a casa da frente baixa ---

## A imagem que diz ao sombreador que casas estão cortadas (`casario`, `claridade`).
func foto_das_baixas() -> Texture2D:
	return _foto_baixas


func baixada(q: Dictionary) -> float:
	return _quanto.get(int(q["quem"]), 0.0)


static func _raio_da_copa(q: Dictionary) -> float:
	return 2.0 if q["oque"] in ["castanheiro", "amieiro", "salgueiro", "carvalho_torto", "mata"] else 0.0


func _procurar_tapando(onde: Vector3) -> void:
	var de := Vector2(onde.x, onde.z)
	var para := Vector2(PedreiroMundo.VISTA.x, PedreiroMundo.VISTA.z).normalized()
	var sobe := PedreiroMundo.VISTA.y / Vector2(PedreiroMundo.VISTA.x, PedreiroMundo.VISTA.z).length()
	var vistos := {}
	for k in 3:
		var b := Regiao.bloco_de(de + para * k * 7.0)
		for y in range(-1, 2):
			for x in range(-1, 2):
				var bb := b + Vector2i(x, y)
				if vistos.has(bb):
					continue
				vistos[bb] = true
				for q: Dictionary in _altas_por_bloco.get(bb, []):
					if _tapa(q, de, para, sobe):
						_cobrindo[int(q["quem"])] = SOLTA_S


## A linha dos olhos (0,5 m do chão, subindo até a câmera) atravessa a caixa da peça?
func _tapa(q: Dictionary, de: Vector2, para: Vector2, sobe: float) -> bool:
	var alcance := (Regiao.topo_de(q) - 0.5) / sobe
	var c: Vector2 = q["c"]
	var meia := (q["meia"] as Vector2) + Vector2.ONE * (0.35 + _raio_da_copa(q))
	if c.distance_to(de) > alcance + meia.length():
		return false
	var g: float = q["giro"]
	var d := de - c
	var o := Vector2(d.x * cos(g) - d.y * sin(g), d.x * sin(g) + d.y * cos(g))
	var v := Vector2(para.x * cos(g) - para.y * sin(g), para.x * sin(g) + para.y * cos(g))
	var t0 := 0.0
	var t1 := alcance
	for e in 2:
		if absf(v[e]) < 0.0001:
			if absf(o[e]) > meia[e]:
				return false
			continue
		var a := (-meia[e] - o[e]) / v[e]
		var b := (meia[e] - o[e]) / v[e]
		t0 = maxf(t0, minf(a, b))
		t1 = minf(t1, maxf(a, b))
	return t1 > t0


func _mover_casas(delta: float) -> void:
	if _quanto.is_empty() and _cobrindo.is_empty():
		return
	var mudou := false
	for i: int in _cobrindo.keys():
		_cobrindo[i] = float(_cobrindo[i]) - delta
		if not _quanto.has(i):
			_quanto[i] = 0.0
	for i: int in _quanto.keys():
		var tapa := float(_cobrindo.get(i, 0.0)) > 0.0
		var antes: float = _quanto[i]
		var agora := move_toward(antes, 1.0 if tapa else 0.0, delta / _baixa_s)
		if agora != antes:
			_quanto[i] = agora
			_baixas.set_pixel(i % FOTO.x, i / FOTO.x, Color(smoothstep(0.0, 1.0, agora), _baixas.get_pixel(i % FOTO.x, i / FOTO.x).g, 0))
			mudou = true
		elif agora == 0.0:
			_quanto.erase(i)
			_cobrindo.erase(i)
	if mudou:
		_foto_baixas.update(_baixas)
