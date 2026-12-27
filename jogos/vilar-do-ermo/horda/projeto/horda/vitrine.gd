extends Node3D
## O modelo aprovado e as reduções dele, lado a lado, na câmera, na luz e na inclinação do jogo.
## Uma coluna por pessoa: em cima o de hoje; abaixo 2000, 1500 e 1000 triângulos.   -- foto=arquivo.png quem=slug,slug alvos=1500 de=0 ate=8 dist=14 acao=walk hora=0.3

var arg := {"foto": "", "de": "0", "ate": "8", "dist": "14", "acao": "idle", "hora": "0.4", "giro": "0.75", "passo": "1.35", "quem": "", "alvos": "2000,1500,1000"}


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		arg[a.get_slice("=", 0)] = a.get_slice("=", 1)
	var ceu := Ceu.new()
	add_child(ceu)
	var chao := MeshInstance3D.new()
	var plano := PlaneMesh.new()
	plano.size = Vector2(80, 80)
	chao.mesh = plano
	var barro := StandardMaterial3D.new()
	barro.albedo_color = Color(0.36, 0.33, 0.29)
	chao.material_override = barro
	add_child(chao)
	var quem: Array = JSON.parse_string(FileAccess.get_file_as_string("res://assado/assado.json")).keys().slice(int(arg["de"]), int(arg["ate"]))
	if arg["quem"] != "":
		quem = Array((arg["quem"] as String).split(","))
	var olhar := deg_to_rad(45.0)
	var lado := Vector3(cos(olhar), 0, -sin(olhar))
	var perto := Vector3(sin(olhar), 0, cos(olhar))
	for i in quem.size():
		var slug: String = quem[i]
		var x := (i - (quem.size() - 1) / 2.0) * float(arg["passo"])
		var lacaio := slug.begins_with("lacaio-do-ermo-")
		var cena: Node3D = Dados.cena("res://elenco/lacaio-do-ermo/lacaio-do-ermo_variantes_leve.glb" if lacaio else "res://elenco/%s/%s_leve.glb" % [slug, slug]).instantiate()
		add_child(cena)
		if lacaio:
			for m in cena.find_children("*", "MeshInstance3D", true, false):
				(m as Node3D).visible = m.name == slug.get_slice("-", 3)
		cena.position = lado * x - perto * 3.0
		cena.rotation.y = float(arg["giro"])
		var toca: AnimationPlayer = cena.find_children("*", "AnimationPlayer", true, false)[0]
		var acao: String = arg["acao"]
		toca.play(acao)
		toca.seek(float(arg["hora"]) * toca.get_animation(acao).length, true)
		toca.pause()
		var linha := 0
		for alvo: int in Array((arg["alvos"] as String).split(",")).map(func(v: String) -> int: return int(v)):
			linha += 1
			var a := Assado.de(slug, alvo)
			var l := Lote.new(a, 1)
			add_child(l)
			var c: Dictionary = a.clipes[acao]
			var o := lado * x - perto * (3.0 - linha * 2.0)
			var s := sin(float(arg["giro"]))
			var co := cos(float(arg["giro"]))
			var f := float(arg["hora"]) * int(c["quadros"])
			l.tabuleiro = PackedFloat32Array([co, 0, s, o.x, 0, 1, 0, 0, -s, 0, co, o.z, 1, 1, 1, 0, int(c["linha"]) + int(f), f - int(f), 0, 0])
			l.quantos = 1
			l.mandar()
			var sol := ceu.sol.light_color.srgb_to_linear() * ceu.sol.light_energy
			var ar := ceu.ar.ambient_light_color.srgb_to_linear() * ceu.ar.ambient_light_energy
			l.tinta.set_shader_parameter("sol_para", ceu.sol.global_basis.z)
			l.tinta.set_shader_parameter("sol_cor", Vector3(sol.r, sol.g, sol.b))
			l.tinta.set_shader_parameter("ar_cor", Vector3(ar.r, ar.g, ar.b))
	var camera := CameraJogo.new()
	camera.enquadrar_pelas_regras()
	camera.distancia = float(arg["dist"])
	add_child(camera)
	camera.make_current()
	for i in 4:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(arg["foto"])
	get_tree().quit()
