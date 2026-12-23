extends Node
## Mede o equilíbrio e o ritmo da luta: joga N partidas por estratégia, sem desenho, o mais rápido que der.
## godot --headless --path projeto --fixed-fps 60 res://testes/medir.tscn -- --estrategia=misturar --sementes=0-19 [--esquiva=0.65] [--kit=0] [--vagar=1]
## --estrategia=bancada mede só o golpe, em bonecos parados: atraso do toque ao acerto e dano em 5 s.

## Inimigo acordado a até isto do Venâncio conta como luta.
const PERTO := 8.0

var _p: Partida
var _soma: Dictionary = {}
var _primeiro: Dictionary = {}


func _ready() -> void:
	var op := {"estrategia": "misturar", "sementes": "0-9", "esquiva": "0.65", "kit": "0", "vagar": "1"}
	for arg in OS.get_cmdline_user_args():
		var par := arg.trim_prefix("--").split("=")
		if par.size() == 2:
			op[par[0]] = par[1]
	Ator.so_regras = true
	# experimento sem mexer no arquivo: --ajuste=inimigos/cepo/dano:30,rpg:habilidades/estalar/recarga_s:6
	for ajuste: String in String(op.get("ajuste", "")).split(",", false):
		var tabela := "regras"
		if ajuste.begins_with("rpg:"):
			tabela = "rpg"
			ajuste = ajuste.trim_prefix("rpg:")
		var caminho := ajuste.get_slice(":", 0).split("/")
		var onde: Variant = Dados.tabela(tabela)
		for i in caminho.size() - 1:
			onde = onde[int(caminho[i])] if onde is Array else onde[caminho[i]]
		onde[int(caminho[-1]) if onde is Array else caminho[-1]] = JSON.parse_string(ajuste.get_slice(":", 1).replace(";", ","))
	if op["estrategia"] == "bancada":
		await _bancada()
		get_tree().quit()
		return
	Eventos.golpe_acertou.connect(_contar_golpe)
	Eventos.personagem_morreu.connect(_contar_queda)
	Eventos.lacaio_erguido.connect(func(_o: Vector3) -> void: _soma["erguidos"] += 1)
	Eventos.calor_colhido.connect(func(_o: Vector3, _q: int) -> void: _soma["colhidos"] += 1)
	var faixa: PackedStringArray = op["sementes"].split("-")
	for s in range(int(faixa[0]), int(faixa[1]) + 1):
		await _jogar(op["estrategia"], s, float(op["esquiva"]), int(op["kit"]), float(op["vagar"]))
	get_tree().quit()


func _jogar(estrategia: String, semente: int, esquiva: float, kit: int, vagar: float) -> void:
	seed(semente)
	_primeiro.clear()
	_soma = {"dano": 0, "erguidos": 0, "colhidos": 0, "luta": 0.0, "quedas": 0, "golpes": 0, "acertos": 0, "dano_dele": 0,
		"dano_dos_lacaios": 0, "dano_das_ordens": 0, "lacaios_x_s": 0.0, "lacaios_caidos": 0, "derrubar": {}, "faz": {}, "habilidades": 0}
	_p = Partida.nova({"semente": semente, "kit": kit})
	add_child(_p)
	var piloto: Node = load("res://testes/piloto.gd").new()
	add_child(piloto)
	piloto.preparar(_p, estrategia, semente, esquiva, vagar)
	var zona := ""
	var antes := 0.0
	var frade: Frade = _p.frade
	while not _p.acabou() and _p.tempo < 420.0:
		await get_tree().physics_frame
		zona = _p.zona()
		var atacando := frade.ator.tempo if frade.ator.acao == "attack" else 99.0
		if atacando < antes:
			_soma["golpes"] += 1
		antes = atacando
		if _p.camponeses.any(func(c: Campones) -> bool: return c.na_luta() and c.distancia(frade) <= PERTO):
			_soma["luta"] += 1.0 / 60.0
			var faz: String = frade.ator.acao
			if faz in ["walk", "run", "idle", ""]:
				faz = "anda" if frade.direcao.length() > 0.1 else "parado"
			_soma["faz"][faz] = _soma["faz"].get(faz, 0.0) + 1.0 / 60.0
			_soma["lacaios_x_s"] += _p.contas() / 60.0
	var fim := "tempo"
	if _p.acabou():
		fim = "venceu" if frade.vivo() else "perdeu"
	_soma.merge({"e": estrategia, "s": semente, "fim": fim, "t": snappedf(_p.tempo, 0.1), "calor": frade.vida, "zona": zona,
		"quem": frade.ultimo_agressor, "habilidades": piloto.contagem.get("habilidades", 0)}, true)
	print("PARTIDA ", JSON.stringify(_soma))
	piloto.queue_free()
	_p.queue_free()
	await get_tree().process_frame
	await get_tree().process_frame


func _contar_golpe(quem: Node3D, alvo: Node3D, quanto: int) -> void:
	if alvo == _p.frade:
		_soma["dano"] += quanto
	elif alvo is Campones:
		if quem == _p.frade:
			_soma["acertos"] += 1
			_soma["dano_dele"] += quanto
		elif quem is Lacaio and not (quem as Lacaio).vivo():
			_soma["dano_das_ordens"] += quanto  # estalar é escolha do jogador
		else:
			_soma["dano_dos_lacaios"] += quanto
		if not _primeiro.has(alvo):
			_primeiro[alvo] = _p.tempo


func _contar_queda(quem: Node3D) -> void:
	if quem is Lacaio:
		_soma["lacaios_caidos"] += 1
	elif quem is Campones:
		_soma["quedas"] += 1
		var tipo: String = (quem as Campones).tipo
		if not _soma["derrubar"].has(tipo):
			_soma["derrubar"][tipo] = []
		_soma["derrubar"][tipo].append(snappedf(_p.tempo - float(_primeiro.get(quem, _p.tempo)), 0.01))


## Quatro bonecos num arco à frente: quanto demora o primeiro acerto e quanto dano sai em 5 s, sem errar o botão.
func _bancada() -> void:
	var tabela: Dictionary = Dados.tabela("regras")["inimigos"]
	tabela["cepo"]["vida"] = 9999
	_p = Partida.nova({"vazia": true, "semente": 1})
	add_child(_p)
	await get_tree().physics_frame
	var f: Frade = _p.frade
	var lugares: Array[Vector3] = []
	for x: float in [-0.9, -0.3, 0.3, 0.9]:
		lugares.append(f.position + Vector3(x, 0, -1.2))
		_p.criar_campones("cepo", lugares[-1], true)
	var passo := [0]
	var primeiro := [-1]
	var total := [0]
	var acertos := [0]
	Eventos.golpe_acertou.connect(func(_q: Node3D, _a: Node3D, d: int) -> void:
		if primeiro[0] < 0:
			primeiro[0] = passo[0]
		total[0] += d
		acertos[0] += 1)
	var golpes := 0
	var antes := 99.0
	for i in 300:
		passo[0] = i
		for n in 4:
			_p.camponeses[n].position = lugares[n]
		if not f.preso():
			f.pedir("atacar")
		await get_tree().physics_frame
		var agora := f.ator.tempo if f.ator.acao == "attack" else 99.0
		if agora < antes:
			golpes += 1
		antes = agora
	print("BANCADA ", JSON.stringify({"toque_ao_acerto_s": snappedf((primeiro[0] + 1) / 60.0, 0.01), "golpes_por_s": golpes / 5.0,
		"alvos_por_golpe": snappedf(float(acertos[0]) / maxi(golpes, 1), 0.1), "dano_por_s": total[0] / 5.0}))
	_p.queue_free()
	await get_tree().process_frame
