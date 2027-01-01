extends Node
## O andar é liso? Ele anda 3 s num ecrã que não desenha a 60 por segundo, e mede-se quanto o passo de cada quadro foge da média.
## godot --headless --path projeto --fixed-fps 100 res://testes/medir_suave.tscn

func _ready() -> void:
	Aquecimento.depressa = true
	var cena: Node = load("res://cenas/principal.tscn").instantiate()
	add_child(cena)
	await get_tree().create_timer(1.0).timeout
	cena._comecar()
	await get_tree().create_timer(0.5).timeout
	print("estado: ", cena.estado())
	Input.action_press("direita")
	await get_tree().create_timer(1.5).timeout
	var f: Frade = cena.partida.frade
	var medidas := {"a regra": [], "o corpo no ecrã": [], "a câmera": []}
	var antes := {}
	for i in 300:
		await get_tree().process_frame
		var agora := {"a regra": f.global_position, "o corpo no ecrã": f.ator.get_global_transform_interpolated().origin, "a câmera": cena.camera.global_position}
		for n: String in agora:
			if antes.has(n):
				medidas[n].append((agora[n] as Vector3).distance_to(antes[n]))
		antes = agora
	for n: String in medidas:
		var m: Array = medidas[n]
		var media: float = m.reduce(func(a: float, b: float) -> float: return a + b, 0.0) / m.size()
		var foge: float = m.reduce(func(a: float, b: float) -> float: return a + absf(b - media), 0.0) / m.size()
		print("%s: %.4f m por quadro, foge %.0f%%" % [n, media, 100.0 * foge / maxf(media, 0.0001)])
	get_tree().quit()
