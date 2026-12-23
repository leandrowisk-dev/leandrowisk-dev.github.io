class_name Passeio
extends Palco
## O mundo para andar: Venâncio, 7 lacaios, mapa e a mancha crescendo por ordem de quem chama.
## Sem luta. É a cena `cenas/mundo.tscn`; os métodos sem "_" são do robô e dos testes.

@export var com_lacaios := 7

var regiao: Regiao
var estado_mundo: EstadoDoMundo
var corrupcao: Corrupcao
var blocos: Blocos
var ceu := Ceu.new()
var camera := CameraJogo.new()
var controle := Controle.new()
var ritmo := RitmoDeAnimacao.new()
var seta := SetaDoMundo.new()
var cortejo: Cortejo
var mapa: Mapa
var tela: TelaDoMundo
var destino := ""
## O robô e os testes andam sozinhos por aqui.
var guia := PackedVector3Array()
## Quem põe o dedo na tela (o robô). Sem ele, o passeio empurra o Venâncio direto.
var mover_dedo := _empurrar
## O que se vê quadro a quadro: o pior atraso de bloco, para o teste.
var buracos := 0
var _na_estrada := true
var _lugar := ""
var _andar: Dictionary = Dados.tabela("mundo")["andar"]
var _biomas: Dictionary = Dados.tabela("locais")["biomas"]


func _ready() -> void:
	_montar(Regiao.criar())


func _montar(r: Regiao) -> void:
	regiao = r
	terreno = regiao.terreno
	corrupcao = Corrupcao.new(regiao)
	estado_mundo = EstadoDoMundo.new(regiao, corrupcao, ceu)
	blocos = Blocos.new(regiao, corrupcao)
	add_child(ceu)
	add_child(blocos)
	add_child(estado_mundo)
	cortejo = Cortejo.new(regiao.terreno)
	add_child(ritmo)
	frade = Frade.novo(self, Regiao.em3(regiao.inicio), int(Dados.progresso.get("kit", 0)))
	add_child(frade)
	SombraSimples.vestir(frade)
	ritmo.foco = frade
	ritmo.sempre = [frade.ator] as Array[Ator]
	blocos.foco = frade
	cortejo.recomecar(frade.position, Vector3.FORWARD)
	for i in com_lacaios:
		_novo_lacaio(cortejo.lugar(i))
	_observar()
	var c: Dictionary = Dados.tabela("regras")["camera"]
	camera.distancia = float(c["distancia"])
	camera.inclinacao = float(c["inclinacao"])
	camera.volta = float(c["volta"])
	camera.alvo = frade
	add_child(camera)
	camera.make_current()
	camera.saltar()
	controle.frade = frade
	controle.camera = camera
	add_child(controle)
	seta.frade = frade
	seta.terreno = regiao.terreno
	add_child(seta)
	mapa = Mapa.new(estado_mundo)
	tela = TelaDoMundo.new(mapa)
	add_child(tela)
	tela.pediu_mapa.connect(abrir_mapa)
	tela.pediu_usar.connect(func() -> void: estado_mundo.usar(frade.position))
	mapa.fechou.connect(fechar_mapa)
	mapa.marcou.connect(_marcar)
	mapa.viajou.connect(viajar)
	estado_mundo.local_descoberto.connect(func(l: Dictionary) -> void: tela.anunciar("Ao longe: %s" % l["nome"]))
	estado_mundo.entrou_no_local.connect(func(l: Dictionary) -> void: tela.anunciar(l["nome"]))
	estado_mundo.lugar_tomado.connect(func(id: String) -> void: tela.anunciar("%s é sua" % regiao.lugar(id).nome, Estilo.VERDE))
	blocos.preparar(frade.position)


func _novo_lacaio(onde: Vector3) -> LacaioDoMundo:
	var l := LacaioDoMundo.novo_no_mundo(self, onde, cortejo)
	lacaios.append(l)
	add_child(l)
	SombraSimples.vestir(l)
	return l


func _observar() -> void:
	blocos.observados = [frade] as Array[Node3D]
	for l in lacaios:
		blocos.observados.append(l)


func perder_lacaio(l: Lutador) -> void:
	lacaios.erase(l)
	_observar()


func _physics_process(delta: float) -> void:
	var c := Vector2(frade.position.x, frade.position.z)
	_velocidade(c)
	_seguir_guia()
	cortejo.andar(frade.position)
	_separar(delta)
	estado_mundo.andar(frade.position)
	corrupcao.passo(delta)
	for l in regiao.lugares:  # no passeio não há quem arrombe: a lenha cai quando ele chega perto
		for t in l.tranqueiras:
			if terreno.fechadas.has(t["id"]) and (t["c"] as Vector2).distance_to(c) < 3.2:
				blocos.abrir_tranqueira(t["id"])
	if Engine.get_physics_frames() % 6 == 0:
		buracos += int(blocos.atrasado(frade.position))
		_contar(c)


func _velocidade(c: Vector2) -> void:
	var uso := regiao.uso_em(c)
	_na_estrada = uso in [Regiao.Uso.ESTRADA, Regiao.Uso.LUGAR, Regiao.Uso.RIO]
	var vezes := 1.0 if _na_estrada else float((_biomas[regiao.paisagem_em(c)] as Dictionary).get("fora_da_estrada_vezes", _andar["fora_da_estrada_vezes"]))
	frade.velocidade = float(_andar["velocidade_estrada"]) * vezes


func _separar(delta: float) -> void:
	var r: Dictionary = Dados.tabela("mundo")["cortejo"]
	var passo := float(r["empurra_ms"]) * delta
	for i in lacaios.size():
		var a := lacaios[i]
		for j in range(i + 1, lacaios.size()):
			_afastar(a, lacaios[j], float(r["entre_lacaios_m"]), passo, 0.5)
		_afastar(a, frade, float(r["do_venancio_m"]), passo * 1.6, 1.0)


func _afastar(a: Lutador, b: Lutador, minimo: float, passo: float, parte: float) -> void:
	var d := a.position - b.position
	d.y = 0.0
	var falta := minimo - d.length()
	if falta <= 0.0:
		return
	var lado := d.normalized() if d.length() > 0.01 else Vector3.RIGHT.rotated(Vector3.UP, a.get_index())
	a.mover(lado * minf(falta * parte, passo))
	if parte < 1.0:
		b.mover(-lado * minf(falta * (1.0 - parte), passo))


func _contar(c: Vector2) -> void:
	var l := regiao.lugar_em(c)
	var texto: String = _biomas[regiao.paisagem_em(c)]["nome"]
	if l:
		texto = "%s, quarteirão %d de %d" % [l.nome, l.quarteirao_em(c) + 1, l.quarteiroes.size()]
	elif not estado_mundo.local_atual.is_empty():
		texto = estado_mundo.local_atual["nome"]
	tela.dizer_onde(texto)
	var agora := l.id if l else ""
	if agora != _lugar:
		_lugar = agora
		if l:
			tela.anunciar(l.nome, Estilo.VERDE if estado_mundo.tomado(l.id) else Estilo.TEXTO)
	tela.pode_usar(not estado_mundo.ponto_de_uso(frade.position).is_empty())
	if destino != "":
		var d := mapa.folha.onde_fica(destino).distance_to(c)
		tela.dizer_destino("%s: %d m" % [_nome_de(destino), roundi(d)])
		if d < 6.0:
			_marcar(destino)


func _nome_de(id: String) -> String:
	if id == "mosteiro":
		return "São Romão do Ermo"
	var l := regiao.lugar(id)
	if l:
		return l.nome
	return regiao.locais.lista.filter(func(q: Dictionary) -> bool: return q["id"] == id)[0]["nome"]


# --- mapa ---

func abrir_mapa() -> void:
	get_tree().paused = true
	mapa.process_mode = Node.PROCESS_MODE_ALWAYS
	get_viewport().disable_3d = true  # o mapa cobre tudo: não paga o mundo por baixo
	tela.jogando(false)
	mapa.abrir(frade.position, frade.global_basis.z, destino)


func fechar_mapa() -> void:
	mapa.hide()
	get_viewport().disable_3d = false
	tela.jogando(true)
	get_tree().paused = false


## Marca (ou desmarca) o destino da seta e volta ao jogo.
func _marcar(id: String) -> void:
	destino = "" if destino == id else id
	seta.marcar(Regiao.em3(mapa.folha.onde_fica(destino)) if destino != "" else Vector3.INF)
	tela.dizer_destino("")
	if mapa.visible:
		fechar_mapa()


func viajar(id: String) -> void:
	var onde := estado_mundo.destino_de_viagem(id)
	if onde == Vector3.INF:
		return
	fechar_mapa()
	por_em(onde.x, -onde.z)


# --- o que o robô pode chamar ou conferir ---

## Só o cenário (para medir o peso dele) ou de volta com gente.
func mostrar_gente(sim: bool) -> void:
	for quem: Node3D in [frade as Node3D] + lacaios + camponeses:
		quem.visible = sim


## Leva o Venâncio e o exército para um ponto (x, avanço).
func por_em(x: float, avanco_m: float) -> void:
	var c := regiao.terreno.limitar(frade.position, Vector3(x, 0, -avanco_m), 0.4)
	frade.position = c
	cortejo.recomecar(c, frade.global_basis.z)
	for i in lacaios.size():
		lacaios[i].position = terreno.limitar(c, cortejo.lugar(i), 0.3)
	camera.saltar()
	blocos.preparar(c)


func ir_para_lugar(id: String) -> void:
	var c: Vector2 = regiao.lugar(id).praca["c"]
	por_em(c.x, -c.y)


func ir_para_quarteirao(id: String, i: int) -> void:
	var c: Vector2 = regiao.lugar(id).quarteiroes[int(i)]["bau"]
	por_em(c.x, -c.y)


func ir_para_local(id: String) -> void:
	for l in regiao.locais.lista:
		if l["id"] == id:
			var c: Vector2 = l["pontos"]["usar"][0]
			por_em(c.x, -c.y)


## Um campo de centeio em pé, para a foto.
func ir_para_seara() -> void:
	for q in regiao.parcelas:
		if q["tipo"] == "centeio" and (q["c"] as Vector2).distance_to(regiao.inicio) > 30.0:
			var c := Planta.para_fora(q, Vector2(0, (q["meia"] as Vector2).y + 2.0))
			por_em(c.x, -c.y)
			return


func corromper(lugar: String, quarteirao: int) -> void:
	estado_mundo.corromper(lugar, int(quarteirao))


func tomar(lugar: String) -> void:
	estado_mundo.tomar(lugar)


func onde_estou() -> String:
	return _lugar


func descobertos() -> int:
	return estado_mundo.visitas.values().count(EstadoDoMundo.Visita.DESCOBERTO) + estado_mundo.visitas.values().count(EstadoDoMundo.Visita.VISITADO)


func local_em_que_estou() -> String:
	return estado_mundo.local_atual.get("id", "")


func mapa_aberto() -> bool:
	return mapa.visible


func destino_marcado() -> String:
	return destino


func ceu_agora() -> int:
	return ceu.passo


func lacaios_perto() -> int:
	return lacaios.filter(func(l: Lutador) -> bool: return l.distancia(frade) < 9.0).size()


func faltam(lugar: String) -> int:
	return estado_mundo.faltam(lugar)


func buracos_vistos() -> int:
	return buracos


## Anda sozinho, com o dedo no direcional, até a praça de um lugar ou o ponto de um local.
func andar_ate(id: String) -> void:
	if Robo.has_method("_andar") and Robo.is_processing():
		mover_dedo = Robo._andar
	guia = regiao.terreno.caminho(frade.position, Regiao.em3(mapa.folha.onde_fica(id)))


func parado() -> bool:
	return guia.is_empty()


func _seguir_guia() -> void:
	if guia.is_empty():
		return
	# larga o que já ficou para trás: o ponto mais perto entre os próximos
	var perto := 0
	for i in mini(guia.size(), 10):
		if guia[i].distance_squared_to(frade.position) < guia[perto].distance_squared_to(frade.position):
			perto = i
	guia = guia.slice(perto)
	while not guia.is_empty() and guia[0].distance_to(frade.position) < 1.0:
		guia.remove_at(0)
	if guia.is_empty():
		mover_dedo.call(Vector3.ZERO)
		return
	var alvo := terreno.rumo(frade.position, guia[mini(2, guia.size() - 1)])
	var d := alvo - frade.position
	d.y = 0.0
	mover_dedo.call(d.normalized())


func _empurrar(d: Vector3) -> void:
	controle.set_physics_process(d == Vector3.ZERO)
	frade.direcao = d


## O quadro mais pesado da fatia: 7 lacaios, 8 inimigos e 3 corpos na praça de Pedralva.
func montar_pior_quadro() -> void:
	frade.vestir(3)
	ir_para_lugar("pedralva")
	var c := frade.position
	for i in 8:
		var a := i * TAU / 8.0
		var n := Campones.novo(self, "cepo" if i % 2 else "restolha", terreno.limitar(c, c + Vector3(cos(a), 0, sin(a)) * 4.2, 0.4))
		camponeses.append(n)
		add_child(n)
		SombraSimples.vestir(n)
		n.set_physics_process(false)
		n.ator.locomover(2.4)
	for i in 3:
		var n := Campones.novo(self, "restolha", c + Vector3(-2.0 + 1.7 * i, 0, 2.2))
		add_child(n)
		n.set_physics_process(false)
		n.ator.agir("death")
