class_name SalaDaMasmorra
extends RefCounted
## O que se faz numa sala de masmorra. A base é Limpar: grupos que dormem nos seus postos e, quando sobram poucos, mais vagas que entram
## pelas bocas, uma de cada vez. Os outros objetivos herdam daqui. Ninguém nasce no meio do chão: quem falta vem sempre das bocas.

var m: Masmorra
var luta: Luta
var n := 0
## {meio_sul, caixa, centro, bocas...}: o que a `Galeria` cavou.
var planta: Dictionary = {}
var regra: Dictionary = {}
var grupos: Array[Bando] = []
var sorte := RandomNumberGenerator.new()
## As vagas que ainda hão de entrar: [receita, quantos]. Cada uma vem quando sobram poucos da anterior.
var fila: Array = []
var _vagas := 0
## A pedra que vem: {c, t}. Vazio = nenhuma.
var pedra: Dictionary = {}
var _falta_pedra := 0.0
## As pipas desta sala; nulo numa masmorra que não as tem.
var pipas: PipasDaMasmorra
## As filas de fardos desta sala; nulo numa masmorra que não as tem.
var fardos: FardosDaMasmorra
## Os tanques e as rodas desta sala; nulo numa masmorra que não os tem.
var agua: AguaDaMasmorra
## O que aqui fecha o chão e se abre: um dos dois de cima, ou nada.
var tapa: TapaChao
var _grupos_feitos := 0
var _faltam_elites := 0


static func de(da_masmorra: Masmorra, qual: int) -> SalaDaMasmorra:
	var r: Dictionary = da_masmorra.galeria.salas[qual]["regra"]
	var s: SalaDaMasmorra
	match r["objetivo"]:
		"quebrar":
			s = SalaDoPaiol.new()
		"levar":
			s = SalaDasVelas.new()
		"chefe":
			s = SalaDaForja.new()
		"aguentar":
			s = SalaDoPoco.new()
		"chefe_da_adega":
			s = SalaDaAdega.new()
		"esvaziar":
			s = SalaDosToneis.new()
		"apanhar":
			s = SalaDasChaves.new()
		"escolher":
			s = SalaDosCurrais.new()
		"acompanhar":
			s = SalaDoCarro.new()
		"chefe_do_celeiro":
			s = SalaDaCaseira.new()
		"chefe_da_cisterna":
			s = SalaDaCisterna.new()
		"apagar":
			s = SalaDosBraseiros.new()
		"abrir":
			s = SalaDasComportas.new()
		"avancar":
			s = SalaDoFogoAtras.new()
		_:
			s = SalaDaMasmorra.new()
	s.m = da_masmorra
	s.luta = da_masmorra.luta
	s.n = qual
	s.planta = da_masmorra.galeria.salas[qual]
	s.regra = r
	s.sorte.seed = hash([da_masmorra.semente, qual])
	s._faltam_elites = da_masmorra.elites_em(qual)
	if da_masmorra.dela().has("pipa"):
		s.pipas = PipasDaMasmorra.new(s)
		s.pipas.preparar()
	if da_masmorra.dela().has("fardo"):
		s.fardos = FardosDaMasmorra.new(s)
		s.fardos.preparar()
		s.tapa = s.fardos
	if r.has("aguas"):
		s.agua = AguaDaMasmorra.new(s)
		s.agua.preparar()
		s.tapa = s.agua
	return s


## Ainda ninguém entrou: os que dormem tomam os seus postos.
func preparar() -> void:
	for g: Array in regra["grupos"]:
		var c := m.galeria.na_sala(n, float(g[2]), float(g[3]))
		grupos.append(novo_grupo(str(grupos.size()), g[0], int(g[1]), c))
	var atras := tapa.atras_da_regra() if tapa else []
	for i in atras.size():
		for qual: float in atras[i]:
			tapa.prender(i, grupos[int(qual)])
	fila = (regra.get("vagas", []) as Array).duplicate()
	_mais_grupos()
	_por_a_dormir()


## O que a sala tem a mais, antes de alguém tomar o seu posto.
func _mais_grupos() -> void:
	pass


func comecar() -> void:
	pass


## Um bando de uma receita de horda.json, com o tamanho da dificuldade e o prêmio do tamanho do Normal. O que a planta manda traz a elite.
func novo_grupo(chave: String, receita: String, quantos: int, onde: Vector2, pode_ser_a_dela := true) -> Bando:
	var h: Dictionary = Dados.tabela("horda")
	var gente := Bando.de_receita(h["receitas"].get(receita, h["mato"].get(receita, {})), sorte, m.forca(), m.gente(quantos))
	_poucas_a_atirar(gente)
	var b := novo_bando(chave, onde)
	b.formar(gente, sorte)
	b.repartir_o_premio(float(quantos))
	_so_metade(b)
	if pode_ser_a_dela:
		_grupos_feitos += 1
		if _faltam_elites > 0 and _grupos_feitos >= 2 and trazer_elite(b):  # do segundo grupo em diante, uma em cada
			_faltam_elites -= 1
	return b


## Um bando vazio que só entra pelas bocas desta sala e não chama os vizinhos.
func novo_bando(chave: String, onde: Vector2) -> Bando:
	var b := Bando.novo(luta, "%s_%d_%s" % [m.qual, n, chave], onde, m.forca())
	b.chama_vizinhos = false
	b.so_por = planta["bocas"]
	b.andam_vezes = m.vezes("andam_vezes")
	b.intervalo_das_bocas = float(m.regra()["intervalo_s"])
	b.raio_maximo = float(regra.get("raio_dos_grupos_m", INF))
	b.acorda_a = float(regra.get("acorda_a_m", m.regra()["acorda_a_m"]))  # onde há pipas a apontar a quem dorme, deixam-no chegar a elas
	return b


func _so_metade(b: Bando) -> void:
	for q in b.membros:
		q["xp_vezes"] = float(m.regra()["xp_dos_comuns"])


## Com uma elite a mais pela regra da vez, todas têm um poder só: duas de dois poderes na mesma sala eram uma parede nos Tormentos.
## Quem largou a regra por estar difícil continua com um: a ajuda não pode trazer a elite mais forte.
func trazer_elite(b: Bando) -> bool:
	if not b.aceita_elite():
		return false
	var poderes := Elites.sortear(sorte, 99)
	var largou: bool = m.partida().get("ofereceu", false) and m.regras().is_empty()
	var quantos := 1 if m.soma("elites") > 0 or largou else int(m.da_faixa(m.regra()["poderes_da_elite"]))
	b.trazer_elite(poderes.slice(0, quantos))
	return b.membros.any(func(q: Dictionary) -> bool: return q.has("elite"))


## Quem atira fica atrás e é quem sobra: nunca mais de duas na sala.
func _poucas_a_atirar(gente: Array[Dictionary]) -> void:
	var r := m.regra()
	var ha := 0
	for b in grupos:
		ha += b.de_pe().count(r["atira_tipo"])
	for g in gente:
		if g["tipo"] == r["atira_tipo"]:
			ha += 1
			if ha > int(r["atiram_no_maximo"]):
				g.merge({"tipo": r["da_lugar_a"], "papel": "fraco"}, true)


func passo(delta: float, sem_luta: float) -> void:
	for b in grupos:
		if b.fase != Bando.Fase.VENCIDO:
			b.passo(delta, sem_luta)
	if Engine.get_physics_frames() % 15 == 0:
		_por_a_dormir()
	_chamar_os_ultimos()
	_passo_da_pedra(delta)
	if pipas:
		pipas.passo(delta)
	if tapa:
		tapa.passo(delta)


## Dorme quem cabe, se ainda ninguém o vê. Quem não coube entra pelas bocas, acordado, quando houver lugar para todo o grupo.
func _por_a_dormir() -> void:
	for b in grupos:
		if b.fase == Bando.Fase.ACORDADO and b.por_entrar() > 0:
			_abrir_a_boca()  # os que não couberam atrás dos fardos, ou do tanque, vêm por ali
		if b.fase != Bando.Fase.LONGE:
			continue
		var cabem := luta.teto_de_vivos() - luta.camponeses.size() - luta.vagas_reservadas
		var preso := tapa != null and tapa.prende(b)
		if preso:  # atrás de uma fila por abrir não entra ninguém: ou já lá estão, ou vêm das bocas quando ela abrir
			if m.fase == Masmorra.Fase.PASSAGEM:
				_montar_preso(b)
			continue
		if cabem < mini(b.restam(), luta.teto_de_vivos() / 2):
			return
		if (luta.heroi_perto(b.posto).position.distance_to(b.posto) >= float(regra.get("montam_longe_m", m.regra()["montam_longe_m"]))) and cabem >= b.restam():
			b.montar()
		else:
			_abrir_a_boca()
			b.despertar(true)


## Quem dorme atrás dos fardos, ou do tanque, vê-se todo; numa máquina que não dá para tantos, vê-se um bocado de cada grupo e o resto vem das bocas.
func _montar_preso(b: Bando) -> void:
	var cabem := (luta as Jornada).horda.teto(false) - luta.camponeses.size()
	var outros := grupos.filter(func(o: Bando) -> bool: return o.fase == Bando.Fase.LONGE and tapa.prende(o))
	var todos: int = outros.reduce(func(t: int, o: Bando) -> int: return t + o.restam(), 0)
	if cabem > 0:
		b.montar(b.restam() if todos <= cabem else mini(ceili(cabem / float(outros.size())), b.restam()))
		for c in b.vivos:
			c.guardado = true


## Sem bocas suas, a desta sala fica para lá da porta do fundo.
func _abrir_a_boca() -> void:
	if not regra["bocas"]:
		m.abrir_porta("norte_%d" % n)


## Com poucos de pé entra a vaga seguinte; sem mais nenhuma por entrar, os que restam vêm ter com ele.
func _chamar_os_ultimos() -> void:
	if m.fase != Masmorra.Fase.SALA:
		return
	if not fila.is_empty():
		if _vagas_podem() and restam() <= mini(int(m.regra()["vaga_com"]), luta.teto_de_vivos() / 2):
			_entra_a_vaga(fila.pop_front())
		return
	if restam() > int(m.regra()["ultimos"]):
		return
	for b in grupos:
		if b.fase == Bando.Fase.DORMINDO and not (tapa and tapa.prende(b)):
			b.perceber(true)


## Ninguém novo entra para trás de uma fila por abrir.
func _vagas_podem() -> bool:
	return tapa == null or not tapa.vagas_esperam() or tapa.por_abrir().is_empty()


func _entra_a_vaga(q: Array) -> void:
	_abrir_a_boca()
	_vagas += 1
	var b := novo_grupo("vaga%d" % _vagas, q[0], int(q[1]), Vector2(planta["centro"].x, planta["centro"].z))
	grupos.append(b)
	b.despertar(true)
	Eventos.no_lugar.emit("vem_gente", (planta["bocas"] as Array[Vector3])[0])


## Os das vagas que ainda não entraram.
func por_vir() -> int:
	return fila.reduce(func(t: int, q: Array) -> int: return t + m.gente(int(q[1])), 0)


## Os grupos que é preciso vencer.
func _contam() -> Array[Bando]:
	return grupos


func restam() -> int:
	var total := 0
	for b in _contam():
		if b.fase != Bando.Fase.VENCIDO:
			total += b.restam()
	return total


func feita() -> bool:
	return restam() == 0 and fila.is_empty()


func frase() -> String:
	if tapa and tapa.lembra():
		return tapa.frase_de_lembrar()
	return "%s: faltam %d" % [regra["diz"], restam() + por_vir()]


func alvo() -> Vector3:
	var sinal := tapa.convida() if tapa else Vector3.INF
	if sinal != Vector3.INF:
		return sinal
	var melhor := Vector3.INF
	var de := luta.heroi_perto(planta["centro"]).position
	for b in _contam():
		if b.fase == Bando.Fase.VENCIDO:
			continue
		for c: Vector3 in b.vivos.map(func(q: Campones) -> Vector3: return q.position) if not b.vivos.is_empty() else [b.posto]:
			if melhor == Vector3.INF or c.distance_to(de) < melhor.distance_to(de):
				melhor = c
	return melhor


## Das filas por abrir com gente atrás, a que chama por ele: a mais a sul. Vazio = nenhuma.
func a_que_chama(quais: Array[Dictionary]) -> Dictionary:
	return quais.reduce(func(a: Dictionary, f: Dictionary) -> Dictionary: return f if tapa.sinal_de(f).z > tapa.sinal_de(a).z else a, quais[0]) if not quais.is_empty() else {}


## O que se escreve por cima de uma coisa da sala: {c, nome, sinal}.
func rotulos() -> Array[Dictionary]:
	return []


## Com `quantos` já pagos, o próximo ainda paga?
func ainda_paga(_quantos: int) -> bool:
	return true


func queda(_c: Campones) -> void:
	pass


func reforcar(_quem: Lutador) -> bool:
	return false


func marcas() -> Array[Dictionary]:
	return tapa.marcas() if tapa else ([] as Array[Dictionary])


## O feixe da roda deste par chama por ele? Aqui, quando ainda falta abrir um fundo.
func convida_a_roda(qual: int) -> bool:
	return agua.tanques[agua.pares[qual]["leva"][0]]["fundo"]


## O que se vê e muda: {que, c, giro, ha, ...}. Quem desenha é `CoisasDaMasmorra`.
func coisas() -> Array[Dictionary]:
	return pipas.coisas() if pipas else ([] as Array[Dictionary])


## As que continuam à vista depois de a sala estar vencida.
func que_fica() -> Array[Dictionary]:
	return []


func tranqueira(_de: Vector3, _ate: float) -> Dictionary:
	return {}


func ferir(_qual: String, _quanto: int) -> void:
	pass


# --- a pedra que cai do teto ---

## A regra da pedra nesta sala; vazia = aqui não cai nenhuma.
func da_pedra() -> Dictionary:
	return m.da_regra("pedra_solta")["pedra"] if "pedra_solta" in m.regras() else {}


## Há luta que a faça cair? Na calma não cai nada.
func _cai_pedra() -> bool:
	if fardos and fardos.fogo_perto(luta.heroi_perto(planta["centro"]).position, float(fardos.r["pedra_espera_a_m"])):
		return false  # nunca dois avisos no mesmo chão
	return (pipas == null or pipas.solta.is_empty()) and luta.camponeses.any(func(c: Campones) -> bool: return c.na_luta())


## Onde ele está, com o aviso antes: quem anda sai dela.
func _passo_da_pedra(delta: float) -> void:
	var r := da_pedra()
	if r.is_empty() or m.fase != Masmorra.Fase.SALA:
		return
	if not pedra.is_empty():
		pedra["t"] = float(pedra["t"]) + delta
		if float(pedra["t"]) >= float(r["aviso_s"]):
			_cair_a_pedra(r)
		return
	if not _cai_pedra():
		return
	_falta_pedra += delta
	if _falta_pedra >= float(r["a_cada_s"]) - float(r["aviso_s"]):
		_falta_pedra = 0.0
		var onde := luta.heroi_perto(planta["centro"]).position
		pedra = {"c": Vector3(onde.x, 0, onde.z), "t": 0.0}
		luta.perigo = {"c": pedra["c"], "raio": float(r["raio_m"])}
		Eventos.no_lugar.emit("pedra_avisa", pedra["c"])


## Fere todos os que lá estiverem: ele, os dele e os outros.
func _cair_a_pedra(r: Dictionary) -> void:
	var onde: Vector3 = pedra["c"]
	var ate := float(r["raio_m"])
	pedra = {}
	luta.perigo = {}
	Eventos.no_lugar.emit("pedra_cai", onde)
	var forte := forca_do_dano()
	for c: Campones in luta.camponeses.duplicate():
		if c.vivo() and c.position.distance_to(onde) <= ate + float(c.ficha.get("raio", 0.0)) and _apanha_com_a_pedra(c):
			c.apanhar(roundi(float(r["dano_em_inimigo"]) * forte), null)
	for l: Lacaio in luta.lacaios.duplicate():
		if l.pronto and l.position.distance_to(onde) <= ate:
			l.apanhar(roundi(float(r["dano_em_lacaio"])), null)
	var f := luta.heroi_perto(planta["centro"]) as Frade
	if f.vivo() and f.position.distance_to(onde) <= ate:
		f.ultimo_agressor = "a pedra"
		f.apanhar(roundi(float(r["dano"]) * forte), null)


## Quantas vezes mais fere, com a força, o que o lugar atira.
func forca_do_dano() -> float:
	return 1.0 + float(Dados.tabela("mundo")["dificuldade"]["dano_por_forca"]) * (m.forca() - 1)


## Quanto mais larga é a pipa para este.
func folga_da_pipa(_c: Campones) -> float:
	return 0.0


## Uma pipa apanhou este, antes de o ferir.
func apanha_com_a_pipa(_c: Campones) -> void:
	pass


## O fogo dos fardos toca neste, antes de o ferir.
func apanha_com_o_fogo(_c: Campones) -> void:
	pass


## Chamada antes de a pedra o ferir. false = desta vez não lhe faz nada.
func _apanha_com_a_pedra(_c: Campones) -> bool:
	return true


func largar() -> void:
	if not pedra.is_empty():
		luta.perigo = {}
	pedra = {}
	if pipas:
		pipas.largar()
	if tapa:
		tapa.largar()
	for b in grupos:
		b.dormir_de_novo()
	grupos.clear()
	fila.clear()
