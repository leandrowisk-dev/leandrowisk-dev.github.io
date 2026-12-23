extends CasoDeTeste
## Regiões, lugares e locais: critérios 1 e 2 do gdd.md e 1 do mundo-vivo.md, no que cabe sem a luta.

const SEMENTES := [1348, 5, 77]

var _guardada: Regiao


func vale() -> Regiao:
	if _guardada == null:
		_guardada = Regiao.criar()
	return _guardada


func _livre_do_inicio(r: Regiao) -> PackedByteArray:
	return r.terreno.alcance(Regiao.em3(r.inicio))


func teste_o_vale_tem_5_32_e_78_casas() -> void:
	var r := vale()
	igual(r.lugares.map(func(l: Planta) -> int: return l.casas.size()), [5, 32, 78], "casas")
	igual(r.lugares.map(func(l: Planta) -> int: return l.defensores()), [14, 34, 52], "defensores")
	igual(r.lugares.map(func(l: Planta) -> int: return l.quarteiroes.size()), [1, 3, 4], "quarteirões")
	igual(r.lugares.map(func(l: Planta) -> int: return l.tranqueiras.size()), [0, 3, 3], "tranqueiras")
	igual(r.locais.lista.size(), 7, "locais")
	igual(r.locais.sem_construtor, [] as Array[String], "tipos sem construtor")


func teste_mesma_semente_mesmo_mapa() -> void:
	var a := vale().assinatura()
	igual(Regiao.criar().assinatura(), a, "assinatura")
	confere(Regiao.criar("vale_do_ermo", 9).assinatura() != a, "outra semente devia dar outro mapa")


func teste_varias_sementes_sem_lugar_inalcancavel() -> void:
	for s: int in SEMENTES:
		var r := vale() if s == 1348 else Regiao.criar("vale_do_ermo", s)
		var marcas := _livre_do_inicio(r)
		var ruins: Array = []
		for p in pontos_de(r):
			if not r.terreno.alcancado(marcas, Regiao.em3(p[1])):
				ruins.append(p)
		confere(ruins.is_empty(), "semente %d sem caminho até %s" % [s, ruins])


## Tudo o que alguém precisa alcançar: [nome, ponto].
static func pontos_de(r: Regiao) -> Array:
	var saida: Array = []
	for l in r.lugares:
		saida.append([l.id + " praça", l.praca["c"]])
		saida.append([l.id + " chefe", l.chefe["c"]])
		for g: Vector2 in l.chefe["guarda"]:
			saida.append([l.id + " guarda", g])
		for e in l.entradas:
			saida.append([e["id"], e["c"]])
		for c in l.casas:
			saida.append(["%s porta %d" % [l.id, c["id"]], Planta.porta_de(c)])
		for q in l.quarteiroes:
			saida.append(["%s baú %d" % [l.id, q["id"]], q["bau"]])
			if l.regra["sino_de_rebate"]:
				saida.append(["%s sino %d" % [l.id, q["id"]], q["sino"]])
			for g: Dictionary in q["grupos"]:
				for m: Dictionary in g["membros"]:
					saida.append([g["id"], m["c"]])
				for d: Vector2 in g["portas"]:
					saida.append([g["id"] + " porta", d])
	for e in r.encontros:
		for m: Dictionary in e["membros"]:
			saida.append([e["id"], m["c"]])
	for l in r.locais.lista:
		for nome: String in l["pontos"]:
			for c: Vector2 in l["pontos"][nome]:
				if nome not in ["dentro", "veio"]:
					saida.append([l["id"] + " " + nome, c])
	for c in r.nomes:
		saida.append(["nome", c])
	for c in r.gente:
		saida.append(["gente", c])
	for bicho: String in r.animais:
		for c: Vector2 in r.animais[bicho]:
			saida.append([bicho, c])
	return saida


func teste_tranqueira_fecha_a_vila_ate_cair() -> void:
	var r := vale()
	var marcas := r.terreno.alcance(Regiao.em3(r.inicio), true)
	for qual: String in ["vilar_do_ermo", "pedralva"]:
		confere(not r.terreno.alcancado(marcas, Regiao.em3(r.lugar(qual).praca["c"])), "%s aberta com as tranqueiras de pé" % qual)
	confere(r.terreno.alcancado(marcas, Regiao.em3(r.lugar("casal_do_souto").praca["c"])), "o casal é aberto")


func teste_grupos_e_portas() -> void:
	for l in vale().lugares:
		var capatazes := 0
		for q in l.quarteiroes:
			confere((q["bau"] as Vector2).distance_to(q["c"]) < 3.0, "baú longe do marco em " + l.id)
			for g: Dictionary in q["grupos"]:
				var n := (g["membros"] as Array).size()
				confere(n >= int(l.regra["grupo"][0]) - 1 and n <= int(l.regra["grupo"][1]), "%s com %d" % [g["id"], n])
				igual(l.quarteirao_em(g["posto"]), q["id"], "quarteirão do posto de " + g["id"])
				for d: Vector2 in g["portas"]:
					confere(d.distance_to(g["posto"]) >= 9.0, "porta de reforço perto demais em %s" % g["id"])
				for m: Dictionary in g["membros"]:
					capatazes += int(m["capataz"])
					confere(vale().terreno.livre(Regiao.em3(m["c"]), 0.3), "%s dentro de parede" % g["id"])
		igual(capatazes, int(l.regra["capatazes"]), "capatazes de " + l.id)


func teste_locais_longe_de_cidade_rio_e_estrada() -> void:
	var r := vale()
	for l in r.locais.lista:
		var c: Vector2 = l["c"]
		var raio: float = l["raio"]
		for p in r.lugares:
			var borda := p.retangulo()
			confere(c.distance_to(c.clamp(borda.position, borda.end)) > raio, "%s encosta em %s" % [l["id"], p.id])
		for e in r.estradas:
			confere(Planta.ate_a_linha(c, e["pontos"]) > raio + float(e["larg"]) / 2.0, "%s encosta na estrada %s" % [l["id"], e["id"]])
		var folga := 0.0 if (l["regra"] as Dictionary).get("encosta_no_rio", false) else raio
		confere(absf(c.y - r.rio_em(c.x)) > folga + r.rio_largura / 2.0, "%s dentro do rio" % l["id"])
		for e in r.encontros:
			confere(c.distance_to(e["c"]) > raio + 4.0, "%s encosta em %s" % [l["id"], e["id"]])


func teste_campo_com_cinco_paisagens() -> void:
	var r := vale()
	var conta := {}
	for i in 95:
		for j in 60:
			var p := r.paisagem_em(Vector2(i * 4 + 2, -j * 4 - 2))
			conta[p] = conta.get(p, 0) + 1
	igual(conta.size(), 5, "paisagens")
	for p: String in conta:
		confere(conta[p] > 5700 * 0.05, "%s só tem %d de 5700" % [p, conta[p]])


## Os outros três tipos já saem pelo mesmo código.
func teste_os_tres_tipos_que_ainda_nao_entram() -> void:
	for tipo: String in ["aldeia", "vila_murada", "cidade"]:
		var l := Gerador.lugar(tipo, Vector2(300, -300), 21)
		var r: Dictionary = l.regra
		igual(l.casas.size(), int(r["casas"]), "casas de " + tipo)
		igual(l.defensores(), int(r["defensores"]), "defensores de " + tipo)
		igual(l.tranqueiras.size(), int(r["tranqueiras"]), "tranqueiras de " + tipo)
		igual(l.quarteiroes.size(), int(r["quarteiroes"]), "quarteirões de " + tipo)


func teste_beco_tem_2_4_m() -> void:
	var l := vale().lugar("pedralva")
	var becos := l.ruas.filter(func(q: Dictionary) -> bool: return is_equal_approx(float(q["larg"]), 2.4))
	confere(becos.size() >= 3, "só %d becos" % becos.size())
	for b: Dictionary in becos:
		for c in l.casas:
			var pontos: PackedVector2Array = b["pontos"]
			for i in pontos.size() - 1:
				var meio := (pontos[i] + pontos[i + 1]) / 2.0
				confere(Planta.vao(meio, Vector2(0.9, 0.9), 0.0, c["c"], c["meia"], c["giro"]) > 0.0, "casa %d entra no beco" % c["id"])
