class_name Luta
extends Palco
## As regras da luta que valem em qualquer lugar: corpos, exército, habilidades e o espaço entre
## as pessoas. Não sabe de grupos, tranqueiras nem vitória: isso é da `Partida` (fase da ponte) ou de
## quem cuidar do mundo. Quem herda chama `passo_da_luta(delta)` a cada passo de física.

var _exercito: Dictionary = Dados.tabela("rpg")["exercito"]
var _do_exercito: Dictionary = Dados.tabela("regras")["exercito"]
## O dano de agora vem do estouro, e não da lâmina de um lacaio.
var estourando := false
## Quanto vale, sem crítico, o estouro que está a acontecer; e quem estourou: {onde, elite}.
var _dano_do_estouro := 0
var _estalado: Dictionary = {}
## Como se ergueu o corpo de agora, para os efeitos: "sozinho" ou "".
var _ergueu_com := ""
## Quanto dois lacaios se afastam um do outro: no mundo é menos, para caber em beco.
var entre_lacaios: float = Dados.tabela("regras")["separacao"]["mesma_equipe"]


## Mais um herói na luta: o registro dele aprende a mexer nela. O deste aparelho entra sozinho.
func receber_comando(c: Comando) -> void:
	if c not in comandos:
		comandos.append(c)
	var i := comandos.find(c)  # pelo número, e não por ele: guardado no próprio registro, nunca sairia da memória
	var r := c.heroi.registro
	r.ensinar("mana", func(p: Dictionary, _x: Dictionary) -> void: _mana_de_efeito(p, comandos[i]))
	r.ensinar("recarga", func(p: Dictionary, _x: Dictionary) -> void: (comandos[i].quem as Frade).devolver_recarga(p["de"], float(p.get("volta_pct", 0.0)), float(p.get("menos_s", 0.0))))
	r.ensinar("marca", func(p: Dictionary, x: Dictionary) -> void: (x["alvo"] as Campones).marcar(float(p["pct"]), float(p["por_s"])))
	r.ensinar("gira", func(p: Dictionary, _x: Dictionary) -> void: (comandos[i].quem as Frade).girar_agora(p))
	r.ensinar("critico_certo", func(p: Dictionary, _x: Dictionary) -> void: (comandos[i].quem as Frade).acertar_em_cheio(float(p.get("mais_depressa_pct", 0.0))))
	r.ensinar("erguer", func(p: Dictionary, x: Dictionary) -> void: _erguer_de_efeito(p, x, comandos[i]))
	r.ensinar("estouro", func(p: Dictionary, x: Dictionary) -> void: _estouro_de_efeito(p, x, comandos[i]))


## Golpe em volta de um ponto, nascido de um efeito. Leva parte do dano dele.
func _estouro_de_efeito(p: Dictionary, x: Dictionary, de: Comando) -> void:
	var onde: Vector3 = x.get("onde", de.quem.global_position)
	if not de.pode_estourar():
		return
	Eventos.lacaio_estourou.emit(onde, float(p["raio"]))
	for c: Campones in camponeses.duplicate():
		if c.na_luta() and c.global_position.distance_to(onde) <= float(p["raio"]):
			c.apanhar(maxi(roundi(float(x.get("dano", de.heroi.dano())) * float(p["dano_parte"])), 1), de.quem, p.get("elemento", ""), "estouro")


## Mana de um efeito: um tanto certo, ou uma parte do que rende um corpo aqui perto, que se desfaz.
func _mana_de_efeito(p: Dictionary, de: Comando) -> void:
	var f := de.quem as Frade
	if not p.has("em_volta_m"):
		f.devolver_mana(float(p.get("quanto", p.get("ganha", 0.0))))
		return
	var corpo := corpo_perto(f.global_position, float(p["em_volta_m"]))
	if corpo:
		_desfazer_em_mana(corpo, de, float(p["rende_parte"]))


## Um efeito ergue alguém: o que ele acabou de estalar, daqui a pouco, ou o corpo mais perto de quem se ergueu, já.
func _erguer_de_efeito(p: Dictionary, x: Dictionary, de: Comando) -> void:
	if p["quem"] == "o_estalado":
		if not _estalado.is_empty():
			_a_erguer.append({"falta": float(p["em_s"]), "de": de, "corpo": null, "onde": _estalado["onde"], "vida": 1.0, "elite": _estalado["elite"]})
		return
	var corpo := corpo_perto(x["onde"], float(p["raio"]))
	if corpo == null or contas(de.quem) >= de.contas_maximas:
		return
	var l := nascer_lacaio(corpo.position, de.quem.global_position, corpo.elite, de.quem) as Lacaio
	confirmar_lacaio(l, corpo)
	l.vida = maxi(roundi(l.vida_maxima * float(p["vida_parte"])), 1)


func _enter_tree() -> void:
	receber_comando(meu)


## Lugares guardados para quem vai sair de uma emboscada: quem dorme não os toma.
var vagas_reservadas := 0


func passo_da_luta(delta: float) -> void:
	for c in comandos:
		c.passo(delta)
		c.sentir(lacaios_de(c.quem).size())
		_passo_dos_corpos(c)
		_passo_das_trevas(c, delta)
		c.quem.max_atacantes = int(_exercito["sem_lacaio"]["atacantes_no_venancio"]) if sem_exercito() \
			else int(regras["medo"]["atacantes_no_venancio"])
		c.quem.max_atacantes += int(medida()["atacantes_a_mais"])
	_goles_do_chefe()
	_passo_da_terra(delta)
	_separar(delta)


## De tempo em tempo o corpo mais perto se ergue sozinho, enquanto houver lugar. A Procissão faz isso mais depressa e de mais longe.
## Com o exército cheio, passar por cima de um corpo recolhe a mana dele.
func _passo_dos_corpos(c: Comando) -> void:
	var r := c.heroi.regra_do_caminho()
	var procissao := r.has("ergue_a_cada_s")
	if Frade.corpo_no_botao() and not procissao or not c.quem.vivo() or acabou():
		return
	var s: Dictionary = regras["erguer"]["sozinho"]
	var de_pe := contas(c.quem)
	if de_pe >= c.contas_maximas and not tem_emprestado(c.quem):
		_recolher_por_cima(c, float(s["por_cima_m"]))
		return
	if de_pe >= int(r.get("ergue_ate", c.contas_maximas + 1)):
		return
	var corpo := corpo_perto(c.quem.global_position, float(r["raio"] if procissao else s["raio_m"]))
	if corpo and c.pode("ergue", float(r["ergue_a_cada_s"] if procissao else s["a_cada_s"]) * espera_vezes()):
		_ergueu_com = "sozinho"
		confirmar_lacaio(nascer_lacaio(corpo.position, c.quem.global_position, corpo.elite, c.quem), corpo)


func _recolher_por_cima(c: Comando, ate: float) -> void:
	var f := c.quem as Frade
	if f.mana >= f.mana_maxima or corpos.is_empty():
		return
	var corpo := corpo_perto(f.global_position, ate)
	if corpo:
		_desfazer_em_mana(corpo, c, 1.0)
	c.heroi.registro.aconteceu("corpo_virou_mana", {"onde": f.global_position})


func _desfazer_em_mana(corpo: Corpo, c: Comando, parte: float) -> void:
	var f := c.quem as Frade
	var ganho := f.devolver_mana(mana_de(corpo, f) * parte)
	corpo.afundar(float(regras["colher"]["corpo_afunda_s"]))
	corpo_gasto(f)
	c.heroi.registro.aconteceu("colheu", {"onde": corpo.global_position})
	Eventos.corpo_recolhido.emit(corpo.global_position, ganho)


## Chefe ferido devolve um gole de cada vez que passa de uma marca.
func _goles_do_chefe() -> void:
	var marcas: Array = regras["vida"]["pocao"]["chefe_com_vida"]
	for c: Campones in camponeses:
		if c.ficha.get("chefe", false) and c.goles_dados < marcas.size() and c.vida <= c.vida_maxima * float(marcas[c.goles_dados]):
			c.goles_dados += 1
			for h in herois():
				(h as Frade).ganhar_pocoes(1)


## O que a terra ainda deve: a cova que ergue o seu corpo e o lacaio teimoso que volta.
var _a_erguer: Array[Dictionary] = []


func _passo_da_terra(delta: float) -> void:
	for e: Dictionary in _a_erguer.duplicate():
		e["falta"] = float(e["falta"]) - delta
		if float(e["falta"]) > 0.0:
			continue
		_a_erguer.erase(e)
		var c: Comando = e["de"]
		var corpo: Variant = e["corpo"]
		if not c.quem.vivo() or contas(c.quem) >= c.contas_maximas:
			continue
		if is_instance_valid(corpo):
			if (corpo as Corpo).usavel():
				confirmar_lacaio(nascer_lacaio((corpo as Corpo).position, c.quem.global_position, false, c.quem), corpo)
		elif float(e["vida"]) > 0.0:
			var l := nascer_lacaio(e["onde"], c.quem.global_position, e["elite"], c.quem) as Lacaio
			l.vida = maxi(roundi(l.vida_maxima * float(e["vida"])), 1)
			lacaios.append(l)
			Eventos.contas_mudaram.emit(contas())
			Eventos.lacaio_erguido.emit(l.global_position)


## Ossos teimosos: de tempo em tempo, quem cai lutando volta com parte da vida.
func lacaio_morreu(l: Lutador) -> void:
	var c := comando_de(l)
	var n := int(c.heroi.nos.get("ossos_teimosos", 0))
	if n == 0 or (l as Lacaio).dura != INF or (l as Lacaio).emprestado:
		return
	var e: Dictionary = Arvore.item("ossos_teimosos")["efeito"]
	if c.pode("teimosos", float(e["a_cada_s"][n - 1])):
		_a_erguer.append({"falta": float(e["volta_s"]), "de": c, "corpo": null, "onde": Vector3(l.position.x, 0, l.position.z), "vida": float(e["volta_vida_pct"]) / 100.0, "elite": (l as Lacaio).elite})


func receber_campones(c: Lutador) -> void:
	super(c)
	if (c as Campones).ficha.get("chefe", false):
		Eventos.chefe_chegou.emit(c)


# --- exército ---

func definir_contas(n: int) -> void:
	contas_maximas = n
	Eventos.contas_maximas.emit(n)


func queda_na_vila(c: Lutador) -> void:
	quedas += 1
	camponeses.erase(c)
	# quem ergueu o lacaio é quem recebe
	var de := comando_de(c.ultimo_golpe_de if is_instance_valid(c.ultimo_golpe_de) else null)
	c.caiu_por = de
	de.heroi.registro.aconteceu("inimigo_caiu", {"com": "golpe" if c.ultimo_com == "golpe_em_volta" else c.ultimo_com, "alvo": c, "onde": c.global_position}.merged({"dano": _dano_do_estouro} if c.ultimo_com == "estalar" else {}))
	de.trevas.caiu_um()
	if de.quem.vivo() and not c.sem_premio:
		_pagar_a_queda(c, de)
	for outro: Campones in camponeses:
		outro.ver_queda(c.global_position)


## O que uma queda devolve: mana, por linha de peça ou passiva, e um gole se era de elite.
func _pagar_a_queda(c: Campones, de: Comando) -> void:
	var f := de.quem as Frade
	if c.de_elite():
		f.ganhar_pocoes(int(regras["vida"]["pocao"]["por_elite"]))
	var quanto := de.heroi.soma("mana_por_abate")
	if c.ultimo_golpe_de is Lacaio:
		quanto += float(de.heroi.regra_do_caminho().get("mana_por_queda_deles", 0.0)) + de.heroi.soma("mana_por_queda_deles")
	var mana := f.devolver_mana(quanto)
	if mana > 0:
		Eventos.abate_deu_mana.emit(c.global_position, mana)


func virar_corpo(l: Lutador) -> void:
	var c := l as Campones
	_abrir_lugar_no_chao()
	var corpo := Corpo.de(c, c.tipo)
	corpo.elite = c.de_elite()
	_por_no_chao(corpo, c.caiu_por if c.caiu_por else meu)


func _por_no_chao(corpo: Corpo, de: Comando) -> void:
	corpo.dura_mais = de.heroi.da_passiva("osso_limpo", "corpo_dura_mais_s")
	corpo.sumiu.connect(func(qual: Corpo) -> void: corpos.erase(qual))
	corpos.append(corpo)
	add_child(corpo)


## Um corpo novo tira o lugar do mais velho quando o chão está cheio.
func _abrir_lugar_no_chao() -> void:
	var no_chao := corpos.filter(func(o: Corpo) -> bool: return not o.em_uso)
	# cada lacaio além das contas (cortejo) tira o lugar de um corpo: o total de figuras em cena não passa do teto
	var cabem := maxi(int(regras["limites"]["corpos_no_chao"]) - maxi(contas() - int(regras["limites"]["lacaios_vivos"]), 0), 1)
	for i in mini(corpos.size() - cabem + 1, no_chao.size()):
		(no_chao[i] as Corpo).afundar()


# --- a terra dá ---

## Cova antiga: um ou dois corpos que ninguém derrubou.
func abrir_cova(onde: Vector3, regra: Dictionary, de: Lutador = null) -> void:
	var c := comando_de(de)
	for i in int(regra["corpos"]):
		var p := onde + Vector3(0.0 if int(regra["corpos"]) == 1 else i * 1.3 - 0.65, 0, 0.0)
		var corpo := _corpo_antigo(terreno.limitar(onde, p, 0.3) if terreno else p, c)
		if regra.has("ergue_em_s"):
			_a_erguer.append({"falta": float(regra["ergue_em_s"]), "de": c, "corpo": corpo, "vida": 0.0})
	if regra.has("prende_s"):
		for alvo: Campones in camponeses.duplicate():
			if alvo.na_luta() and alvo.global_position.distance_to(onde) <= float(regra["raio_m"]):
				alvo.por_estado("atordoamento", 0, c.quem, float(regra["prende_s"]))


func desenterrar(onde: Vector3, de: Lutador) -> bool:
	var c := comando_de(de)
	if not c.pode("corpo_criado", 1.0 / float(Dados.tabela("combate")["por_segundo"]["corpos_criados"])):
		return false
	_corpo_antigo(terreno.limitar(c.quem.position, onde, 0.3) if terreno else onde, c)
	return true


func _corpo_antigo(onde: Vector3, c: Comando) -> Corpo:
	_abrir_lugar_no_chao()
	var corpo := Corpo.da_terra(self, onde)
	_por_no_chao(corpo, c)
	Eventos.cova_abriu.emit(corpo.position)
	return corpo


func corpo_gasto(de: Lutador) -> void:
	var c := comando_de(de)
	(c.quem as Frade).devolver_mana(c.heroi.da_passiva("cova_que_paga", "mana_por_corpo"))


## A lasca de osso: sai da ponta do cajado, corre em linha e atravessa alguns.
func lancar_estilhaco(de: Lutador, regra: Dictionary, critico: bool) -> void:
	var l := Estilhaco.novo(self, de as Frade, regra, critico)
	add_child(l)
	Eventos.estilhaco_saiu.emit(l)


func atirar_bola(de: Lutador, golpe: Dictionary, vezes: float, critico: bool) -> void:
	var b := BolaDoCajado.atirar(self, de as Frade, golpe, vezes, critico)
	add_child(b)
	Eventos.bola_saiu.emit((de as Frade).ponto("cajado"), b.cor)
	b.sair()


func lancar_lamina(de: Lutador, regra: Dictionary, vezes: float, critico: bool, leque := {}) -> void:
	var l := LaminaFria.nova(self, de as Frade, regra, vezes, critico)
	if not leque.is_empty():
		l.em_leque(leque["virada"], leque["ja"])
	add_child(l)
	Eventos.lamina_saiu.emit(l)


## Começa a sair da terra; só vira lacaio de verdade em `confirmar_lacaio`. `de` = o herói que o ergue.
func nascer_lacaio(onde: Vector3, olhando: Vector3, elite := false, de: Lutador = null) -> Lutador:
	var l := _novo_lacaio(onde, elite and pode_ter_elite(de), comando_de(de))
	add_child(l)
	l.olhar_para(olhando)
	return l


func _novo_lacaio(onde: Vector3, elite: bool, de: Comando) -> Lacaio:
	return Lacaio.novo(self, onde, elite, de)


func pode_ter_elite(de: Lutador = null) -> bool:
	return lacaios_de(comando_de(de).quem).filter(func(l: Lacaio) -> bool: return l.elite).size() < int(_exercito["lacaio_de_elite"]["maximo"])


## Contas cheias: o emprestado de menos vida dá o lugar e afunda. Devolve se havia um.
func dispensar_emprestado(de: Lutador = null) -> bool:
	var fora: Lacaio = null
	for l: Lacaio in lacaios_de(comando_de(de).quem):
		if l.emprestado and l.pronto and (fora == null or l.vida < fora.vida):
			fora = l
	if fora == null:
		return false
	perder_lacaio(fora)
	fora.remove_from_group(Lutador.GRUPO)
	fora.desistir(0.6)
	return true


func tem_emprestado(de: Lutador = null) -> bool:
	return lacaios_de(comando_de(de).quem).any(func(l: Lacaio) -> bool: return l.emprestado and l.pronto)


func confirmar_lacaio(l: Lutador, corpo: Corpo) -> void:
	var de := comando_de(l)
	if contas(de.quem) >= de.contas_maximas and (l as Lacaio).dura == INF:
		dispensar_emprestado(de.quem)
	lacaios.append(l)
	corpo.afundar()
	corpo_gasto(de.quem)
	(l as Lacaio).proteger(float(de.heroi.do_ultimo_grau("ossos_fortes").get("por_s", 0.0)))
	Eventos.contas_mudaram.emit(contas())
	Eventos.lacaio_erguido.emit(l.global_position)
	var como := _ergueu_com
	_ergueu_com = ""
	de.heroi.registro.aconteceu("ergueu", {"com": como, "onde": l.global_position})
	_espantar(l.global_position)


func perder_lacaio(l: Lutador) -> void:
	if l in lacaios:
		lacaios.erase(l)
		comando_de(l).heroi.registro.aconteceu("lacaio_caiu", {"onde": l.global_position if l.is_inside_tree() else l.position})
		Eventos.contas_mudaram.emit(contas())


func _espantar(onde: Vector3) -> void:
	var e: Dictionary = regras["erguer"]
	for c: Campones in camponeses:
		if c.global_position.distance_to(onde) <= float(e["espanto_raio"]):
			c.espantar(onde, float(e["espanto_s"]), float(e["espanto_intervalo_s"]))


# --- comandos ---

func mirar_em(alvo: Lutador, de: Lutador = null) -> void:
	comando_de(de).foco = alvo
	comando_de(de).foco_s = float(_do_exercito["foco_s"])


## Quem atira de longe é o alvo que importa: a ordem vai nele, sem pedir mira fina. Direcional para outro lado, vale o direcional.
func mira_da_ordem(alvo: Lutador, ponto: Vector3, de: Lutador = null) -> Dictionary:
	var quem := comando_de(de).quem
	var melhor: Campones = null
	for c: Campones in camponeses:
		if c.ficha.has("tiro") and c.na_luta() and c.distancia(quem) <= float(_do_exercito["ordem_na_flecha_ate"]) \
				and (quem.direcao == Vector3.ZERO or quem.direcao.dot(c.position - quem.position) > 0.0) \
				and (melhor == null or c.distancia(quem) < melhor.distancia(quem)):
			melhor = c
	return {"alvo": melhor, "ponto": melhor.position} if melhor else super(alvo, ponto, de)


func mandar_avancar(ponto: Vector3, alvo: Lutador, regra: Dictionary, de: Lutador = null) -> void:
	var c := comando_de(de)
	c.ordem = {"resta": regra["dura_s"], "ponto": ponto, "alvo": alvo, "raio": regra["raio"],
		"dano_pct": float(regra["dano_pct"]), "velocidade": regra["velocidade_vezes"], "habilidade": regra.get("id", ""),
		"carga": float(regra.get("primeiro_golpe_vezes", 0.0)), "vez": int(c.ordem["vez"]) + 1}
	if regra.has("provoca_s"):
		for quem: Campones in camponeses:
			if quem.na_luta() and quem.position.distance_to(ponto) <= float(regra["provoca_raio_m"]):
				quem.provocar(float(regra["provoca_s"]))
	Eventos.exercito_avancou.emit(ponto, float(regra["raio"]), float(regra["dura_s"]))


## O lacaio mais perto de um inimigo estoura (na Pira, um corpo). O golpe do lacaio é dele.
func estalar_lacaio(regra: Dictionary, de: Lutador = null) -> int:
	var com := comando_de(de)
	var raio := float(regra["raio"])
	var onde := Vector3.ZERO
	var autor: Lutador = com.quem
	_estalado = {}
	if not com.pode_estourar():
		return 0
	if regra.has("corpo_a_ate_m"):
		var corpo := _corpo_que_estoura(raio, com.quem.global_position, float(regra["corpo_a_ate_m"]))
		if corpo == null:
			return 0
		onde = corpo.global_position
		_estalado = {"onde": Vector3(onde.x, 0, onde.z), "elite": corpo.elite}
		corpo.afundar(0.1)
		corpo_gasto(com.quem)
	else:
		autor = _quem_estoura(raio, com.quem)
		if autor == null:
			return 0
		onde = autor.global_position
		_estalado = {"onde": Vector3(onde.x, 0, onde.z), "elite": (autor as Lacaio).elite}
		(autor as Lacaio).estourar()
	Eventos.lacaio_estourou.emit(onde, raio)
	if regra["elemento"] == "fogo":
		Eventos.pira_acendeu.emit(onde, raio)
	var critico: bool = regra.get("critico_certo", false) or com.critico.sai(com.heroi.chance_de_critico())
	_dano_do_estouro = com.habilidade_em(null, float(regra["dano"]), false)
	var pegos: Array[Lutador] = []
	estourando = true
	for c: Campones in camponeses.duplicate():
		if c.na_luta() and c.global_position.distance_to(onde) <= raio:
			var fora := c.global_position - onde
			fora.y = 0.0
			c.empurrar(fora.normalized() * float(regra["empurra_m"]) * float(c.ficha["empurrao"]))
			pegos.append(c)
			var antes := c.vida
			var saiu := com.critico_em(c, critico)
			var valeu := c.apanhar(com.habilidade_em(c, float(regra["dano"]), saiu), autor, regra.get("elemento", ""), regra.get("id", ""))
			if valeu:
				(com.quem as Frade).roubar_vida(antes - c.vida, c.global_position)
			if valeu and saiu:
				Eventos.critico.emit(c)
			if not c.vivo() and autor == com.quem:
				com.derrubou()
	estourando = false
	estouro_pegou(pegos, float(regra.get("linha_nao_reabre_s", 0.0)))
	return pegos.size()


## Entre os corpos ao alcance, o que pega mais gente; empate, o mais perto dela.
func _corpo_que_estoura(raio: float, de: Vector3, ate: float) -> Corpo:
	var melhor: Corpo = null
	var nota := -INF
	for corpo in corpos:
		if not corpo.usavel() or corpo.position.distance_to(de) > ate:
			continue
		var pega := 0
		var perto := 90.0
		for c: Campones in camponeses:
			if c.na_luta():
				var d := c.position.distance_to(corpo.position)
				perto = minf(perto, d)
				pega += 1 if d <= raio else 0
		if pega * 100.0 - perto > nota:
			nota = pega * 100.0 - perto
			melhor = corpo
	return melhor


## Entre os prontos, o que pega mais gente; empate, o de menos vida.
func _quem_estoura(raio: float, de: Lutador) -> Lutador:
	var melhor: Lutador = null
	var nota := -INF
	for l: Lacaio in lacaios_de(de):
		if not l.pronto:
			continue
		var pega := 0
		var perto := 99.0
		for c: Campones in camponeses:
			if c.na_luta():
				perto = minf(perto, l.distancia(c))
				pega += 1 if l.distancia(c) <= raio else 0
		var n := pega * 100.0 - minf(perto, 90.0) - 0.05 * l.vida
		if n > nota:
			nota = n
			melhor = l
	return melhor


func acender_trevas(regra: Dictionary, de: Lutador) -> void:
	comando_de(de).trevas.acender(regra, de)


func _passo_das_trevas(c: Comando, delta: float) -> void:
	if not c.trevas.ativas():
		return
	var vela := c.trevas.passo(delta)
	if vela.is_empty():
		return
	var onde := c.quem.global_position
	var ultima := not c.trevas.ativas()
	if ultima:
		Eventos.trevas_estrondo.emit(onde, float(vela["raio"]))
	else:
		Eventos.vela_apagou.emit(onde, c.trevas.acesas, float(vela["raio"]))
	_ferir_com_a_vela(c, vela)
	if ultima:
		Eventos.trevas_acabaram.emit(true)
		(c.quem as Frade).recarregar_a_ultimate()


func _ferir_com_a_vela(de: Comando, vela: Dictionary) -> void:
	var f := de.quem as Frade
	var t := de.trevas
	var critico := de.critico.sai(de.heroi.chance_de_critico())
	for c: Campones in camponeses.duplicate():
		if not c.na_luta() or c.distancia(f) > float(vela["raio"]):
			continue
		var antes := c.vida
		var saiu := de.critico_em(c, critico)
		c.cabe = t.cabe(c.get_instance_id(), c.vida_maxima, "chefe" if c.ficha.get("chefe", false) else ("forte" if c.de_elite() else ""))
		f.ferir_com(c, de.habilidade_em(c, float(vela["dano"]), saiu), t.regra["elemento"], t.regra["id"], saiu)
		c.cabe = -1
		t.tirou(c.get_instance_id(), antes - c.vida)
		if vela["estado"] != "":
			c.por_estado(vela["estado"], 0, f)


## Todo corpo em volta se ergue de uma vez. Quem passa das contas dura pouco.
func erguer_cortejo(regra: Dictionary, de: Lutador = null) -> void:
	var c := comando_de(de)
	var onde := c.quem.global_position
	var ergueu := 0
	for corpo: Corpo in corpos.duplicate():
		if ergueu >= int(regra.get("corpos_maximos", 99)):
			break
		if not corpo.usavel() or corpo.global_position.distance_to(onde) > float(regra["raio"]):
			continue
		if contas(c.quem) >= c.contas_maximas + int(regra["extras_maximos"]) and not tem_emprestado(c.quem):
			break
		var l := nascer_lacaio(corpo.position, onde, corpo.elite, c.quem) as Lacaio
		if contas(c.quem) >= c.contas_maximas and not tem_emprestado(c.quem):
			l.dura = float(regra["extra_dura_s"])
		confirmar_lacaio(l, corpo)
		ergueu += 1
	if regra.has("lacaio_dano_pct"):
		c.animo_pct = float(regra["lacaio_dano_pct"])
		c.animo_s = float(regra["por_s"])
	Eventos.cortejo_erguido.emit(onde, float(regra["raio"]))


# --- a vila manda e chama ---

func ordenar(quem: Lutador, regra: Dictionary) -> void:
	for c: Campones in camponeses:
		if c != quem and c.na_luta() and c.distancia(quem) <= float(regra["raio"]):
			c.receber_ordem(float(regra["vale_s"]), float(regra["pausa_vezes"]))
	Eventos.ordem_dada.emit(quem.global_position, float(regra["raio"]))


## Um nome certo solta um morto: ele larga a arma e cai.
func chamar_pelo_nome(quem: Lutador, regra: Dictionary) -> void:
	var perto: Array[Lutador] = lacaios.filter(func(l: Lacaio) -> bool: return l.pronto and l.vivo() and l.distancia(quem) <= float(regra["raio"]))
	perto.sort_custom(func(a: Lutador, b: Lutador) -> bool: return a.distancia(quem) < b.distancia(quem))
	for l in perto.slice(0, int(regra["solta_lacaios"])):
		Eventos.nome_soltou.emit(l.global_position)
		l.morrer()


# --- espaço ---

## Ninguém fica dentro de ninguém. Lacaio não atrapalha o Venâncio: é ele quem sai do caminho.
func _separar(delta: float) -> void:
	var s: Dictionary = regras["separacao"]
	var passo := float(s["velocidade"]) * delta
	var todos := herois()
	for l: Lacaio in lacaios:
		if l.pronto:
			todos.append(l)
	for c: Campones in camponeses:
		if c.estado not in [Campones.Estado.ENTRA, Campones.Estado.FOGE]:
			todos.append(c)
	for i in todos.size():
		for j in range(i + 1, todos.size()):
			var a := todos[i]
			var b := todos[j]
			var minimo := entre_lacaios if a is Lacaio and b is Lacaio else float(s["mesma_equipe"] if a.equipe == b.equipe else s["equipes_diferentes"])
			if a is Campones and b is Campones:
				minimo = maxf(minimo, minf((a as Campones).espaco(), (b as Campones).espaco()))
			if e_heroi(a):
				if (a as Frade).esquivando():  # passa por gente
					continue
				minimo = float(s["frade_e_lacaio"] if b is Lacaio else s["frade_e_campones"])
			var d := b.position - a.position
			d.y = 0.0
			var falta := minimo - d.length()
			if falta <= 0.0:
				continue
			var lado := d.normalized() if d.length() > 0.01 else Vector3.RIGHT.rotated(Vector3.UP, i + j)
			var parte_a := 0.5
			if e_heroi(a):
				parte_a = 0.0 if b is Lacaio else float(s["frade_cede"])
			elif a.ator.acao == "attack" or b.ator.acao == "attack":
				parte_a = 0.0 if a.ator.acao == "attack" else 1.0
			a.mover(-lado * minf(falta * parte_a, passo))
			b.mover(lado * minf(falta * (1.0 - parte_a), passo))
