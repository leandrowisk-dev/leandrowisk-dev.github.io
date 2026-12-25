class_name DefesaDaPonte
extends Defesa
## "A linha da ponte": cinco fecham a boca da rua, e outra linha espera atrás.

var linhas: Array[Linha] = []
var recuou := false
var _r: Dictionary = Dados.tabela("defesas")["vila_de_ponte"]


func compor(os_quarteiroes: Array, conquistas: int, forca: int, sorte: RandomNumberGenerator, novo: Callable) -> void:
	super(os_quarteiroes, conquistas, forca, sorte, novo)
	linhas.clear()
	recuou = false
	var milicianos := int(por_n(_r["milicianos_por_n"], n))
	var um: Bando = quarteiroes[0][int(_r["linha_1"]["substitui_grupo"]) - 1]
	var dois: Bando = quarteiroes[0][int(_r["linha_2"]["usa_grupo"]) - 1]
	var tipos: Array = (_r["linha_1"]["vagas"] as Array).duplicate()
	var atras: Array = por_n(_r["segunda_fila_por_n"], n)
	var l1 := _formar(um, _r["linha_1"], tipos, milicianos >= 1, int(atras[0]))
	var l2 := _formar(dois, _r["linha_2"], dois.membros.filter(func(m: Dictionary) -> bool: return not m["de_casa"] and m["tipo"] != "capataz").map(func(m: Dictionary) -> String: return m["tipo"]).slice(0, int(_r["linha_2"]["vagas"])), milicianos >= 2, int(atras[1]))
	l1.proxima = l2
	for t in planta.tranqueiras:
		if (t["c"] as Vector2).distance_to(Vector2(l1.centro.x, l1.centro.z)) < 3.0:
			l1.lenha = t["id"]
	_trazer_especiais(1, func(_b: Bando) -> bool: return true)
	var rondam := int(por_n(_r["ronda_do_poente"]["por_n"], n))
	if rondam > 0:
		var rota := PackedVector2Array()
		for p: Array in _r["ronda_do_poente"]["rota"]:
			rota.append(Vector2(float(p[0]), -float(p[1])))
		var b: Bando = novo.call("%s_ronda" % planta.id, rota[0], (quarteiroes[2][0] as Bando).portas)
		for t in Bando.compor(sorte, rondam, forca, false, [], false):
			b.por(t, rota[0] + Vector2(0.9 * (b.membros.size() % 2), 0.9 * b.membros.size()))
		b.rota = rota
		(quarteiroes[2] as Array[Bando]).append(b)


## Refaz o posto do grupo em arco: os das vagas e o Capataz atrás. Na primeira linha ninguém sai de casa.
func _formar(b: Bando, regra: Dictionary, tipos: Array, com_miliciano: bool, no_fundo: int) -> Linha:
	if com_miliciano:
		var qual := tipos.find("cepo")
		tipos[qual if qual >= 0 else 0] = "miliciano"
	var quantas: int = regra["vagas"] if regra["vagas"] is float or regra["vagas"] is int else (regra["vagas"] as Array).size()
	var vagas: Array[Vector3] = []
	for c in Preparo.arco(regra, quantas):
		vagas.append(_livre_perto(Regiao.em3(c)))
	var de_casa := b.membros.filter(func(m: Dictionary) -> bool: return m["de_casa"]) if b == quarteiroes[0][int(_r["linha_2"]["usa_grupo"]) - 1] else ([] as Array[Dictionary])
	b.membros.clear()
	b.posto = vagas[quantas / 2]
	# menos gente que vagas: começa pelo meio
	var ordem := range(quantas)
	ordem.sort_custom(func(x: int, y: int) -> bool: return absf(x - quantas / 2) < absf(y - quantas / 2))
	if tipos.size() == quantas:
		ordem = range(quantas)
	var centro := Vector2(float(regra["centro"][0]), -float(regra["centro"][1]))
	for i in tipos.size():
		var v := vagas[ordem[i]]
		b.por(tipos[i], Vector2(v.x, v.z))
		b.membros[-1].merge({"vaga": ordem[i], "olha": centro + Vector2(0, 6)})
	b.por("capataz", centro + Vector2(0, -float(regra["raio"]) - float(regra["capataz_atras_m"])))
	b.membros[-1]["olha"] = centro
	for i in no_fundo:
		b.por("vara", centro + Vector2(0.6 - 1.2 * i, -float(regra["raio"]) - float(_r["segunda_fila_atras_m"])))
		b.membros[-1].merge({"olha": centro, "fundo": true})
	for m: Dictionary in de_casa:  # na segunda linha, os de casa tomam as vagas que abrem
		b.por(m["tipo"], Vector2(b.posto.x, b.posto.z), true)
	var l := Linha.nova(luta, b, regra, vagas)
	l.abre_por_s = float(por_n(_r["estalar_abre"]["por_s_por_n"], n))
	linhas.append(l)
	return l


func _livre_perto(p: Vector3) -> Vector3:
	var t := luta.terreno as TerrenoMundo
	if t.livre(p, 0.35):
		return p
	for r: float in [0.3, 0.6, 1.0]:
		for i in 12:
			var q := p + Vector3(r, 0, 0).rotated(Vector3.UP, TAU * i / 12.0)
			if t.livre(q, 0.35):
				return q
	return p


func passo(delta: float) -> void:
	for l in linhas:
		l.passo(delta)
	if not recuou and linhas[0].fase == Linha.Fase.DESFEITA and linhas[1].correndo.size() > 0:
		recuou = true
		surpreendeu = true
		Eventos.sino_tocou.emit(Regiao.em3(planta.quarteiroes[0]["sino"]))


func repovoar() -> void:
	recuou = false
	for l in linhas:
		l.recomecar()


## Linha e grupo solto nunca acordam juntos: só a segunda linha se junta à primeira.
func fora_do_sino(b: Bando) -> bool:
	return b in quarteiroes[0]


## A seta leva à ponte: dar a volta pelo poente é descoberta dele.
func porta_da_frente() -> Bando:
	return linhas[0].bando


func aceita_refugiado(b: Bando) -> bool:
	return b != linhas[0].bando


func vida_da_lenha(t: Dictionary) -> float:
	return float(por_n(_r["lenha_do_poente"]["por_n"], n)) if t["id"] == _r["lenha_do_poente"]["id"] else super(t)


func estouro(quem: Array[Lutador], nao_reabre_s := 0.0) -> void:
	for l in linhas:
		l.estouro(quem, nao_reabre_s)


func frase_do_fim() -> String:
	match linhas[0].abriu_por:
		"costas":
			return "A linha caiu pelas costas"
		"estalar":
			return "A linha abriu no estouro"
		"capataz":
			return "A linha ficou sem grito"
	return "A linha caiu de frente"
