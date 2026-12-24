class_name Luta
extends Palco
## As regras da luta que valem em qualquer lugar: corpos, exército, dízimo, habilidades e o espaço entre
## as pessoas. Não sabe de grupos, tranqueiras nem vitória: isso é da `Partida` (fase da ponte) ou de
## quem cuidar do mundo. Quem herda chama `passo_da_luta(delta)` a cada passo de física.

var _exercito: Dictionary = Dados.tabela("rpg")["exercito"]
var _do_exercito: Dictionary = Dados.tabela("regras")["exercito"]
var _foco_s := 0.0
## O dano de agora vem do estouro, e não da lâmina de um lacaio.
var estourando := false
## Quanto dois lacaios se afastam um do outro: no mundo é menos, para caber em beco.
var entre_lacaios: float = Dados.tabela("regras")["separacao"]["mesma_equipe"]


## Lugares guardados para quem vai sair de uma emboscada: quem dorme não os toma.
var vagas_reservadas := 0


func passo_da_luta(delta: float) -> void:
	ordem["resta"] = maxf(float(ordem["resta"]) - delta, 0.0)
	_foco_s -= delta
	if _foco_s <= 0.0 or not is_instance_valid(foco) or not foco.vivo():
		foco = null
	frade.max_atacantes = int(_exercito["sem_lacaio"]["atacantes_no_venancio"]) if sem_exercito() \
		else int(regras["medo"]["atacantes_no_venancio"])
	_separar(delta)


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
	if c.ultimo_golpe_de is Lacaio and frade.vivo():
		var quanto := heroi.dizimo()
		(frade as Frade).mudar_calor(quanto)
		Eventos.dizimo_pago.emit(c.global_position, quanto)
	for outro: Campones in camponeses:
		outro.ver_queda(c.global_position)


func virar_corpo(l: Lutador) -> void:
	var c := l as Campones
	var no_chao := corpos.filter(func(o: Corpo) -> bool: return not o.em_uso)
	# cada lacaio além das contas (cortejo) tira o lugar de um corpo: o total de figuras em cena não passa do teto
	var cabem := maxi(int(regras["limites"]["corpos_no_chao"]) - maxi(contas() - int(regras["limites"]["lacaios_vivos"]), 0), 1)
	for i in mini(corpos.size() - cabem + 1, no_chao.size()):
		(no_chao[i] as Corpo).afundar()
	var corpo := Corpo.de(c, c.tipo, int(c.ficha["calor_do_corpo"]))
	corpo.elite = c.de_elite()
	corpo.sumiu.connect(func(qual: Corpo) -> void: corpos.erase(qual))
	corpos.append(corpo)
	add_child(corpo)


## Começa a sair da terra; só vira lacaio de verdade em `confirmar_lacaio`.
func nascer_lacaio(onde: Vector3, olhando: Vector3, elite := false) -> Lutador:
	var l := _novo_lacaio(onde, elite and pode_ter_elite())
	add_child(l)
	l.olhar_para(olhando)
	return l


func _novo_lacaio(onde: Vector3, elite: bool) -> Lacaio:
	return Lacaio.novo(self, onde, elite)


func pode_ter_elite() -> bool:
	return lacaios.filter(func(l: Lacaio) -> bool: return l.elite).size() < int(_exercito["lacaio_de_elite"]["maximo"])


## Contas cheias: o emprestado de menos vida dá o lugar e afunda. Devolve se havia um.
func dispensar_emprestado() -> bool:
	var fora: Lacaio = null
	for l: Lacaio in lacaios:
		if l.emprestado and l.pronto and (fora == null or l.vida < fora.vida):
			fora = l
	if fora == null:
		return false
	perder_lacaio(fora)
	fora.remove_from_group(Lutador.GRUPO)
	fora.desistir(0.6)
	return true


func tem_emprestado() -> bool:
	return lacaios.any(func(l: Lacaio) -> bool: return l.emprestado and l.pronto)


func confirmar_lacaio(l: Lutador, corpo: Corpo) -> void:
	if contas() >= contas_maximas and (l as Lacaio).dura == INF:
		dispensar_emprestado()
	lacaios.append(l)
	corpo.afundar()
	Eventos.contas_mudaram.emit(contas())
	Eventos.lacaio_erguido.emit(l.global_position)
	_espantar(l.global_position)


func perder_lacaio(l: Lutador) -> void:
	if l in lacaios:
		lacaios.erase(l)
		Eventos.contas_mudaram.emit(contas())


func _espantar(onde: Vector3) -> void:
	var e: Dictionary = regras["erguer"]
	for c: Campones in camponeses:
		if c.global_position.distance_to(onde) <= float(e["espanto_raio"]):
			c.espantar(onde, float(e["espanto_s"]), float(e["espanto_intervalo_s"]))


# --- comandos ---

func mirar_em(alvo: Lutador) -> void:
	foco = alvo
	_foco_s = float(_do_exercito["foco_s"])


## Vara, garça e fornada aparecem para ele agora? A Jornada responde pela folga de quem já caiu.
func quer_especiais() -> bool:
	return true


## Quem atira de longe é o alvo que importa: a ordem vai nele, sem pedir mira fina. Direcional para outro lado, vale o direcional.
func mira_da_ordem(alvo: Lutador, ponto: Vector3) -> Dictionary:
	var melhor: Campones = null
	for c: Campones in camponeses:
		if c.ficha.has("tiro") and c.na_luta() and c.distancia(frade) <= float(_do_exercito["ordem_na_flecha_ate"]) \
				and (frade.direcao == Vector3.ZERO or frade.direcao.dot(c.position - frade.position) > 0.0) \
				and (melhor == null or c.distancia(frade) < melhor.distancia(frade)):
			melhor = c
	return {"alvo": melhor, "ponto": melhor.position} if melhor else super(alvo, ponto)


func mandar_avancar(ponto: Vector3, alvo: Lutador, regra: Dictionary) -> void:
	ordem = {"resta": regra["dura_s"], "ponto": ponto, "alvo": alvo, "raio": regra["raio"],
		"dano": 1.0 + float(regra["dano_pct"]) / 100.0, "velocidade": regra["velocidade_vezes"]}
	Eventos.exercito_avancou.emit(ponto, float(regra["raio"]), float(regra["dura_s"]))


## O lacaio mais perto de um inimigo estoura. O golpe é dele: quem cai paga o dízimo.
func estalar_lacaio(regra: Dictionary, dano: int) -> void:
	var l := _quem_estoura(float(regra["raio"]))
	if l == null:
		return
	var onde := l.global_position
	var raio := float(regra["raio"])
	(l as Lacaio).estourar()
	Eventos.lacaio_estourou.emit(onde, raio)
	var pegos: Array[Lutador] = []
	estourando = true
	for c: Campones in camponeses.duplicate():
		if c.na_luta() and c.global_position.distance_to(onde) <= raio:
			var fora := c.global_position - onde
			fora.y = 0.0
			c.empurrar(fora.normalized() * float(regra["empurra_m"]) * float(c.ficha["empurrao"]))
			pegos.append(c)
			c.apanhar(dano, l)
	estourando = false
	estouro_pegou(pegos)


## Entre os prontos, o que pega mais gente; empate, o de menos vida.
func _quem_estoura(raio: float) -> Lutador:
	var melhor: Lutador = null
	var nota := -INF
	for l: Lacaio in lacaios:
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


## Todo corpo em volta se ergue de uma vez. Quem passa das contas dura pouco.
func erguer_cortejo(regra: Dictionary) -> void:
	for corpo: Corpo in corpos.duplicate():
		if not corpo.usavel() or corpo.global_position.distance_to(frade.global_position) > float(regra["raio"]):
			continue
		if contas() >= contas_maximas + int(regra["extras_maximos"]) and not tem_emprestado():
			break
		var l := nascer_lacaio(corpo.position, frade.global_position, corpo.elite) as Lacaio
		if contas() >= contas_maximas and not tem_emprestado():
			l.dura = float(regra["extra_dura_s"])
		confirmar_lacaio(l, corpo)
	Eventos.cortejo_erguido.emit(frade.global_position, float(regra["raio"]))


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
	var todos: Array[Lutador] = [frade]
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
			if a == frade:
				minimo = float(s["frade_e_lacaio"] if b is Lacaio else s["frade_e_campones"])
			var d := b.position - a.position
			d.y = 0.0
			var falta := minimo - d.length()
			if falta <= 0.0:
				continue
			var lado := d.normalized() if d.length() > 0.01 else Vector3.RIGHT.rotated(Vector3.UP, i + j)
			var parte_a := 0.5
			if a == frade:
				parte_a = 0.0 if b is Lacaio else float(s["frade_cede"])
			elif a.ator.acao == "attack" or b.ator.acao == "attack":
				parte_a = 0.0 if a.ator.acao == "attack" else 1.0
			a.mover(-lado * minf(falta * parte_a, passo))
			b.mover(lado * minf(falta * (1.0 - parte_a), passo))
