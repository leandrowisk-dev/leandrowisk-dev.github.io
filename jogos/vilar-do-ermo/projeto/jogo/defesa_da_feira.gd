class_name DefesaDaFeira
extends Defesa
## "A feira vazia": o grupo mais longe da praça espera dentro das casas de um trecho de rua. Passou do meio, saem todos.

enum Passo { ARMADA, AVISO, FORA, FEITA }

## [{t (o trecho do Preparo), bando (null = trecho falso), passo, conta, entrou (-1 ou 1), carro (ponta à espera de cair)}]
var trechos: Array[Dictionary] = []
var de_costas := 0
var cercado := 0
var _r: Dictionary = Dados.tabela("defesas")["vila_de_mercado"]
var _meio: float = float(Dados.tabela("defesas")["vila_de_mercado"]["trecho"]["comprido_m"]) / 2.0


func compor(os_quarteiroes: Array, conquistas: int, forca: int, sorte: RandomNumberGenerator, novo: Callable) -> void:
	super(os_quarteiroes, conquistas, forca, sorte, novo)
	_abrir_todos()
	trechos.clear()
	var cabem := int(por_n(_r["emboscadas_por_n"], n))
	var todos: Array = planta.defesa["trechos"]
	for q in quarteiroes.size():
		for t: Dictionary in todos:
			if t["falso"] or int(t["q"]) != q or trechos.size() >= cabem or q == 3 and n < int(_r["quarto_quarteirao_desde_n"]):
				continue
			var b: Bando = null
			for outro: Bando in quarteiroes[q]:
				if b == null or outro.posto.distance_to(Regiao.em3(planta.praca["c"])) > b.posto.distance_to(Regiao.em3(planta.praca["c"])):
					b = outro
			b.escondido = true
			b.posto = Regiao.em3(t["c"])
			b.portas = (t["portas"] as Array).map(func(p: Dictionary) -> Vector2: return p["c"])
			trechos.append({"t": t, "bando": b, "passo": Passo.ARMADA, "conta": 0.0, "entrou": -1.0, "carro": {}, "costas": false})
	# a Fornada fecha a rua com o corpo; no quarteirão de quem vem direto do Casal, só gente comum até n = 2
	if n < int(_r["quarto_quarteirao_desde_n"]) and quarteiroes.size() > 3:
		for b: Bando in quarteiroes[3]:
			b.so_comuns()
	_trazer_especiais(0, func(_b: Bando) -> bool: return true)
	var falsos := int(por_n(_r["trechos_falsos_por_n"], n))
	for t: Dictionary in todos:
		if t["falso"] and falsos > 0:
			falsos -= 1
			trechos.append({"t": t, "bando": null, "passo": Passo.FEITA, "conta": 0.0, "entrou": -1.0, "carro": {}, "costas": false})


func _abrir_todos() -> void:
	for id: String in carros.keys():
		_abrir_carro(id)
	luta.vagas_reservadas = 0


func repovoar() -> void:
	_abrir_todos()
	for e in trechos:
		if e["bando"] and (e["bando"] as Bando).fase != Bando.Fase.VENCIDO:
			e["passo"] = Passo.ARMADA
			e["carro"] = {}


func fora_do_sino(b: Bando) -> bool:
	return b.escondido


## O 4º quarteirão é o primeiro de quem vem do Casal: antes de n = 2 os refugiados vão para os outros.
func aceita_refugiado(b: Bando) -> bool:
	return n >= int(_r["refugiado_no_quarto_desde_n"]) or quarteiroes.size() <= 3 or b not in quarteiroes[3]


## Posição ao longo e de lado do trecho.
static func no_trecho(t: Dictionary, p: Vector3) -> Vector2:
	var v := Vector2(p.x, p.z) - (t["c"] as Vector2)
	return Vector2(v.dot(t["eixo"]), v.dot((t["eixo"] as Vector2).orthogonal()))


## Metros até a borda do trecho (0 = dentro).
func fora_do_trecho(t: Dictionary, p: Vector3) -> float:
	var v := no_trecho(t, p)
	return Vector2(maxf(absf(v.x) - _meio, 0.0), maxf(absf(v.y) - float(t["meia_larg"]) - 0.4, 0.0)).length()


func _alguem_saindo() -> bool:
	return trechos.any(func(e: Dictionary) -> bool: return e["passo"] in [Passo.AVISO, Passo.FORA])


func passo(delta: float) -> void:
	for e in trechos:
		if e["bando"] == null:
			continue
		var b: Bando = e["bando"]
		match e["passo"]:
			Passo.ARMADA:
				if b.fase == Bando.Fase.VENCIDO:
					e["passo"] = Passo.FEITA
				else:
					_vigiar(e)
			Passo.AVISO:
				e["conta"] += delta
				if e["conta"] >= float(_r["aviso_s"]):
					_sair(e)
			Passo.FORA:
				e["conta"] += delta
				_talvez_cair(e)
				if b.terminou_de_sair():
					luta.vagas_reservadas = 0
				if b.fase in [Bando.Fase.VENCIDO, Bando.Fase.LONGE]:
					e["passo"] = Passo.FEITA if b.fase == Bando.Fase.VENCIDO else Passo.ARMADA
					e["carro"] = {}
					luta.vagas_reservadas = 0
					for ponta: Dictionary in e["t"]["pontas"]:
						if carros.has(ponta["id"]):
							_abrir_carro(ponta["id"])
							Eventos.tranqueira_abriu.emit(ponta["id"])


func _vigiar(e: Dictionary) -> void:
	var t: Dictionary = e["t"]
	var v := no_trecho(t, _ele(t).position)
	if absf(v.x) > float(_r["trecho"]["dispara_a_m_do_meio"]):
		e["entrou"] = signf(v.x)
	if luta.acabou() or _ele(t).position.distance_to(Regiao.em3(t["c"])) > 24.0 or _alguem_saindo():
		return
	var quem: Lutador = _ele(t) if _no_meio(t, _ele(t)) else null
	for l: Lacaio in luta.lacaios:
		if quem == null and l.pronto and l.vivo() and _no_meio(t, l):
			quem = l
	if quem == null or not _ha_vagas():
		return
	e["passo"] = Passo.AVISO
	e["conta"] = 0.0
	e["costas"] = not luta.e_heroi(quem) and fora_do_trecho(t, _ele(t).position) >= float(_r["de_costas"]["venancio_fora_m"])
	luta.vagas_reservadas = int(luta.regras["limites"]["inimigos_vivos"])
	Eventos.trincos_bateram.emit(Regiao.em3(t["c"]))


func _no_meio(t: Dictionary, l: Lutador) -> bool:
	var v := no_trecho(t, l.position)
	return absf(v.x) <= float(_r["trecho"]["dispara_a_m_do_meio"]) and absf(v.y) <= float(t["meia_larg"]) + 0.4


## Quem dorme por perto dá lugar; quem já luta, não.
func _ha_vagas() -> bool:
	var livres := func() -> int: return int(luta.regras["limites"]["inimigos_vivos"]) - luta.camponeses.size()
	if livres.call() < int(_r["vagas_minimas"]):
		for q: Array in quarteiroes:
			for b: Bando in q:
				if b.fase == Bando.Fase.DORMINDO and b.posto.distance_to(luta.heroi_perto(b.posto).position) > 9.0:
					b.dormir_de_novo()
	return livres.call() >= int(_r["vagas_minimas"])


func _sair(e: Dictionary) -> void:
	var b: Bando = e["bando"]
	var t: Dictionary = e["t"]
	e["passo"] = Passo.FORA
	e["conta"] = 0.0
	# alterna os lados da rua, a começar pelas portas mais perto do meio
	var lados: Array = [[], []]
	for p: Dictionary in t["portas"]:
		(lados[int(p["lado"] > 0.0)] as Array).append(p["c"])
	var portas: Array[Vector3] = []
	for i in maxi((lados[0] as Array).size(), (lados[1] as Array).size()):
		for lado: Array in lados:
			if i < lado.size():
				portas.append(Regiao.em3(lado[i]))
	var c: Dictionary = _r["de_costas"]
	b.emboscar(portas, float(_r["sai_um_a_cada_s"]), {"por_s": c["por_s"], "vezes": c["dano_vezes"]} if e["costas"] else {})
	if e["costas"]:
		de_costas += 1
	else:
		cercado += 1
		surpreendeu = true
		if fora_do_trecho(t, _ele(t).position) <= 0.0:
			for ponta: Dictionary in t["pontas"]:
				if signf(ponta["lado"]) == e["entrou"] and ponta["pode_fechar"]:
					e["carro"] = ponta
	Eventos.emboscada_saiu.emit(e["costas"], b.posto)


## O carro só cai se ninguém está embaixo, e desiste se não abrem espaço.
func _talvez_cair(e: Dictionary) -> void:
	var ponta: Dictionary = e["carro"]
	if ponta.is_empty():
		return
	if e["conta"] > float(_r["carro"]["desiste_s"]):
		e["carro"] = {}
		return
	var folga := float(_r["carro"]["livre_m"])
	var gente := luta.herois()
	gente.append_array(luta.lacaios)
	gente.append_array(luta.camponeses)
	for l in gente:
		if l.position.distance_to(Regiao.em3(ponta["c"])) < float(ponta["larg"]) / 2.0 + folga:
			var v := no_trecho(e["t"], l.position) - Vector2(float(ponta["lado"]) * _meio, 0)
			if absf(v.x) < 0.45 + folga:
				return
	e["carro"] = {}
	_fechar_carro(carro(ponta["id"]), float(_r["carro"]["vida"]))
	Eventos.carro_caiu.emit(Regiao.em3(ponta["c"]))


## Avançar sem inimigo à vista, de frente para um trecho armado: os mortos passam do meio.
func mira(alvo: Lutador, ponto: Vector3) -> Dictionary:
	if alvo != null and is_instance_valid(alvo):
		return super(alvo, ponto)
	var r: Dictionary = _r["avancar"]
	for e in trechos:
		var f := _ele(e["t"])
		var c := Regiao.em3(e["t"]["c"])
		if e["passo"] not in [Passo.ARMADA, Passo.FEITA] or e["bando"] and (e["bando"] as Bando).fase == Bando.Fase.VENCIDO or f.position.distance_to(c) > float(r["ate_m"]):
			continue
		if f.global_basis.z.dot((c - f.position).normalized()) < float(r["cone"]):
			continue
		var eixo := Regiao.em3(e["t"]["eixo"])
		return {"alvo": null, "ponto": c - eixo * signf(no_trecho(e["t"], f.position).x) * float(r["passa_do_meio_m"])}
	return super(alvo, ponto)


## O que se vê na rua: [{t, armado, carros caídos}].
func sinais() -> Array[Dictionary]:
	var saida: Array[Dictionary] = []
	for e in trechos:
		saida.append({"t": e["t"], "armado": e["bando"] == null or e["passo"] == Passo.ARMADA})
	return saida


func frase_do_fim() -> String:
	if de_costas + cercado == 0:
		return ""
	return "%d de %d emboscadas saíram de costas" % [de_costas, de_costas + cercado]


## O herói que interessa a este trecho: o mais perto dele.
func _ele(t: Dictionary) -> Lutador:
	return luta.heroi_perto(Regiao.em3(t["c"]))
