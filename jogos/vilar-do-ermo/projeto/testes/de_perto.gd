extends CanvasLayer
## Ver de perto como o herói segura e usa uma arma: o corpo do jogo, tocado como o jogo o toca, numa folha de fotos.
##   xvfb-run godot --path projeto --rendering-driver opengl3 --fixed-fps 60 res://testes/de_perto.tscn -- folha=/tmp/f.png peca=varinha peito=1
## Com `os_dois=1`, o Venâncio e a Besta do Ossário lado a lado, em três momentos da Suprema.

const LADO := Vector2i(420, 480)
## [velocidade, pés (graus), tiros seguidos, quadros até à foto, de que lado, foco (altura), campo]
const FOTOS := [
	[0.0, 0.0, 0, 40, 25.0, 0.95, 24.0], [0.0, 0.0, 0, 40, -60.0, 1.0, 9.0], [0.0, 0.0, 0, 40, 60.0, 1.0, 9.0],
	[0.6, 0.0, 0, 35, 25.0, 0.95, 24.0], [0.6, 0.0, 0, 50, -60.0, 1.0, 9.0],
	[2.4, 0.0, 0, 30, 25.0, 0.95, 24.0], [2.4, 0.0, 0, 36, 25.0, 0.95, 24.0], [2.4, 0.0, 0, 42, -60.0, 0.95, 24.0], [2.4, 0.0, 0, 45, 60.0, 0.95, 24.0], [2.4, 0.0, 0, 52, 60.0, 0.75, 15.0],
	[0.0, 0.0, 1, 5, 25.0, 0.95, 24.0], [0.0, 0.0, 1, 9, 25.0, 0.95, 24.0], [0.0, 0.0, 1, 9, -60.0, 1.2, 10.0], [0.0, 0.0, 2, 9, 25.0, 0.95, 24.0], [0.0, 0.0, 2, 18, 25.0, 0.95, 24.0],
	[1.32, 0.0, 1, 9, 25.0, 0.95, 24.0], [1.32, 90.0, 3, 9, 25.0, 0.95, 24.0], [1.32, -90.0, 2, 9, 25.0, 0.95, 24.0], [1.32, 180.0, 2, 9, 25.0, 0.95, 24.0], [2.4, 0.0, 1, 26, 25.0, 0.95, 24.0]]
var _janela := SubViewport.new()
var _camera := Camera3D.new()


func _ready() -> void:
	RenderingServer.render_loop_enabled = false  # só se desenha para a foto: o monitor virtual é lento
	var com := {}
	for a in OS.get_cmdline_user_args():
		com[a.get_slice("=", 0)] = a.get_slice("=", 1)
	_janela.size = LADO
	_janela.own_world_3d = true
	_janela.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	_janela.msaa_3d = Viewport.MSAA_4X
	add_child(_janela)
	_janela.add_child(Ceu.new())
	var chao := MeshInstance3D.new()
	var plano := PlaneMesh.new()
	plano.size = Vector2(80, 80)
	chao.mesh = plano
	var terra := StandardMaterial3D.new()
	terra.albedo_color = Color(0.3, 0.28, 0.26)
	chao.material_override = terra
	_janela.add_child(chao)
	_janela.add_child(_camera)
	_camera.make_current()
	if com.has("os_dois"):
		await _os_dois(com["folha"])
		return
	var golpe: Dictionary = Dados.tabela("armas")["varinha"]["golpe"]
	var folha := Image.create(LADO.x * 5, LADO.y * ceili(FOTOS.size() / 5.0), false, Image.FORMAT_RGB8)
	for i in FOTOS.size():
		var f: Array = FOTOS[i]
		var a := Ator.new()
		_janela.add_child(a)
		a.carregar("venancio-cardo")
		for e in ["cabeca", "peito", "bracos", "pernas", "pes"]:
			a.equipar(e, com.get("peito", "1"))
		a.equipar("arma", com.get("peca", "varinha"))
		var tiro := 0
		var no_tiro := 0
		var andou := 0
		while true:
			await get_tree().process_frame
			a.locomover(f[0])
			a.pes = deg_to_rad(f[1])
			andou += 1
			if f[2] > 0 and andou > 40 and tiro < f[2] and (tiro == 0 or no_tiro >= 21):
				a.agir("attack", float(golpe["ritmo"]), {}, 0.07, {"anim": golpe["gestos"]["anims"][tiro], "por_cima": true, "efeito": 0.33})
				tiro += 1
				no_tiro = 0
			no_tiro += 1
			if (no_tiro if f[2] > 0 else andou) >= f[3] and tiro == f[2]:
				break
		var alvo := Vector3(0, f[5], 0)
		var v := deg_to_rad(f[4])
		if float(f[6]) < 16.0:
			alvo = a.ponto({"osso": "mixamorig_RightHand", "em": [0, 0, 0]}) if f[5] > 0.8 else alvo
		_camera.fov = f[6]
		_camera.look_at_from_position(alvo + Vector3(sin(v) * 4.6, 1.0, cos(v) * 4.6), alvo)
		a.process_mode = Node.PROCESS_MODE_DISABLED
		await get_tree().process_frame
		RenderingServer.force_draw()
		var img := _janela.get_texture().get_image()
		img.convert(Image.FORMAT_RGB8)
		print("foto ", i)
		folha.blit_rect(img, Rect2i(Vector2i.ZERO, LADO), Vector2i(LADO.x * (i % 5), LADO.y * (i / 5)))
		a.queue_free()
	folha.save_png(com.get("folha", "user://de_perto.png"))
	get_tree().quit()


## [gesto dele, a que segundo, gesto dela, a que segundo]
func _os_dois(folha_em: String) -> void:
	var lado := Vector2i(760, 760)
	var quadros := [["ult_ossuary", 0.95, "spawn", 0.9], ["idle", 0.5, "idle", 0.5], ["idle", 1.0, "stomp", 0.45], ["idle", 1.0, "stomp", 0.72]]
	_janela.size = lado
	var folha := Image.create(lado.x * 4, lado.y, false, Image.FORMAT_RGB8)
	var ele := Ator.new()
	var ela := Ator.new()
	for a: Ator in [ele, ela]:
		_janela.add_child(a)
	ele.carregar("venancio-cardo")
	ela.carregar("gigante-do-ossario")
	for e in ["cabeca", "peito", "bracos", "pernas", "pes"]:
		ele.equipar(e, "1")
	ele.equipar("arma", "varinha")
	ele.position = Vector3(-1.9, 0, 0.6)
	ela.position = Vector3(0.9, 0, -0.4)
	for a: Ator in [ele, ela]:
		a.rotation.y = 0.35
		a.process_mode = Node.PROCESS_MODE_DISABLED
	_camera.fov = 36.0
	_camera.look_at_from_position(Vector3(0.5, 2.4, 9.6), Vector3(0.5, 1.7, 0.0))
	for i in quadros.size():
		for par: Array in [[ele, quadros[i][0], quadros[i][1]], [ela, quadros[i][2], quadros[i][3]]]:
			(par[0] as Ator).tocador.play(par[1], 0.0)
			(par[0] as Ator).tocador.seek(par[2], true)
		await get_tree().process_frame
		RenderingServer.force_draw()
		var img := _janela.get_texture().get_image()
		img.convert(Image.FORMAT_RGB8)
		folha.blit_rect(img, Rect2i(Vector2i.ZERO, lado), Vector2i(lado.x * i, 0))
	folha.save_png(folha_em)
	get_tree().quit()
