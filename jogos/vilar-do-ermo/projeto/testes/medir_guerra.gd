extends Node
## Mede a guerra (resistencia.md, 7): o piloto joga com um perfil durante um tempo fixo, e conta tramas, quedas, mortes e respostas.
## godot --headless --path projeto --fixed-fps 60 res://testes/medir_guerra.tscn -- --perfil=impede --sementes=0-1 [--minutos=60]
##   [--esquiva=0.65] [--vagar=1] [--ordem=casal_do_souto,vilar_do_ermo,pedralva] [--liga=0]

var _j: Jornada
var _p: Node
var _conta: Dictionary = {}
var _tentativa: Dictionary = {}
var _guerra_em := -1000


func _ready() -> void:
	var op := {"perfil": "impede", "sementes": "0-0", "minutos": "60", "esquiva": "0.65", "vagar": "1", "ordem": "casal_do_souto,vilar_do_ermo,pedralva", "liga": "1"}
	for arg in OS.get_cmdline_user_args():
		var par := arg.trim_prefix("--").split("=")
		if par.size() == 2:
			op[par[0]] = par[1]
	Ator.so_regras = true
	Dados.tabela("resistencia")["ligada"] = op["liga"] == "1"
	var regiao := Regiao.criar()
	Eventos.trama_comecou.connect(func(c: String, n: int) -> void:
		_conta["tramas"].append({"t": roundi(_j.tempo), "alvo": c, "n": n, "ultima": _j.guerra.ultima, "guarda": _j.guerra.guarda(c).lacaios if _j.guerra.guarda(c) else -1, "raiz": _j.guerra.guarda(c).raiz if _j.guerra.guarda(c) else -1})
		_conta["avisos"].append(roundi(_j.tempo)))
	Eventos.coluna_saiu.connect(func(_c: String, _n: int) -> void: _conta["avisos"].append(roundi(_j.tempo)))
	Eventos.coluna_chegou.connect(func(_c: String, _n: int) -> void: _conta["avisos"].append(roundi(_j.tempo)))
	Eventos.trama_acabou.connect(func(como: String, c: String) -> void:
		_conta["fins"].append([roundi(_j.tempo), como, c]))
	Eventos.evento_avisou.connect(func(_i: String) -> void: _conta["avisos"].append(roundi(_j.tempo)))
	Eventos.evento_comecou.connect(func(id: String) -> void: _conta["eventos"].append({"id": id, "t": roundi(_j.tempo), "inteiro": _j.regente.agora.inteiro, "soltou": _j.regente.agora.soltou, "como": "", "nomes": 0,}))
	Eventos.evento_andou.connect(func(_i: String, que: String) -> void:
		if que in ["cova", "cacada", "cacada_caiu"]:
			_conta["eventos"][-1][que] = int(_conta["eventos"][-1].get(que, 0)) + 1)
	Eventos.nomes_soltos.connect(func(_o: Vector3, n: int) -> void: _conta["eventos"][-1]["nomes"] += n)
	Eventos.evento_acabou.connect(func(_i: String, como: String) -> void:
		_conta["eventos"][-1]["como"] = como
		_conta["eventos"][-1]["fim"] = roundi(_j.tempo))
	Eventos.vale_tomado.connect(func() -> void: _conta["vale"] = roundi(_j.tempo))
	Eventos.vale_calou.connect(func(cartao: String) -> void: _conta["calou"].append([roundi(_j.tempo), cartao]))
	Eventos.leva_chegou.connect(func(n: int) -> void: _conta["levas"].append([roundi(_j.tempo), n]))
	Eventos.item_caiu.connect(func(_i: Dictionary, _o: Vector3) -> void:
		_conta["pecas"] += 1
		if _na_guerra() or Engine.get_physics_frames() - _guerra_em < 60:
			_conta["pecas_na_guerra"] += 1)
	Eventos.lugar_caiu.connect(func(c: String) -> void:
		_conta["tomou"].append([roundi(_j.tempo), c])
		_fechar_tentativa("reconquista", true))
	Eventos.fogo_apagado.connect(func(_o: Vector3) -> void: _fechar_tentativa("fogo", true))
	Eventos.perdeu.connect(func(_q: String) -> void:
		_conta["mortes"].append([roundi(_j.tempo), _onde()])
		for qual: String in _tentativa.keys():
			_fechar_tentativa(qual, false))
	var faixa: PackedStringArray = op["sementes"].split("-")
	for s in range(int(faixa[0]), int(faixa[1]) + 1):
		await _jogar(regiao, op, s)
	get_tree().quit()


## Ocupado com a guerra agora.
func _na_guerra() -> bool:
	var c := _j.conquista_em_luta()
	var no_fogo := _j.guerra.fogo.aceso() and _j.guerra.fogo.distancia() < 40.0  # perto dele o piloto já não o tem por destino
	return no_fogo or _j.destino in [Coluna.ID, FogoDeReuniao.ID] or _j.guerra.fase == Guerra.Fase.TOMAM and _j.guerra.ele_defende() or c and not c.retomada.is_empty()


func _onde() -> String:
	if _j.coluna.ativa() and _j.coluna.bando.fase == Bando.Fase.ACORDADO:
		return "coluna"
	if _j.guerra.fogo.aceso() and _j.guerra.fogo.bando.fase == Bando.Fase.ACORDADO:
		return "fogo"
	var c := _j.conquista_em_luta()
	return ("reconquista " if c and not c.retomada.is_empty() else "") + (c.planta.id if c else "campo")


func _fechar_tentativa(qual: String, venceu: bool) -> void:
	if _tentativa.has(qual):
		_conta[qual].append([_tentativa[qual]["nivel"], venceu, roundi(_j.tempo - float(_tentativa[qual]["t"]))])
		_tentativa.erase(qual)


func _anotar_tentativas() -> void:
	var g := _j.guerra
	if g.fogo.aceso() and g.fogo.bando.fase == Bando.Fase.ACORDADO and not _tentativa.has("fogo"):
		_tentativa["fogo"] = {"t": _j.tempo, "nivel": "ultima" if g.ultima else "fogo"}
	if not g.fogo.aceso():
		_tentativa.erase("fogo")
	var c := _j.conquista_em_luta()
	if c and not c.retomada.is_empty() and c.em_luta() and not _tentativa.has("reconquista"):
		_tentativa["reconquista"] = {"t": _j.tempo, "nivel": int(c.retomada["nivel"])}


func _jogar(regiao: Regiao, op: Dictionary, semente: int) -> void:
	seed(semente)
	_conta = {"tramas": [], "avisos": [], "fins": [], "calou": [], "levas": [], "tomou": [], "mortes": [], "fogo": [], "reconquista": [], "pecas": 0, "vale": -1, "donas": [], "guerra_s": 0.0, "evento_s": 0.0, "livre_s": 0.0, "eventos": [], "pecas_na_guerra": 0}
	_tentativa = {}
	_j = Jornada.nova({"regiao": regiao, "semente": semente, "cenario": false})
	add_child(_j)
	_p = (load("res://testes/piloto_mundo.gd") as GDScript).new()
	_p.set("ordem", Array(String(op["ordem"]).split(",")))
	_p.set("perfil", {"reconquista": "ignora"}.get(op["perfil"], op["perfil"]))
	_p.set("corta", 0.0)
	_p.set("reconquista_com", {"reconquista": 600.0, "ignora": INF}.get(op["perfil"], 0.0))
	add_child(_p)
	_p.call("preparar", _j, "misturar", semente, float(op["esquiva"]), float(op["vagar"]))
	var fim := float(op["minutos"]) * 60.0
	var marca := 600.0
	while _j.tempo < fim:
		await get_tree().physics_frame
		if Engine.get_physics_frames() % 6 == 0:
			_anotar_tentativas()
			if _na_guerra():
				_guerra_em = Engine.get_physics_frames()  # o prêmio cai quando ela acaba
				_conta["guerra_s"] += 0.1
			elif _j.regente.agora and _j.regente.agora.correndo() and _j.regente.agora.dentro(_j.frade.position):
				_conta["evento_s"] += 0.1
			elif _j.mundo.conquistas() > 0:  # depois da primeira cidade: nem guerra nem evento a pedir por ele
				_conta["livre_s"] += 0.1
		if _j.tempo >= marca:
			marca += 600.0
			_conta["donas"].append("".join(["casal_do_souto", "vilar_do_ermo", "pedralva"].map(func(id: String) -> String: return id[0].to_upper() if _j.mundo.tomado(id) else "-")))
	var g := _j.guerra
	var bate := int(g.conta["estrada"]) + int(g.conta["fogo"]) + int(g.conta["praca"]) + int(g.conta["casa"]) + g.gente == int(g.conta["entraram"])
	print("GUERRA ", JSON.stringify(_conta.merged({"s": semente, "perfil": op["perfil"], "t": roundi(_j.tempo), "nivel": _j.heroi.nivel, "leva": g.leva, "bate": bate or g.tregua(), "fase": Guerra.Fase.keys()[g.fase], "gente": g.gente, "onde": [snappedf(_j.frade.position.x, 1), snappedf(-_j.frade.position.z, 1), _onde(), _j.destino]}, true)))
	_p.queue_free()
	_j.queue_free()
	await get_tree().process_frame
	await get_tree().process_frame
