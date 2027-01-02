class_name ElementosAVista
extends MultiMeshInstance3D
## Tudo o que o fogo, o frio, o osso e a alma mostram. São dois desenhos, por mais gente que haja: este, de folhas viradas para a
## câmara e marcas no chão (`elementos.gdshader`), e o das pedras de gelo e osso (`CristaisAVista`). A luz que deitam é de
## `LumesNoMundo`, e a cor de quem arde ou gela é do sombreador da multidão. A forma diz o elemento, não só a cor.

const CABEM := 420
## Grupo do que voa: quem atira põe lá um nó vazio, e aqui se lhe dá corpo.
const VOAM := "efeitos_que_voam"
## Grupo de quem tem luz sua para deitar no mundo: `luzes()` devolve [onde, raio, cor, força].
const DEITAM_LUZ := "deitam_luz"
const FOGO := 0.0
const FRIO := 1.0
## As que `elementos.gdshader` sabe e ninguém mais nomeia. As outras: `TrevasAVista` (2 a 7) e `HabilidadesAVista` (8 a 14).
const CORPO := 15.0
const REBENTA := 16.0
const NEVOA := 17.0
const GEADA := 18.0
const RACHA := 19.0
const CLARAO := 20.0
const RISCA := 21.0
const POR_TRAS := 22.0
## As das habilidades em camadas (`FeitosAVista`): vulto escuro com beira clara.
const ANEL := 23.0
const SULCO := 24.0
const RASTO := 25.0
const CAVEIRA := 26.0
const VULTO := 28.0
const POCO := 29.0
const FIO := 30.0
const RAIO := 14.0
## O halo frio na ponta da arma, no lugar da chama.
const FRIO_LUZ := 1.001
const DEITADAS: Array[float] = [3.0, 4.0, 5.0, 11.0, 18.0, 19.0, 23.0, 24.0, 29.0]
## Destas, as que têm comprido e largo diferentes.
const COMPRIDAS: Array[float] = [24.0]
const FORMAS := 31
## Quantos dos que ardem deitam também fumo e brasas: no meio de vinte, mais fumo só tapa.
const COM_FUMO := 10

## As velas do Ofício de trevas vão no mesmo desenho.
var trevas := TrevasAVista.new()
## E tudo o que as habilidades de frio, de vela e o Tenebrário mostram.
var habilidades := HabilidadesAVista.new()
## O peso dos golpes, o osso, a cova e a alma.
var pancadas := PancadasAVista.new()
## As habilidades em camadas, pela ficha de cada classe.
var feitos := FeitosAVista.new()
var pedras := CristaisAVista.new()
var lumes := LumesNoMundo.new()

var frade: Lutador
var ensaio := false
var _gente: Dictionary = {}
var _ardiam := 0
static var _tinta: ShaderMaterial


func _ready() -> void:
	var q := QuadMesh.new()
	q.size = Vector2.ONE
	q.center_offset = Vector3(0, 0.5, 0)
	var m := MultiMesh.new()
	m.transform_format = MultiMesh.TRANSFORM_3D
	m.use_custom_data = true
	m.mesh = q
	m.instance_count = CABEM
	m.visible_instance_count = 0
	multimesh = m
	material_override = tinta()
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	extra_cull_margin = 500.0
	add_child(trevas)
	add_child(habilidades)
	add_child(pancadas)
	add_child(feitos)
	add_child(pedras)
	process_priority = 12  # depois da pose e do rastro
	Eventos.estado_pegou.connect(func(quem: Node3D, _e: String) -> void: _gente[quem.get_instance_id()] = weakref(quem))
	Eventos.partida_comecou.connect(func(_c: int, _m: int) -> void:
		_gente.clear()
		pancadas.calar())


## A de todos os efeitos de luta, também para quem desenha fogo noutra malha.
static func tinta() -> ShaderMaterial:
	if _tinta == null:
		_tinta = ShaderMaterial.new()
		_tinta.shader = load("res://arte/elementos.gdshader")
		_tinta.set_shader_parameter("fogo", load("res://arte/folhas/fogo.png"))
		_tinta.set_shader_parameter("marcas", load("res://arte/folhas/marcas.png"))
	return _tinta


## Uma folha e uma pedra bastam: cada desenho tem um sombreador só. Na tela de carregamento.
func ensaiar(onde: Vector3) -> void:
	ensaio = true
	for i in FORMAS:
		_por(i, onde, 1.0, 1.6, float(i), 0.5)
	multimesh.visible_instance_count = FORMAS
	show()
	pedras.limpar()
	pedras.espetar(onde, 0.0, 0.2, 0.3, 0.8)
	pedras.osso(CristaisAVista.COSTELA, onde, Vector3.UP, Vector3.RIGHT, 0.8, 0.06, 1.5)
	pedras.mostrar()


func descansar() -> void:
	ensaio = false
	multimesh.visible_instance_count = 0
	pedras.limpar()
	pedras.mostrar()


func _por(i: int, onde: Vector3, largo: float, alto: float, forma: float, fase := i * 1.7, forca := 1.0, mais := 1.0, virado := 0.0) -> void:
	var fundo := 1.0
	if forma in DEITADAS:
		fundo = alto if forma in COMPRIDAS else largo
	multimesh.set_instance_transform(i, Transform3D(Basis(Vector3.UP, virado) * Basis.from_scale(Vector3(largo, alto, fundo)), onde))
	multimesh.set_instance_custom_data(i, Color(forma, fase, forca, mais))


## Uma peça [onde, tamanho, forma, fase, força, mais, virado, base] vai para o desenho dela. Devolve o lugar livre a seguir.
func _pousar(n: int, p: Array) -> int:
	var onde: Vector3 = p[0]
	var t: Vector2 = p[1]
	var forma: float = p[2]
	var fase: float = p[3]
	var forca: float = p[4]
	var mais: float = p[5] if p.size() > 5 else 1.0
	match forma:
		FRIO:  # um molho de cristais
			pedras.espetar(onde, fase, 0.1, t.x * 0.34, t.y * forca)
			for i in 2:
				var a := (i * 2.6 + 1.0) + fase
				pedras.espetar(onde + Vector3(sin(a), 0, cos(a)) * t.x * 0.2, a, 0.55, t.x * 0.24, t.y * (0.5 + 0.2 * i) * forca)
			return n
		HabilidadesAVista.CACO:
			pedras.atirar(onde + Vector3(0, t.y * 0.5, 0), Vector3(fase * 0.7, fase * 1.3, fase), t.x * 0.4, t.y * clampf(forca, 0.0, 1.0), mais)
			return n
		HabilidadesAVista.GELO:
			_congelado(onde, t, mais)
			return n
		FOGO:  # a chama ocupa menos de metade da folha dela
			t = Vector2(maxf(t.x * 1.7, t.y * 0.62), t.y * 1.45)
		TrevasAVista.COLUNA:
			t = Vector2(maxf(t.x * 1.45, t.y * 0.42), t.y * 1.12)
	if n >= CABEM or forca == 0.0:
		return n
	if p.size() > 7 and p[7] != null:  # fita: o lugar e o rumo já vêm feitos
		multimesh.set_instance_transform(n, Transform3D(p[7], onde))
		multimesh.set_instance_custom_data(n, Color(forma, fase, forca, mais))
		return n + 1
	_por(n, onde, t.x, t.y, forma, fase, forca, mais, p[6] if p.size() > 6 else 0.0)
	return n + 1


## O gelo cresce-lhe à volta, dos pés ao peito; do lado da câmara é mais baixo, para se ver quem está preso.
func _congelado(onde: Vector3, t: Vector2, racha: float) -> void:
	var camera := get_viewport().get_camera_3d()
	var para_a_camera := camera.global_basis.z if camera else Vector3.BACK
	for i in 11:
		var a := TAU * i / 11.0 + 0.5 * sin(i * 2.1) + onde.x
		var lado := Vector3(sin(a), 0, cos(a))
		var frente := smoothstep(-0.35, 0.7, lado.dot(para_a_camera))
		var alto := t.y * lerpf(0.72, 0.27, frente) * (0.65 + 0.4 * absf(sin(i * 1.7 + onde.z)))
		var treme := Vector3(sin(i * 7.0 + racha * 60.0), 0, cos(i * 5.0 + racha * 70.0)) * 0.02 * racha
		pedras.espetar(onde + lado * t.x * (0.27 + 0.05 * sin(i * 3.3)) + treme, a, 0.12 + 0.14 * absf(sin(i * 2.7)), t.x * (0.2 + 0.06 * sin(i * 4.1)), alto, 0.0, 1.0, racha)


## O mundo e a multidão: quem recebe a luz dos efeitos.
func _com_luz() -> Array[ShaderMaterial]:
	var saida: Array[ShaderMaterial] = Assado.tintas()
	if frade is Frade and is_instance_valid(frade) and (frade as Frade).partida is Jornada and ((frade as Frade).partida as Jornada).blocos:
		saida.append_array(((frade as Frade).partida as Jornada).blocos.com_luz())
	return saida


func _process(delta: float) -> void:
	if ensaio:
		return
	var n := 0
	pedras.limpar()
	lumes.limpar()
	var agora := Time.get_ticks_msec() * 0.001
	var chao: Array[Array] = []
	var altas: Array[Array] = []
	trevas.passo(delta)
	habilidades.passo(delta)
	pancadas.passo(delta)
	feitos.passo(delta)
	feitos.pecas(chao, altas, pedras, lumes)
	pancadas.pecas(chao, altas, pedras, lumes)
	_da_gente(chao, altas, agora)
	_da_arma(altas, agora)
	for m: Node3D in get_tree().get_nodes_in_group(VOAM):
		_do_que_voa(altas, m)
	for p in chao:  # primeiro: o que está no chão fica por baixo de tudo
		n = _pousar(n, p)
	for p in trevas.pecas():
		n = _pousar(n, p)
	for p in habilidades.pecas():
		n = _pousar(n, p)
	for p in altas:
		n = _pousar(n, p)
	_das_outras_luzes(agora)
	multimesh.visible_instance_count = n
	visible = n > 0 or pedras.quantos() > 0
	pedras.mostrar()
	lumes.mandar(_com_luz())


static func treme(agora: float, fase: float) -> float:
	return 0.82 + 0.13 * sin(agora * 11.0 + fase) + 0.09 * sin(agora * 17.3 + fase * 2.0)


## Quem arde, quem tem frio, quem está preso no gelo e quem sangra.
func _da_gente(chao: Array[Array], altas: Array[Array], agora: float) -> void:
	var ardem := 0
	var menos := lerpf(1.0, 0.52, smoothstep(6.0, 24.0, float(_ardiam)))  # uma multidão a arder são chamas baixas, para se ver quem lá está
	for id: int in _gente.keys():
		var c: Campones = (_gente[id] as WeakRef).get_ref()
		if c == null or not c.vivo() or not c.is_inside_tree() or c.estados.vazio():
			if c and c.ator is AtorDeLote:
				(c.ator as AtorDeLote).estado = 0
			_gente.erase(id)
			continue
		var fase := float(id % 97)
		var onde := c.global_position
		var vezes: float = c.ator.scale.x
		var pele := 0
		if c.estados.esta("queimadura"):
			pele = 1
			ardem += 1
			var arde := clampf(c.estados.resta("queimadura") * 2.5, 0.35, 1.0)
			altas.append([onde + Vector3(0, 0.02, 0), Vector2(1.9, 2.85) * vezes * menos, POR_TRAS, fase, arde * lerpf(0.75, 1.0, menos)])
			if ardem <= COM_FUMO:
				altas.append([onde + Vector3(0, -0.02, 0), Vector2(1.0, 2.2) * vezes, CORPO, fase, arde * 0.82])
			lumes.por(onde + Vector3(0, 0.8, 0), 3.0, PancadasAVista.LUZ[0.0], 0.8 * menos * treme(agora, fase))
			if ardem <= COM_FUMO:
				for i in 3:
					var f := fposmod(agora * (0.55 + 0.12 * i) + fase * 0.37 + i * 0.33, 1.0)
					altas.append([onde + Vector3(sin(fase + i * 2.1 + f * 3.0) * 0.38, 0.7 + 1.9 * f, cos(fase * 1.3 + i * 2.6) * 0.3), Vector2.ONE * 0.13, TrevasAVista.FAGULHA, fase, (1.0 - f) * minf(f * 6.0, 1.0), 0.0])
				var g := fposmod(agora * 0.62 + fase * 0.21, 1.0)
				altas.append([onde + Vector3(0.15 * g, 1.2 + 1.0 * g, 0) * vezes, Vector2.ONE * (0.8 + 0.7 * g), HabilidadesAVista.FUMO, fase, (1.0 - g) * minf(g * 5.0, 1.0) * 0.7, 1.0])
		if c.estados.esta("lentidao") and c.agua_s <= 0.0:  # quem só tem os pés na água não leva gelo
			pele = maxi(pele, 3) if pele == 0 else pele
			var quanto := clampf(c.estados.resta("lentidao") * 2.5, 0.0, 1.0)
			chao.append([onde + Vector3(0, 0.05, 0), Vector2.ONE * 1.7 * vezes, GEADA, fase, 0.9 * quanto, 1.0])
			for i in 4:
				var a := fase + i * 1.7
				pedras.espetar(onde + Vector3(sin(a), 0, cos(a)) * 0.36 * vezes, a, 0.5, 0.13, (0.24 + 0.14 * absf(sin(a * 2.0))) * quanto)
			altas.append([onde + Vector3(0, -0.35, 0), Vector2.ONE * 1.25 * vezes, NEVOA, fase + agora * 0.4, 0.34 * quanto, 1.0])
		if c.estados.esta("congelamento"):
			pele = 2
			var resta := c.estados.resta("congelamento")
			chao.append([onde + Vector3(0, 0.05, 0), Vector2.ONE * 2.5 * vezes, GEADA, fase, 1.0, 1.05])
			_congelado(onde, Vector2(1.35, 2.0) * vezes, clampf(1.0 - resta / 0.45, 0.0, 1.0))
			lumes.por(onde + Vector3(0, 0.7, 0), 2.6, PancadasAVista.LUZ[1.0], 0.55)
			altas.append([onde + Vector3(0, -0.3, 0), Vector2.ONE * 1.5 * vezes, NEVOA, fase + agora * 0.3, 0.3, 1.0])
		if c.estados.esta("sangramento"):
			altas.append([onde + Vector3(0, 0.05, 0), Vector2(1.3, 1.75) * vezes, HabilidadesAVista.LASCAS, fase, 1.0 if c.a_mexer() else 0.55])
		if c.ator is AtorDeLote:
			(c.ator as AtorDeLote).estado = pele
	_ardiam = ardem


## O elemento na ponta da arma dele, e o que se junta ali antes de um golpe ou de uma habilidade sair.
func _da_arma(altas: Array[Array], agora: float) -> void:
	if not (frade is Frade and is_instance_valid(frade) and frade.is_inside_tree() and frade.vivo()):
		return
	var f := frade as Frade
	var e := f.comando.heroi.elemento_da_arma()
	var ponta := f.ponto("cajado")
	var falta := f.ator.falta_para_o_impacto()
	var junta := clampf(1.0 - falta / 0.32, 0.0, 1.0) if falta > 0.0 and falta < 0.32 else 0.0
	var cor := 0.0 if e == "fogo" else (1.0 if e == "frio" or f.ator.acao == "breath" else 2.0)
	var varre := f.ator.acao == "attack" and ArcoDoGolpe.varre(f)  # o arco diz tudo: a chama da ponta não cresce para cima de quem vai apanhar
	if varre:
		junta = 0.0
	if e != "" and f.velas_acesas == 0:
		if e == "fogo":
			altas.append([ponta - Vector3(0, 0.14, 0), Vector2(0.4, 0.62) * (0.6 if varre else 1.0 + 0.45 * junta), FOGO, 0.0, 1.0])
			for i in 3:
				var g := fposmod(agora * 0.9 + i * 0.33, 1.0)
				altas.append([ponta + Vector3(sin(i * 2.0 + g * 4.0) * 0.14, 0.15 + 0.8 * g, cos(i * 3.0) * 0.1), Vector2.ONE * 0.09, TrevasAVista.FAGULHA, 0.0, 1.0 - g, 0.0])
		else:
			for i in 5:
				var a := i * 1.257
				pedras.espetar(ponta + Vector3(0, -0.08, 0), a, 0.62 if i > 0 else 0.0, 0.075, (0.3 if i > 0 else 0.44) * (1.0 + 0.3 * junta))
			altas.append([ponta - Vector3(0, 0.35, 0), Vector2.ONE * 0.75, FRIO_LUZ, 0.0, 0.8])
			altas.append([ponta - Vector3(0, 0.55, 0), Vector2.ONE * 0.8, NEVOA, agora * 0.5, 0.35, 1.0])
		lumes.por(ponta, (3.2 if e == "fogo" else 2.4) * (0.7 if varre else 1.0), PancadasAVista.LUZ[cor], (0.75 * treme(agora, 0.0) if e == "fogo" else 0.4) + 0.5 * junta)
	if junta > 0.0 and not (f.ator.acao == "attack" and ArcoDoGolpe.pede(f.golpe_de_agora)):  # antecipação: a força recolhe-se na ponta, em fitas que se enrolam
		if f.ator.acao == "attack":
			cor = float(ArcoDoGolpe.tinta_de(f.golpe_de_agora, e)["de_que"])
		else:
			cor = FeitosAVista.materia(FeitosAVista.regra("preparo").get(f.elemento_da_habilidade(), "aco"))
		for i in 5:
			var a := i * 1.257 + junta * 3.0
			var fora := Vector3(sin(a), 0.55 * cos(a * 1.7) + 0.1, cos(a))
			feitos.fita(altas, ponta + fora * 1.45, ponta, 1.3, FIO, i * 3.7 + 1.0, clampf(0.25 + 0.75 * junta, 0.02, 1.0), cor)
		altas.append([ponta - Vector3(0, 0.3, 0), Vector2.ONE * 0.6, CLARAO, 1.0, 0.8 * junta * junta, cor])

## A bola do cajado, a lâmina de gelo e a lasca de osso: cada uma é um nó vazio no grupo VOAM, com {cor, que} em `meta`.
func _do_que_voa(altas: Array[Array], m: Node3D) -> void:
	var onde := m.global_position
	var frente := m.global_basis.z.normalized()
	var cor: float = m.get_meta("cor")
	var comprido := clampf(m.global_basis.z.length(), 0.15, 1.0)
	lumes.por(onde, 2.3 if m.get_meta("que") == "bola" else 1.5, PancadasAVista.LUZ[cor], 0.42)
	match String(m.get_meta("que")):
		"bola":  # pesada: um núcleo que arde, lascas a girar à volta dele e um rasto escuro, esfarrapado, com fios de luz por cima
			for i in 4:
				var atras := onde - frente * (0.45 + 0.5 * i) * comprido
				altas.append([atras - Vector3(0, 0.34 - 0.03 * i, 0), Vector2.ONE * (0.72 - 0.1 * i), NEVOA, onde.x + i * 1.9, (0.85 - 0.18 * i) * comprido, PancadasAVista.TERRA])
				pancadas._risca(altas, atras + Vector3(0, 0.09 * sin(i * 2.4 + onde.x * 3.0), 0), frente, (1.15 - 0.15 * i) * comprido, 0.17 - 0.03 * i, 0.9 - 0.2 * i, cor)
			altas.append([onde - Vector3(0, 0.42, 0), Vector2.ONE * 0.84, CLARAO, onde.x * 2.0, 0.9, cor])
			altas.append([onde - Vector3(0, 0.22, 0), Vector2.ONE * 0.44, REBENTA, onde.z, 0.86, cor])
			for i in 4:
				var volta := m.global_basis.orthonormalized() * Vector3.RIGHT.rotated(Vector3.BACK, i * TAU / 4.0 + (onde.x + onde.z) * 2.2) * 0.25
				pedras.atirar(onde + volta - frente * 0.12 * i, Vector3(i + onde.x * 4.0, i * 2.0, onde.z * 3.0), 0.085, 0.24, PancadasAVista._pedra_de(cor), 1.2)
		"tiro", "tiro_forte":  # a lasca da Varinha: um osso fino a girar num rasto escuro com a espinha clara. O quarto é o dobro, e leva três farpas em volta
			var forte := String(m.get_meta("que")) == "tiro_forte"
			var vezes := 2.1 if forte else 1.25
			var base := m.global_basis.orthonormalized()
			feitos.fita(altas, onde - frente * 2.1 * comprido * vezes, onde + frente * 0.05, 0.7 * vezes, RASTO, onde.y + 2.0, 1.0, cor)
			pedras.por(Transform3D(base * Basis(Vector3.BACK, onde.x * 5.0 + onde.z * 5.0) * Basis(Vector3.RIGHT, PI / 2.0) * Basis.from_scale(Vector3(0.2, 1.15, 0.17) * vezes), onde - frente * 0.4 * vezes), PancadasAVista._pedra_de(cor), 1.0, 1.35)
			pancadas._risca(altas, onde - frente * 0.35 * comprido * vezes, frente, 1.3 * comprido * vezes, 0.15 * vezes, 1.0, cor)
			altas.append([onde - Vector3(0, 0.3, 0) * vezes, Vector2.ONE * 0.75 * vezes, CLARAO, onde.x * 2.0, 0.45, cor])
			if forte:
				for i in 3:
					var volta := base * Vector3.RIGHT.rotated(Vector3.BACK, i * TAU / 3.0 + (onde.x + onde.z) * 2.4) * 0.5
					feitos._ponta(pedras, onde + volta - frente * 0.85, frente - volta * 0.35, 0.15, 0.85, cor, 1.25)
					feitos.fita(altas, onde + volta * 1.1 - frente * 2.3 * comprido, onde + volta - frente * 0.3, 0.36, RASTO, i * 3.0, 0.9, cor)
		"lamina":
			for i in 3:
				var lado := m.global_basis.x.normalized() * (0.24 * (i - 1))
				pedras.por(Transform3D(m.global_basis.orthonormalized() * Basis(Vector3.RIGHT, PI / 2.0) * Basis.from_scale(Vector3(0.2, 1.15 if i == 1 else 0.75, 0.2)), onde + lado - frente * 0.2), 0.0, i * 2.0)
				pancadas._risca(altas, onde + lado * 1.3 - frente * 0.75, frente, 1.3, 0.2, 0.75, cor)
			altas.append([onde - frente * 0.5 - Vector3(0, 0.5, 0), Vector2.ONE, NEVOA, onde.x, 0.55, cor])
		"lasca":  # a lança: um osso comprido com farpas viradas para trás, e um rasto escuro que a faz ver de longe
			var base := m.global_basis.orthonormalized()
			var gira := Basis(Vector3.BACK, (onde.x + onde.z) * 2.6)
			var alma := FeitosAVista.materia(FeitosAVista.regra("estilhaco_saiu").get("lume", "osso"))
			feitos.fita(altas, onde - frente * 3.4 * comprido, onde + frente * 0.1, 1.15, RASTO, 3.0, 1.0, alma)
			pedras.por(Transform3D(base * gira * Basis(Vector3.RIGHT, PI / 2.0) * Basis.from_scale(Vector3(0.3, 2.3, 0.24)), onde - frente * 0.9), 1.0, 1.0, 1.35)
			for i in 4:
				var volta := base * gira * Vector3.RIGHT.rotated(Vector3.BACK, i * TAU / 4.0)
				feitos._ponta(pedras, onde - frente * (0.35 + 0.28 * (i % 2)) + volta * 0.06, volta * 0.75 - frente, 0.13, 0.55, cor, 1.15)
			pancadas._risca(altas, onde - frente * 0.2, frente, 1.9 * comprido, 0.13, 0.9, cor)
			for i in 3:  # o que se vai soltando dela
				var g := fposmod(onde.length() * 0.7 + i * 0.33, 1.0)
				pedras.atirar(onde - frente * (0.9 + 1.9 * g) * comprido + Vector3(sin(i * 2.4) * 0.25, -0.5 * g, cos(i * 2.4) * 0.25), Vector3(g * 9.0, i, g * 7.0), 0.07, 0.24 * (1.0 - g), 1.0, 1.1)

## As luzes de quem não diz a sua: velas cravadas, chão em brasa, sopro, trevas.
func _das_outras_luzes(agora: float) -> void:
	for no in get_tree().get_nodes_in_group(DEITAM_LUZ):
		for l: Array in no.call("luzes"):
			lumes.por(l[0], l[1], l[2], l[3])
	for l in habilidades.luzes(agora):
		lumes.por(l[0], l[1], l[2], l[3])
	for l in trevas.luzes(agora):
		lumes.por(l[0], l[1], l[2], l[3])
	var e := trevas.escuro()
	if not e.is_empty():
		lumes.escurecer(e[0], e[1], e[2])
