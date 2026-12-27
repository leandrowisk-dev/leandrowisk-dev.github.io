extends "res://testes/caso_de_partida.gd"
## Um impacto por golpe: pausa e tremor não somam por alvo, nem quando os acertos chegam em fila.

var _e: Efeitos
var _camera: CameraJogo


func _montar() -> void:
	await abrir()
	_camera = CameraJogo.new()
	_camera.alvo = p.frade
	add_child(_camera)
	_e = Efeitos.new()
	_e.camera = _camera
	_e.frade = p.frade
	add_child(_e)


func _desmontar() -> void:
	_e.queue_free()
	_camera.queue_free()
	await fechar()


## `n` pessoas levam o mesmo golpe, uma a cada `fila` passos (0 = juntas). Devolve [passos com ele parado, soma do tremor].
func _golpe_em(n: int, fila: int) -> Array[float]:
	var gente: Array[Campones] = []
	for i in n:
		var c := p.criar_campones("cepo", p.frade.position + Vector3(cos(i * 0.31), 0, sin(i * 0.31)) * 1.6, true)
		c.set_physics_process(false)
		gente.append(c)
	_camera._tremor = 0.0
	p.meu.novo_golpe()
	p.frade.agir("summon", 1.0)  # não acerta em ninguém por si
	var parado := 0.0
	var tremeu := 0.0
	for q in 60:
		for c in gente.duplicate():
			if q >= 4 and (fila == 0 or gente.size() + (q - 4) / fila == n):
				c.apanhar(1, p.frade)
				gente.erase(c)
				if fila > 0:
					break
		await get_tree().process_frame
		parado += float(p.frade.ator.tocador.speed_scale == 0.0 and p.frade.ator.ocupado())
		tremeu += _camera._tremor
	p.frade.ator.soltar()
	for c: Campones in p.camponeses.duplicate():
		p.camponeses.erase(c)
		c.queue_free()
	await passos(20)
	return [parado, tremeu]


func teste_vinte_em_fila_pausam_e_tremem_como_um() -> void:
	await _montar()
	var um := await _golpe_em(1, 2)
	confere(um[0] >= 2.0 and um[1] > 0.0, "um golpe não se sente: %s" % [um])
	for fila: int in [0, 2]:
		var muitos := await _golpe_em(20, fila)
		confere(muitos[0] <= um[0] + 1.0, "20 alvos (fila %d) param-no %d quadros; um, %d" % [fila, muitos[0], um[0]])
		confere(muitos[1] <= um[1] * 1.3, "20 alvos (fila %d) tremem %.2f; um, %.2f" % [fila, muitos[1], um[1]])
	await _desmontar()


func teste_a_queda_no_mesmo_golpe_pesa_mais_mas_uma_vez() -> void:
	await _montar()
	var forte := p.criar_campones("cepo", p.frade.position + Vector3(1.5, 0, 0), true)
	var fraco := p.criar_campones("vizinha", p.frade.position + Vector3(0, 0, 1.5), true)
	p.meu.novo_golpe()
	p.frade.agir("summon", 1.0)  # não acerta em ninguém por si
	forte.apanhar(1, p.frade)
	igual(_e._sentido["pausa"], float(r["camera"]["congelar_golpe_s"]), "a pausa do acerto")
	fraco.apanhar(999, p.frade)
	igual(_e._sentido["pausa"], float(r["camera"]["congelar_queda_s"]), "a queda estica-a")
	confere(p.frade.ator._gelo <= float(r["camera"]["congelar_queda_s"]) + 0.001, "a pausa ficou em %.3f" % p.frade.ator._gelo)
	var outro := p.criar_campones("cepo", p.frade.position + Vector3(-1.5, 0, 0), true)
	p.meu.novo_golpe()
	outro.apanhar(1, p.frade)
	igual(_e._sentido["pausa"], float(r["camera"]["congelar_golpe_s"]), "outro golpe conta de novo")
	await _desmontar()


## O Estilhaço que atravessa, e o que volta, são o mesmo golpe; o toque seguinte é outro.
func teste_o_que_nasce_de_um_toque_tem_o_mesmo_numero() -> void:
	await abrir()
	var vistos: Array[int] = []
	var ver := func(quem: Node3D, _a: Node3D, _d: int) -> void:
		if quem == p.frade:
			vistos.append(p.meu.golpe)
	Eventos.golpe_acertou.connect(ver)
	for i in 3:
		p.criar_campones("cepo", p.frade.position + Vector3(0, 0, -2.0 - i), true)
	p.frade.pedir("estilhaco")
	await jogar(1.2)
	p.frade.pedir("estilhaco")
	await jogar(1.2)
	confere(vistos.size() >= 4, "acertou %d vezes" % vistos.size())
	var numeros := {}
	for v in vistos:
		numeros[v] = true
	igual(numeros.size(), 2, "dois toques, dois golpes")
	Eventos.golpe_acertou.disconnect(ver)
	await fechar()
