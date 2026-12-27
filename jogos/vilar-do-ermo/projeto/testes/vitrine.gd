extends CanvasLayer
## A prancha da multidão: cada tipo de gente comum de corpo inteiro e em lote, no mesmo lugar, com a luz do jogo, e a conta da diferença.
##   godot --path projeto res://testes/vitrine.tscn -- prancha=/tmp/prancha.png      (ou o roteiro `multidao` do robô)
## Em cada pose, da esquerda para a direita: corpo inteiro, multidão, multidão com a tinta do tipo.

const LADO := Vector2i(300, 390)
const POSES := [["idle", 0.4], ["attack", 0.45], ["walk", 0.3], ["death", 1.0]]

var comecou := true
var pronta := false
## Por tipo: a maior diferença, de 0 a 255, de cor e de brilho entre o corpo inteiro e a multidão, sem tinta.
var diferencas: Dictionary = {}
## Por tipo com tinta: quanto a tinta mexeu na cara, e quanto a roupa ficou longe da cor que a mesma tinta dá ao corpo inteiro.
var na_cara: Dictionary = {}
var na_roupa: Dictionary = {}
var _janela := SubViewport.new()
var _camera := CameraJogo.new()


func _ready() -> void:
	_janela.size = LADO
	_janela.own_world_3d = true
	_janela.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	_janela.msaa_3d = get_viewport().msaa_3d
	add_child(_janela)
	_janela.add_child(Ceu.new())
	var chao := MeshInstance3D.new()
	var plano := PlaneMesh.new()
	plano.size = Vector2(80, 80)
	chao.mesh = plano
	var barro := StandardMaterial3D.new()
	barro.albedo_color = Color(0.36, 0.33, 0.29)
	chao.material_override = barro
	_janela.add_child(chao)
	var alvo := Node3D.new()
	alvo.position.y = 0.1
	_janela.add_child(alvo)
	_camera.enquadrar_pelas_regras()
	_camera.distancia = 5.4
	_camera.alvo = alvo
	_janela.add_child(_camera)
	_camera.make_current()
	_camera.fov = 19.0
	_camera.saltar()
	var tipos: Array[String] = []
	for tipo: String in Dados.tabela("rpg")["inimigos"]:
		if tipo != "_leia":
			var f := Campones.ficha_de(tipo)
			if f.has("slug") and Assado.ha(f["slug"]) and not f.get("elite", false) and not f.get("chefe", false):
				tipos.append(tipo)
	var folha := Image.create(LADO.x * 3 * POSES.size(), LADO.y * tipos.size(), false, Image.FORMAT_RGB8)
	for i in tipos.size():
		await _linha(tipos[i], folha, i)
	var tela := TextureRect.new()
	tela.texture = ImageTexture.create_from_image(folha)
	tela.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	tela.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	tela.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(tela)
	pronta = true
	for a in OS.get_cmdline_user_args():
		if a.begins_with("prancha="):
			folha.save_png(a.trim_prefix("prancha="))
			print("SEM TINTA ", diferencas, "\nCARA ", na_cara, "\nROUPA ", na_roupa)
			get_tree().quit()


## O que não está igual, para o robô conferir. Com a tinta passada a linear dava 30 a 60 na roupa; com ela no corpo todo, 40 ou mais na cara.
func fora_do_igual() -> Array:
	var saida := []
	for conta: Array in [["diferencas", 14.0], ["na_cara", 2.0], ["na_roupa", 6.0]]:
		var tudo: Dictionary = get(conta[0])
		for tipo: String in tudo:
			if tudo[tipo] > conta[1]:
				saida.append("%s, %s: %.0f" % [tipo, conta[0], tudo[tipo]])
	return saida


func _linha(tipo: String, folha: Image, i: int) -> void:
	var slug: String = Campones.ficha_de(tipo)["slug"]
	var tom := Color(String(Campones.ficha_de(tipo).get("tom", "#FFFFFF")))
	var vazio := await _foto(null)
	diferencas[tipo] = 0.0
	for p in POSES.size():
		var pose: Array = POSES[p]
		var fotos: Array[Image] = []
		for qual in 3:
			var a: Ator = Ator.new() if qual == 0 else AtorDeLote.new()
			var raiz := Node3D.new()
			_janela.add_child(raiz)
			raiz.add_child(a)
			a.carregar(slug)
			a.rotation.y = 0.75
			a.process_mode = Node.PROCESS_MODE_DISABLED
			a.tocador.play(pose[0], 0.0)
			a.tocador.seek(a.tocador.get_animation(pose[0]).length * minf(pose[1], 0.999), true)
			if qual > 0:
				(a as AtorDeLote).tingir(tom if qual == 2 else Color.WHITE)
				Lote.por(raiz, a as AtorDeLote)
			SombraSimples.vestir_parado(a)
			fotos.append(await _foto(a))
			if qual == 0 and tom != Color.WHITE and pose[0] == "idle":
				var m := a.malhas[0].get_active_material(0).duplicate() as BaseMaterial3D
				m.albedo_color *= tom
				a.malhas[0].set_surface_override_material(0, m)
				fotos.append(await _foto(a))
			folha.blit_rect(fotos[-1 if qual > 0 else 0], Rect2i(Vector2i.ZERO, LADO), Vector2i(LADO.x * (p * 3 + qual), LADO.y * i))
			raiz.queue_free()
		diferencas[tipo] = maxf(diferencas[tipo], _longe(_media(fotos[0], vazio), _media(fotos[-2], vazio)))
		if fotos.size() == 4:
			var cara := _camera.unproject_position(Vector3(0, 1.5, 0))
			var peito := _camera.unproject_position(Vector3(0, 1.12, 0))
			na_cara[tipo] = _longe(_ali(fotos[2], cara), _ali(fotos[3], cara))
			na_roupa[tipo] = _longe(_ali(fotos[2], peito) * _ali(fotos[1], peito) / _ali(fotos[0], peito), _ali(fotos[3], peito))


func _foto(_a: Ator) -> Image:
	for i in 3:
		await get_tree().process_frame
	RenderingServer.force_draw()  # o robô só desenha nas fotos dele
	var img := _janela.get_texture().get_image()
	img.convert(Image.FORMAT_RGB8)
	return img


## A cor média da figura: só os pontos que não são o chão vazio.
func _media(foto: Image, vazio: Image) -> Vector3:
	var soma := Vector3.ZERO
	var n := 0
	for y in LADO.y:
		for x in LADO.x:
			var c := foto.get_pixel(x, y)
			var v := vazio.get_pixel(x, y)
			if absf(c.r - v.r) + absf(c.g - v.g) + absf(c.b - v.b) > 0.06:
				soma += Vector3(c.r, c.g, c.b)
				n += 1
	return soma / maxi(n, 1) * 255.0


func _ali(foto: Image, onde: Vector2) -> Vector3:
	var soma := Vector3.ZERO
	for y in range(-5, 6):
		for x in range(-5, 6):
			var c := foto.get_pixelv(Vector2i(onde) + Vector2i(x, y))
			soma += Vector3(c.r, c.g, c.b)
	return soma / 121.0 * 255.0


func _longe(a: Vector3, b: Vector3) -> float:
	return maxf(maxf(absf(a.x - b.x), absf(a.y - b.y)), absf(a.z - b.z))
