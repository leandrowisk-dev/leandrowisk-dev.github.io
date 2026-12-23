class_name Efeitos
extends Node3D
## O que o mundo mostra quando algo acontece: terra, faísca, clarão, tremor e o calor colhido.
## Só escuta `Eventos`. Trocar a aparência aqui não mexe em regra nenhuma.

const VERDE := Color(0.3, 1.0, 0.75)
const BRASA := Color(1.0, 0.62, 0.25)
const TERRA := Color(0.33, 0.26, 0.2)

var camera: CameraJogo
var frade: Lutador
var _r: Dictionary = Dados.tabela("regras")["camera"]
var _nuvens: Dictionary = {}
var _onda := MeshInstance3D.new()
var _clarao := StandardMaterial3D.new()
var _mota := QuadMesh.new()
var _tex: GradientTexture2D
var _calor_voando: StandardMaterial3D


func _ready() -> void:
	_mota.size = Vector2.ONE
	_nuvem("faisca", 10, 0.28, 0.09, 3.6, BRASA, true)
	_nuvem("clarao", 18, 0.42, 0.15, 5.2, Color(1.0, 0.86, 0.5), true)
	_nuvem("terra", 16, 0.7, 0.2, 2.6, TERRA, false)
	_nuvem("cova", 22, 0.9, 0.24, 2.3, TERRA * 0.85, false)
	_nuvem("alma", 16, 0.9, 0.13, 1.5, VERDE, true)
	_nuvem("dor", 9, 0.35, 0.1, 3.0, Color(0.62, 0.75, 1.0), true)
	_clarao.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_clarao.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_clarao.albedo_color = Color(1.0, 0.9, 0.75, 0.45)
	_montar_onda()
	Eventos.golpe_acertou.connect(_golpe)
	Eventos.lamina_presa.connect(func(onde: Vector3) -> void:
		_soltar("terra", onde + Vector3(0, 0.1, 0))
		camera.tremer(float(_r["tremor_golpe"])))
	Eventos.golpe_na_lamina_presa.connect(func(onde: Vector3) -> void: _soltar("clarao", onde + Vector3(0, 1.2, 0)))
	Eventos.lacaio_erguido.connect(func(onde: Vector3) -> void:
		_soltar("cova", onde + Vector3(0, 0.1, 0))
		_abrir_onda(onde))
	Eventos.chamado_falhou.connect(func(onde: Vector3) -> void: _soltar("terra", Vector3(onde.x, 0.1, onde.z)))
	Eventos.calor_colhido.connect(_calor)


func vestir_quem_chega(no: Node) -> void:
	if no is Lutador:
		SombraSimples.vestir.call_deferred(no)


func _golpe(quem: Node3D, alvo: Node3D, _dano: int) -> void:
	var no_jogador := alvo == frade
	_soltar("dor" if no_jogador else "faisca", alvo.global_position + Vector3(0, 1.15, 0))
	camera.tremer(float(_r["tremor_golpe_no_jogador" if no_jogador else "tremor_golpe"]))
	var gelo := float(_r["congelar_golpe_s"])
	if quem is Lutador:
		(quem as Lutador).ator.congelar(gelo)
	var ferido := alvo as Lutador
	ferido.ator.congelar(gelo)
	# clarão no corpo: só em quem tem um material só, senão custaria dezenas de desenhos
	if ferido.ator.malhas.size() == 1:
		var malha := ferido.ator.malhas[0]
		malha.material_overlay = _clarao
		get_tree().create_timer(0.09).timeout.connect(func() -> void:
			if is_instance_valid(malha):
				malha.material_overlay = null)


func _calor(de: Vector3, _quanto: int) -> void:
	_soltar("alma", de + Vector3(0, 0.3, 0))
	if not is_instance_valid(frade):
		return
	if _calor_voando == null:
		_calor_voando = _brilho(BRASA, true)
		_calor_voando.albedo_color = BRASA
	# bolas de calor voam do corpo para a mão dele
	for i in 3:
		var bola := MeshInstance3D.new()
		bola.mesh = _mota
		bola.material_override = _calor_voando
		bola.scale = Vector3.ONE * 0.34
		bola.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(bola)
		var a := de + Vector3(0, 0.35, 0)
		var meio := a.lerp(frade.global_position, 0.4) + Vector3(randf_range(-0.7, 0.7), 1.5 + 0.3 * i, randf_range(-0.7, 0.7))
		var t := create_tween()
		t.tween_method(func(f: float) -> void:
			var fim := frade.global_position + Vector3(0, 1.1, 0) if is_instance_valid(frade) else a
			bola.position = a.lerp(meio, f).lerp(meio.lerp(fim, f), f)
			bola.scale = Vector3.ONE * lerpf(0.34, 0.12, f), 0.0, 1.0, 0.36 + i * 0.09).set_ease(Tween.EASE_IN_OUT).set_trans(Tween.TRANS_SINE)
		t.tween_callback(bola.queue_free)


func _montar_onda() -> void:
	_onda.mesh = AnelDoCorpo._malha(1.0, 0.07)
	_onda.material_override = _brilho(VERDE, false)
	_onda.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_onda.visible = false
	add_child(_onda)


## O espanto se vê: um anel corre do lacaio até onde o susto alcança.
func _abrir_onda(onde: Vector3) -> void:
	var raio := float(Dados.tabela("regras")["erguer"]["espanto_raio"])
	_onda.position = Vector3(onde.x, 0.06, onde.z)
	_onda.visible = true
	var m := _onda.material_override as StandardMaterial3D
	var t := create_tween()
	t.tween_method(func(f: float) -> void:
		_onda.scale = Vector3(1, 1, 1) * lerpf(0.4, raio, f)
		m.albedo_color = Color(VERDE, 0.75 * (1.0 - f)), 0.0, 1.0, 0.55).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
	t.tween_callback(_onda.hide)


func _soltar(nome: String, onde: Vector3) -> void:
	var par: Array = _nuvens[nome]
	var n: CPUParticles3D = par.pop_front()
	par.append(n)
	n.global_position = onde
	n.visible = true
	n.restart()


## Duas nuvens de cada tipo, reaproveitadas em rodízio.
func _nuvem(nome: String, quantas: int, vida: float, tamanho: float, forca: float, cor: Color, brilha: bool) -> void:
	var par: Array = []
	for i in 2:
		var n := CPUParticles3D.new()
		n.emitting = false
		n.visible = false
		n.one_shot = true
		n.explosiveness = 0.95
		n.amount = quantas
		n.lifetime = vida
		n.mesh = _mota
		n.material_override = _brilho(cor, true) if brilha else _poeira()
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		n.direction = Vector3.UP
		n.spread = 65.0
		n.initial_velocity_min = forca * 0.45
		n.initial_velocity_max = forca
		n.gravity = Vector3(0, 0.8 if nome == "alma" else -7.0, 0)
		n.scale_amount_min = tamanho * 0.5
		n.scale_amount_max = tamanho
		n.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
		n.emission_sphere_radius = 0.45 if nome in ["cova", "alma"] else 0.12
		n.color = cor
		var some := Gradient.new()
		some.set_color(0, Color.WHITE)
		some.set_color(1, Color(1, 1, 1, 0))
		some.add_point(0.6, Color(1, 1, 1, 0.9))
		n.color_ramp = some
		n.finished.connect(n.hide)
		add_child(n)
		par.append(n)
	_nuvens[nome] = par


func _brilho(cor: Color, redondo: bool) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	m.vertex_color_use_as_albedo = true
	if redondo:
		m.albedo_texture = _bolinha()
		m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
		m.billboard_keep_scale = true
	else:
		m.albedo_color = cor
	return m


func _poeira() -> StandardMaterial3D:
	var m := _brilho(Color.WHITE, true)
	m.blend_mode = BaseMaterial3D.BLEND_MODE_MIX
	return m


func _bolinha() -> GradientTexture2D:
	if _tex == null:
		var g := Gradient.new()
		g.set_color(0, Color.WHITE)
		g.set_color(1, Color(1, 1, 1, 0))
		g.add_point(0.45, Color(1, 1, 1, 0.85))
		_tex = GradientTexture2D.new()
		_tex.gradient = g
		_tex.fill = GradientTexture2D.FILL_RADIAL
		_tex.fill_from = Vector2(0.5, 0.5)
		_tex.fill_to = Vector2(1.0, 0.5)
		_tex.width = 32
		_tex.height = 32
	return _tex
