extends Node
## Quanto custa o mundo andando: criar a região, montar cada bloco e o pior pedaço de uma vez.
## godot --headless --path projeto --fixed-fps 60 res://testes/medir_blocos.tscn


func _ready() -> void:
	var t := Time.get_ticks_usec()
	var r := Regiao.criar()
	print("região: %.0f ms, %d peças, %d altas" % [(Time.get_ticks_usec() - t) / 1000.0, r.pecas.size(), r.altas.size()])
	var blocos := Blocos.new(r, Corrupcao.new(r))
	add_child(blocos)
	var tempos: Array[float] = []
	var pior := 0.0
	var piores: Dictionary = {}
	for y in 12:
		for x in 19:
			blocos._fila = [Vector2i(x, y)] as Array[Vector2i]
			var soma := 0.0
			while not blocos._fila.is_empty() or not blocos._obra.is_empty():
				var o_que: String = Blocos.Fase.keys()[blocos._obra.get("fase", 0)]
				if o_que == "PECAS" and not blocos._obra.is_empty() and int(blocos._obra["i"]) < (blocos._obra["pecas"] as Array).size():
					o_que = blocos._obra["pecas"][blocos._obra["i"]]["oque"]
				t = Time.get_ticks_usec()
				blocos._trabalhar(1)
				var foi := (Time.get_ticks_usec() - t) / 1000.0
				soma += foi
				pior = maxf(pior, foi)
				piores[o_que] = maxf(piores.get(o_que, 0.0), foi)
			tempos.append(soma)
	tempos.sort()
	print("bloco: metade até %.1f ms, 9 em 10 até %.1f ms, pior %.1f ms; maior pedaço sem parar %.1f ms" % [tempos[tempos.size() / 2], tempos[tempos.size() * 9 / 10], tempos[-1], pior])
	for o_que: String in piores:
		if piores[o_que] > 1.5:
			print("    %s: até %.1f ms" % [o_que, piores[o_que]])
	var alvo := Regiao.em3(r.lugar("pedralva").quarteiroes[1]["bau"])
	t = Time.get_ticks_usec()
	for i in 200:
		blocos._procurar_tapando(alvo)
	print("procurar casa que tapa: %.3f ms" % ((Time.get_ticks_usec() - t) / 200000.0))
	Som.calar()
	get_tree().quit()
