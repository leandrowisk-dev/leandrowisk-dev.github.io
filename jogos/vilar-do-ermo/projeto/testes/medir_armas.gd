extends CasoDeTeste
## As armas do jogo lado a lado, sem habilidades nem lacaios:
##   godot --headless --path projeto --fixed-fps 60 res://testes/medir_armas.tscn -- [--quais=baculo,varinha_de_osso:fogo] [--niveis=1,5,10] [--sementes=3] [--s=30] [--so=bancada|luta] [--ajuste=armas:varinha/mana:4] [--bando=almotace ou miliciano:brasa,vizinha]
## bancada = bonecos parados que nunca caem: um, uma fila de cinco e uma roda de cinco. luta = catorze pessoas de verdade, sorteadas em volta,, com ele parado ou a recuar
## enquanto atira; quem é de perto vai ao encontro. A vida dele é reposta a cada passo: conta-se o que perdeu.

const PODER := [[1, 10], [5, 20], [8, 30]]
const PERTO := {"pa_de_cova": 1.7, "castical_de_trevas": 2.6}
const BANDO: Array[String] = ["cepo", "restolha", "ajudante", "vizinha", "corredeira", "restolha", "ajudante", "vizinha", "cepo", "ajudante", "corredeira", "restolha", "vizinha", "ajudante"]

var p: Partida
var f: Frade
var _perdeu := 0.0
var _bando: Array[String] = BANDO.duplicate()


func _ready() -> void:
	var op := {"quais": "baculo,baculo:fogo,baculo:frio,castical_de_trevas,pa_de_cova,varinha_de_osso,varinha_de_osso:fogo,varinha_de_osso:frio", "niveis": "1,5,10", "sementes": "3", "s": "30", "so": "", "ajuste": "", "bando": ""}
	for arg in OS.get_cmdline_user_args():
		var par := arg.trim_prefix("--").split("=")
		if par.size() == 2:
			op[par[0]] = par[1]
	Ator.so_regras = true
	(load("res://testes/medir_jornada.gd") as GDScript).new()._ajustar(op["ajuste"])
	if op["bando"] != "":
		_bando.assign(String(op["bando"]).split(","))
	for nivel: String in String(op["niveis"]).split(","):
		for qual: String in String(op["quais"]).split(","):
			var x := {"arma": qual, "nivel": int(nivel)}
			if op["so"] != "luta":
				for forma: String in ["um", "fila", "roda"]:
					var soma := 0.0
					for s in int(op["sementes"]):
						soma += await _bancada(qual, int(nivel), forma, s, float(op["s"]))
					x[forma] = snappedf(soma / int(op["sementes"]), 0.1)
			if op["so"] != "bancada":
				for modo: String in ["parado", "a_recuar"]:
					var v := [0.0, 0.0]
					for s in int(op["sementes"]):
						var r: Array = await _luta(qual, int(nivel), modo, s)
						v[0] += r[0]
						v[1] += r[1]
					x[modo] = {"limpa_s": snappedf(v[0] / int(op["sementes"]), 0.1), "perde_pct": snappedf(v[1] / int(op["sementes"]), 1.0)}
			print("ARMA ", JSON.stringify(x))
	get_tree().quit()


func _abrir(qual: String, nivel: int, semente: int) -> void:
	seed(semente)
	p = Partida.nova({"vazia": true, "semente": semente})
	add_child(p)
	f = p.frade as Frade
	await get_tree().physics_frame
	var poder := 10
	for q: Array in PODER:
		poder = q[1] if nivel >= int(q[0]) else poder
	p.heroi.nivel = nivel
	for e in Itens.ENCAIXES:
		if e != "arma":
			p.heroi.equipado[e] = Itens.feita(e, poder, "couro_do_coveiro")
	var arma := Itens.feita("arma", poder, qual.get_slice(":", 0))
	if ":" in qual:
		arma["elemento"] = qual.get_slice(":", 1)
	p.heroi.equipado["arma"] = arma
	f.aplicar_heroi()
	f.habilidades.clear()
	await get_tree().physics_frame


func _fechar() -> void:
	p.queue_free()
	await get_tree().process_frame
	await get_tree().process_frame


## Dano por segundo, somado em todos.
func _bancada(qual: String, nivel: int, forma: String, semente: int, segundos: float) -> float:
	await _abrir(qual, nivel, semente)
	var longe: float = PERTO.get(qual.get_slice(":", 0), 4.0)
	var onde: Array[Vector3] = [Vector3(0, 0, -longe)]
	for i in 4:
		if forma == "fila":
			onde.append(Vector3(0, 0, -longe - 0.75 * (i + 1)))
		elif forma == "roda":
			onde.append(Vector3(cos(TAU * i / 4.0 + 0.4), 0, sin(TAU * i / 4.0 + 0.4)) * 1.0 + Vector3(0, 0, -longe - 0.9))
	var gente: Array[Campones] = []
	for v in onde:
		var c := p.criar_campones("restolha", f.position + v, true)
		c.vida_maxima = 10000000
		c.vida = 10000000
		gente.append(c)
	var base := f.position
	f.protegido = true
	f.pedir("atacar")
	f.segurando = true
	var de := 0
	for i in roundi((segundos + 3.0) * 60.0):
		if i == 180:
			de = gente.reduce(func(s: int, c: Campones) -> int: return s + c.vida, 0)
		await get_tree().physics_frame
		f.position = base
		for k in gente.size():
			gente[k].position = base + onde[k]
	var ate: int = gente.reduce(func(s: int, c: Campones) -> int: return s + c.vida, 0)
	await _fechar()
	return (de - ate) / segundos


## [segundos até caírem todos, % da vida que ele perdeu].
func _luta(qual: String, nivel: int, modo: String, semente: int) -> Array:
	await _abrir(qual, nivel, semente)
	var de_perto: bool = PERTO.has(qual.get_slice(":", 0))
	var forca := {1: 0, 5: 2}.get(nivel, 4) as int
	var gente: Array[Campones] = []
	for i in _bando.size():
		var a := -PI / 2.0 + randf_range(-1.9, 1.9)
		var c := Campones.novo(p, _bando[i].get_slice(":", 0), f.position + Vector3(cos(a), 0, sin(a)) * randf_range(6.5, 11.0), forca)
		p.receber_campones(c)
		if ":" in _bando[i]:
			c.virar_elite(Array(_bando[i].get_slice(":", 1).split("+")))
		c.lutar()
		gente.append(c)
	_perdeu = 0.0
	f.vida = f.vida_maxima
	var t := 0.0
	f.pedir("atacar")
	f.segurando = true
	while t < 180.0 and gente.any(func(c: Variant) -> bool: return is_instance_valid(c) and (c as Campones).na_luta()):
		await get_tree().physics_frame
		t += 1.0 / 60.0
		_perdeu += f.vida_maxima - f.vida  # o que saiu mesmo, com a armadura e a Guarda; os toques curam no mesmo passo
		f.vida = f.vida_maxima
		var perto: Campones = null
		for c: Variant in gente:
			if is_instance_valid(c) and (c as Campones).na_luta() and (perto == null or f.distancia(c) < f.distancia(perto)):
				perto = c
		f.direcao = Vector3.ZERO
		if perto:
			var d := (perto.position - f.position) * Vector3(1, 0, 1)
			if de_perto and d.length() > 1.6 or d.length() > 6.5:
				f.direcao = d.normalized()
			elif not de_perto and modo == "a_recuar" and d.length() < 4.5:
				f.direcao = -d.normalized().rotated(Vector3.UP, 0.35)
	var perdeu := 100.0 * _perdeu / f.vida_maxima
	await _fechar()
	return [t, perdeu]
