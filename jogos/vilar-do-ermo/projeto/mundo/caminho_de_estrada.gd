class_name CaminhoDeEstrada
extends RefCounted
## De um lugar a outro pela estrada, e não pelo atalho do campo: quem marcha em coluna anda onde se pode esperá-la.

## Pontas de estrada a até isto da borda contam como porta do lugar.
const DA_BORDA := 12.0
## Duas estradas se encontram quando passam a até isto uma da outra.
const ENCONTRO := 4.0


## Da porta de `de` até `fim`, dentro de `ate`. Vazio = não há estrada.
static func entre(regiao: Regiao, de: Planta, ate: Planta, fim: Vector3) -> PackedVector3Array:
	var malha := AStar2D.new()
	var portas: Array[Array] = [[], []]
	for e in regiao.estradas:
		var pontos: PackedVector2Array = e["pontos"]
		for i in pontos.size():
			var n := malha.get_point_count()
			for outro in n:
				if outro < n - i and malha.get_point_position(outro).distance_to(pontos[i]) <= ENCONTRO:
					malha.add_point(n, pontos[i])
					malha.connect_points(n, outro)
			if not malha.has_point(n):
				malha.add_point(n, pontos[i])
			if i > 0:
				malha.connect_points(n, n - 1)
			for k in 2:
				if i in [0, pontos.size() - 1] and [de, ate][k].retangulo().grow(DA_BORDA).has_point(pontos[i]):
					portas[k].append(n)
	var melhor := PackedVector2Array()
	var menor := INF
	for a: int in portas[0]:
		for b: int in portas[1]:
			var c := malha.get_point_path(a, b)
			if c.size() > 1 and comprimento(c) < menor:
				menor = comprimento(c)
				melhor = c
	if melhor.is_empty():
		return PackedVector3Array()
	var saida := PackedVector3Array()
	for c in melhor:
		var p := Regiao.em3(c)
		if regiao.terreno.livre(p, 0.45):
			saida.append(p)
	# do fim da estrada à praça, por onde se passa entre as casas
	for p in regiao.terreno.caminho(saida[-1], fim).slice(1):
		saida.append(p)
	return saida


static func comprimento(c: PackedVector2Array) -> float:
	var m := 0.0
	for i in c.size() - 1:
		m += c[i].distance_to(c[i + 1])
	return m
