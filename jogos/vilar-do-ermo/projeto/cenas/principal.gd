extends Node3D
## Cena principal: junta cenário, partida, câmera, tela e som, e troca de partida sem recarregar.
## Métodos sem "_" podem ser chamados pelo robô de testes.

enum Fase { ABERTURA, JOGANDO, PAUSA, VITORIA, DERROTA }

const TITULO := "Vilar do Ermo"

var partida: Partida
var camera := CameraJogo.new()
var hud := Hud.new()
var controle := Controle.new()
var efeitos := Efeitos.new()
var sons := SonsDoJogo.new()
var seta := SetaDoCaminho.new()
var fase := Fase.ABERTURA
var _zona := ""


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for slug: String in Dados.tabela("elenco"):  # nada de travar no primeiro chamado
		Dados.cena(Dados.ficha(slug)["cena"])
	add_child(CenarioPonte.new())
	var c: Dictionary = Dados.tabela("regras")["camera"]
	camera.distancia = float(c["distancia"])
	camera.inclinacao = float(c["inclinacao"])
	camera.volta = float(c["volta"])
	efeitos.camera = camera
	controle.camera = camera
	add_child(camera)  # segue mesmo na pausa, para a abertura já nascer enquadrada
	for no: Node in [controle, efeitos, sons, seta]:
		no.process_mode = Node.PROCESS_MODE_PAUSABLE
		add_child(no)
	camera.make_current()
	add_child(hud)
	hud.pediu.connect(_escolher)
	Eventos.venceu.connect(_venceu)
	Eventos.perdeu.connect(_perdeu)
	_nova_partida()
	_abertura()


# --- o que o robô pode chamar ou conferir ---

func estado() -> String:
	return (Fase.keys()[fase] as String).to_lower()


func zona() -> String:
	return partida.zona()


func calor() -> int:
	return partida.frade.vida


func lacaios() -> int:
	return partida.contas()


func inimigos() -> int:
	return partida.camponeses.size()


func corpos() -> int:
	return partida.corpos.size()


func chamando() -> bool:
	return partida.frade.ator.acao == "summon"


func golpeando() -> bool:
	return partida.frade.ator.acao == "attack"


## Chamado na parte que se vê: o lacaio já rompendo a terra.
func chamado_no_auge() -> bool:
	return chamando() and partida.frade.ator.tempo > 1.3


func corpo_ao_alcance() -> bool:
	return pode_andar() and (partida.frade as Frade).pode_erguer()


## O quadro mais pesado que as regras permitem, no largo: kit 1, 7 lacaios, 8 da vila (com o chefe) e 3 corpos.
func montar_pior_quadro() -> void:
	Dados.progresso["kit"] = 1
	_nova_partida()
	partida.grupos.clear()
	partida.frade.position = Terreno.ponto(0, 32)
	camera.saltar()
	for i in 3:
		var c := partida.criar_campones("restolha", Terreno.ponto(-3.0 + 2.6 * i, 29.5), true)
		c.apanhar(999, partida.frade)
	for i in 7:
		var l := partida.nascer_lacaio(Terreno.ponto(-3.6 + 1.2 * i, 30.8 + 0.7 * (i % 2)), Terreno.ponto(0, 36)) as Lacaio
		partida.lacaios.append(l)
	var quem: Array[String] = ["vizinha", "ajudante", "cepo", "domingos", "restolha", "ajudante", "vizinha", "cepo"]
	for i in quem.size():
		partida.criar_campones(quem[i], Terreno.ponto(-3.8 + 1.1 * i, 34.2 + 0.9 * (i % 2)), true).olhar_para(partida.frade.position)
	Eventos.contas_mudaram.emit(7)


func luta_cheia() -> bool:
	return partida.camponeses.size() >= 5 and partida.contas() >= 4


func avancando() -> bool:
	return partida.avancando()


func estourou() -> bool:
	return float((partida.frade as Frade).recargas.get("estalar", 0.0)) > 7.7


func chefe_golpeando() -> bool:
	return partida.camponeses.any(func(c: Campones) -> bool: return c.ficha.get("chefe", false) and c.golpeando() and c.ator.tempo > 0.2 and c.ator.tempo < 0.36)


func perder_calor(quanto: int) -> void:
	(partida.frade as Frade).mudar_calor(-quanto)


## Põe gente parada em volta, para foto e para conferir os botões sem depender da sorte.
func montar_roda(quantos: int, lacaios_de_pe: int) -> void:
	partida.grupos.clear()
	for i in quantos:
		var a := deg_to_rad(-60.0 + 120.0 * i / maxf(quantos - 1, 1))
		partida.criar_campones("ajudante" if i % 2 else "vizinha", partida.frade.position + Vector3(sin(a), 0, -cos(a)) * 1.5, true)
	for i in lacaios_de_pe:
		var l := partida.nascer_lacaio(partida.frade.position + Vector3(-1.0 + 2.0 * i, 0, 0.6), Vector3(0, 0, -20)) as Lacaio
		partida.lacaios.append(l)
	Eventos.contas_mudaram.emit(partida.contas())


func pode_andar() -> bool:
	return fase == Fase.JOGANDO and not partida.frade.preso()


func kit() -> int:
	return partida.kit


func andou() -> bool:
	return partida.frade.position.distance_to(Terreno.ponto(0, 3)) > 0.8


## Apaga o progresso, para o roteiro começar como na primeira vez.
func zerar_progresso() -> void:
	Dados.progresso = {"versao": Dados.VERSAO}
	Dados.salvar_progresso()


# --- partida ---

func _nova_partida() -> void:
	if partida:
		partida.queue_free()
		remove_child(partida)
	get_tree().call_group("tranqueiras", "fechar")
	partida = Partida.nova({"kit": int(Dados.progresso.get("kit", 0))})
	partida.process_mode = Node.PROCESS_MODE_PAUSABLE
	partida.child_entered_tree.connect(efeitos.vestir_quem_chega)
	add_child(partida)
	for quem: Node in [controle, efeitos, sons]:
		quem.set("frade", partida.frade)
	seta.partida = partida
	camera.alvo = partida.frade
	camera.saltar()
	_zona = ""


## Jogando, ele fica um pouco à esquerda, longe dos botões; com painel aberto, sai de trás dele.
func _enquadrar(com_painel: bool) -> void:
	var em_pe := get_window().size.y > get_window().size.x
	if com_painel:
		camera.desvio = Vector2(0, 3.2) if em_pe else Vector2(3.6, 0.0)
	else:
		camera.desvio = Vector2.ZERO if em_pe else Vector2(0.7, 0.0)


func _comecar() -> void:
	_enquadrar(false)
	partida.frade.ator.process_mode = Node.PROCESS_MODE_INHERIT
	hud.painel.fechar()
	hud.jogando(true)
	fase = Fase.JOGANDO
	get_tree().paused = false


func _abertura() -> void:
	fase = Fase.ABERTURA
	get_tree().paused = true
	partida.frade.ator.process_mode = Node.PROCESS_MODE_ALWAYS  # parado, mas respirando
	hud.jogando(false)
	var linhas: Array[String] = ["Você é Venâncio Cardo. Tome a vila.",
		"Junte um exército: toque em Corpo para erguer quem caiu; segure para colher o calor.",
		"Dedo na esquerda anda. Segure Atacar para bater sem parar."]
	if get_window().size.y > get_window().size.x:
		linhas.append("Fica melhor com o celular deitado.")
	elif not DisplayServer.is_touchscreen_available():
		linhas[2] = "Setas andam. Espaço ataca, E ergue, Q colhe, 1, 2 e 3 comandam."
	_enquadrar(true)
	camera.saltar()
	hud.painel.abrir(TITULO, Estilo.TEXTO, linhas, ["Começar"])


func _pausar() -> void:
	if fase != Fase.JOGANDO or partida.acabou():
		return
	fase = Fase.PAUSA
	get_tree().paused = true
	hud.jogando(false)
	_enquadrar(true)
	hud.painel.abrir("Pausa", Estilo.TEXTO, [partida.bairro["nome"]] as Array[String], ["Continuar", "Recomeçar"])


func _escolher(o_que: String) -> void:
	match o_que:
		"pausar":
			_pausar()
		"Começar", "Continuar":
			_comecar()
		"Recomeçar", "De novo", "Jogar de novo":
			_nova_partida()
			_comecar()


func _venceu(resumo: Dictionary) -> void:
	fase = Fase.VITORIA
	var tempo: float = resumo["tempo"]
	var melhores: Dictionary = Dados.progresso.get("melhor_tempo", {})
	var antes: float = melhores.get(resumo["bairro"], INF)
	melhores[resumo["bairro"]] = minf(tempo, antes)
	Dados.progresso["melhor_tempo"] = melhores
	var tomados: Array = Dados.progresso.get("bairros", [])
	if resumo["bairro"] not in tomados:
		tomados.append(resumo["bairro"])
	Dados.progresso["bairros"] = tomados
	var novo := int(resumo["kit"])
	var ganhou := novo > int(Dados.progresso.get("kit", 0))
	Dados.progresso["kit"] = maxi(novo, int(Dados.progresso.get("kit", 0)))
	Dados.salvar_progresso()
	(partida.frade as Frade).vestir(int(Dados.progresso["kit"]))
	var regra: Dictionary = Dados.tabela("regras")["kits"][str(novo)]
	var linhas: Array[String] = ["%s agora é sua." % partida.bairro["nome"]]
	linhas.append("Tempo %s   Melhor %s%s" % [_relogio(tempo), _relogio(minf(tempo, antes)), "  (novo recorde)" if tempo < antes and antes != INF else ""])
	linhas.append("%s: calor máximo %d%s" % [regra["nome"], Frade.maximo_com(novo), "" if ganhou else " (já é seu)"])
	hud.jogando(false)
	_enquadrar(true)
	hud.painel.abrir("Bairro tomado", Estilo.VERDE, linhas, ["Jogar de novo"])


func _perdeu(quem: String) -> void:
	fase = Fase.DERROTA
	hud.jogando(false)
	var linhas: Array[String] = ["%s apagou o seu calor." % (quem.left(1).to_upper() + quem.substr(1)) if quem != "" else "Seu calor acabou.",
		"Você aguentou %s." % _relogio(partida.tempo)]
	_enquadrar(true)
	hud.painel.abrir("A vila resistiu", Estilo.CALOR_BAIXO.lightened(0.25), linhas, ["De novo"])


static func _relogio(s: float) -> String:
	return "%d:%02d" % [floori(s / 60.0), int(s) % 60]


func _process(_delta: float) -> void:
	if fase == Fase.JOGANDO and partida.zona() != _zona:
		_zona = partida.zona()
		hud.anunciar({"estrada": "A estrada", "ponte": "A ponte", "largo": "O largo"}.get(_zona, ""))
	if Input.is_action_just_pressed("pausar"):
		if fase == Fase.JOGANDO:
			_pausar()
		elif fase == Fase.PAUSA:
			_comecar()


func _notification(aviso: int) -> void:
	# app fora da tela: o jogo espera
	if aviso in [NOTIFICATION_APPLICATION_FOCUS_OUT, NOTIFICATION_APPLICATION_PAUSED] and is_node_ready():
		_pausar()
