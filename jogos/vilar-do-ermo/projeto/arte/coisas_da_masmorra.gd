class_name CoisasDaMasmorra
extends Node3D
## O que muda numa sala de masmorra e por isso não está assente nos blocos: os montes de armas e as velas. Só mostra o que a sala diz em
## `coisas()`. Um molde de cada, repetido: as cópias partilham a malha.

var masmorra: Masmorra
var _nos: Dictionary = {}


func _init(da_masmorra: Masmorra = null) -> void:
	masmorra = da_masmorra


## Lanças encostadas a um cavalete, um caixote e um pendão.
static func monte() -> Node3D:
	var no := Node3D.new()
	var p := Pedreiro.new(51)
	var pau := Color(0.36, 0.27, 0.18)
	for x: float in [-0.75, 0.75]:
		p.tronco("madeira", Vector3(x, 0, -0.1), Vector3(x, 0.95, -0.1), 0.055, 0.045, pau, 5)
	p.tronco("madeira", Vector3(-0.9, 0.9, -0.1), Vector3(0.9, 0.9, -0.1), 0.045, 0.045, pau, 5)
	for i in 6:
		var x := (i - 2.5) * 0.27 + p.sorte.randf_range(-0.05, 0.05)
		var de := Vector3(x, 0, 0.42)
		var ate := Vector3(x + p.sorte.randf_range(-0.12, 0.12), 1.75, -0.36)
		p.tronco("madeira", de, ate, 0.028, 0.024, p.variar(pau, 0.2), 4)
		p.tronco("muro", ate, ate + (ate - de).normalized() * 0.3, 0.06, 0.006, Color(0.62, 0.64, 0.66), 4)
	p.caixa("madeira", Transform3D(Basis(Vector3.UP, 0.35), Vector3(0.55, 0.3, 0.62)), Vector3(0.7, 0.6, 0.6), Color(0.44, 0.33, 0.21))
	p.caixa("madeira", Transform3D(Basis(Vector3.UP, 0.35), Vector3(0.55, 0.62, 0.62)), Vector3(0.76, 0.05, 0.66), Color(0.3, 0.22, 0.14))
	p.caixa("madeira", Transform3D(Basis(Vector3.UP, -0.5), Vector3(-0.6, 0.22, 0.6)), Vector3(0.55, 0.44, 0.45), Color(0.4, 0.3, 0.19))
	p.tronco("madeira", Vector3(-0.95, 0, -0.25), Vector3(-0.9, 2.5, -0.25), 0.05, 0.04, pau, 5)
	p.caixa("palha", Transform3D(Basis(Vector3.BACK, 0.04), Vector3(-0.58, 1.85, -0.22)), Vector3(0.62, 1.1, 0.04), Color(0.5, 0.15, 0.12))
	p.entregar(no)
	return no


## Uma vela grossa, acesa, com a cera escorrida.
static func vela() -> Node3D:
	var no := Node3D.new()
	var p := Pedreiro.new(13)
	var cera := Color(0.86, 0.8, 0.64)
	p.tronco("muro", Vector3(0, 0, 0), Vector3(0, 0.1, 0), 0.24, 0.2, Color(0.42, 0.32, 0.18), 8)
	p.tronco("muro", Vector3(0, 0.08, 0), Vector3(0, 0.84, 0), 0.15, 0.13, cera, 8, cera * 1.05)
	for a: float in [0.4, 2.3, 4.4]:
		p.tronco("muro", Vector3(cos(a) * 0.14, 0.84, sin(a) * 0.14), Vector3(cos(a) * 0.17, 0.4 + 0.07 * a, sin(a) * 0.17), 0.045, 0.02, cera, 4)
	p.entregar(no)
	no.add_child(SinaisDosLugares.chamas([Vector3.ZERO]))
	return no


func _process(_delta: float) -> void:
	var quais: Array[Dictionary] = masmorra.coisas() if masmorra else ([] as Array[Dictionary])
	var quantos := {"monte": 0, "vela": 0}
	for q in quais:
		var no := _no(q["que"], quantos[q["que"]])
		quantos[q["que"]] += 1
		no.visible = q["ha"]
		no.position = q["c"]
		no.rotation = Vector3(0, q["giro"], 0)
		if float(q.get("treme", 0.0)) > 0.0:
			no.rotation.z = 0.05 * sin(float(q["treme"]) * 90.0)
	for que: String in quantos:
		for i in range(quantos[que], (_nos.get(que, []) as Array).size()):
			(_nos[que][i] as Node3D).hide()


func _no(que: String, i: int) -> Node3D:
	var lista: Array = _nos.get_or_add(que, [])
	if i >= lista.size():
		var no: Node3D = (monte() if que == "monte" else vela()) if i == 0 else (lista[0] as Node3D).duplicate()
		add_child(no)
		lista.append(no)
	return lista[i]
