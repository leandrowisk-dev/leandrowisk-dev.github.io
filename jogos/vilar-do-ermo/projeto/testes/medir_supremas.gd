extends CasoDeTeste
## A Besta contra o Ofício, com o piloto a jogar a mesma luta com cada uma, sem nenhuma, e com a Besta sem ocupar lugares (o preço dos lacaios):
##   godot --headless --path projeto --fixed-fps 60 res://testes/medir_supremas.tscn -- [--niveis=6,12] [--lutas=comuns,elite,chefe] [--sementes=10] [--quais=...] [--mais=besta_larga,besta_dura] [--ajuste=classes.necromante:habilidades/ossario_aberto/dano:24]
## A Suprema está pronta no começo da luta e só sai uma vez. A vida dele é reposta a cada passo: conta-se o que perdeu.

const PODER := [[1, 10], [3, 20], [6, 25], [8, 30]]
const LUTAS := {
	"cinco": ["cepo", "restolha", "ajudante", "vizinha", "ajudante"],  # com vida para durar: conta quantos cada pisão apanha
	"comuns": ["cepo", "restolha", "ajudante", "vizinha", "ajudante", "restolha", "vizinha", "ajudante", "restolha", "vizinha", "cepo", "ajudante",
		"cepo", "restolha", "ajudante", "vizinha", "ajudante", "restolha", "vizinha", "ajudante", "restolha", "vizinha", "cepo", "ajudante"],
	"elite": ["miliciano:brasa", "vizinha", "ajudante", "restolha", "cepo", "vizinha", "ajudante", "restolha"],
	"chefe": ["CHEFE", "SEGUNDO", "vizinha", "ajudante", "restolha", "vizinha", "ajudante", "restolha"]}
const ORDEM: Array[String] = ["avancar", "estalar", "golpe_forte", "SUPREMA", "cortejo", "golpe", "erguer", "estilhaco", "estalar", "avancar"]

var p: Partida
var f: Frade
var _perdeu := 0.0
var _lugares := 3
var _no_pisao := 0.0
var _pisoes: Array[int] = []
var _inteiros := 0.0  # alvos por pisão em danos inteiros: quem fica na beira conta a parte que leva


func _ready() -> void:
	var op := {"niveis": "6,12", "lutas": "comuns,elite,chefe", "sementes": "10", "quais": "nenhuma,oficio_de_trevas,ossario_aberto,sem_preco", "mais": "", "ajuste": ""}
	for arg in OS.get_cmdline_user_args():
		var par := arg.trim_prefix("--").split("=")
		if par.size() == 2:
			op[par[0]] = par[1]
	Ator.so_regras = true
	Eventos.besta_pisou.connect(func(_c: Vector3, _r: float, _p: Vector3, n: int) -> void:
		var a: Dictionary = Arvore.regras()["area"]
		_pisoes.append(n)
		_inteiros += minf(n, float(a["cheia_ate"])) + maxf(n - float(a["cheia_ate"]), 0.0) * float(a["resto_vezes"]))
	(load("res://testes/medir_jornada.gd") as GDScript).new()._ajustar(op["ajuste"])
	_lugares = int(Dados.tabela("classes/necromante")["habilidades"]["ossario_aberto"]["lugares"])
	for nivel: String in String(op["niveis"]).split(","):
		for luta: String in String(op["lutas"]).split(","):
			for qual: String in String(op["quais"]).split(","):
				var v: Array[Array] = []
				_pisoes.clear()
				_inteiros = 0.0
				for s in int(op["sementes"]):
					v.append(await _luta(int(nivel), luta, qual, s, Array(String(op["mais"]).split(",", false))))
				var tempos := v.map(func(x: Array) -> float: return x[0])
				var media := func(i: int) -> float: return snappedf(v.reduce(func(a: float, x: Array) -> float: return a + float(x[i]), 0.0) / v.size(), 0.1)
				var m: float = media.call(0)
				var dp := sqrt(tempos.reduce(func(a: float, t: float) -> float: return a + (t - m) * (t - m), 0.0) / v.size())
				print("SUPREMA ", JSON.stringify({"nivel": int(nivel), "luta": luta, "qual": qual, "limpa_s": m, "tempos": tempos.map(func(x: float) -> float: return snappedf(x, 0.1)), "erro": snappedf(dp / sqrt(v.size()), 0.1), "perde_pct": media.call(1), "usou": media.call(2), "dela_pct": media.call(3), "perdas": v.map(func(x: Array) -> float: return snappedf(x[1], 0.1)), "por_pisao": snappedf(float(_pisoes.reduce(func(a: int, n: int) -> int: return a + n, 0)) / maxi(_pisoes.size(), 1), 0.01), "inteiros": snappedf(_inteiros / maxi(_pisoes.size(), 1), 0.01), "pisoes": snappedf(float(_pisoes.size()) / v.size(), 0.1)}))
	get_tree().quit()


func _luta(nivel: int, luta: String, qual: String, semente: int, mais: Array) -> Array:
	Dados.tabela("classes/necromante")["habilidades"]["ossario_aberto"]["lugares"] = 0 if qual == "sem_preco" else _lugares
	seed(semente)
	p = Partida.nova({"vazia": true, "semente": semente})
	add_child(p)
	f = p.frade as Frade
	await get_tree().physics_frame
	var poder := 10
	for q: Array in PODER:
		poder = q[1] if nivel >= int(q[0]) else poder
	var h := p.heroi
	h.nivel = nivel
	h.pontos = Arvore.pontos_no(nivel)
	var suprema := "ossario_aberto" if qual == "sem_preco" else qual
	for id in ORDEM + mais + ORDEM:
		if h.pontos > 0 and not (id == "SUPREMA" and suprema == "nenhuma"):
			h.escrever(suprema if id == "SUPREMA" else id)
	for e in Itens.ENCAIXES:
		h.equipado[e] = Itens.feita(e, poder, "baculo" if e == "arma" else "couro_do_coveiro", "raro")
	if semente == 0 and not mais.is_empty():
		print("ESCOLHEU ", mais.filter(h.tem), ", falta ", h.pontos)
	h.mudou.emit()
	f.aplicar_heroi()
	f.habilidades = h.abertas()
	if suprema != "nenhuma" and suprema not in f.habilidades:
		f.habilidades.append(suprema)
	p.definir_contas(h.contas())
	for i in h.contas():
		p.lacaios.append(p.nascer_lacaio(f.position + Vector3(cos(i * 1.3), 0, 1.0 + sin(i * 1.3)), f.position))
	Eventos.contas_mudaram.emit(p.contas())
	await _espera(150)
	var gente: Array[Campones] = []
	for t: String in LUTAS[luta]:
		var a := -PI / 2.0 + randf_range(-1.2, 1.2)
		var tipo: String = {"CHEFE": "estevao" if nivel < 8 else "almotace", "SEGUNDO": "constanca" if nivel < 8 else "domingos"}.get(t, t.get_slice(":", 0))
		var c := Campones.novo(p, tipo, f.position + Vector3(cos(a), 0, sin(a)) * randf_range(7.0, 12.0), 3 if nivel < 8 else 4)
		p.receber_campones(c)
		if ":" in t:
			c.virar_elite([t.get_slice(":", 1)])
		if luta == "cinco":
			c.vida_maxima *= 8
			c.vida = c.vida_maxima
		c.lutar()
		gente.append(c)
	var piloto: Node = (load("res://testes/piloto.gd") as GDScript).new()
	add_child(piloto)
	piloto.call("preparar", p, "misturar", semente, 0.65, 1.0)
	_perdeu = 0.0
	f.vida = f.vida_maxima
	_no_pisao = 0.0
	var total := 0.0
	for c in gente:
		total += c.vida_maxima
	var teto_dela := {}
	var t := 0.0
	while t < 180.0 and gente.any(func(c: Variant) -> bool: return is_instance_valid(c) and (c as Campones).vivo() and (c as Campones).na_luta()):
		await get_tree().physics_frame
		t += 1.0 / 60.0
		_perdeu += f.vida_maxima - f.vida  # o que saiu mesmo, com a armadura e a Guarda; os toques curam no mesmo passo
		f.vida = f.vida_maxima
		if p.meu.besta:
			teto_dela = p.meu.besta.teto._tirou
		elif p.meu.trevas.ativas():
			teto_dela = p.meu.trevas.teto._tirou
	for q: Variant in teto_dela.values():
		_no_pisao += float(q)
	Dados.tabela("classes/necromante")["habilidades"]["ossario_aberto"]["lugares"] = _lugares
	var perdeu := 100.0 * _perdeu / f.vida_maxima
	piloto.queue_free()
	p.queue_free()
	await _espera(2)
	return [t, perdeu, 0.0 if teto_dela.is_empty() else 1.0, 100.0 * _no_pisao / total]


func _espera(n: int) -> void:
	for i in n:
		await get_tree().physics_frame
