extends Node3D
## Sala de teste do estúdio: prova que o elenco importado anda, bate, apanha, morre e
## troca de equipamento. Num jogo novo, a cena principal é outra; esta continua útil
## para conferir personagem recém-chegado.

var heroi: Lutador
var camera := CameraJogo.new()
var rotulo := Label.new()
var barra_vida := Label.new()
var botao_kit: Button
var elenco: Array = []
var escolhido := 0
var nivel_kit := 0


func _ready() -> void:
	elenco = Dados.tabela("elenco").keys()
	_montar_cenario()
	if elenco.is_empty():
		rotulo.text = "Elenco vazio: rode importar_personagem.py"
		_montar_tela()
		return
	heroi = Lutador.criar(elenco[0], Vector3.ZERO)
	add_child(heroi)
	heroi.ator.terminou.connect(_ao_terminar)
	camera.alvo = heroi
	add_child(camera)
	camera.make_current()
	_montar_tela()
	recomecar()


func _physics_process(_delta: float) -> void:
	if heroi == null:
		return
	heroi.direcao = camera.no_chao(Input.get_vector("esquerda", "direita", "cima", "baixo"))
	if Input.is_action_just_pressed("atacar"):
		heroi.atacar()


## Põe o herói no centro e os outros do elenco (até 4) em volta.
func recomecar() -> void:
	for l in get_tree().get_nodes_in_group("lutadores"):
		if l != heroi:
			l.remove_from_group("lutadores")
			l.queue_free()
	heroi.position = Vector3.ZERO
	heroi.rotation = Vector3(0, deg_to_rad(45), 0)
	var outros := elenco.filter(func(s: String) -> bool: return s != elenco[escolhido])
	var postos: Array[Vector3] = [Vector3(1.6, 0, -0.9), Vector3(-1.8, 0, 0.4), Vector3(0.3, 0, -2.4), Vector3(2.4, 0, 1.2)]
	for i in mini(outros.size(), postos.size()):
		var l := Lutador.criar(outros[i], postos[i])
		add_child(l)
		l.olhar_para(Vector3.ZERO)
	_atualizar_tela()


func trocar_personagem(quanto := 1) -> void:
	escolhido = posmod(escolhido + int(quanto), elenco.size())
	nivel_kit = 0
	heroi.trocar_corpo(elenco[escolhido])
	recomecar()


func trocar_kit(nivel := -1) -> void:
	var niveis: Array = heroi.ator.ficha.get("kits", {}).get("arma", {}).keys()
	if niveis.is_empty():
		return
	nivel_kit = int(niveis[(niveis.find(str(nivel_kit)) + 1) % niveis.size()]) if nivel < 0 else int(nivel)
	for encaixe: String in heroi.ator.ficha.get("kits", {}):
		heroi.ator.equipar(encaixe, nivel_kit)
	_atualizar_tela()


func vivos() -> int:
	return get_tree().get_nodes_in_group("lutadores").filter(func(l: Lutador) -> bool: return l.vivo()).size()


## O herói saiu do centro? (o robô confere se o controle de polegar funciona)
func saiu_do_lugar() -> bool:
	return heroi.position.length() > 0.8


## Encosta o herói num alvo, para o roteiro do robô testar o golpe.
func aproximar() -> void:
	for l: Lutador in get_tree().get_nodes_in_group("lutadores"):
		if l != heroi and l.vivo():
			heroi.global_position = l.global_position + l.global_basis.z * 1.1
			heroi.olhar_para(l.global_position)
			return


func _ao_terminar(_acao: String) -> void:
	_atualizar_tela()


func _montar_cenario() -> void:
	var sol := DirectionalLight3D.new()
	sol.rotation_degrees = Vector3(-52, 100, 0)
	sol.light_color = Color(1.0, 0.93, 0.82)
	sol.light_energy = 0.95
	sol.shadow_enabled = true
	sol.directional_shadow_max_distance = 30.0
	add_child(sol)
	# céu com contraste: sem ele o metal dos personagens não tem o que refletir
	var ceu := ProceduralSkyMaterial.new()
	ceu.sky_top_color = Color(0.32, 0.42, 0.6)
	ceu.sky_horizon_color = Color(0.85, 0.82, 0.78)
	ceu.ground_bottom_color = Color(0.12, 0.11, 0.12)
	ceu.ground_horizon_color = Color(0.5, 0.46, 0.42)
	var ambiente := Environment.new()
	ambiente.background_mode = Environment.BG_COLOR
	ambiente.background_color = Color(0.13, 0.15, 0.2)
	ambiente.sky = Sky.new()
	ambiente.sky.sky_material = ceu
	ambiente.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	ambiente.ambient_light_energy = 0.45
	ambiente.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	ambiente.tonemap_mode = Environment.TONE_MAPPER_ACES
	var mundo := WorldEnvironment.new()
	mundo.environment = ambiente
	add_child(mundo)
	var chao := StaticBody3D.new()
	var forma := CollisionShape3D.new()
	forma.shape = WorldBoundaryShape3D.new()
	chao.add_child(forma)
	var piso := MeshInstance3D.new()
	var plano := PlaneMesh.new()
	plano.size = Vector2(40, 40)
	piso.mesh = plano
	var quadriculado := StandardMaterial3D.new()
	quadriculado.albedo_texture = _textura_piso()
	quadriculado.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	quadriculado.uv1_scale = Vector3(20, 20, 1)
	quadriculado.roughness = 0.95
	piso.material_override = quadriculado
	chao.add_child(piso)
	add_child(chao)


## Quadrados de 1 m: régua para medir passo, alcance e tamanho.
func _textura_piso() -> Texture2D:
	var img := Image.create(128, 128, false, Image.FORMAT_RGB8)
	for x in 128:
		for y in 128:
			var claro := (x < 64) == (y < 64)
			img.set_pixel(x, y, Color(0.3, 0.27, 0.24) if claro else Color(0.25, 0.225, 0.2))
	img.generate_mipmaps()
	return ImageTexture.create_from_image(img)


func _montar_tela() -> void:
	var tela := CanvasLayer.new()
	add_child(tela)
	tela.add_child(Direcional.new())
	var topo := VBoxContainer.new()
	topo.position = Vector2(28, 20)
	topo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	rotulo.add_theme_font_size_override("font_size", 30)
	barra_vida.add_theme_font_size_override("font_size", 22)
	topo.add_child(rotulo)
	topo.add_child(barra_vida)
	tela.add_child(topo)
	if heroi == null:
		return
	var acoes := HBoxContainer.new()
	acoes.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT, Control.PRESET_MODE_MINSIZE, 28)
	acoes.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	acoes.grow_vertical = Control.GROW_DIRECTION_BEGIN
	acoes.add_theme_constant_override("separation", 14)
	tela.add_child(acoes)
	_botao(acoes, "Trocar", trocar_personagem)
	botao_kit = _botao(acoes, "Kit", trocar_kit)
	_botao(acoes, "Reiniciar", recomecar)
	_botao(acoes, "Atacar", heroi.atacar)


func _botao(pai: Control, texto: String, faz: Callable) -> Button:
	var b := Button.new()
	b.text = texto
	b.custom_minimum_size = Vector2(130, 84)
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_font_size_override("font_size", 24)
	b.pressed.connect(func() -> void:
		Som.tocar("toque", -8.0)
		faz.call())
	pai.add_child(b)
	return b


func _atualizar_tela() -> void:
	var ficha := heroi.ator.ficha
	var tem_kit: bool = not ficha.get("kits", {}).is_empty()
	rotulo.text = ficha.get("nome", heroi.ator.slug)
	barra_vida.text = "%d em pé na sala" % vivos()
	if botao_kit:
		botao_kit.visible = tem_kit
		botao_kit.text = "Kit %d" % nivel_kit
