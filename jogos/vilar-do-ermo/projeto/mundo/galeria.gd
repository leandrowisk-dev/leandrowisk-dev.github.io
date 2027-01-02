class_name Galeria
extends Regiao
## Uma masmorra por dentro: salas em fila, passagens e bocas, cavadas na rocha. Terreno à parte, longe do vale e com grade sua, para
## que nada dele acorde nem mude. Só dados e onde se pisa; quem desenha é `Blocos`, e a rocha é da `RochaDaGaleria`.
## Dentro, o chão é uma quadrícula de 1 m: o que não é sala, passagem ou boca é rocha.

enum Piso { ROCHA, SALA, PASSAGEM, BOCA, SAIDA }

## {n, id, nome, regra, meio_sul: Vector2, caixa: Rect2, centro: Vector3, entra: Vector3, sul: Vector2, norte: Vector2, bocas: [Vector3]}
var salas: Array[Dictionary] = []
var regra: Dictionary = {}
## Tudo o que foi cavado, para o mapa pequeno.
var aberturas: Array[Rect2] = []
## As poças de luz pintadas ({c, raio, luz, caixa}), de `TracoDaGaleria` para `LuzDaGaleria`.
var lumes: Array[Dictionary] = []
var _celulas: Dictionary = {}
var _fora := 0


## `do_vale` = o tamanho do vale: a galeria fica a leste dele, no primeiro múltiplo de um bloco.
## `como` = {ordem, espelho, listas} da partida (`SorteDaMasmorra`); vazio = como na planta.
static func cavar(qual: String, do_vale: Vector2, uma_semente := 1, como := {}) -> Galeria:
	var g := Galeria.new()
	g.regra = Dados.tabela("masmorras")[qual]
	g.id = qual
	g.nome = g.regra["nome"]
	g.semente = uma_semente
	g._s.seed = uma_semente
	var p: Dictionary = g.regra["planta"]
	g._fora = int(p["fora_m"])
	g.origem = Vector2(ceilf((do_vale.x + float(p["longe_m"])) / BLOCO) * BLOCO, 0.0)
	g.tamanho = Vector2(float(p["largura"]), float(p["fundo"])) + Vector2.ONE * g._fora * 2.0
	g.dados = {"travessias": []}
	g._cavar(p, SorteDaMasmorra.arrumar(g.regra, como))
	g._erguer(p)
	return g


## De (x, avanço) da planta para o mundo.
func _no_mundo(x: float, avanco: float) -> Vector2:
	return origem + Vector2(_fora + x, -(_fora + avanco))


## Um ponto de uma sala, a contar do meio da parede sul.
func na_sala(n: int, x: float, avanco: float) -> Vector2:
	return (salas[n]["meio_sul"] as Vector2) + Vector2(x, -avanco)


func piso_em(c: Vector2) -> int:
	return _celulas.get(_celula_de(c), Piso.ROCHA)


func _celula_de(c: Vector2) -> Vector2i:
	return Vector2i(floori(c.x - origem.x), floori(origem.y - c.y))


## A sala em que se está, ou a que vem a seguir a esta passagem. -1 = fora daqui.
func sala_em(c: Vector2) -> int:
	for s in salas:
		if c.y >= (s["caixa"] as Rect2).position.y:
			return s["n"]
	return -1


# --- a planta ---

func _cavar(p: Dictionary, arrumadas: Array[Dictionary]) -> void:
	var meio := float(p["largura"]) / 2.0
	var vao := float(p["passagem_larg"])
	var antes := 0.0
	for r in arrumadas:
		var n := salas.size()
		var de := float(r["avanco"][0])
		var ate := float(r["avanco"][1])
		var larg := float(r["largura"])
		var s := {"n": n, "id": r["id"], "nome": r["nome"], "regra": r, "meio_sul": _no_mundo(meio, de), "bocas": [] as Array[Vector3], "fogos": [] as Array[Dictionary], "feixes": [], "aguas": [], "molhados": []}
		s["caixa"] = Rect2(_no_mundo(meio - larg / 2.0, ate), Vector2(larg, ate - de))
		s["centro"] = em3((s["caixa"] as Rect2).get_center())
		s["sul"] = _no_mundo(meio + float(r["sul"]), de)
		s["entra"] = em3((s["sul"] as Vector2) + Vector2(0, -1.6))
		salas.append(s)
		_abrir(meio - larg / 2.0, de, larg, ate - de, Piso.SALA)
		_abrir(meio + float(r["sul"]) - vao / 2.0, antes, vao, de - antes, Piso.PASSAGEM if n > 0 else Piso.SAIDA)
		antes = ate
		if r.has("norte"):
			s["norte"] = _no_mundo(meio + float(r["norte"]), ate)
			portas.append({"id": "norte_%d" % n, "c": (s["norte"] as Vector2) + Vector2(0, -0.8), "giro": 0.0, "larg": vao})
		portas.append({"id": "sul_%d" % n, "c": (s["sul"] as Vector2) + Vector2(0, 0.8), "giro": 0.0, "larg": vao})
		if r["bocas"]:
			for lado: float in [-1.0, 1.0]:
				_boca(s, meio + lado * larg / 2.0, de + float(p["boca_a_m"]), lado, p)
		if not r["bocas"] and r.has("norte"):  # sem bocas suas: quem falta vem de uma na passagem, e entra pela porta norte
			var lado := -signf(float(r["norte"]))
			_boca(s, meio + float(r["norte"]) + lado * vao / 2.0, ate + 3.5, lado, p)


func _boca(s: Dictionary, x: float, avanco: float, lado: float, p: Dictionary) -> void:
	var larg := float(p["boca_larg"])
	var fundo := float(p["boca_fundo"])
	_abrir(x if lado > 0.0 else x - fundo, avanco - larg / 2.0, fundo, larg, Piso.BOCA)
	(s["bocas"] as Array[Vector3]).append(em3(_no_mundo(x + lado * (fundo - 1.4), avanco)))


func _abrir(x: float, avanco: float, larg: float, fundo: float, piso: Piso) -> void:
	aberturas.append(Rect2(_no_mundo(x, avanco + fundo), Vector2(larg, fundo)))
	for a in range(roundi(avanco), roundi(avanco + fundo)):
		for i in range(roundi(x), roundi(x + larg)):
			_celulas[Vector2i(_fora + i, _fora + a)] = piso


func _erguer(_p: Dictionary) -> void:
	terreno = TerrenoMundo.new(tamanho, origem)
	_paredes()
	for s in salas:
		_mobilar(s)
		_por_os_montes(s)
		_por_as_pipas(s)
		_por_os_fardos(s)
		_por_as_aguas(s)
		for q: Array in s["regra"].get("toneis", {}).get("onde", []):
			terreno.por_redondo(na_sala(s["n"], q[0], q[1]), float(s["regra"]["toneis"]["raio_m"]))
		_por_local(s)
	for s in salas:  # depois de tudo: o que se veste não gasta o sorteio de quem já estava
		TracoDaGaleria.vestir(self, s)
		_por_aguas(s)
	for b: Vector2i in _blocos_com_rocha():
		pecas.append({"oque": "rocha_da_galeria", "c": Vector2(b.x + 0.5, -(b.y + 0.5)) * BLOCO, "meia": Vector2.ONE * BLOCO / 2.0, "giro": 0.0, "alto": 0.05, "solido": false, "semente": semente + b.y, "bloco": b})
	inicio = Vector2(salas[0]["entra"].x, salas[0]["entra"].z)
	_separar_em_blocos()
	for t in portas:
		terreno.por_tranqueira(t["id"], t["c"], Vector2(float(t["larg"]) / 2.0, 0.6), t["giro"])
	terreno.pronto()


## A rocha em que se bate: as linhas iguais juntam-se numa caixa só.
func _paredes() -> void:
	var abertas: Dictionary = {}
	for a in int(tamanho.y) + 1:
		var agora: Dictionary = {}
		if a < int(tamanho.y):
			var de := 0
			for x in int(tamanho.x) + 1:
				var rocha := x < int(tamanho.x) and not _celulas.has(Vector2i(x, a))
				if not rocha:
					if x > de:
						agora[Vector2i(de, x)] = a
					de = x + 1
		for k: Vector2i in abertas:
			if agora.has(k):
				agora[k] = abertas[k]
			else:
				var c := origem + Vector2((k.x + k.y) / 2.0, -(int(abertas[k]) + a) / 2.0)
				terreno.por_caixa(c, Vector2(k.y - k.x, a - int(abertas[k])) / 2.0, 0.0)
		abertas = agora


## [oque, x, avanço, meia x, meia z, giro, alto, sólido?]
func _mobilar(s: Dictionary) -> void:
	for q: Array in s["regra"]["pecas"]:
		pecas.append({"oque": q[0], "c": na_sala(s["n"], q[1], q[2]), "meia": Vector2(q[3], q[4]), "giro": float(q[5]), "alto": float(q[6]),
			"solido": q.size() < 8 or int(q[7]) == 1, "semente": _s.randi()})


## Fecham o chão como uma tranqueira: partidos, passa-se por cima. Quem os desenha é `CoisasDaMasmorra`.
func _por_os_montes(s: Dictionary) -> void:
	s["montes"] = [] as Array[Dictionary]
	var r: Dictionary = s["regra"].get("montes", {})
	for q: Array in r.get("onde", []):
		var id := "monte_%d_%d" % [s["n"], (s["montes"] as Array).size()]
		var c := na_sala(s["n"], q[0], q[1])
		(s["montes"] as Array[Dictionary]).append({"id": id, "c": c, "giro": float(q[2]), "larg": r["larg"]})
		terreno.por_tranqueira(id, c, Vector2(float(r["larg"]) / 2.0, float(r["meia_funda"])), float(q[2]))


## As paradas: fecham o chão até ele as empurrar. Quem as desenha é `CoisasDaMasmorra`.
func _por_as_pipas(s: Dictionary) -> void:
	s["pipas"] = [] as Array[Dictionary]
	for q: Array in s["regra"].get("pipas", {}).get("onde", []):
		var r: Dictionary = regra["pipa"]
		var id := "pipa_%d_%d" % [s["n"], (s["pipas"] as Array).size()]
		var c := na_sala(s["n"], q[0], q[1])
		(s["pipas"] as Array[Dictionary]).append({"id": id, "c": c, "giro": float(q[2])})
		terreno.por_tranqueira(id, c, Vector2(float(r["larg"]) / 2.0, float(r["meia_funda"])), float(q[2]))


## As filas de fardos: cada troço fecha o chão por si, e é baixo, que um tiro passa-lhe por cima. Quem os desenha é `FardosAVista`.
func _por_os_fardos(s: Dictionary) -> void:
	s["fardos"] = [] as Array[Dictionary]
	for f: Dictionary in s["regra"].get("fardos", {}).get("filas", []):
		var r: Dictionary = regra["fardo"]
		var de := na_sala(s["n"], f["de"][0], f["de"][1])
		var ate := na_sala(s["n"], f["ate"][0], f["ate"][1])
		var giro := 0.0 if de == ate else -(ate - de).angle()
		var trocos: Array[Dictionary] = []
		for i in int(f["quantos"]):
			var id := "fardo_%d_%d_%d" % [s["n"], (s["fardos"] as Array).size(), i]
			var c := de.lerp(ate, i / maxf(float(f["quantos"]) - 1.0, 1.0))
			trocos.append({"id": id, "c": c, "giro": giro})
			terreno.por_tranqueira(id, c, Vector2(float(r["larg"]) / 2.0, float(r["meia_funda"])), giro)
			terreno.baixas[id] = true
		(s["fardos"] as Array[Dictionary]).append({"trocos": trocos, "candeia": int(f.get("candeia", -1)), "ponta": int(f.get("ponta", maxi(int(f.get("candeia", 0)), 0)))})


## Os tanques e as rodas. Um fundo cheio fecha o chão e é baixo, que um tiro passa-lhe por cima; a roda é um corpo que fica sempre. As
## beiras, os regos e os braseiros são pedra assente nos blocos; a água, as tábuas e as rodas são da `AguaAVista`.
func _por_as_aguas(s: Dictionary) -> void:
	s["tanques"] = [] as Array[Dictionary]
	s["rodas"] = [] as Array[Dictionary]
	var r: Dictionary = s["regra"].get("aguas", {})
	for q: Dictionary in r.get("tanques", []):
		var c: Array = q["caixa"]
		var de := na_sala(s["n"], c[0], c[3])
		var caixa := Rect2(de, na_sala(s["n"], c[2], c[1]) - de)
		var id := "tanque_%d_%d" % [s["n"], (s["tanques"] as Array).size()]
		(s["tanques"] as Array[Dictionary]).append({"id": id, "caixa": caixa, "fundo": q.get("fundo", false), "cheio": q.get("cheio", false), "atras": q.get("atras", [])})
		if q.get("fundo", false):
			terreno.por_tranqueira(id, caixa.get_center(), caixa.size / 2.0, 0.0)
			terreno.baixas[id] = true
	for q: Dictionary in r.get("comportas", []):
		var meia: Array = regra["agua"]["meia"]
		var id := "roda_%d_%d" % [s["n"], (s["rodas"] as Array).size()]
		var c := na_sala(s["n"], q["em"][0], q["em"][1])
		(s["rodas"] as Array[Dictionary]).append({"id": id, "c": c, "giro": 0.0, "leva": q["leva"]})
		terreno.por_tranqueira(id, c, Vector2(float(meia[0]), float(meia[1])), 0.0)
		terreno.baixas[id] = true
	for p: Array in s["regra"].get("braseiros", {}).get("onde", []):
		pecas.append({"oque": "da_cisterna", "que": "braseiro", "c": na_sala(s["n"], p[0], p[1]), "meia": Vector2(0.32, 0.32), "redondo": true, "giro": 0.0, "alto": 0.7, "solido": true, "semente": _s.randi()})


## Cada sala é um lugar do campo para quem desenha: chão, luz e ar.
func _por_local(s: Dictionary) -> void:
	var r: Rect2 = s["caixa"]
	var manchas: Array[Dictionary] = []
	for lado: Array in [[Vector2(r.position.x, r.get_center().y), Vector2(0.3, r.size.y / 2.0)], [Vector2(r.end.x, r.get_center().y), Vector2(0.3, r.size.y / 2.0)],
			[Vector2(r.get_center().x, r.position.y), Vector2(r.size.x / 2.0, 0.3)], [Vector2(r.get_center().x, r.end.y), Vector2(r.size.x / 2.0, 0.3)]]:
		manchas.append({"canal": 0, "c": lado[0], "meia": lado[1], "giro": 0.0, "alem": 1.5, "forca": 0.8, "redondo": false})
	for k in 7:  # o que os pés gastaram e a água que pinga
		var c := r.position + Vector2(_s.randf_range(3, r.size.x - 3), _s.randf_range(3, r.size.y - 3))
		manchas.append({"canal": 2 if k > 4 and s["id"] == "poco" else 1, "c": c, "meia": Vector2(_s.randf_range(0.5, 1.6), _s.randf_range(0.4, 1.0)), "giro": _s.randf() * PI, "alem": 1.2, "forca": 0.7, "redondo": true})
	locais.lista.append({"id": s["id"], "nome": s["nome"], "tipo": "galeria_" + String(s["id"]), "sala": s, "c": r.get_center(), "raio": 15.0, "giro": 0.0, "dono": "", "piso": "", "pontos": {}, "passagens": [], "manchas": manchas, "regra": {"ar": {"bruma": 4, "feixes": 0}}})
	if s["regra"]["piso"] == "laje":
		pisos.append({"c": r.get_center(), "meia": r.size / 2.0 - Vector2(2.2, 2.2), "giro": 0.0})


func _por_aguas(s: Dictionary) -> void:
	for l in locais.lista:
		if l["id"] == s["id"]:
			for q: Array in s["aguas"]:
				(l["manchas"] as Array).append({"canal": 2, "c": q[0], "meia": q[1], "giro": _s.randf(), "alem": 1.3, "forca": q[2], "redondo": true})
			for q: Array in s["molhados"]:
				(l["manchas"] as Array).append({"canal": 2, "c": q[0], "meia": q[1], "giro": 0.0, "alem": 0.3, "forca": q[2], "redondo": false})


func _blocos_com_rocha() -> Array[Vector2i]:
	var saida: Array[Vector2i] = []
	var de := bloco_de(origem)
	for y in range(-1, ceili(tamanho.y / BLOCO) + 1):
		for x in range(-1, ceili(tamanho.x / BLOCO) + 1):
			saida.append(de + Vector2i(x, y))
	return saida


# --- o que quem desenha pergunta ---

func paisagem_em(_p: Vector2) -> String:
	return "galeria"


func paisagem_unica(_area: Rect2) -> String:
	return "galeria"


## Debaixo da rocha não cresce nada: conta como água para quem planta.
func uso_em(p: Vector2) -> int:
	return Uso.LOCAL if piso_em(p) in [Piso.SALA, Piso.PASSAGEM] else Uso.RIO
