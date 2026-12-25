class_name CaminhoDeEstrada
extends RefCounted
## De um lugar a outro pela estrada, e não pelo atalho do campo: quem marcha em coluna anda onde se pode esperá-la.

## Pontas de estrada a até isto da borda contam como porta do lugar.
const DA_BORDA := 12.0
## Duas estradas se encontram quando passam a até isto uma da outra.
const ENCONTRO := 4.0
## Cada metro de campo custa isto de estrada: quem marcha procura a estrada, sem dar a volta ao vale por ela.
const FORA_DA_ESTRADA := 1.5


## Da porta de `de` até `fim`, dentro de `ate`. Vazio = não há estrada.
static func entre(regiao: Regiao, de: Planta, ate: Planta, fim: Vector3) -> PackedVector3Array:
	return _ate_a_praca(regiao, _mais_curto(_malha(regiao), _portas(regiao, de), _portas(regiao, ate), Vector2.INF), fim)


## De um ponto do campo até `fim`, dentro de `ate`: corta direito até a estrada que mais encurta, e segue por ela.
static func do_campo(regiao: Regiao, de: Vector3, ate: Planta, fim: Vector3) -> PackedVector3Array:
	var malha := _malha(regiao)
	var c := _mais_curto(malha, Array(malha.get_point_ids()), _portas(regiao, ate), Vector2(de.x, de.z))
	if c.is_empty():
		return regiao.terreno.caminho(de, fim)
	var saida := regiao.terreno.caminho(de, Regiao.em3(c[0]))
	var resto := _ate_a_praca(regiao, c, fim)
	saida.append_array(resto.slice(1) if resto.size() > 1 else resto)
	return saida


## Todas as estradas numa rede só, ligadas onde se encontram.
static func _malha(regiao: Regiao) -> AStar2D:
	var malha := AStar2D.new()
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
	return malha


## As pontas de estrada que servem de porta a um lugar.
static func _portas(regiao: Regiao, l: Planta) -> Array:
	var saida := []
	var n := 0
	for e in regiao.estradas:
		var pontos: PackedVector2Array = e["pontos"]
		for i in pontos.size():
			if i in [0, pontos.size() - 1] and l.retangulo().grow(DA_BORDA).has_point(pontos[i]):
				saida.append(n)
			n += 1
	return saida


## O caminho mais curto de qualquer um a qualquer outro; com `de_fora`, conta também a ida até a estrada.
static func _mais_curto(malha: AStar2D, de: Array, ate: Array, de_fora: Vector2) -> PackedVector2Array:
	var melhor := PackedVector2Array()
	var menor := INF
	for a: int in de:
		var ida := 0.0 if de_fora == Vector2.INF else malha.get_point_position(a).distance_to(de_fora) * FORA_DA_ESTRADA
		if ida >= menor:
			continue
		for b: int in ate:
			var c := malha.get_point_path(a, b)
			if c.size() > 1 and ida + comprimento(c) < menor:
				menor = ida + comprimento(c)
				melhor = c
	return melhor


static func _ate_a_praca(regiao: Regiao, c: PackedVector2Array, fim: Vector3) -> PackedVector3Array:
	var saida := PackedVector3Array()
	for q in c:
		var p := Regiao.em3(q)
		if regiao.terreno.livre(p, 0.45):
			saida.append(p)
	if saida.is_empty():
		return saida
	# do fim da estrada à praça, por onde se passa entre as casas
	for p in regiao.terreno.caminho(saida[-1], fim).slice(1):
		saida.append(p)
	return saida


static func comprimento(c: PackedVector2Array) -> float:
	var m := 0.0
	for i in c.size() - 1:
		m += c[i].distance_to(c[i + 1])
	return m
