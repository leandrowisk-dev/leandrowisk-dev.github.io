class_name Regiao
extends RefCounted
## Uma região inteira: lugares sorteados, rio, estradas, campo, locais e os pontos que a luta usa.
## Só dados e onde se pisa (`terreno`). Não desenha: quem desenha é `Blocos`, com o `Casario` e o `Chao`.
## Coordenadas em Vector2(x, z), com z = -avanço.

const BLOCO := 20.0
## Quanto do mundo aparece além da borda (a câmera vê, ninguém pisa).
const FRANJA := 26.0

enum Uso { NADA, ESTRADA, RIO, LUGAR, LOCAL, LAVOURA, MURO }

var id := ""
var nome := ""
var dados: Dictionary = {}
var tamanho := Vector2.ZERO
## Onde começa, em (x, z). O vale começa em zero; um terreno à parte, longe dele.
var origem := Vector2.ZERO
## Portas que se abrem uma vez, sem serem de nenhuma povoação: {id, c, giro, larg}.
var portas: Array[Dictionary] = []
var semente := 0
var inicio := Vector2.ZERO
var lugares: Array[Planta] = []
var locais := Locais.new()
var terreno: TerrenoMundo
## {id, larg, pontos}
var estradas: Array[Dictionary] = []
var rio := PackedVector2Array()
var rio_largura := 0.0
## {c, meia, giro, tipo}: lavrada, restolho, couves, pousio
var parcelas: Array[Dictionary] = []
## Chão de laje que não é casa: {c, meia, giro}
var pisos: Array[Dictionary] = []
var pecas: Array[Dictionary] = []
## Vector2i do bloco -> peças que nascem nele
var por_bloco: Dictionary = {}
## Peças altas, que podem tapar a câmera: `quem` = índice, também gravado na malha.
var altas: Array[Dictionary] = []
## {id, tipo, c, membros: [{c, capataz}], bau, rota}
var encontros: Array[Dictionary] = []
## Pontos marcados, sem ninguém neles: {bicho: [Vector2]}. O modelo vem do Estúdio de Personagens.
var animais: Dictionary = {}
var gente: Array[Vector2] = []
## Cruzes de quem ninguém anotou: {c, lido} fica com a atividade; aqui só o lugar.
var nomes: Array[Vector2] = []
var _s := RandomNumberGenerator.new()
var _uso := PackedByteArray()
var _manchas: Array[Rect2] = []
var _biomas: Array[String] = []
var _largo := 0
var _fundo := 0


static func criar(qual := "vale_do_ermo", outra_semente := -1) -> Regiao:
	var m := Dados.tabela("mundo")
	for d: Dictionary in m["regioes"]:
		if d["id"] == qual:
			var r := Regiao.new()
			r._montar(d, outra_semente if outra_semente >= 0 else int(m["semente_do_mundo"]))
			return r
	push_error("Região não existe: %s" % qual)
	return null


## Um lugar só, com um pouco de campo em volta (fotos e testes dos seis tipos).
static func de_tipo(tipo: String, uma_semente: int) -> Regiao:
	var t: Dictionary = Dados.tabela("mundo")["tipos_de_lugar"][tipo]
	var tam := Vector2(float(t["tamanho"][0]) + 56.0, float(t["tamanho"][1]) + 56.0)
	var meio := tam / 2.0
	var d := {"id": "so_" + tipo, "nome": t["nome"], "tamanho": [tam.x, tam.y], "inicio": {"x": meio.x, "avanco": 8.0},
		"marcos": [], "encontros": [], "estradas": [], "travessias": [], "muros_de_campo": 10,
		"manchas_de_bioma": [{"bioma": "castanhal", "x": [-30, tam.x + 30.0], "avanco": [tam.y - 24.0, tam.y + 30.0]}, {"bioma": "charneca", "x": [tam.x - 22.0, tam.x + 30.0], "avanco": [-30, tam.y]}],
		"lugares": [{"id": tipo, "nome": t["nome"], "tipo": tipo, "ordem": 0, "centro": {"x": meio.x, "avanco": meio.y}}]}
	for k: String in ["pedras_a_cada_m2", "moitas_a_cada_m2"]:
		d[k] = Dados.tabela("mundo")["regioes"][0][k]
	if t["tracado"] == "ponte_e_rua":
		(d["manchas_de_bioma"] as Array).push_front({"bioma": "varzea", "x": [-30, tam.x + 30.0], "avanco": [6, 30]})
		d["rio"] = {"largura": 10, "pontos": [[-30, 23], [tam.x + 30.0, 23]]}
		d["travessias"] = [{"id": "ponte", "tipo": "ponte", "x": meio.x, "avanco": [18, 28], "largura": 5}]
	var r := Regiao.new()
	r._montar(d, uma_semente)
	return r


func lugar(qual: String) -> Planta:
	for l in lugares:
		if l.id == qual:
			return l
	return null


func lugar_em(p: Vector2) -> Planta:
	for l in lugares:
		if l.retangulo().has_point(p):
			return l
	return null


func uso_em(p: Vector2) -> int:
	var x := floori(p.x)
	var y := floori(-p.y)
	return _uso[y * _largo + x] if x >= 0 and y >= 0 and x < _largo and y < _fundo else Uso.NADA


static func em3(c: Vector2) -> Vector3:
	return Vector3(c.x, 0.0, c.y)


## z do meio do rio neste x (INF se não há rio).
func rio_em(x: float) -> float:
	if rio.size() < 2:
		return INF
	for i in rio.size() - 1:
		if x <= rio[i + 1].x or i == rio.size() - 2:
			return lerpf(rio[i].y, rio[i + 1].y, clampf(inverse_lerp(rio[i].x, rio[i + 1].x, x), 0.0, 1.0))
	return INF


## Bioma de `locais.json` neste ponto. A fronteira treme uns metros, para não sair régua.
func paisagem_em(p: Vector2) -> String:
	var q := Vector2(p.x + 3.0 * sin(p.y * 0.13) + 2.2 * sin(p.y * 0.31 + p.x * 0.07), -p.y + 3.0 * sin(p.x * 0.11) + 2.0 * sin(p.x * 0.29 - p.y * 0.09))
	for i in _manchas.size():
		if _manchas[i].has_point(q):
			return _biomas[i]
	return "centeio"


## A paisagem desta área inteira, ou "" se houver mais do que uma. A fronteira treme no máximo 5,2 m.
func paisagem_unica(area: Rect2) -> String:
	var q := Rect2(area.position.x, -area.end.y, area.size.x, area.size.y).grow(5.3)
	for i in _manchas.size():
		if _manchas[i].encloses(q):
			return _biomas[i]
		if _manchas[i].intersects(q):
			return ""
	return "centeio"


# --- montagem ---

func _montar(d: Dictionary, a_semente: int) -> void:
	dados = d
	id = d["id"]
	nome = d["nome"]
	semente = a_semente
	_s.seed = a_semente
	tamanho = Vector2(d["tamanho"][0], d["tamanho"][1])
	_largo = ceili(tamanho.x)
	_fundo = ceili(tamanho.y)
	_uso.resize(_largo * _fundo)
	inicio = Vector2(float(d["inicio"]["x"]), -float(d["inicio"]["avanco"]))
	var campo: Dictionary = d if d.has("manchas_de_bioma") else {}
	for chave: String in Dados.tabela("locais"):
		if chave.begins_with("fatia_") and Dados.tabela("locais")[chave]["regiao"] == id:
			campo = Dados.tabela("locais")[chave]
	for m: Dictionary in campo["manchas_de_bioma"]:
		var fora := 60.0  # a mancha que toca a borda continua por ela afora
		var x0 := float(m["x"][0]) - (fora if float(m["x"][0]) <= 0.0 else 0.0)
		var y0 := float(m["avanco"][0]) - (fora if float(m["avanco"][0]) <= 0.0 else 0.0)
		var x1 := float(m["x"][1]) + (fora if float(m["x"][1]) >= tamanho.x else 0.0)
		var y1 := float(m["avanco"][1]) + (fora if float(m["avanco"][1]) >= tamanho.y else 0.0)
		_manchas.append(Rect2(x0, y0, x1 - x0, y1 - y0))
		_biomas.append(m["bioma"])
	for q: Array in campo.get("nomes", []):
		nomes.append(Vector2(float(q[0]), -float(q[1])))
	for q: Array in campo.get("gente_em_rotina", []):
		gente.append(Vector2(float(q[0]), -float(q[1])))
	for bicho: String in campo.get("espera_animal", {}):
		var onde: Array[Vector2] = []
		for q: Array in campo["espera_animal"][bicho]:
			onde.append(Vector2(float(q[0]), -float(q[1])))
		animais[bicho] = onde
	terreno = TerrenoMundo.new(tamanho)
	terreno.margem = 4.0
	for l: Dictionary in d["lugares"]:
		var c := Vector2(float(l["centro"]["x"]), -float(l["centro"]["avanco"]))
		var portas: Array[Vector2] = []
		for e: Array in l.get("entradas", []):
			portas.append(Vector2(float(e[0]), -float(e[1])) - c)
		var p := Gerador.lugar(l["tipo"], c, a_semente + int(l["ordem"]), {"id": l["id"], "nome": l["nome"], "entradas": portas})
		lugares.append(p)
		pecas.append_array(p.pecas)
		_carimbar_caixa(p.retangulo().grow(1.5), Uso.LUGAR)
	_rio()
	_estradas()
	locais.ler(id, a_semente)
	pecas.append_array(locais.pecas)
	for l in locais.lista:
		_carimbar(l["c"], float(l["raio"]) + 1.5, Uso.LOCAL)
	if not d["marcos"].is_empty():
		_mosteiro()
	for e: Dictionary in d["encontros"]:
		_carimbar(Vector2(float(e["x"]), -float(e["avanco"])), 7.0, Uso.LOCAL)
	for c in nomes:
		pecas.append({"oque": "nome", "c": c, "meia": Vector2.ONE * 0.3, "giro": _s.randf_range(0.3, 1.2), "alto": 1.0, "solido": false, "semente": _s.randi()})
		_carimbar(c, 1.6, Uso.LOCAL)
	for c in gente:
		_carimbar(c, 2.0, Uso.LOCAL)
	_lavouras()
	_vegetacao()
	_borda()
	Preparo.pecas(self)
	_separar_em_blocos()
	for p in lugares:
		for t in p.tranqueiras:
			terreno.por_tranqueira(t["id"], t["c"], Vector2(float(t["larg"]) / 2.0 + 0.1, 0.5), t["giro"])
	for l in locais.lista:
		for t: Dictionary in l["passagens"]:
			terreno.por_passagem(t["id"], t["c"], t["meia"], t["giro"])
	terreno.pronto()
	terreno.fechar_bolsoes(em3(inicio))
	Preparo.passagens(self)
	_encontros()


func _carimbar(c: Vector2, raio: float, uso: Uso) -> void:
	for y in range(maxi(floori(-c.y - raio), 0), mini(ceili(-c.y + raio), _fundo)):
		for x in range(maxi(floori(c.x - raio), 0), mini(ceili(c.x + raio), _largo)):
			if Vector2(x + 0.5, -y - 0.5).distance_squared_to(c) < raio * raio:
				_uso[y * _largo + x] = uso


func _carimbar_caixa(r: Rect2, uso: Uso) -> void:
	for y in range(maxi(floori(-r.end.y), 0), mini(ceili(-r.position.y), _fundo)):
		for x in range(maxi(floori(r.position.x), 0), mini(ceili(r.end.x), _largo)):
			_uso[y * _largo + x] = uso


func _rio() -> void:
	if not dados.has("rio"):
		return
	rio_largura = float(dados["rio"]["largura"])
	for q: Array in dados["rio"]["pontos"]:
		rio.append(Vector2(float(q[0]), -float(q[1])))
	# margem de ponta a ponta, aberta só nas travessias
	var cortes: Array = [[-40.0, -40.0]]
	for t: Dictionary in dados["travessias"]:
		cortes.append([float(t["x"]) - float(t["largura"]) / 2.0, float(t["x"]) + float(t["largura"]) / 2.0])
	cortes.sort()
	cortes.append([tamanho.x + 40.0, tamanho.x + 40.0])
	for i in cortes.size() - 1:
		var de: float = cortes[i][1]
		var ate: float = cortes[i + 1][0]
		var nos: Array[float] = [de]
		for q in rio:
			if q.x > de and q.x < ate:
				nos.append(q.x)
		nos.append(ate)
		for k in nos.size() - 1:
			var a := Vector2(nos[k], rio_em(nos[k]))
			var b := Vector2(nos[k + 1], rio_em(nos[k + 1]))
			var v := b - a
			terreno.por_caixa((a + b) / 2.0, Vector2(v.length() / 2.0, rio_largura / 2.0), -v.angle())
	for x in _largo:
		_carimbar_caixa(Rect2(x, rio_em(x) - rio_largura / 2.0 - 1.5, 1.0, rio_largura + 3.0), Uso.RIO)
	for t: Dictionary in dados["travessias"]:
		var c := Vector2(float(t["x"]), rio_em(float(t["x"])))
		pecas.append({"oque": t["id"] if t["id"] in ["passadico"] else t["tipo"], "c": c, "meia": Vector2(float(t["largura"]) / 2.0, rio_largura / 2.0), "giro": 0.0, "alto": 0.6,
			"solido": false, "semente": 33, "larga": true})


func _estradas() -> void:
	var todas: Array = (dados["estradas"] as Array).duplicate()
	if todas.is_empty():  # lugar avulso: uma estrada por entrada, até a borda
		for l in lugares:
			for e in l.entradas:
				var fora := -Vector2(sin(float(e["giro"])), cos(float(e["giro"])))
				var c: Vector2 = e["c"]
				var ate := c - fora * 40.0
				todas.append({"id": e["id"], "largura": 4, "pontos": [[c.x, -c.y], [ate.x, -ate.y]]})
	for e: Dictionary in todas:
		var nos: Array[Vector2] = []
		for q: Array in e["pontos"]:
			nos.append(Vector2(float(q[0]), -float(q[1])))
		var linha := PackedVector2Array()
		for i in nos.size() - 1:
			var antes := nos[maxi(i - 1, 0)]
			var depois := nos[mini(i + 2, nos.size() - 1)]
			var n := maxi(ceili(nos[i].distance_to(nos[i + 1]) / 4.0), 1)
			for k in n:
				linha.append(nos[i].cubic_interpolate(nos[i + 1], antes, depois, float(k) / n))
		linha.append(nos[-1])
		estradas.append({"id": e["id"], "larg": float(e["largura"]), "pontos": linha})
		for i in linha.size() - 1:
			for k in 3:
				var c := linha[i].lerp(linha[i + 1], k / 3.0)
				if uso_em(c) != Uso.LUGAR:
					_carimbar(c, float(e["largura"]) / 2.0 + 1.4, Uso.ESTRADA)


## São Romão do Ermo: o mosteiro em ruína de onde ele sai, com o marco e o ossário.
func _mosteiro() -> void:
	var o := inicio
	_carimbar(o, 19.0, Uso.LOCAL)
	var por := func(oque: String, x: float, y: float, mx: float, my: float, giro: float, alto: float, solido := true) -> void:
		pecas.append({"oque": oque, "c": o + Vector2(x, y), "meia": Vector2(mx, my), "giro": giro, "alto": alto, "solido": solido, "semente": _s.randi()})
	# nave a poente, aberta para o adro; claustro partido a norte
	por.call("lajeado", -10.5, 1.0, 4.2, 7.4, 0.0, 0.0, false)
	por.call("parede_ruina", -15.0, 1.0, 7.6, 0.45, PI / 2.0, 5.2)
	por.call("parede_ruina", -10.5, -6.8, 4.6, 0.45, 0.0, 6.2)
	por.call("parede_ruina", -6.0, -4.2, 2.6, 0.45, PI / 2.0, 3.0)
	por.call("parede_ruina", -10.8, 8.6, 4.2, 0.45, 0.0, 1.0)
	por.call("altar", -10.5, -4.9, 1.3, 0.55, 0.0, 0.95)
	for i in 3:
		por.call("coluna", -7.6, -0.4 + i * 3.0, 0.34, 0.34, 0.0, [2.9, 1.2, 0.7][i])
		por.call("coluna", -13.2, -0.4 + i * 3.0, 0.34, 0.34, 0.0, [3.2, 2.8, 1.0][i])
	por.call("arco_ruina", 7.5, -9.6, 2.2, 0.35, 0.0, 3.4, false)
	for lado: float in [-1.0, 1.0]:
		por.call("nada", 7.5 + lado * 1.9, -9.6, 0.4, 0.4, 0.0, 3.0)
	por.call("parede_ruina", 12.6, -9.6, 3.0, 0.35, 0.0, 2.2)
	por.call("ossario", 11.0, -1.0, 1.9, 1.5, -PI / 2.0, 2.3)
	por.call("marco", 3.6, -4.2, 0.45, 0.45, 0.0, 2.4)
	for i in 9:
		por.call("campa", 6.2 + 2.1 * (i % 3), 4.6 + 2.3 * floorf(i / 3.0), 0.36, 0.12, _s.randf_range(-0.2, 0.2), _s.randf_range(0.6, 1.0), false)
	por.call("arvore_seca", -3.6, -10.4, 0.35, 0.35, 0.0, 5.0)
	por.call("arvore_seca", 15.2, 7.6, 0.35, 0.35, 1.3, 4.2)
	for i in 7:
		por.call("pedra", _s.randf_range(-6.0, 0.0), _s.randf_range(8.5, 11.0), 0.4, 0.34, _s.randf_range(0, 3), 0.45, false)
	# o pátio dos ofícios: semente certa, para o resto do vale continuar igual
	var oficio: Dictionary = Dados.tabela("ouro")["mosteiro"]
	var aldara := Vector2(oficio["aldara"]["x"], oficio["aldara"]["y"])
	var rui := Vector2(oficio["rui"]["x"], oficio["rui"]["y"])
	for q: Array in [["banca", aldara + Vector2(0.1, -1.75), 1.3, 0.8, 0.0, 2.1, 5], ["barril", aldara + Vector2(1.85, -1.5), 0.32, 0.32, 0.0, 0.8, 2],
			["nada", aldara, 0.4, 0.35, 0.0, 1.7, 0], ["nada", rui, 0.4, 0.4, 0.0, 1.7, 0], ["bigorna", rui + Vector2(-1.15, 0.75), 0.45, 0.35, 0.5, 0.85, 1],
			["lenha", rui + Vector2(-0.7, -1.3), 0.5, 0.45, 0.2, 0.7, 3], ["bau", Vector2(oficio["bau"]["x"], oficio["bau"]["y"]), 0.5, 0.32, 0.0, 0.8, 4]]:
		pecas.append({"oque": q[0], "c": o + q[1], "meia": Vector2(q[2], q[3]), "giro": q[4], "alto": q[5], "solido": true, "semente": q[6]})


## Parcelas com muro de pedra solta, por todo o centeio que estiver vago.
func _lavouras() -> void:
	var muros := int(dados.get("muros_de_campo", 0))
	var celulas: Array[Vector2] = []
	for j in floori(tamanho.y / 15.5):
		for i in floori(tamanho.x / 19.5):
			celulas.append(Vector2((i + 0.5) * 19.5, -(j + 0.5) * 15.5))
	for i in celulas.size():  # em ordem sorteada, para os muros não ficarem todos num canto
		var k := _s.randi_range(i, celulas.size() - 1)
		var troca := celulas[i]
		celulas[i] = celulas[k]
		celulas[k] = troca
	for o in celulas:
		var giro := 0.3 * sin(o.x * 0.021 + 1.0) + 0.25 * sin(o.y * 0.03)
		var meia := Vector2(_s.randf_range(7.2, 8.8), _s.randf_range(5.2, 6.4))
		if paisagem_em(o) != "centeio" or not _parcela_cabe(o, meia, giro):
			continue
		var tipo: String = ["lavrada", "centeio", "restolho", "centeio", "restolho", "pousio"][_s.randi() % 6]
		parcelas.append({"c": o, "meia": meia, "giro": giro, "tipo": tipo, "semente": _s.randi()})
		_carimbar(o, minf(meia.x, meia.y) + 1.2, Uso.LAVOURA)
		var caixa := {"c": o, "giro": giro}
		if tipo in ["centeio", "restolho"]:
			_semear(caixa, meia, tipo == "centeio")
		# dois ou três lados murados, cada um com uma falha por onde se passa
		for lado in 4:
			if muros <= 0 or _s.randf() > 0.55:
				continue
			muros -= 1
			var ao_longo := lado < 2
			var comp := meia.x if ao_longo else meia.y
			var falha := _s.randf_range(-0.3, 0.3) * comp
			for t: Array in [[-comp, falha - 1.6], [falha + 1.6, comp]]:
				var meio := (float(t[0]) + float(t[1])) / 2.0
				var fora := ((meia.y if ao_longo else meia.x) + 0.7) * (1.0 if lado % 2 else -1.0)
				pecas.append({"oque": "muro_baixo", "c": Planta.para_fora(caixa, Vector2(meio, fora) if ao_longo else Vector2(fora, meio)),
					"meia": Vector2((float(t[1]) - float(t[0])) / 2.0, 0.22), "giro": giro + (0.0 if ao_longo else PI / 2.0), "alto": _s.randf_range(0.7, 0.95), "solido": true, "semente": _s.randi()})


## Centeio em pé, em fileiras; ou só o restolho e uma meda.
func _semear(caixa: Dictionary, meia: Vector2, em_pe: bool) -> void:
	var passo := Vector2(1.35, 1.5)
	for x in floori(meia.x * 2.0 / passo.x):
		for y in floori(meia.y * 2.0 / passo.y):
			if _s.randf() < (0.12 if em_pe else 0.45):
				continue
			var q := Vector2((x + 0.5) * passo.x - meia.x, (y + 0.5) * passo.y - meia.y + _s.randf_range(-0.15, 0.15))
			pecas.append({"oque": "centeio", "c": Planta.para_fora(caixa, q), "meia": Vector2.ONE * 0.5, "giro": float(caixa["giro"]) + _s.randi_range(0, 3) * PI / 2.0, "alto": _s.randf_range(0.95, 1.2) if em_pe else 0.32, "solido": false, "semente": _s.randi()})
	if not em_pe:
		for i in _s.randi_range(1, 2):
			var c := Planta.para_fora(caixa, Vector2(_s.randf_range(-0.6, 0.6) * meia.x, _s.randf_range(-0.5, 0.5) * meia.y))
			pecas.append({"oque": "meda", "c": c, "meia": Vector2.ONE * 0.95, "giro": _s.randf_range(0, 3), "alto": 1.9, "solido": true, "redondo": true, "semente": _s.randi()})


func _parcela_cabe(c: Vector2, meia: Vector2, giro: float) -> bool:
	var caixa := {"c": c, "giro": giro}
	for x in range(-4, 5):
		for y in range(-3, 4):
			var q := Planta.para_fora(caixa, Vector2(x / 4.0 * (meia.x + 1.5), y / 3.0 * (meia.y + 1.5)))
			if q.x < 9.0 or q.x > tamanho.x - 9.0 or q.y > -9.0 or q.y < 9.0 - tamanho.y or uso_em(q) != Uso.NADA:
				return false
	return true


## Árvores, pedras e moitas conforme a paisagem. O castanhal fecha; a serra é só pedra; a várzea, junco.
func _vegetacao() -> void:
	const ARVORES := {"castanhal": ["castanheiro"], "varzea": ["amieiro", "salgueiro"], "centeio": ["castanheiro", "carvalho_torto"], "charneca": ["carvalho_torto", "arvore_seca"], "serra_de_pedra": ["carvalho_torto", "arvore_seca"]}
	const MOITAS := {"castanhal": ["feto", "feto", "silva"], "varzea": ["junco", "junco", "silva"], "centeio": ["silva"], "charneca": ["urze", "urze", "urze", "giesta"], "serra_de_pedra": ["urze"]}
	var biomas: Dictionary = Dados.tabela("locais")["biomas"]
	_espalhar(4.6, func(p: String) -> float: return 1000.0 / float(biomas[p]["arvores_por_1000m2"]), func(c: Vector2, p: String) -> Dictionary:
		if p == "castanhal" and _s.randf() < 0.1:
			return {"oque": "tronco_caido", "c": c, "meia": Vector2(1.5, 0.3), "giro": _s.randf_range(0, TAU), "alto": 0.6, "solido": true, "semente": _s.randi()}
		var tam := _s.randf_range(0.8, 1.25)
		var qual: Array = ARVORES[p]
		return {"oque": qual[_s.randi() % qual.size()], "c": c, "meia": Vector2.ONE * 0.36 * tam, "giro": _s.randf_range(0, TAU), "alto": 5.0 * tam, "tam": tam, "solido": true, "redondo": true, "semente": _s.randi()})
	var pedras: Dictionary = dados["pedras_a_cada_m2"]
	_espalhar(4.4, func(p: String) -> float: return float(pedras[p]), func(c: Vector2, p: String) -> Dictionary:
		if p == "serra_de_pedra" and _s.randf() < 0.45:
			return {"oque": "degrau", "c": c, "meia": Vector2(_s.randf_range(1.6, 3.6), _s.randf_range(0.7, 1.2)), "giro": 0.35 + _s.randf_range(-0.3, 0.3), "alto": _s.randf_range(0.5, 1.7), "solido": true, "semente": _s.randi()}
		var tam := _s.randf_range(0.5, 1.0) if _s.randf() < 0.6 or p not in ["charneca", "serra_de_pedra"] else _s.randf_range(1.2, 2.2)
		return {"oque": "pedra", "c": c, "meia": Vector2(tam, tam * _s.randf_range(0.7, 0.95)), "giro": _s.randf_range(0, TAU), "alto": tam * _s.randf_range(0.8, 1.25), "solido": true, "semente": _s.randi()})
	var moitas: Dictionary = dados["moitas_a_cada_m2"]
	_espalhar(2.7, func(p: String) -> float: return float(moitas[p]), func(c: Vector2, p: String) -> Dictionary:
		var qual: Array = MOITAS[p]
		return {"oque": qual[_s.randi() % qual.size()], "c": c, "meia": Vector2.ONE * 0.6, "giro": _s.randf_range(0, TAU), "alto": _s.randf_range(0.7, 1.2), "solido": false, "semente": _s.randi()})


## Uma chance por célula de `passo` metros, conforme quantos m² cada coisa pede naquela paisagem.
func _espalhar(passo: float, metros: Callable, fazer: Callable) -> void:
	for j in floori(tamanho.y / passo):
		for i in floori(tamanho.x / passo):
			var c := Vector2((i + _s.randf_range(0.12, 0.88)) * passo, -(j + _s.randf_range(0.12, 0.88)) * passo)
			if c.x < 7.0 or c.x > tamanho.x - 7.0 or c.y > -7.0 or c.y < 7.0 - tamanho.y or uso_em(c) != Uso.NADA:
				continue
			var p := paisagem_em(c)
			if _s.randf() < passo * passo / float(metros.call(p)):
				pecas.append(fazer.call(c, p))


## Borda da região: muro de pedra e, atrás dele, mato fechado até onde a câmera vê.
func _borda() -> void:
	var t := tamanho
	var a := 2.6
	var cantos: Array[Vector2] = [Vector2(a, -a), Vector2(t.x - a, -a), Vector2(t.x - a, a - t.y), Vector2(a, a - t.y)]
	for k in 4:
		var de := cantos[k]
		var ate := cantos[(k + 1) % 4]
		var n := ceili(de.distance_to(ate) / 6.0)
		for i in n:
			var c := de.lerp(ate, (i + 0.5) / n)
			if absf(c.y - rio_em(c.x)) < rio_largura / 2.0 + 2.5:
				continue
			pecas.append({"oque": "muro_baixo", "c": c, "meia": Vector2(de.distance_to(ate) / n / 2.0 + 0.05, 0.3), "giro": 0.0 if k % 2 == 0 else PI / 2.0, "alto": _s.randf_range(0.9, 1.25), "solido": false, "semente": _s.randi()})
	var passo := 4.6
	for j in range(-6, ceili((t.y + FRANJA) / passo)):
		for i in range(-6, ceili((t.x + FRANJA) / passo)):
			var c := Vector2((i + _s.randf_range(0.15, 0.85)) * passo, -(j + _s.randf_range(0.15, 0.85)) * passo)
			if c.x > 1.2 and c.x < t.x - 1.2 and c.y < -1.2 and c.y > 1.2 - t.y or absf(c.y - rio_em(c.x)) < rio_largura / 2.0 + 2.0:
				continue
			var tam := _s.randf_range(0.9, 1.35)
			var p := paisagem_em(c)
			if p in ["charneca", "serra_de_pedra"] and _s.randf() < 0.5:
				pecas.append({"oque": "pedra", "c": c, "meia": Vector2(1.5, 1.2) * tam, "giro": _s.randf_range(0, TAU), "alto": 1.6 * tam, "solido": false, "semente": _s.randi()})
				continue
			var arvore := _s.randf() < 0.55
			pecas.append({"oque": ("amieiro" if _s.randf() < 0.3 else "castanheiro") if arvore else "mata", "c": c, "meia": Vector2.ONE * 0.35, "giro": _s.randf_range(0, TAU), "alto": 5.0 * tam if arvore else 1.9 * tam, "tam": tam, "solido": false, "semente": _s.randi()})


func _separar_em_blocos() -> void:
	for p in pecas:
		if p["solido"]:
			if p.has("redondo"):
				terreno.por_redondo(p["c"], (p["meia"] as Vector2).x)
			else:
				terreno.por_caixa(p["c"], p["meia"], p["giro"])
		if p["oque"] in ["lajeado", "eira"]:
			pisos.append(p)
		if topo_de(p) > 2.3 and p["oque"] not in ["nada", "arco", "arco_ruina", "chapeu", "marco", "sineta", "pelourinho", "cabrea", "espigueiro", "arvore_seca", "coluna"]:
			altas.append(p)
			p["quem"] = altas.size()  # 0 = ninguém
		var b := bloco_de(p["c"])
		if not por_bloco.has(b):
			por_bloco[b] = [] as Array[Dictionary]
		(por_bloco[b] as Array[Dictionary]).append(p)


## Altura do ponto mais alto da peça, com telhado.
static func topo_de(q: Dictionary) -> float:
	var alto: float = q["alto"]
	match q["oque"]:
		"casa":
			return alto + (q["meia"] as Vector2).y * 0.9 + 0.3
		"igreja":
			return alto * 1.75 + 2.0
		"capela":
			return alto + 4.0
		"torre", "muralha", "menagem":
			return alto + 1.0
	return alto


static func bloco_de(c: Vector2) -> Vector2i:
	return Vector2i(floori(c.x / BLOCO), floori(-c.y / BLOCO))


# --- pontos para a luta ---

func _encontros() -> void:
	var tipos: Dictionary = Dados.tabela("mundo")["encontros"]["tipos"]
	var i := 0
	for e: Dictionary in dados["encontros"]:
		i += 1
		var t: Dictionary = tipos[e["tipo"]]
		var c := Vector2(float(e["x"]), -float(e["avanco"]))
		var rota := PackedVector2Array()
		if t["anda_na_estrada"]:  # a ronda anda no trecho de estrada mais perto
			var melhor := INF
			for r in estradas:
				var d := Planta.ate_a_linha(c, r["pontos"])
				if d < melhor:
					melhor = d
					rota = _trecho(r["pontos"], c, 16.0)
			if rota.size() > 0:
				c = rota[rota.size() / 2]
		var tam := _s.randi_range(int(t["grupo"][0]), int(t["grupo"][1]))
		var membros: Array = []
		for q in ao_redor(c, tam):
			membros.append({"c": q, "capataz": t.get("capataz", false) and membros.is_empty()})
		encontros.append({"id": "encontro_%d" % i, "tipo": e["tipo"], "c": c, "membros": membros, "bau": t["bau"], "rota": rota})
	if not dados["encontros"].is_empty():
		_postos()


## Os outros postos do campo, até `campo.postos`: primeiro ao longo das estradas, com outro bando do outro lado, depois campo
## fora, sempre no ponto mais longe dos que já há. Sorteio próprio: o resto do vale fica como estava.
func _postos() -> void:
	var r: Dictionary = Dados.tabela("horda")["campo"]
	var s := RandomNumberGenerator.new()
	s.seed = hash([semente, "postos"])
	var marcas := terreno.alcance(em3(inicio))
	var ja: Array[Vector2] = []
	for e in encontros:
		ja.append(e["c"])
	var na_estrada: Array[Dictionary] = []
	for e in estradas:
		var linha: PackedVector2Array = e["pontos"]
		for i in range(1, linha.size() - 1):
			if _serve_de_posto(linha[i], r, marcas):
				na_estrada.append({"c": linha[i], "ao_longo": (linha[i + 1] - linha[i - 1]).normalized()})
	var no_campo: Array[Dictionary] = []
	for x in range(20, int(tamanho.x) - 20, 8):
		for y in range(20, int(tamanho.y) - 20, 8):
			var c := Vector2(x, -y) + Vector2(s.randf_range(-3, 3), s.randf_range(-3, 3))
			if uso_em(c) in [Uso.NADA, Uso.LAVOURA] and _serve_de_posto(c, r, marcas):
				no_campo.append({"c": c})
	var n := ja.size()
	for i in ja.size():  # quem ronda a estrada também tem quem o ouça do outro lado
		if encontros[i]["tipo"] == "ronda":
			var perto := _mais_perto_na_estrada(ja[i])
			_por_posto("encontro_%db" % (i + 1), _ao_lado(perto["c"], perto["ao_longo"], -float(r["do_outro_lado_m"]), float(r["adiante_m"]), marcas))
	while n < int(r["postos"]):
		var fonte := na_estrada if n - 6 < int(r["na_estrada"]) - 2 else no_campo
		var p := _o_mais_longe(fonte, ja)
		if p.is_empty() or _ate_o_mais_perto(p["c"], ja) < float(r["entre_m"]) * 0.7:
			if fonte == no_campo:
				break
			p = _o_mais_longe(no_campo, ja)
			if p.is_empty():
				break
		n += 1
		ja.append(p["c"])
		if not p.has("ao_longo"):
			_por_posto("posto_%d" % n, p["c"])
			if n % int(r["par_no_campo_a_cada"]) == 0:
				_por_posto("posto_%db" % n, _ao_lado(p["c"], Vector2.RIGHT.rotated(s.randf() * TAU), float(r["ao_lado_m"]) + float(r["do_outro_lado_m"]), 0.0, marcas))
			continue
		_por_posto("posto_%d" % n, _ao_lado(p["c"], p["ao_longo"], float(r["ao_lado_m"]), 0.0, marcas))
		_por_posto("posto_%db" % n, _ao_lado(p["c"], p["ao_longo"], -float(r["do_outro_lado_m"]), float(r["adiante_m"]), marcas))
		if n % int(r["terceiro_a_cada"]) == 0:
			_por_posto("posto_%dc" % n, _ao_lado(p["c"], p["ao_longo"], float(r["ao_lado_m"]), float(r["adiante_m"]) * 2.5, marcas))


func _por_posto(o_id: String, c: Vector2) -> void:
	if c == Vector2.INF:
		return
	var membros: Array = []
	for q in ao_redor(c, 8):
		membros.append({"c": q, "capataz": false})
	encontros.append({"id": o_id, "tipo": "posto", "c": c, "membros": membros, "bau": false, "rota": PackedVector2Array()})


func _serve_de_posto(c: Vector2, r: Dictionary, marcas: PackedByteArray) -> bool:
	if c.distance_to(inicio) < float(r["fora_do_inicio_m"]) or c.x < 18.0 or -c.y < 18.0 or c.x > tamanho.x - 18.0 or -c.y > tamanho.y - 18.0:
		return false
	if terreno.folga(em3(c)) < 1.2 or not terreno.alcancado(marcas, em3(c)):
		return false
	if not rio.is_empty() and absf(c.y - rio_em(c.x)) < rio_largura / 2.0 + 7.0:
		return false
	for l in lugares:
		if l.retangulo().grow(float(r["fora_de_lugar_m"])).has_point(c):
			return false
	for l in locais.lista:
		if c.distance_to(l["c"]) < float(l["raio"]) + float(r["fora_de_local_m"]):
			return false
	return true


## Ao lado da estrada, onde houver chão livre. INF = não há.
func _ao_lado(c: Vector2, ao_longo: Vector2, lado: float, adiante: float, marcas: PackedByteArray) -> Vector2:
	var fora := ao_longo.orthogonal()
	for mais: float in [0.0, 1.5, -1.5, 3.0]:
		for passo: float in [0.0, 2.0, -2.0, 4.0, -4.0]:
			var q := c + fora * (lado + signf(lado) * mais) + ao_longo * (adiante + passo)
			if terreno.folga(em3(q)) > 1.0 and terreno.alcancado(marcas, em3(q)) and terreno.em_reta(em3(c), em3(q)):
				return q
	return Vector2.INF


func _mais_perto_na_estrada(de: Vector2) -> Dictionary:
	var melhor := {"c": de, "ao_longo": Vector2.RIGHT}
	var menor := INF
	for e in estradas:
		var linha: PackedVector2Array = e["pontos"]
		for i in range(1, linha.size() - 1):
			if linha[i].distance_to(de) < menor:
				menor = linha[i].distance_to(de)
				melhor = {"c": linha[i], "ao_longo": (linha[i + 1] - linha[i - 1]).normalized()}
	return melhor


func _o_mais_longe(de: Array[Dictionary], ja: Array[Vector2]) -> Dictionary:
	var melhor := {}
	var maior := 0.0
	for p in de:
		var d := _ate_o_mais_perto(p["c"], ja)
		if d > maior:
			maior = d
			melhor = p
	return melhor


static func _ate_o_mais_perto(c: Vector2, ja: Array[Vector2]) -> float:
	var menor := INF
	for q in ja:
		menor = minf(menor, c.distance_to(q))
	return menor


func _trecho(linha: PackedVector2Array, perto: Vector2, meio: float) -> PackedVector2Array:
	var curva := Curve2D.new()
	for c in linha:
		curva.add_point(c)
	var s := curva.get_closest_offset(perto)
	var saida := PackedVector2Array()
	for k in 5:
		saida.append(curva.sample_baked(clampf(s + (k - 2) * meio / 2.0, 0.0, curva.get_baked_length())))
	return saida


## Lugares de pé em volta de um ponto, sem parede no meio e sem ninguém empilhado.
func ao_redor(c: Vector2, quantos: int, espaco := 1.2) -> Array[Vector2]:
	var saida: Array[Vector2] = []
	for r in 12:
		for i in 10:
			if saida.size() >= quantos:
				return saida
			var q := c + Vector2.from_angle(i * TAU / 10.0 + r * 0.4) * r * 0.9
			if terreno.livre(em3(q), 0.4) and terreno.folga(em3(q)) >= 0.42 and terreno.em_reta(em3(c), em3(q)) \
					and saida.all(func(o: Vector2) -> bool: return o.distance_to(q) >= espaco):
				saida.append(q)
	return saida


## Muda se qualquer coisa do mundo mudar.
func assinatura() -> int:
	var t := ""
	for l in lugares:
		t += str(l.assinatura())
	for p in pecas:
		t += "%s%.2f,%.2f;" % [p["oque"], p["c"].x, p["c"].y]
	return t.hash()
