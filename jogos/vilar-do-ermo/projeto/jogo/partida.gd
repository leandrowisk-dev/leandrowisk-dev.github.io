class_name Partida
extends Palco
## Uma partida num bairro: quem está em pé, quem caiu, as contas do terço, vitória e derrota.
## Só regra. Cenário, tela e som ficam de fora e escutam `Eventos`.

var bairro_id := "ponte"
var bairro: Dictionary = {}
var kit := 0
var tempo := 0.0
var grupos: Array[Grupo] = []
var _venancio: Frade
var _fim := 0.0
var _tocou := false
var _cortejo := false


## `com`: kit, semente, vazia (sem grupos, para testes de regra).
static func nova(com: Dictionary = {}) -> Partida:
	var p := Partida.new()
	p.name = "Partida"
	p.bairro = p.regras["bairros"][p.bairro_id]
	p.kit = int(com.get("kit", 0))
	p.sorte.seed = int(com.get("semente", 0)) if com.has("semente") else randi()
	p.terreno = Terreno.new(p.bairro)
	if not com.get("vazia", false):
		for g: Dictionary in p.bairro["grupos"]:
			p.grupos.append(Grupo.new(p, g, p.grupo))
	return p


func _ready() -> void:
	var inicio: Dictionary = bairro["inicio"]
	_venancio = Frade.novo(self, Terreno.ponto(float(inicio["x"]), float(inicio["avanco"])), kit)
	frade = _venancio
	add_child(frade)
	_venancio.vestir(kit)
	frade.olhar_para(frade.position + Vector3.FORWARD)
	Eventos.partida_comecou.emit(frade.vida, frade.vida_maxima)


func grupo(id: String) -> Grupo:
	for g in grupos:
		if g.id == id:
			return g
	return null


## Boneco ou inimigo avulso, sem grupo (testes).
func criar_campones(tipo: String, onde: Vector3, parado := false) -> Campones:
	var c := Campones.novo(self, tipo, onde)
	receber_campones(c)
	c.parado = parado
	c.chegou_ao_posto.connect(c.lutar)
	c.lutar()
	return c


func queda_na_vila(c: Lutador) -> void:
	camponeses.erase(c)
	for g in grupos:
		g.caiu(c)
	for outro: Campones in camponeses:
		outro.ver_queda(c.global_position)
	for g in grupos:
		if g.vencido():
			_abrir_depois_de(g.id)


func virar_corpo(l: Lutador) -> void:
	var c := l as Campones
	var no_chao := corpos.filter(func(o: Corpo) -> bool: return not o.em_uso)
	if corpos.size() >= int(regras["limites"]["corpos_no_chao"]) and not no_chao.is_empty():
		(no_chao[0] as Corpo).afundar()
	var corpo := Corpo.de(c, c.tipo, int(c.ficha["calor_do_corpo"]))
	corpo.sumiu.connect(func(qual: Corpo) -> void: corpos.erase(qual))
	corpos.append(corpo)
	add_child(corpo)
	if acabou():
		corpo.usar()
	if _cortejo:
		_erguer_do_cortejo(corpo)


## Começa a sair da terra; só vira lacaio de verdade em `confirmar_lacaio`.
func nascer_lacaio(onde: Vector3, olhando: Vector3) -> Lutador:
	var l := Lacaio.novo(self, onde)
	add_child(l)
	l.olhar_para(olhando)
	return l


func confirmar_lacaio(l: Lutador, corpo: Corpo) -> void:
	lacaios.append(l)
	corpo.afundar()
	Eventos.contas_mudaram.emit(contas())
	Eventos.lacaio_erguido.emit(l.global_position)
	var e: Dictionary = regras["erguer"]
	for c: Campones in camponeses:
		if c.global_position.distance_to(l.global_position) <= float(e["espanto_raio"]):
			c.espantar(l.global_position, float(e["espanto_s"]), float(e["espanto_intervalo_s"]))


func perder_lacaio(l: Lutador) -> void:
	if l in lacaios:
		lacaios.erase(l)
		Eventos.contas_mudaram.emit(contas())


## Vitória: a campainha chama todo corpo do chão, sem custo nem limite.
func erguer_todos() -> void:
	_cortejo = true
	for c: Corpo in corpos.duplicate():
		_erguer_do_cortejo(c)


## Próximo ponto do caminho, para a seta; `Vector3.INF` quando não há para onde ir.
func proximo_destino() -> Vector3:
	for g in grupos:
		if not g.disparado:
			if g.criado and g.dados["gatilho"]["tipo"] == "avanco":
				return terreno.rumo(frade.position, Terreno.ponto(0.0, float(g.dados["gatilho"]["valor"]) + 1.5))
			return Vector3.INF
	return Vector3.INF


func inimigo_perto(raio: float) -> bool:
	return camponeses.any(func(c: Lutador) -> bool: return c.distancia(frade) <= raio)


func _physics_process(delta: float) -> void:
	# a derrota vem primeiro: se os dois caem juntos, vale a derrota
	if estado in [Estado.JOGANDO, Estado.VENCENDO] and not frade.vivo():
		_perder()
	match estado:
		Estado.JOGANDO:
			tempo += delta
			for g in grupos:
				g.passo(delta)
			_separar(delta)
			if not grupos.is_empty() and grupos.all(func(g: Grupo) -> bool: return g.vencido()):
				estado = Estado.VENCENDO
				_fim = 0.0
				_venancio.protegido = true
				for c in corpos:
					c.usar()
		Estado.VENCENDO:
			_fim += delta
			if not _tocou and _fim >= float(regras["fim"]["vitoria_espera_s"]) and not frade.preso():
				_tocou = true
				_venancio.celebrar()
			if _fim >= float(regras["fim"]["vitoria_painel_s"]) and _cortejo:
				estado = Estado.VENCIDA
				Eventos.venceu.emit({"bairro": bairro_id, "tempo": tempo, "kit": int(bairro["premio_kit"])})
		Estado.PERDENDO:
			_fim += delta
			if _fim >= float(regras["fim"]["derrota_painel_s"]):
				estado = Estado.PERDIDA
				Eventos.perdeu.emit(_venancio.ultimo_agressor)


func _perder() -> void:
	estado = Estado.PERDENDO
	_fim = 0.0
	for l: Lutador in lacaios.duplicate():
		l.morrer()
	for c: Campones in camponeses:
		c.parar()


func _abrir_depois_de(grupo_id: String) -> void:
	for t: Dictionary in bairro["tranqueiras"]:
		if t["abre_ao_vencer"] == grupo_id and terreno.fechadas.has(t["id"]):
			Eventos.tranqueira_abriu.emit(t["id"])
			get_tree().create_timer(float(bairro["tranqueira_abre_s"]), false, true).timeout.connect(terreno.abrir.bind(t["id"]))


func _erguer_do_cortejo(corpo: Corpo) -> void:
	var l := nascer_lacaio(corpo.position, frade.global_position) as Lacaio
	l.figurante = true
	corpo.afundar()


## Ninguém fica dentro de ninguém. Lacaio não atrapalha o Venâncio: é ele quem sai do caminho.
func _separar(delta: float) -> void:
	var s: Dictionary = regras["separacao"]
	var passo := float(s["velocidade"]) * delta
	var todos: Array[Lutador] = [frade]
	for l: Lacaio in lacaios:
		if l.pronto:
			todos.append(l)
	for c: Campones in camponeses:
		if c.estado != Campones.Estado.ENTRA:
			todos.append(c)
	for i in todos.size():
		for j in range(i + 1, todos.size()):
			var a := todos[i]
			var b := todos[j]
			var minimo := float(s["mesma_equipe"] if a.equipe == b.equipe else s["equipes_diferentes"])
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
				parte_a = 0.0 if b is Lacaio else 1.0
			elif a.ator.acao == "attack" or b.ator.acao == "attack":
				parte_a = 0.0 if a.ator.acao == "attack" else 1.0
			a.mover(-lado * minf(falta * parte_a, passo))
			b.mover(lado * minf(falta * (1.0 - parte_a), passo))
