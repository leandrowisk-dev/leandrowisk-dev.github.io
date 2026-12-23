extends Node
## Mede o equilíbrio: joga N partidas por estratégia, sem desenho, o mais rápido que der.
## godot --headless --path projeto --fixed-fps 60 res://testes/medir.tscn -- --estrategia=misturar --sementes=0-19 [--esquiva=0.65] [--kit=0] [--vagar=1]


func _ready() -> void:
	var op := {"estrategia": "misturar", "sementes": "0-9", "esquiva": "0.65", "kit": "0", "vagar": "1"}
	for arg in OS.get_cmdline_user_args():
		var par := arg.trim_prefix("--").split("=")
		if par.size() == 2:
			op[par[0]] = par[1]
	Ator.so_regras = true
	# experimento sem mexer no arquivo: --ajuste=inimigos/cepo/dano:30,inimigos/restolha/dano:12
	for ajuste: String in String(op.get("ajuste", "")).split(",", false):
		var caminho := ajuste.get_slice(":", 0).split("/")
		var onde: Variant = Dados.tabela("regras")
		for i in caminho.size() - 1:
			onde = onde[int(caminho[i])] if onde is Array else onde[caminho[i]]
		onde[caminho[-1]] = JSON.parse_string(ajuste.get_slice(":", 1).replace(";", ","))
	var faixa: PackedStringArray = op["sementes"].split("-")
	for s in range(int(faixa[0]), int(faixa[1]) + 1):
		await _jogar(op["estrategia"], s, float(op["esquiva"]), int(op["kit"]), float(op["vagar"]))
	get_tree().quit()


func _jogar(estrategia: String, semente: int, esquiva: float, kit: int, vagar: float) -> void:
	seed(semente)
	var p := Partida.nova({"semente": semente, "kit": kit})
	add_child(p)
	var piloto: Node = load("res://testes/piloto.gd").new()
	add_child(piloto)
	piloto.preparar(p, estrategia, semente, esquiva, vagar)
	var zona := ""
	var dano := [0]
	var levou := func(_q: Node3D, alvo: Node3D, quanto: int) -> void:
		if alvo == p.frade:
			dano[0] += quanto
	Eventos.golpe_acertou.connect(levou)
	var chamados := [0]
	var ergueu := func(_o: Vector3) -> void: chamados[0] += 1
	Eventos.lacaio_erguido.connect(ergueu)
	var colhidos := [0]
	var colheu := func(_o: Vector3, _q: int) -> void: colhidos[0] += 1
	Eventos.calor_colhido.connect(colheu)
	while not p.acabou() and p.tempo < 420.0:
		await get_tree().physics_frame
		zona = p.zona()
	var fim := "tempo"
	if p.acabou():
		fim = "venceu" if p.frade.vivo() else "perdeu"
	print("PARTIDA ", JSON.stringify({"e": estrategia, "s": semente, "fim": fim, "t": snappedf(p.tempo, 0.1), "calor": p.frade.vida,
		"zona": zona, "dano": dano[0], "erguidos": chamados[0], "colhidos": colhidos[0], "faltam": p.camponeses.size()}))
	Eventos.golpe_acertou.disconnect(levou)
	Eventos.lacaio_erguido.disconnect(ergueu)
	Eventos.calor_colhido.disconnect(colheu)
	piloto.queue_free()
	p.queue_free()
	await get_tree().process_frame
	await get_tree().process_frame
