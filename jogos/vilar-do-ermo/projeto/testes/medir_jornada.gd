extends Node
## Mede a conquista: o piloto joga o vale numa ordem e cada tentativa de quarteirão, chefe e dobre é contada.
## godot --headless --path projeto --fixed-fps 60 res://testes/medir_jornada.tscn -- --ordem=casal_do_souto,vilar_do_ermo,pedralva
##   --sementes=0-3 [--estrategia=misturar] [--esquiva=0.65] [--vagar=1] [--limite=2400] [--ossario=1] [--ajuste=lacaio/dano:6]

var _j: Jornada
var _p: Node
var _etapas: Array = []
var _comeco := 0.0
var _nome := ""


func _ready() -> void:
	var op := {"estrategia": "misturar", "sementes": "0-0", "esquiva": "0.65", "vagar": "1", "ordem": "casal_do_souto,vilar_do_ermo,pedralva", "limite": "2400", "ossario": "1", "corta": "0.5"}
	for arg in OS.get_cmdline_user_args():
		var par := arg.trim_prefix("--").split("=")
		if par.size() == 2:
			op[par[0]] = par[1]
	Ator.so_regras = true
	_ajustar(op.get("ajuste", ""))
	var regiao := Regiao.criar()
	Eventos.quarteirao_caiu.connect(func(l: String, q: int) -> void: _marcar("%s q%d" % [l, q], true))
	Eventos.perdeu.connect(func(_q: String) -> void:
		if _j.coluna.ativa() and _j.coluna.bando.fase == Bando.Fase.ACORDADO:
			_na_coluna += 1
			_marcar("coluna", false)
		else:
			_marcar(_onde(), false))
	Eventos.coluna_saiu.connect(func(_d: String, _p2: String, _n: int) -> void: _coluna = "saiu")
	Eventos.coluna_chegou.connect(func(_p2: String, _n: int) -> void: _coluna = "chegou")
	Eventos.coluna_acabou.connect(func(como: String, _l: String) -> void:
		_coluna = _coluna + " " + como
		if como == "caiu":
			_marcar("coluna", true))
	Eventos.lugar_caiu.connect(func(l: String) -> void:
		_marcar("%s dobre" % l, true)
		var g: Dictionary = (_j.conquistas[l] as Conquista).golpes
		var soma: float = maxf(g.values().reduce(func(s: float, v: Variant) -> float: return s + float(v), 0.0), 1.0)
		_habitos.append([l, _j.mundo.habito, roundi(100.0 * float(g.get("estalar", 0)) / soma), roundi(100.0 * float(g.get("lacaios", 0)) / soma), roundi(100.0 * float(g.get("golpe", 0)) / soma)]))
	Eventos.grupo_vencido.connect(func(id: String) -> void:
		if id.ends_with("_chefe"):
			_marcar("%s chefe" % id.trim_suffix("_chefe"), true))
	var faixa: PackedStringArray = op["sementes"].split("-")
	for s in range(int(faixa[0]), int(faixa[1]) + 1):
		await _jogar(regiao, op, s)
	get_tree().quit()


func _ajustar(tudo: String) -> void:
	for ajuste: String in tudo.split(",", false):
		var tabela := "regras"
		for t: String in ["rpg", "mundo", "defesas"]:
			if ajuste.begins_with(t + ":"):
				tabela = t
				ajuste = ajuste.trim_prefix(t + ":")
		var caminho := ajuste.get_slice(":", 0).split("/")
		var onde: Dictionary = Dados.tabela(tabela)
		for i in caminho.size() - 1:
			onde = onde[caminho[i]]
		onde[caminho[-1]] = JSON.parse_string(ajuste.get_slice(":", 1).replace(";", ","))


func _onde() -> String:
	var c := _j.conquista_aqui()
	if c == null:
		return "campo"
	match c.etapa:
		Conquista.Etapa.QUARTEIROES:
			return "%s q%d" % [c.planta.id, c.planta.quarteirao_em(Vector2(_j.frade.position.x, _j.frade.position.z))]
		Conquista.Etapa.CHEFE:
			return "%s chefe" % c.planta.id
	return "%s dobre" % c.planta.id


func _marcar(o_que: String, venceu: bool) -> void:
	_etapas.append({"o": o_que, "v": venceu, "t": snappedf(_j.tempo, 1.0), "nv": _j.heroi.nivel, "l": _j.lacaios.size(), "quem": (_j.frade as Frade).ultimo_agressor if not venceu else "",
		"calor": roundi(100.0 * _calor_antes / _j.frade.vida_maxima), "min": roundi(_pior)})
	_pior = 100.0


## Como a coluna acabou, mortes contra ela e o hábito depois de cada conquista.
var _coluna := ""
var _na_coluna := 0
var _habitos: Array = []
var _calor_antes := 100
var _pior := 100.0


func _jogar(regiao: Regiao, op: Dictionary, semente: int) -> void:
	seed(semente)
	_etapas = []
	_coluna = ""
	_na_coluna = 0
	_habitos = []
	_j = Jornada.nova({"regiao": regiao, "semente": semente, "cenario": false})
	add_child(_j)
	_p = (load("res://testes/piloto_mundo.gd") as GDScript).new()
	_p.set("ordem", Array(String(op["ordem"]).split(",")))
	_p.set("corta", float(op["corta"]))
	_p.set("sem_ossario", op["ossario"] == "0")
	add_child(_p)
	_p.call("preparar", _j, op["estrategia"], semente, float(op["esquiva"]), float(op["vagar"]))
	var limite := float(op["limite"])
	var alvo: int = String(op["ordem"]).split(",").size()
	var trava := 0.0
	var antes := 0
	while _j.tempo < limite and _j.mundo.conquistas() < alvo:
		_calor_antes = _j.frade.vida
		_pior = minf(_pior, 100.0 * _j.frade.vida / _j.frade.vida_maxima)
		await get_tree().physics_frame
		trava = trava + 1.0 / 60.0 if _j.quedas == antes and _j.sem_luta > 1.0 else 0.0
		antes = _j.quedas
		if trava > 150.0:
			break
	if _j.tempo >= limite:
		trava = 999.0
	print("JORNADA ", JSON.stringify({"s": semente, "ordem": op["ordem"], "t": roundi(_j.tempo), "tomadas": _j.mundo.conquistas(), "mortes": _j.mortes, "nivel": _j.heroi.nivel,
		"travou": [] if trava < 150.0 else [snappedf(_j.frade.position.x, 0.1), snappedf(-_j.frade.position.z, 0.1), _onde(), _j.lacaios.size(), _j.camponeses.map(func(c: Campones) -> String: return "%s %s %.0f" % [c.tipo, Campones.Estado.keys()[c.estado], c.distancia(_j.frade)])],
		"equip": _j.heroi.equipado.values().map(func(i: Dictionary) -> int: return int(i["nivel"])), "etapas": _etapas,
		"coluna": {"como": _coluna, "baixas": _j.conquistas.values().reduce(func(s: int, c: Conquista) -> int: return s + c.na_estrada(), 0), "mortes": _na_coluna},
		"habitos": _habitos,
		"defesas": _j.conquistas.keys().map(func(id: String) -> String: return (_j.conquistas[id] as Conquista).cartao)}))
	_p.queue_free()
	_j.queue_free()
	await get_tree().process_frame
	await get_tree().process_frame
