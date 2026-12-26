extends Node
## Quanto fere por segundo uma build, com o piloto a jogá-la contra cinco pessoas que nunca faltam. É a medida do teto das
## combinações de poderes: a pior não passa de 150% do meio das builds (livro/lendarios-e-ultimate.md).
##   --quais=fogueira,pior --s=90 --sementes=3 [--nivel=12] [--poder=30] [--sem=cera_nova] [--ajuste=poderes:itens/cera_nova/...]

## A pior que o simulador do livro achou, dano em cinco.
const PIOR := {"nos": ["cinza_fina", "cinza_fina", "mao_pesada", "mao_pesada", "estouro_largo", "voto_pira", "apagar", "apagar", "apagar", "sopro", "sopro", "sopro", "estilhaco", "estilhaco", "estalar", "estalar", "estilhaco_que_crava", "apagar_e_guardar",
	"olho_certo", "olho_certo", "gelo_grosso", "gelo_grosso", "oficio_de_trevas", "lasca_fina", "lasca_fina"],
	"barra": ["estalar", "sopro", "estilhaco", "apagar"], "familia": "castical_de_trevas", "elemento": "fogo",
	"poderes": ["brasa_funda", "passo_de_claustro", "estouro_em_cadeia", "cera_nova", "ferro_preso", "vento_de_volta"]}
const QUANTOS := 5
const VIDA := 420

var p: Partida
var f: Frade


func _ready() -> void:
	var op := {"quais": "", "s": "90", "sementes": "3", "nivel": "12", "poder": "30", "sem": "", "ajuste": "", "vagar": "0.5"}
	for arg in OS.get_cmdline_user_args():
		var par := arg.trim_prefix("--").split("=")
		if par.size() == 2:
			op[par[0]] = par[1]
	Ator.so_regras = true
	(load("res://testes/medir_jornada.gd") as GDScript).new()._ajustar(op["ajuste"])
	var quais: Array = Array(String(op["quais"]).split(",", false))
	if quais.is_empty():
		quais = Arvore.builds().keys() + ["pior"]
	for qual: String in quais:
		for s in int(op["sementes"]):
			await _medir(qual, s, op)
	get_tree().quit()


func _medir(qual: String, semente: int, op: Dictionary) -> void:
	seed(semente)
	p = Partida.nova({"vazia": true, "semente": semente})
	add_child(p)
	f = p.frade as Frade
	await get_tree().physics_frame
	var h := p.heroi
	h.nivel = int(op["nivel"])
	h.pontos = 60
	var b: Dictionary = PIOR if qual == "pior" else Arvore.builds()[qual]
	if qual == "pior":
		for id: String in b["nos"]:
			if not h.escrever(id):
				print("RECUSADO ", id)
		for i in 4:
			h.levar(b["barra"][i], i)
	else:
		h.pontos = 29
		h.escrever_build(qual, true)
	var arma: Dictionary = b.get("arma", b)
	var item := Itens.feita("arma", int(op["poder"]), arma["familia"], "raro")
	if arma.has("elemento"):
		item["elemento"] = arma["elemento"]
	h.equipado["arma"] = item
	for e in Itens.ENCAIXES:
		if e != "arma":
			h.equipado[e] = Itens.feita(e, int(op["poder"]), "garras_do_abismo", "raro")
	var quer: Array = b["poderes"] if qual == "pior" else Poderes.itens().keys().filter(h.serve_o_poder)
	var fora: Array = Array(String(op["sem"]).split(",", false))
	for e in Itens.ENCAIXES:
		for id: String in quer:
			if id not in fora and Poderes.cabe(id, e) and id not in h.poderes_vestidos():
				h.equipado[e] = Poderes.por(h.equipado[e], id, 0.5)
				break
	h.mudou.emit()
	f.aplicar_heroi()
	f.habilidades = h.abertas()
	f.protegido = true
	var piloto: Node = (load("res://testes/piloto.gd") as GDScript).new()
	add_child(piloto)
	piloto.call("preparar", p, "misturar", semente, 0.0, float(op["vagar"]))
	var viu := {}
	var conta := func(o_que: String, quanto := 1.0) -> void: viu[o_que] = snappedf(float(viu.get(o_que, 0.0)) + quanto, 0.1)
	var ligou: Array[Array] = [
		[Eventos.golpe_acertou, func(q: Node3D, _a: Node3D, d: int) -> void: conta.call("acerta " + ("ele" if q is Frade else "lacaio"), d)],
		[Eventos.tenebrario_soprou, func(_q: Node3D, _r: float, _e: bool) -> void: conta.call("apagou as sete")],
		[Eventos.vela_atirou, func(_d: Vector3, _e: Vector3) -> void: conta.call("vela atira")],
		[Eventos.chamas_apagadas, func(o: Array[Vector3], _q: Vector3) -> void: conta.call("apagar, pessoas", o.size())],
		[Eventos.habilidade_saiu, func(h: String, _q: Vector3) -> void: conta.call(h)]]
	for l: Array in ligou:
		(l[0] as Signal).connect(l[1])
	var vidas := {}
	var dano := 0.0
	var quedas := 0
	var tempo := 0.0
	var tipos: Array[String] = ["cepo", "restolha", "ajudante", "vizinha", "ajudante"]
	var k := 0
	while tempo < float(op["s"]):
		await get_tree().physics_frame
		tempo += 1.0 / 60.0
		for c: Variant in vidas.keys():
			var agora := (c as Campones).vida if is_instance_valid(c) else 0
			dano += maxf(float(vidas[c]) - maxf(agora, 0.0), 0.0)
			vidas[c] = agora
			if agora <= 0:
				vidas.erase(c)
				quedas += 1
		while vidas.size() < QUANTOS:
			var a := TAU * k * 0.382
			var c := p.criar_campones(tipos[k % tipos.size()], f.position + Vector3(sin(a), 0, cos(a)) * 2.6, true)
			c.vida_maxima = VIDA
			c.vida = VIDA
			vidas[c] = VIDA
			k += 1
		while p.contas() < 3:
			p.lacaios.append(p.nascer_lacaio(f.position + Vector3(1.0, 0, 1.0), f.position))
			Eventos.contas_mudaram.emit(p.contas())
	print("DANO ", JSON.stringify({"qual": qual, "s": semente, "por_s": snappedf(dano / tempo, 0.1), "quedas": quedas, "viu": viu, "poderes": h.poderes_vestidos().keys(), "caminho": h.caminho(), "gastos": h.gastos(), "barra": h.abertas(), "fez": piloto.get("contagem")}))
	for l: Array in ligou:
		(l[0] as Signal).disconnect(l[1])
	piloto.queue_free()
	p.queue_free()
	await get_tree().process_frame
	await get_tree().process_frame
