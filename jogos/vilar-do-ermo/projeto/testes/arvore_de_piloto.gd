class_name ArvoreDePiloto
extends RefCounted
## As quatro árvores com que os pilotos medem, de arvores_de_piloto.json. Só os testes as leem: no jogo não há build pronta.
## `ordem` = cada ponto por ordem: o id aprende a habilidade ou escreve a escolha; "id+" compra mais um grau.


static func todas() -> Dictionary:
	return (JSON.parse_string(FileAccess.get_file_as_string("res://testes/arvores_de_piloto.json")) as Dictionary)["itens"]


## Escreve o que os pontos de agora alcançam, leva as habilidades e escolhe as Especializações que cabem. Devolve quantos pontos pôs.
static func seguir(h: Heroi, a: Dictionary) -> int:
	var antes := h.pontos
	for id: String in a["especializacoes"]:
		if not h.tem(id) and h.falta_para(id) == "" and h.no_lugar_de(id) == "":
			h.escrever(id)
	var quer := {}
	for passo: String in a["ordem"]:
		var id := passo.trim_suffix("+")
		quer[id] = int(quer.get(id, Arvore.de_graca(id))) + 1
		if h.comprado(id) < int(quer[id]) and not h.escrever(id):
			break  # pela ordem: espera pelo ponto ou pelo nível
	var barra: Array = a["barra"]
	for i in barra.size():
		if h.aberta(barra[i]):
			h.levar(barra[i], i)
	return antes - h.pontos


## Uma árvore ao acaso para o nível 30: 4 habilidades da barra (uma principal, quase sempre), até 2 Especializações, e os pontos por qualquer ordem.
static func sorteada(semente: int) -> Dictionary:
	var sorte := RandomNumberGenerator.new()
	sorte.seed = semente
	var barra: Array[String] = []
	var principais := Arvore.da_aba("principal", "habilidade")
	if sorte.randf() < 0.85:
		barra.append(principais[sorte.randi() % principais.size()])
	var outras := Arvore.itens().keys().filter(func(id: String) -> bool: return Arvore.item(id)["tipo"] == "habilidade" and Arvore.item(id)["galho"] != "principal")
	while barra.size() < 4:
		var h: String = outras[sorte.randi() % outras.size()]
		if h not in barra:
			barra.append(h)
	var pedras := Arvore.da_aba(Arvore.ESPECIAL, "caminho")
	_baralhar(pedras, sorte)
	var dela: Array[String] = ["golpe", "erguer", "oficio_de_trevas"]
	dela.append_array(barra)
	var resto: Array[String] = []
	for h in dela:
		for ramo in Arvore.RAMOS:
			var e := Arvore.escolhas(h, ramo)
			resto.append(e[sorte.randi() % e.size()])
		for i in 4:
			resto.append(h + "+")
	_baralhar(resto, sorte)
	return {"nome": "Sorteada %d" % semente, "barra": barra, "especializacoes": pedras.slice(0, 2), "resto": resto, "arma": {}}


## A sorteada não tem ordem certa: aprende a barra, e depois cada ponto vai para o primeiro nó da lista que já abriu.
static func seguir_sorteada(h: Heroi, a: Dictionary) -> int:
	var antes := h.pontos
	for id: String in a["especializacoes"]:
		if not h.tem(id) and h.falta_para(id) == "" and h.no_lugar_de(id) == "":
			h.escrever(id)
	for id: String in a["barra"] + ["oficio_de_trevas"]:
		if h.comprado(id) == 0:
			h.escrever(id)
	var quer := {}
	for passo: String in a["resto"]:
		if h.pontos == 0:
			break
		var id := passo.trim_suffix("+")
		quer[id] = int(quer.get(id, 1 if passo.ends_with("+") else 0)) + 1
		if h.comprado(id) < int(quer[id]):
			h.escrever(id)
	for i in (a["barra"] as Array).size():
		if h.aberta(a["barra"][i]):
			h.levar(a["barra"][i], i)
	return antes - h.pontos


static func _baralhar(lista: Array, sorte: RandomNumberGenerator) -> void:
	for i in range(lista.size() - 1, 0, -1):
		var j := sorte.randi() % (i + 1)
		var x: Variant = lista[i]
		lista[i] = lista[j]
		lista[j] = x
