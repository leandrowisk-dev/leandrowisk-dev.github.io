class_name ArcoDoGolpe
extends MeshInstance3D
## O golpe que varre, em camadas e num desenho só: corpo escuro, fio de luz na beira de fora, riscos soltos e a marca no chão.
## A malha é uma fatia de coroa feita uma vez; o sombreador põe-na no alcance e na abertura do golpe. A lâmina só diz até onde já passou.
## Com `cai` na forma, em vez de dar a volta deitado, vem de cima e acaba no chão à frente: é a pancada.
## Forma, cor e peso vêm de `golpes_a_vista.json`: aqui não se sabe de que classe é.

## O dano entrou neste quadro: é agora que o chão salta.
signal bateu(arco: ArcoDoGolpe)

## A lâmina começou a correr.
signal comecou(quem: Lutador)

const TABELA := "golpes_a_vista"
## Pontos do arco em que se guarda há quanto tempo a lâmina passou. O mesmo número está no sombreador.
const NOS := 33
const GOMOS := 64
const AINDA_NAO := -1.0
const CLARAO_S := 0.085
## A pancada roda à volta do ombro. De onde se começa a ver e onde a ponta está no acerto, em rad acima do horizonte.
const OMBRO_M := 1.1
const DE_CIMA := 1.6
const NO_ACERTO := -0.12

static var _malha: ArrayMesh

var forma: Dictionary = {}
var tinta: Dictionary = {}
## Até onde fere (m) e meia abertura (rad).
var alcance := 1.0
var meia := 1.0
var sentido := 1.0
var _lamina: Dictionary = {}
var _quem: WeakRef
var _vez := 0.0
## De 0 (onde começa a varrer) a 1 (onde acaba). -1 = ainda não começou.
var _cabeca := AINDA_NAO
var _idades := PackedFloat32Array()
## Segundos desde o acerto; menos de zero, ainda não foi.
var _desde := -1.0
var _tinta := ShaderMaterial.new()


func _init() -> void:
	if _malha == null:
		_malha = _fatia()
	mesh = _malha
	_tinta.shader = load("res://arte/arco_do_golpe.gdshader")
	_tinta.set_shader_parameter("marcas", load("res://arte/folhas/marcas.png"))
	material_override = _tinta
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	extra_cull_margin = 12.0
	process_priority = 11  # depois da pose, antes de `ElementosAVista`
	_idades.resize(NOS)
	hide()


## Este golpe pede um arco?
static func pede(golpe: Dictionary) -> bool:
	return golpe.get("a_vista", {}).has("lamina")


## O golpe que ele está a dar varre, e não foi trocado por outra coisa (lâmina fria, as sete velas).
static func varre(quem: Node3D) -> bool:
	return quem is Frade and pede((quem as Frade).golpe_de_agora) and not (quem as Frade).lanca() and not (quem as Frade).sopra()


static func forma_de(golpe: Dictionary) -> Dictionary:
	return Dados.tabela(TABELA)["formas"][golpe["a_vista"]["forma"]]


## O que o golpe desta arma faz ver em quem apanha: o da forma ou o do tiro dela; sem nada dito, o de todos.
static func no_alvo(golpe: Dictionary) -> Dictionary:
	var t := Dados.tabela(TABELA)
	var v: Dictionary = golpe.get("a_vista", {})
	var base: Dictionary = t["em_quem_apanha"]
	if v.is_empty():
		return base
	return base.merged((t["formas"] if pede(golpe) else t["tiros"])[v["forma"]].get("em_quem_apanha", {}), true)


static func tinta_de(golpe: Dictionary, elemento: String) -> Dictionary:
	var todas: Dictionary = Dados.tabela(TABELA)["tintas"]
	return todas.get(elemento, todas[golpe.get("a_vista", {}).get("tinta", "osso")])


## O golpe acabou de sair.
func seguir(quem: Lutador, golpe: Dictionary, elemento: String) -> void:
	_quem = weakref(quem)
	_lamina = golpe["a_vista"]["lamina"]
	_preparar(forma_de(golpe), tinta_de(golpe, elemento), float(golpe["alcance"]), acos(float(golpe["cone"])))
	sentido = float(golpe["a_vista"]["sentidos"].get(quem.ator.gesto, 1.0))
	_vez = INF


func _preparar(f: Dictionary, t: Dictionary, ate: float, meia_abertura: float) -> void:
	forma = f
	tinta = t
	alcance = ate
	meia = meia_abertura
	_cabeca = AINDA_NAO
	_desde = -1.0
	_idades.fill(AINDA_NAO)
	for nome: String in ["corpo", "fio", "risco"]:
		_tinta.set_shader_parameter("cor_" + nome, Color(String(t[nome])))
	_tinta.set_shader_parameter("brasa", float(t["brasa"]))
	_tinta.set_shader_parameter("forcas", Vector4(f["corpo"], f["fio"], f["riscos"], f["mancha"]))
	_tinta.set_shader_parameter("medidas", Vector4(alcance, meia, f["altura_m"][0], f["altura_m"][1]))
	_tinta.set_shader_parameter("dentro", float(f["dentro"]))
	_tinta.set_shader_parameter("cai", 1.0 if f.has("cai") else 0.0)
	_tinta.set_shader_parameter("semente", randf())
	hide()


## Parado, com tudo à mostra (tela de carregamento).
func ensaiar(onde: Vector3) -> void:
	_quem = null
	var formas: Dictionary = Dados.tabela(TABELA)["formas"]
	_preparar(formas.values()[0], (Dados.tabela(TABELA)["tintas"] as Dictionary).values()[0], 1.2, 1.9)
	global_transform = Transform3D(Basis.IDENTITY, onde)
	_cabeca = 1.0
	_idades.fill(0.2)
	_desde = 0.02
	_mandar()
	show()


func parar() -> void:
	_quem = null
	forma = {}
	hide()


func _process(delta: float) -> void:
	if forma.is_empty() or _quem == null:
		return
	for i in NOS:
		if _idades[i] >= 0.0:
			_idades[i] += delta / float(forma["some_s"])
	if _desde >= 0.0:
		_desde += delta
		if _desde > maxf(float(forma["mancha_s"]), float(forma["some_s"]) + float(forma["depois_s"])):
			parar()
			return
	elif not _armar():
		return
	if _desde >= 0.0 and _cabeca < 1.0:  # a lâmina pode parar antes; o que fere, não
		_passar(minf(maxf(_onde_vai(), _cabeca + delta / float(forma["depois_s"]) * 0.6), 1.0))
	_mandar()
	show()


## Antes do acerto. Devolve se já há o que mostrar.
func _armar() -> bool:
	var quem: Lutador = _quem.get_ref()
	if quem == null or not quem.is_inside_tree() or not quem.vivo() or quem.ator.acao != "attack":
		parar()
		return false
	var falta := quem.ator.falta_para_o_impacto()
	if falta > _vez + 0.001:  # já é outro golpe
		parar()
		return false
	_vez = falta
	if falta > float(forma["antes_s"]):
		return false
	global_transform = Transform3D(quem.global_basis.orthonormalized(), quem.global_position)
	if _cabeca < 0.0:
		comecou.emit(quem)
	_passar(_onde_vai())
	if falta <= 0.0:  # a partir daqui fica onde feriu, ande ele para onde andar
		_desde = 0.0
		if forma.has("cai"):
			_passar(1.0)
		bateu.emit(self)
	return true


## Em que parte do arco está a ponta da lâmina.
func _onde_vai() -> float:
	var quem: Lutador = _quem.get_ref()
	if quem == null or not quem.is_inside_tree() or quem.ator.acao != "attack":
		return _cabeca
	var p := to_local(quem.ator.ponto(_lamina))
	if forma.has("cai"):
		return clampf((DE_CIMA - atan2(p.y - OMBRO_M, p.z)) / (DE_CIMA - NO_ACERTO), 0.0, 1.0)
	return clampf(0.5 + 0.5 * atan2(p.x, p.z) * sentido / meia, 0.0, 1.0)


## A cabeça avança até `ate`, e nunca volta. O que fica para trás conta a idade a partir de quando ela lá passou.
func _passar(ate: float) -> void:
	var de := maxf(_cabeca, 0.0)
	if ate <= _cabeca:
		return
	for i in NOS:
		var n := float(i) / (NOS - 1)
		if _idades[i] < 0.0 and n <= ate:
			_idades[i] = (ate - n) / maxf(ate - de, 0.001) * (1.0 / 60.0) / float(forma["some_s"])
	_cabeca = ate


func _mandar() -> void:
	_tinta.set_shader_parameter("idades", _idades)
	_tinta.set_shader_parameter("cabeca", _cabeca)
	_tinta.set_shader_parameter("sentido", sentido)
	_tinta.set_shader_parameter("clarao", maxf(1.0 - _desde / CLARAO_S, 0.0) if _desde >= 0.0 else 0.0)
	_tinta.set_shader_parameter("no_chao", -1.0 if _desde < 0.0 else _desde / float(forma["mancha_s"]))


## Um ponto do chão debaixo do arco: `parte` de 0 a 1 ao longo dele, `longe` em partes do alcance.
func no_chao(parte: float, longe: float) -> Vector3:
	return global_transform * (_rumo(parte) * alcance * longe)


## Para onde ia a lâmina ao passar ali.
func corrida(parte: float) -> Vector3:
	return global_basis * (_rumo(parte).rotated(Vector3.UP, PI / 2.0) * sentido)


func _rumo(parte: float) -> Vector3:
	var a := (parte * 2.0 - 1.0) * meia * sentido
	return Vector3(sin(a), 0.0, cos(a))


## VERTEX = (ao longo, de dentro para fora, 0 no ar ou 1 no chão). O lugar é do sombreador.
static func _fatia() -> ArrayMesh:
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	for camada: float in [1.0, 0.0]:
		for g in GOMOS:
			var a := float(g) / GOMOS
			var b := float(g + 1) / GOMOS
			for v: Vector3 in [Vector3(a, 0, camada), Vector3(a, 1, camada), Vector3(b, 1, camada), Vector3(a, 0, camada), Vector3(b, 1, camada), Vector3(b, 0, camada)]:
				s.add_vertex(v)
	return s.commit()
