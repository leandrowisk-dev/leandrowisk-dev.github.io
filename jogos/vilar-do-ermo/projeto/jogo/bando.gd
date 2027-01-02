class_name Bando
extends RefCounted
## Um grupo da vila no mundo aberto. Longe, é só uma lista; perto, dorme no posto; ao perceber o Venâncio, luta.
## Quem foi deixado para trás some e volta a esperar. Só fica vencido quando todos caíram, os do posto e os das casas.

signal acordou(bando: Bando)
signal vencido(bando: Bando)

enum Fase { LONGE, DORMINDO, ACORDADO, VENCIDO }

const PESADOS: Array[String] = ["cepo", "miliciano"]

var id := ""
var luta: Luta
var posto := Vector3.ZERO
## [{c: Vector2, capataz, tipo, caiu}]
var membros: Array[Dictionary] = []
var portas: Array = []
var forca := 0
var fase := Fase.LONGE
var vivos: Array[Campones] = []
## Trecho de estrada por onde o grupo anda dormindo (ronda).
var rota := PackedVector2Array()
var acorda_a := 9.0
## Com quantos ainda de pé os das casas (ou os de trás, na estrada) começam a entrar.
var entram_com: int = int(Dados.tabela("mundo")["conquista"]["reforco_de_porta"]["entra_quando_restam"])
## Dentro das casas de um trecho de emboscada: não entra em cena, não conta e não ouve o sino.
var escondido := false
## (quanto mais longe cercam, quanto ficam um do outro), de quem já conhece o Estalar.
var espalha := Vector2.ZERO
## Evento repetido cedo demais ensina menos.
var xp_vezes := 1.0
## A regra do lugar por cima da dificuldade (`Campones.ser_do_lugar`).
var do_lugar := {}
## A que passo anda a gente deste bando, em vezes o de sempre.
var andam_vezes := 1.0
var voz: Campones
## O que o bando ainda deve pelos que já caíram; `fim` = caiu o último. Quem paga são os `Despojos`.
var conta := {"xp": 0.0, "ouro": 0.0, "peca": 0.0, "fim": false}
var _r: Dictionary = Dados.tabela("mundo")["conquista"]["bando"]
var _porta: Dictionary = Dados.tabela("mundo")["conquista"]["reforco_de_porta"]
## Quem ainda vai entrar por uma porta (índice em `membros`).
var _faltam: Array[int] = []
var _proximo := 0.0
var _avisando := 0.0
var _voz_acabou := false
var _longe: Dictionary = {}
var _passo_da_ronda := 0
var _ida := 1
## Foi chamado de longe: vem até ele, mesmo que o posto fique longe.
var _vem := false
## Acorda os bandos que estão perto e acorda com eles. Chefe e linha não.
var chama_vizinhos := true
## De que lado do herói entrou a última onda (radianos), e a quantos metros entram.
var _lado := INF
var _onda_a := 0.0
## O que uma onda deste bando muda na regra de `horda.json` (0 = nada): quantos de cada vez e de quanto em quanto tempo.
var de_cada_vez := 0
var entre_s := 0.0
## Lado por onde ninguém entra (uma parede grande): {de: Vector3, rumo: Vector3, graus}. Vazio = de todos.
var nao_vem := {}
## Quem não coube à chegada espera que os de pé desçam a esta parte do teto: a segunda leva. 0 = entra logo que haja lugar.
var segunda_leva_a := 0.0
var _leva_solta := false
## Numa sala fechada: quem falta só entra por aqui, e ninguém some nem volta a dormir por ele se afastar. Vazio = campo aberto.
var so_por: Array[Vector3] = []
var intervalo_das_bocas := 0.45
## Ninguém dorme mais longe do posto do que isto.
var raio_maximo := INF
## Emboscada saindo: {portas, i, intervalo, costas}. Vazio = entrada comum.
var _saida: Dictionary = {}


static func novo(da_luta: Luta, o_id: String, onde: Vector2, a_forca: int) -> Bando:
	var b := Bando.new()
	b.luta = da_luta
	b.id = o_id
	b.posto = Vector3(onde.x, 0, onde.y)
	b.forca = a_forca
	return b


func por(tipo: String, c: Vector2, de_casa := false) -> void:
	membros.append({"tipo": tipo, "c": c, "de_casa": de_casa, "caiu": false})


## Tipos sorteados para um grupo na força dada. Um pesado a cada quatro, no máximo um de cada tipo raro.
static func compor(sorte: RandomNumberGenerator, quantos: int, f: int, capataz: bool, so_tipos: Array = [], com_especiais := true) -> Array[String]:
	var tabela: Dictionary = Dados.tabela("rpg")["composicao_por_forca"]
	var regra: Dictionary = tabela["_por_grupo"]
	var linha := "0"
	for k: String in tabela:
		if k.is_valid_int() and int(k) <= f and int(k) >= int(linha):
			linha = k
	var saida: Array[String] = []
	if capataz and f >= int(Dados.tabela("rpg")["inimigos"]["capataz"]["desde_forca"]):
		saida.append("capataz")
	while saida.size() < quantos:
		var pesos: Dictionary = (tabela[linha] as Dictionary).duplicate()
		var pesados := saida.filter(func(t: String) -> bool: return t in PESADOS).size()
		for t: String in pesos.keys():
			var cheio: bool = t in PESADOS and pesados >= ceili(quantos / float(regra["um_pesado_a_cada"])) or t in regra["no_maximo_um"] and t in saida
			if cheio or t in regra["especiais"] or not so_tipos.is_empty() and t not in so_tipos:
				pesos.erase(t)
		saida.append(sortear_de(sorte, pesos))
	return misturar(saida, f, so_tipos) if com_especiais else saida


## Os que mudam o jeito da luta: vara, garça, fornada. Poucos por grupo.
static func especiais() -> Array:
	return Dados.tabela("rpg")["composicao_por_forca"]["_por_grupo"]["especiais"]


## Os especiais entram por cima do grupo já sorteado, com sorteio próprio: tirá-los devolve exatamente a gente de antes.
static func misturar(tipos: Array[String], f: int, so_tipos: Array = []) -> Array[String]:
	var tabela: Dictionary = Dados.tabela("rpg")["composicao_por_forca"]
	var regra: Dictionary = tabela["_por_grupo"]
	var linha := "0"
	for k: String in tabela:
		if k.is_valid_int() and int(k) <= f and int(k) >= int(linha):
			linha = k
	var sorte := RandomNumberGenerator.new()
	sorte.seed = hash([tipos, f])
	var saida := tipos.duplicate()
	var cabem := ceili(tipos.size() / float(regra["um_especial_a_cada"])) - tipos.filter(func(t: String) -> bool: return t in regra["especiais"]).size()
	for i in saida.size():
		if cabem <= 0:
			break
		if saida[i] not in regra["dao_lugar"]:
			continue
		var pesos: Dictionary = (tabela[linha] as Dictionary).duplicate()
		for t: String in pesos.keys():
			if t in regra["especiais"] and (t in saida or not so_tipos.is_empty() and t not in so_tipos):
				pesos.erase(t)
		var t := sortear_de(sorte, pesos)
		if t in regra["especiais"]:
			saida[i] = t
			cabem -= 1
	return saida


## Neste grupo não entra ninguém que mude o jeito da luta.
var so_gente_comum := false


## O mesmo, num grupo já montado: só entre quem guarda o posto solto, sem lugar marcado numa linha.
func misturar_membros() -> void:
	var soltos := membros.filter(func(m: Dictionary) -> bool: return not m["de_casa"] and not m.has("vaga") and not m.has("responde") and not m["caiu"])
	if so_gente_comum or soltos.is_empty() or membros.any(func(m: Dictionary) -> bool: return m.get("fundo", false)):
		return
	var tipos: Array[String] = []
	tipos.assign(soltos.map(func(m: Dictionary) -> String: return m["tipo"]))
	var novos := misturar(tipos, forca)
	for i in soltos.size():
		if novos[i] != tipos[i]:
			_trocar(soltos[i], novos[i])


func _trocar(m: Dictionary, tipo: String) -> void:
	if not m.has("era"):
		m["era"] = m["tipo"]
	m["tipo"] = tipo


## Garante um deste tipo entre os que guardam o posto, no lugar de um comum; cheio de especiais, no lugar de um que não
## esteja em `ficam`. Devolve se coube.
func trazer(tipo: String, ficam: Array = []) -> bool:
	if so_gente_comum or membros.any(func(m: Dictionary) -> bool: return m["tipo"] == tipo):
		return not so_gente_comum
	var regra: Dictionary = Dados.tabela("rpg")["composicao_por_forca"]["_por_grupo"]
	var outros := membros.filter(func(m: Dictionary) -> bool: return m["tipo"] in especiais())
	if outros.size() >= ceili(membros.size() / float(regra["um_especial_a_cada"])):
		for m: Dictionary in outros:
			if m["tipo"] not in ficam and not m["de_casa"]:
				_trocar(m, tipo)
				return true
		return false
	for m in membros:
		if not m["de_casa"] and not m.has("vaga") and m["tipo"] in regra["dao_lugar"]:
			_trocar(m, tipo)
			return true
	return false


## Uma pessoa deste tipo no quarteirão, no lugar de um comum, se ainda não há. Primeiro quem guarda o posto à vista, depois
## quem está nas casas, por fim quem espera na emboscada. Só troca quem não caiu nem tem vaga numa linha. Devolve se há uma.
static func garantir(tipo: String, grupos: Array) -> bool:
	var fila: Array = []
	for b: Bando in grupos:
		if b.fase != Fase.LONGE:
			continue
		for m in b.membros:
			if m["caiu"]:
				continue
			if m["tipo"] == tipo:
				return true
			if not b.so_gente_comum and not m.has("vaga") and not m.has("responde") and m["tipo"] in Dados.tabela("rpg")["composicao_por_forca"]["_por_grupo"]["dao_lugar"]:
				fila.append([int(b.escondido) * 2 + int(m["de_casa"]), b, m])
	for custo in 4:
		for p: Array in fila:
			if p[0] == custo:
				(p[1] as Bando)._trocar(p[2], tipo)
				return true
	return false


## Sem ninguém que mude o jeito da luta: volta quem estaria ali se eles não existissem. A segunda fila da linha vai embora.
func so_comuns() -> void:
	so_gente_comum = true
	for m in membros:
		if m["caiu"]:
			continue
		if m.get("fundo", false):
			m["caiu"] = true
			m["foi_para_casa"] = true
		elif m.has("era"):
			m["tipo"] = m["era"]
			m.erase("era")


# --- bandos de receita (horda.json) ---

## Uma receita que se dê nesta paisagem e nesta força.
static func sortear_receita(sorte: RandomNumberGenerator, f: int, paisagem: String) -> String:
	var pesos := {}
	var todas: Dictionary = Dados.tabela("horda")["receitas"]
	for nome: String in todas:
		if nome in ["_leia", "troca"]:
			continue
		var r: Dictionary = todas[nome]
		var onde: Array = r["onde"]
		if float(r["peso"]) > 0.0 and f >= int(r.get("desde", 0)) and (onde.is_empty() or paisagem in onde):
			pesos[nome] = r["peso"]
	return sortear_de(sorte, pesos)


## Quem vem: [{tipo, papel}]. Os lugares certos primeiro; os fracos enchem o resto. Quem ainda não aparece nesta força dá o lugar.
static func de_receita(r: Dictionary, sorte: RandomNumberGenerator, f: int, quantos := 0) -> Array[Dictionary]:
	var troca: Dictionary = Dados.tabela("horda")["receitas"]["troca"]
	var ficha: Dictionary = Dados.tabela("rpg")["inimigos"]
	if quantos == 0:
		quantos = sorte.randi_range(int(r["quantos"][0]), int(r["quantos"][1]))
	var saida: Array[Dictionary] = []
	for papel: String in ["escudo", "manda", "cura", "atira"]:
		for t: String in r.get(papel, []):
			var vale := f >= int(ficha[t].get("desde_forca", 0))
			saida.append({"tipo": t if vale else troca[papel], "papel": papel if vale else "fraco"})
	var pesos: Dictionary = (r["fraco"] as Dictionary).duplicate()
	for t: String in pesos.keys():
		if f < int(ficha[t].get("desde_forca", 0)):
			pesos.erase(t)
	while saida.size() < quantos:
		saida.append({"tipo": sortear_de(sorte, pesos), "papel": "fraco"})
	return saida


## Cada um no lugar do seu papel: escudos por fora, fracos no meio, quem atira, cura e manda por dentro.
func formar(gente: Array[Dictionary], sorte: RandomNumberGenerator) -> void:
	var papeis: Dictionary = Dados.tabela("horda")["papeis"]
	var conta := {}
	for g in gente:
		conta[g["papel"]] = int(conta.get(g["papel"], 0)) + 1
	var vez := {}
	var gira := sorte.randf() * TAU
	for g in gente:
		var papel: String = g["papel"]
		var i := int(vez.get(papel, 0))
		vez[papel] = i + 1
		var longe := float(papeis[papel]["raio_m"]) * (1.0 if i % 2 == 0 or papel == "escudo" else 0.72)
		longe = minf(longe, raio_maximo)
		var c := Vector2(posto.x, posto.z) + Vector2(longe, 0).rotated(gira + TAU * i / float(conta[papel]))
		var q := Vector3(c.x, 0, c.y)
		var t := luta.terreno as TerrenoMundo
		if not t.livre(q, 0.45) or not t.em_reta(posto, q):
			c = _lugar_no_grupo(sorte, 0.95)
		por(g["tipo"], c)
		membros[-1]["papel"] = papel


## Cabe aqui uma elite? Linha, emboscada e quem só tem gente comum, não.
func aceita_elite() -> bool:
	return not escondido and not so_gente_comum and not membros.is_empty() and not membros.any(func(m: Dictionary) -> bool: return m.has("vaga") or m["caiu"])


## O papel de quem não veio de uma receita sai do tipo.
static func _papel_de(m: Dictionary) -> String:
	return m.get("papel", "escudo" if m["tipo"] in PESADOS else "fraco")


## Um deles passa a mandar, com estes poderes; os outros herdam-nos fracos, um em cada tantos.
func trazer_elite(poderes: Array[String]) -> void:
	var quem := -1
	for papel: String in Dados.tabela("elites")["chefia"]["papeis"]:
		for i in membros.size():
			if quem < 0 and _papel_de(membros[i]) == papel and not membros[i]["de_casa"] and membros[i]["tipo"] not in especiais() and membros[i]["tipo"] != "capataz":
				quem = i
	if quem < 0:
		return
	membros[quem]["elite"] = poderes
	var n := 0
	for i in membros.size():
		if i == quem or membros[i]["tipo"] == "capataz":
			continue
		n += 1
		membros[i]["sequito"] = poderes.filter(func(p: String) -> bool:
			var s: Dictionary = Dados.tabela("elites")["poderes"][p].get("sequito", {})
			return not s.is_empty() and n % int(s["um_em"]) == 0)


## Mais gente, o mesmo prêmio: os comuns valem juntos o que valiam `quantos`.
func repartir_o_premio(quantos: float) -> void:
	var comuns := membros.filter(func(m: Dictionary) -> bool: return m["tipo"] != "capataz" and not m.has("elite")).size()
	for m in membros:
		if m["tipo"] != "capataz" and not m.has("elite"):
			m["premio_vezes"] = minf(quantos / maxi(comuns, 1), 1.0)


## O enxame: gente fraca que engrossa o grupo já montado, para um golpe bem dado limpar vários. Tem sorteio próprio, e o
## prêmio dos comuns é repartido por todos: mais gente, a mesma experiência e o mesmo ouro. Linha e emboscada não crescem.
func engrossar(conquistas: int) -> void:
	var regra: Dictionary = Dados.tabela("rpg")["composicao_por_forca"]["_por_grupo"]["enxame"]
	if not regra["ligada"] or escondido or membros.is_empty() or membros.any(func(m: Dictionary) -> bool: return m.has("vaga") or m["caiu"]):
		return
	var sorte := RandomNumberGenerator.new()
	sorte.seed = hash([id, forca, membros.size()])
	var comuns := membros.filter(func(m: Dictionary) -> bool: return m["tipo"] != "capataz").size()
	var a_mais := int(Defesa.por_n(regra["ate_por_n"], conquistas)) - membros.size()
	for i in a_mais:
		por(sortear_de(sorte, regra["tipos"]), _lugar_no_grupo(sorte, float(regra["entre_eles_m"])))
	if a_mais > 0:
		for m in membros:
			if m["tipo"] != "capataz":
				m["premio_vezes"] = comuns / float(comuns + a_mais)


## Ao lado de alguém do posto, sem encostar em ninguém nem na parede.
func _lugar_no_grupo(sorte: RandomNumberGenerator, folga: float) -> Vector2:
	var postos := membros.filter(func(m: Dictionary) -> bool: return not m["de_casa"])
	var t := luta.terreno as TerrenoMundo
	for k in 40:
		var de: Vector2 = Vector2(posto.x, posto.z) if postos.is_empty() else postos[sorte.randi() % postos.size()]["c"]
		var q := de + Vector2(folga * (1.05 + 0.03 * k), 0).rotated(sorte.randf() * TAU)
		if t.livre(Vector3(q.x, 0, q.y), 0.45) and q.distance_to(Vector2(posto.x, posto.z)) <= raio_maximo and t.em_reta(posto, Vector3(q.x, 0, q.y)) \
				and postos.all(func(m: Dictionary) -> bool: return (m["c"] as Vector2).distance_to(q) >= folga):
			return q
	return Vector2(posto.x, posto.z)


## Gente armada que vem de `de_m` metros à volta de `centro`. Quem chama acorda-os.
static func vindo_de(da_luta: Luta, o_id: String, centro: Vector3, a_forca: int, tipos: Array[String], de_m: float, sorte: RandomNumberGenerator) -> Bando:
	var b := Bando.novo(da_luta, o_id, Vector2(centro.x, centro.z), a_forca)
	b.entram_com = tipos.size()
	for t in tipos:
		var onde := centro
		for k in 14:
			onde = centro + Vector3(de_m, 0, 0).rotated(Vector3.UP, sorte.randf_range(0, TAU))
			if (da_luta.terreno as TerrenoMundo).livre(onde, 0.45) and (da_luta.terreno as TerrenoMundo).folga(onde) > 0.45:
				break
		b.por(t, Vector2(onde.x, onde.z))
	return b


static func sortear_de(sorte: RandomNumberGenerator, pesos: Dictionary) -> String:
	var total := 0.0
	for t: String in pesos:
		total += float(pesos[t])
	var x := sorte.randf() * total
	for t: String in pesos:
		x -= float(pesos[t])
		if x <= 0.0:
			return t
	return pesos.keys()[-1]


func restam() -> int:
	return membros.filter(func(m: Dictionary) -> bool: return not m["caiu"]).size()


## Os tipos de quem ainda não caiu.
func de_pe() -> Array[String]:
	var saida: Array[String] = []
	for m in membros:
		if not m["caiu"]:
			saida.append(m["tipo"])
	return saida


func passo(delta: float, sem_luta: float) -> void:
	match fase:
		Fase.LONGE:
			_talvez_entrar(sem_luta)
		Fase.DORMINDO:
			_dormir()
		Fase.ACORDADO:
			_lutar(delta)


# --- entrar e sair de cena ---

func _do_posto() -> Array[int]:
	var saida: Array[int] = []
	for i in membros.size():
		if not membros[i]["caiu"] and not membros[i]["de_casa"]:
			saida.append(i)
	return saida


func _de_casa() -> Array[int]:
	var saida: Array[int] = []
	for i in membros.size():
		if not membros[i]["caiu"] and membros[i]["de_casa"]:
			saida.append(i)
	return saida


func _talvez_entrar(sem_luta: float) -> void:
	var d := luta.heroi_perto(posto).position.distance_to(posto)
	if not so_por.is_empty() or escondido or d > float(_r["monta_a"]):
		return
	var quem := _do_posto()
	if quem.is_empty():  # do posto não sobrou ninguém: os de casa saem quando ele chega
		if d < acorda_a:
			despertar()
	elif d > float(_r["a_vista"]):
		var cabem := luta.teto_de_vivos() - luta.camponeses.size() - luta.vagas_reservadas
		if cabem < mini(quem.size(), int(_r["aparece_com"])):
			return  # sem lugar para um grupo: ficam em casa
		_faltam = quem.slice(cabem)  # os que não couberam chegam na luta, conforme há vaga
		for i in quem.slice(0, cabem):
			_por_em_cena(i, Vector3(membros[i]["c"].x, 0, membros[i]["c"].y))
		fase = Fase.DORMINDO
	elif sem_luta >= float(_r["respiro_s"]):
		despertar()  # já à vista: não aparece do nada, sai de casa, um a um conforme há vaga


## Já no posto, sem esperar a distância (o primeiro encontro do jogo e os testes).
## Com um limite, os outros chegam na luta, conforme há vaga.
func montar(ate := 1000) -> void:
	var quem := _do_posto()
	_faltam = quem.slice(ate)
	for i in quem.slice(0, ate):
		_por_em_cena(i, Vector3(membros[i]["c"].x, 0, membros[i]["c"].y))
	fase = Fase.DORMINDO


## Acorda onde estiver. Quem não está em cena vem do posto, se ninguém o vê nascer, ou de uma porta.
func despertar(vem := false) -> void:
	if fase in [Fase.ACORDADO, Fase.VENCIDO] or escondido:
		return
	_vem = vem
	if fase == Fase.DORMINDO:
		perceber()
		return
	_faltam = _do_posto()
	_faltam.append_array(_de_casa())
	fase = Fase.ACORDADO
	_voz_acabou = true
	acordou.emit(self)


## Todos os que restam saem pelas portas dadas, um a cada `intervalo`. `costas` = {por_s, vezes}: saem sem ver o Venâncio.
func emboscar(por_onde: Array[Vector3], intervalo: float, costas: Dictionary) -> void:
	_faltam = _do_posto()
	_faltam.append_array(_de_casa())
	_saida = {"portas": por_onde, "i": 0, "intervalo": intervalo, "costas": costas}
	_proximo = 0.0
	fase = Fase.ACORDADO
	_voz_acabou = true
	acordou.emit(self)


func terminou_de_sair() -> bool:
	return _saida.is_empty()


## Alguém deste tipo entra já por uma porta: um dos de casa, se houver. `null` = não há por onde.
func chamar_da_porta(tipo: String) -> Campones:
	var i := -1
	for k in _faltam:
		if membros[k]["de_casa"] and (i < 0 or membros[k]["tipo"] == tipo):
			i = k
	if i < 0:
		por(tipo, Vector2(posto.x, posto.z), true)
		i = membros.size() - 1
		_faltam.append(i)
	var onde := _por_onde_entra(i)
	if onde == Vector3.INF:
		return null
	membros[i]["tipo"] = tipo
	_faltam.erase(i)
	var c := _por_em_cena(i, onde)
	c.lutar()
	return c


func _por_em_cena(i: int, onde: Vector3) -> Campones:
	var m := membros[i]
	var c := Campones.novo(luta, m["tipo"], onde, forca)
	c.set_meta("lugar_no_bando", i)
	c.set_meta("do_bando", id)
	c.sem_premio = m.get("sem_premio", false)
	c.premio_vezes = float(m.get("premio_vezes", 1.0))
	c.conta = conta
	c.xp_vezes = float(m.get("xp_vezes", 1.0)) * xp_vezes
	if m.has("elite"):
		c.virar_elite(m["elite"])
	if m.has("vida_vezes"):
		c.engrossar(float(m["vida_vezes"]))
	if not do_lugar.is_empty():
		c.ser_do_lugar(do_lugar)
	if andam_vezes != 1.0:
		c.apressar(andam_vezes)
	c.sequito_de.assign(m.get("sequito", []))
	if espalha != Vector2.ZERO:
		c.espalhar(espalha.x, espalha.y)
	c.caiu.connect(_caiu)
	c.percebeu.connect(func() -> void: perceber(true))
	c.terminou_o_aviso.connect(_todos_lutam)
	if voz == null or m["tipo"] == "capataz" or c.ficha.get("chefe", false):
		voz = c
	vivos.append(c)
	luta.receber_campones(c)
	if m.has("pausa_vezes"):
		_enfurecer(c, m)
	if m.has("olha"):
		c.olhar_para(Vector3(m["olha"].x, 0, m["olha"].y))
		return c
	c.olhar_para(onde + Vector3.FORWARD.rotated(Vector3.UP, luta.sorte.randf_range(0, TAU)) if fase == Fase.LONGE else luta.heroi_perto(posto).position)
	return c


func _tirar_de_cena(c: Campones) -> void:
	vivos.erase(c)
	luta.vez.soltar(c)
	luta.camponeses.erase(c)
	c.queue_free()


## Todos somem; quem já caiu continua caído.
func dormir_de_novo() -> void:
	for c in vivos.duplicate():
		_tirar_de_cena(c)
	voz = null
	_faltam.clear()
	_longe.clear()
	_voz_acabou = false
	_leva_solta = false
	_avisando = 0.0
	_vem = false
	_lado = INF
	_saida = {}
	if fase != Fase.VENCIDO:
		fase = Fase.LONGE


## Morte do Venâncio: o quarteirão inteiro volta.
func repovoar() -> void:
	conta.merge({"xp": 0.0, "ouro": 0.0, "peca": 0.0, "fim": false}, true)
	fase = Fase.LONGE
	dormir_de_novo()
	for m in membros:
		m["caiu"] = m.has("foi_para_casa")
		m.erase("pausa_vezes")


func dar_por_vencido() -> void:
	dormir_de_novo()
	for m in membros:
		m["caiu"] = true
	fase = Fase.VENCIDO


# --- dormindo ---

func _dormir() -> void:
	var perto := INF
	for c in vivos:
		c.voz = voz
		perto = minf(perto, c.distancia(luta.heroi_perto(posto)))
	if perto > float(_r["some_a"]) and so_por.is_empty():
		dormir_de_novo()
	elif perto < acorda_a and not luta.acabou():
		perceber()
	elif not rota.is_empty():
		_rondar()


func _rondar() -> void:
	var alvo := Vector3(rota[_passo_da_ronda].x, 0, rota[_passo_da_ronda].y)
	for i in vivos.size():
		vivos[i].passeio = luta.terreno.limitar(alvo, alvo + Vector3(0.9 * (i % 2), 0, 1.0 * i), 0.3)
	if voz and voz.position.distance_to(voz.passeio) < 0.6:
		if _passo_da_ronda + _ida < 0 or _passo_da_ronda + _ida >= rota.size():
			_ida = -_ida
		_passo_da_ronda += _ida


# --- acordado ---

## Um avisa, os outros viram para o Venâncio e já vão. `ferido` = um deles levou golpe ou tiro: ninguém para para avisar, vêm todos.
func perceber(ferido := false) -> void:
	if fase != Fase.DORMINDO:
		return
	fase = Fase.ACORDADO
	Eventos.grupo_percebeu.emit(id)
	_faltam.append_array(_de_casa())
	for c in vivos:
		c.ouvir()
	if not ferido and voz and voz.vivo() and voz.estado == Campones.Estado.OUVE:
		voz.avisar()
	else:
		_todos_lutam()
	acordou.emit(self)


func _todos_lutam() -> void:
	_voz_acabou = true
	for c in vivos:
		c.lutar()


func _lutar(delta: float) -> void:
	var so_um := vivos.size() == 1 and _faltam.is_empty()
	for c in vivos:
		c.sozinho = so_um
		c.voz = voz if is_instance_valid(voz) else null
	if not _voz_acabou:
		_avisando += delta
		if voz == null or not is_instance_valid(voz) or voz.estado not in [Campones.Estado.OUVE, Campones.Estado.AVISA]:
			_todos_lutam()
		elif _avisando >= float(luta.regras["medo"]["aviso_basta_s"]):
			_voz_acabou = true
			for c in vivos:
				if c != voz:
					c.lutar()
	if so_por.is_empty():
		_ver_quem_ficou_longe(delta)
	elif _saida.is_empty() and not _faltam.is_empty():
		_saida = {"portas": so_por, "i": luta.sorte.randi() % so_por.size(), "intervalo": intervalo_das_bocas, "costas": {}}
	_proximo -= delta
	if not _saida.is_empty():
		_sair_das_casas()
		return
	if _faltam.is_empty() or _proximo > 0.0 or not luta.ha_vaga() or luta.acabou():
		return
	# os do posto que ainda não vieram entram logo; os de casa, quando o grupo afina
	if membros[_faltam[0]]["de_casa"] and vivos.size() > entram_com:
		return
	if segunda_leva_a > 0.0 and not _leva_solta:
		if luta.camponeses.size() > luta.teto_de_vivos() * segunda_leva_a:
			return
		_leva_solta = true  # daqui em diante vêm todos
	if portas.is_empty() and _faltam.size() > 1:
		_entrar_em_onda()
		return
	var onde := _por_onde_entra(_faltam[0])
	if onde != Vector3.INF:
		_proximo = float(_porta["intervalo_s"])
		_por_em_cena(_faltam.pop_front(), onde).lutar()


## Ouve um vizinho e acorda por ele? Quem está numa linha tem quem o mande.
func ouve_vizinhos() -> bool:
	return chama_vizinhos and not escondido and fase in [Fase.DORMINDO, Fase.LONGE] and not membros.any(func(m: Dictionary) -> bool: return m.has("vaga"))


## A primeira onda vem deste lado do herói, desta distância.
func onda_de(lado: float, metros: float) -> void:
	_lado = lado - deg_to_rad(float(Dados.tabela("horda")["ondas"]["outro_lado_graus"]))
	_onda_a = metros


## O lado da onda que vem a seguir a esta, para o próximo bando continuar a volta.
func proximo_lado() -> float:
	return _lado + volta_da_onda()


static func volta_da_onda() -> float:
	return deg_to_rad(float(Dados.tabela("horda")["ondas"]["outro_lado_graus"]))


## Quantos ainda não entraram, e quanto falta para os próximos. Quem junta bandos uns atrás dos outros é que manda esperar.
func por_entrar() -> int:
	return _faltam.size()


## O mesmo, só de um tipo.
func faltam_entrar_de(tipo: String) -> int:
	return _faltam.filter(func(i: int) -> bool: return membros[i]["tipo"] == tipo).size()


func falta_para_entrar() -> float:
	return maxf(_proximo, 0.0)


func esperar(segundos: float) -> void:
	_proximo = segundos


func _lado_fechado(q: Vector3) -> bool:
	return not nao_vem.is_empty() and rad_to_deg((q - (nao_vem["de"] as Vector3)).angle_to(nao_vem["rumo"])) < float(nao_vem["graus"]) / 2.0


## Vários juntos, de fora da tela, cada vez de outro lado. Espera até caberem todos.
func _entrar_em_onda() -> void:
	var r: Dictionary = Dados.tabela("horda")["ondas"]
	var de := luta.heroi_perto(posto).position
	var n := mini(de_cada_vez if de_cada_vez > 0 else int(r["de_cada_vez"]), _faltam.size())
	if luta.teto_de_vivos() - luta.camponeses.size() < n:
		return
	if _lado == INF:
		_lado = Vector3.FORWARD.signed_angle_to((posto - de).normalized(), Vector3.UP) if posto.distance_to(de) > 0.5 else 0.0
	var t := luta.terreno as TerrenoMundo
	var longe := _onda_a if _onda_a > 0.0 else float(r["chega_a_m"])
	var centro := Vector3.INF
	var lado := _lado + deg_to_rad(float(r["outro_lado_graus"]))
	for k in 9:  # parede desse lado: o mais perto dele, para um e para o outro
		var tenta := lado + deg_to_rad(20.0) * ceilf(k / 2.0) * (1.0 if k % 2 else -1.0)
		var q := de + Vector3.FORWARD.rotated(Vector3.UP, tenta) * longe
		if not _lado_fechado(q) and t.livre(q, 0.45) and t.folga(q) > 0.8 and t.rumo(q, de) != q:
			centro = q
			lado = tenta
			break
	if centro == Vector3.INF:
		_proximo = 0.5
		_lado = lado
		return
	_lado = wrapf(lado, -PI, PI)
	_proximo = entre_s if entre_s > 0.0 else float(r["entre_s"])
	var ao_lado := (centro - de).normalized().rotated(Vector3.UP, PI / 2.0)
	for i in n:
		var folga := float(r["entre_eles_m"])
		var q := centro + ao_lado * folga * (i % 3 - 1) + (centro - de).normalized() * folga * (i / 3)
		_por_em_cena(_faltam.pop_front(), q if t.livre(q, 0.4) and t.em_reta(centro, q) else centro + ao_lado * 0.2 * i).lutar()
	Eventos.onda_entrou.emit(id, centro)


## Metros entre os dois mais chegados destes dois bandos. Quem ainda não está em cena conta no posto.
func metros_ate(outro: Bando) -> float:
	var menor := INF
	for a in _lugares():
		for b in outro._lugares():
			menor = minf(menor, a.distance_to(b))
	return menor


func _lugares() -> Array[Vector3]:
	var saida: Array[Vector3] = []
	for c in vivos:
		saida.append(c.position)
	if saida.is_empty():
		saida.append(posto)
	return saida


func _sair_das_casas() -> void:
	if _faltam.is_empty():
		_saida = {}
		return
	if _proximo > 0.0 or not luta.ha_vaga() or luta.acabou():
		return
	_proximo = float(_saida["intervalo"])
	var portas_da_rua: Array = _saida["portas"]
	var onde: Vector3 = portas_da_rua[int(_saida["i"]) % portas_da_rua.size()]
	_saida["i"] = int(_saida["i"]) + 1
	var c := _por_em_cena(_faltam.pop_front(), onde)
	c.lutar()
	var costas: Dictionary = _saida["costas"]
	if not costas.is_empty():
		var frade := luta.heroi_perto(posto).position
		c.sair_de_costas(float(costas["por_s"]), float(costas["vezes"]), onde + (onde - frade).normalized() * 4.0)


## Do posto, se ele não é visto; senão, da porta que não se vê mais perto. No campo, atrás do posto.
func _por_onde_entra(i: int) -> Vector3:
	var de := luta.heroi_perto(posto).position
	var fora := float(_r["a_vista"])
	var c := Vector3(membros[i]["c"].x, 0, membros[i]["c"].y)
	if c.distance_to(de) > fora and c.distance_to(de) < float(_r["perdido_a"]):
		return c
	var melhor := Vector3.INF
	var nota := INF
	for p: Vector2 in portas:
		var q := Vector3(p.x, 0, p.y)
		var d := q.distance_to(de)
		if d < float(_porta["porta_a_pelo_menos"]) * 0.7 or d > float(_r["perdido_a"]) - 1.0:
			continue
		var lado := Vector3.FORWARD.signed_angle_to((q - de).normalized(), Vector3.UP)
		# a última porta foi deste lado: outra do outro lado serve melhor
		var n := d + (30.0 if d < fora else 0.0) + (10.0 if _lado != INF and absf(angle_difference(lado, _lado)) < 1.0 else 0.0)
		if n < nota:
			nota = n
			melhor = q
	if melhor != Vector3.INF:
		_lado = Vector3.FORWARD.signed_angle_to((melhor - de).normalized(), Vector3.UP)
		return melhor
	for k in 12:  # sem porta que sirva: chega andando de fora da vista
		var q := de + Vector3.FORWARD.rotated(Vector3.UP, luta.sorte.randf_range(0, TAU)) * (fora + 1.5)
		if not _lado_fechado(q) and (luta.terreno as TerrenoMundo).livre(q, 0.45) and (luta.terreno as TerrenoMundo).folga(q) > 0.45 and luta.terreno.rumo(q, de) != q:
			return q
	return Vector3.INF


## Quem se perdeu (casa no meio, corrida do Venâncio) volta a esperar em casa e entra por outra porta.
func _ver_quem_ficou_longe(delta: float) -> void:
	for c in vivos.duplicate():
		var longe: float = _longe.get(c.get_instance_id(), 0.0) + delta if c.distancia(luta.heroi_perto(posto)) > float(_r["perdido_a"]) and not c.correndo() else 0.0
		_longe[c.get_instance_id()] = longe
		if longe >= float(_r["perdido_s"]):
			var i: int = c.get_meta("lugar_no_bando")
			_tirar_de_cena(c)
			_faltam.push_front(i)
	if _vem and not _faltam.is_empty() and luta.heroi_perto(posto).position.distance_to(posto) < float(_r["some_a"]) * 2.0:
		return
	if vivos.is_empty() and luta.heroi_perto(posto).position.distance_to(posto) > float(_r["some_a"]):
		dormir_de_novo()


func _caiu(quem: Lutador) -> void:
	var c := quem as Campones
	if c not in vivos:
		return
	vivos.erase(c)
	var i: int = c.get_meta("lugar_no_bando")
	membros[i]["caiu"] = true
	if c == voz:
		voz = null
	_vingar(i)
	perceber(true)  # caiu do primeiro tiro: os outros viram
	if restam() == 0:
		fase = Fase.VENCIDO
		conta["fim"] = true
		vencido.emit(self)


## Dupla de chefes: quando um cai, o outro bate mais seguido.
func _vingar(i: int) -> void:
	var par: int = membros[i].get("par", -1)
	if par < 0 or membros[par]["caiu"]:
		return
	membros[par].merge(membros[i]["ao_cair_um"])
	for c in vivos:
		if c.get_meta("lugar_no_bando") == par:
			_enfurecer(c, membros[par])


func _enfurecer(c: Campones, m: Dictionary) -> void:
	c.pausa_vezes *= float(m["pausa_vezes"])
	c.ritmo_ataque *= float(m["o_outro_ritmo_vezes"])


## O chefe chamou: mais gente, das casas. Contam como do grupo. `valem` = juntos, o prêmio de tantos.
func reforcar(tipos: Array[String], valem := 999) -> void:
	for t in tipos:
		por(t, Vector2(posto.x, posto.z), true)
		_faltam.append(membros.size() - 1)
		membros[-1]["premio_vezes"] = minf(valem / float(tipos.size()), 1.0)
		membros[-1]["de_casa"] = false  # não espera o grupo afinar
