extends CanvasLayer
## Ver de perto como o herói segura e usa uma arma: o corpo do jogo, tocado como o jogo o toca, numa folha de fotos.
##   xvfb-run godot --path projeto --rendering-driver opengl3 --fixed-fps 60 res://testes/de_perto.tscn -- folha=/tmp/f.png peca=varinha peito=1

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
	_janela.add_child(chao)
	_janela.add_child(_camera)
	_camera.make_current()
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
