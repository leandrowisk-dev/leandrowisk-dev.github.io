extends CasoDeTeste
## Quanto custa um golpe em área com 20 e com 40 alvos, no jogo inteiro (efeitos, números e tela a ouvir):
##   godot --headless --path projeto --fixed-fps 60 res://testes/medir_golpe.tscn

var _jogo: Node


func _ready() -> void:
	Aquecimento.depressa = true
	_jogo = (load("res://cenas/principal.tscn") as PackedScene).instantiate()
	add_child(_jogo)
	await get_tree().process_frame
	_jogo.call("_comecar")
	await get_tree().process_frame
	var p: Jornada = _jogo.get("partida")
	var f := p.frade as Frade
	p.set_physics_process(false)  # só o golpe
	for c: Campones in p.camponeses.duplicate():
		p.camponeses.erase(c)
		c.free()
	print("estado ", _jogo.call("estado"))
	for quantos: int in [20, 40]:
		for quem: String in ["soprar", "trevas", "estalar", "queda"]:
			await _medir(p, f, quem, quantos)
	get_tree().quit()


func _medir(p: Jornada, f: Frade, quem: String, quantos: int) -> void:
	var tempos: Array[float] = []
	for vez in 12:
		var gente: Array[Campones] = []
		for i in quantos:
			var a := i * TAU / quantos
			var c := Campones.novo(p, ["cepo", "restolha", "vara", "vizinha"][i % 4], f.position + Vector3(cos(a) * 0.5, 0, sin(a) * 0.5) * (1.0 + i % 3) + f.global_basis.z * 2.0)
			p.receber_campones(c)
			c.parado = true
			c.estado = Campones.Estado.CERCA
			c.vida_maxima = 100000
			c.vida = 1 if quem == "queda" else 100000
			gente.append(c)
		for i in 6:
			await get_tree().physics_frame
		var de := Time.get_ticks_usec()
		var pegos := 0
		match quem:
			"soprar", "queda":
				pegos = p.soprar(f.regra_de("sopro").merged({"alcance": 9.0, "cone": -1.0}, true), f).size()
			"trevas":
				f.comando.trevas.acender(f.regra_de("oficio_de_trevas"), f)
				de = Time.get_ticks_usec()
				p._ferir_com_a_vela(f.comando, {"raio": 9.0, "dano": 1.0, "estado": ""})
				pegos = quantos
				f.comando.trevas.acesas = 0
			"estalar":
				var corpo := Corpo.da_terra(p, f.position + Vector3(0, 0, 2))
				p._por_no_chao(corpo, f.comando)
				de = Time.get_ticks_usec()
				(f.comando.get("_estouros") as Array).clear()  # o limite por segundo conta no passo, que aqui está parado
				pegos = p.estalar_corpo(f.regra_de("estalar").merged({"raio": 9.0, "corpo_a_ate_m": 12.0}, true), f)
		tempos.append((Time.get_ticks_usec() - de) / 1000.0)
		if vez == 0:
			print(quem, " pegou ", pegos)
		for i in 3:
			await get_tree().physics_frame
		for c in gente:
			p.camponeses.erase(c)
			if is_instance_valid(c):
				c.free()
		for c: Corpo in p.corpos.duplicate():
			c.afundar(0.01)
		for i in 90 if quem in ["estalar", "queda"] else 5:  # os corpos acabam de afundar
			await get_tree().physics_frame
	tempos.sort()
	print("MEDIDA %d alvos, %s: meio %.2f ms, pior %.2f ms" % [quantos, quem, tempos[6], tempos[-1]])
