extends Node
## Mede a conquista: o piloto joga o vale numa ordem e cada tentativa de quarteirão, chefe e dobre é contada.
## godot --headless --path projeto --fixed-fps 60 res://testes/medir_jornada.tscn -- --ordem=casal_do_souto,vilar_do_ermo,pedralva
##   --sementes=0-3 [--estrategia=misturar] [--esquiva=0.65] [--vagar=1] [--limite=2400] [--ossario=1] [--ajuste=lacaio/dano:6] [--lugares=1 (todos) ou ids] [--dificuldade=facil|normal|dificil]

var _j: Jornada
var _p: Node
var _etapas: Array = []
var _comeco := 0.0
var _nome := ""
## Quanto ouro já tinha ganho, e quantas mortes, ao tomar cada cidade.
var _ouro_ate: Dictionary = {}
var _mortes_ate: Dictionary = {}


func _ready() -> void:
	var op := {"estrategia": "misturar", "sementes": "0-0", "esquiva": "0.65", "vagar": "1", "ordem": "casal_do_souto,vilar_do_ermo,pedralva", "limite": "2400", "ossario": "1", "lugares": "0", "gasta": "1", "dificuldade": "normal"}
	for arg in OS.get_cmdline_user_args():
		var par := arg.trim_prefix("--").split("=")
		if par.size() == 2:
			op[par[0]] = par[1]
	Ator.so_regras = true
	_ajustar(op.get("ajuste", ""))
	var regiao := Regiao.criar()
	Eventos.quarteirao_caiu.connect(func(l: String, q: int) -> void: _marcar("%s q%d" % [l, q], true))
	Eventos.perdeu.connect(func(_q: String) -> void:
		_marcar(_onde(), false)
		_contar_morte())
	Eventos.elite_chegou.connect(func(_c: Node3D) -> void: _conta("elites", 1.0))
	Eventos.item_caiu.connect(func(_i: Dictionary, _o: Vector3) -> void: _conta("pecas", 1.0))
	Eventos.venancio_ferido.connect(func(quanto: int) -> void:
		_ferida(quanto)
		_conta("perdeu", 100.0 * quanto / _j.frade.vida_maxima)
		_da_luta["dano"] = float(_da_luta.get("dano", 0.0)) + 100.0 * quanto / _j.frade.vida_maxima)
	Eventos.lugar_caiu.connect(func(l: String) -> void:
		_marcar("%s dobre" % l, true)
		var g: Dictionary = (_j.conquistas[l] as Conquista).golpes
		var soma: float = maxf(g.values().reduce(func(s: float, v: Variant) -> float: return s + float(v), 0.0), 1.0)
		_habitos.append([l, _j.mundo.habito, roundi(100.0 * float(g.get("estalar", 0)) / soma), roundi(100.0 * float(g.get("lacaios", 0)) / soma), roundi(100.0 * float(g.get("golpe", 0)) / soma)]))
	Eventos.lugar_caiu.connect(func(l: String) -> void:
		_mortes_ate[l] = _j.mortes
		await get_tree().physics_frame  # o prêmio da cidade entra logo a seguir
		_ouro_ate[l] = _ganho())
	Eventos.investida_anunciada.connect(func(_q: Node3D) -> void: _conta("investidas", 1.0))
	Eventos.flecha_saiu.connect(func(_f: Node3D) -> void: _conta("flechas", 1.0))
	Eventos.trevas_acenderam.connect(func(_q: Node3D, _v: int) -> void:
		_oficios += 1
		_chefes_vistos = {}
		for c in _j.camponeses:
			if c.ficha.get("chefe", false):
				_chefes_vistos[c.get_instance_id()] = c.vida_maxima)
	Eventos.trevas_acabaram.connect(func(_fim: bool) -> void:
		for id: int in _j.meu.trevas._tirou:
			if _chefes_vistos.has(id):
				_no_chefe_pct.append(snappedf(100.0 * int(_j.meu.trevas._tirou[id]) / int(_chefes_vistos[id]), 0.1)))
	Eventos.bebeu.connect(func(_q: Node3D, _c: int) -> void:
		_conta("pocoes", 1.0)
		_goles.append([snappedf(_j.tempo, 1.0), _onde()]))
	Eventos.grupo_vencido.connect(func(id: String) -> void:
		if id.ends_with("_chefe"):
			_marcar("%s chefe" % id.trim_suffix("_chefe"), true))
	Eventos.golpe_acertou.connect(_contar_alvos)
	var faixa: PackedStringArray = op["sementes"].split("-")
	for s in range(int(faixa[0]), int(faixa[1]) + 1):
		await _jogar(regiao, op, s)
	get_tree().quit()


func _ajustar(tudo: String) -> void:
	for ajuste: String in tudo.split(",", false):
		var tabela := "regras"
		for t: String in ["rpg", "mundo", "horda", "elites", "defesas", "locais", "ouro", "combate", "armas", "dificuldade", "conjuntos", "poderes", "classes.necromante"]:
			if ajuste.begins_with(t + ":"):
				tabela = t.replace(".", "/")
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


## As feridas dos últimos 10 s: [tempo, % da vida, quem, do chão?, vida que ficou, %]. E cada morte, com o que a trouxe.
var _feridas: Array = []
var _mortes_vistas: Array = []


func _ferida(quanto: int) -> void:
	var quem := (_j.frade as Frade).ultimo_agressor
	var p := _j.frade.position
	var no_chao := ""
	for a in _j.elites.areas:
		var de: Campones = (a["de"] as WeakRef).get_ref()
		if float(a["aviso"]) <= 0.0 and de and de.nome == quem and Vector2(p.x - a["onde"].x, p.z - a["onde"].z).length() <= float(a["raio"]):
			no_chao = a["que"]
	_feridas.append([_j.tempo, 100.0 * quanto / _j.frade.vida_maxima, quem, no_chao, 100.0 * _j.frade.vida / _j.frade.vida_maxima])
	while not _feridas.is_empty() and _j.tempo - float(_feridas[0][0]) > 10.0:
		_feridas.pop_front()


func _contar_morte() -> void:
	var por := {}
	var cheia := 99.0  # segundos desde que tinha 95% da vida ou mais
	var antes := 100.0
	for f: Array in _feridas:
		antes = float(f[4]) + float(f[1])
		if antes >= 95.0:
			cheia = _j.tempo - float(f[0])
		if _j.tempo - float(f[0]) <= 5.0:
			var nome := "%s%s" % [f[2], " (chão: %s)" % f[3] if f[3] != "" else ""]
			por[nome] = snappedf(float(por.get(nome, 0.0)) + float(f[1]), 0.1)
	var na_luta := _j.camponeses.filter(func(c: Campones) -> bool: return c.acordado() and c.distancia(_j.frade) < 16.0)
	_mortes_vistas.append({"onde": _onde(), "t": roundi(_j.tempo), "casa_m": roundi(Vector2(_j.frade.position.x, _j.frade.position.z).distance_to(_j.regiao.inicio)), "forca": na_luta.reduce(func(m: int, c: Campones) -> int: return maxi(m, c.forca), 0),
		"elite": na_luta.any(func(c: Campones) -> bool: return not c.poderes.is_empty()), "chefe": na_luta.any(func(c: Campones) -> bool: return c.ficha.get("chefe", false)), "vivos": na_luta.size(), "lacaios": _de_pe, "pocoes": (_j.frade as Frade).pocoes,
		"cheia_s": snappedf(cheia, 0.01), "por": por, "nivel": _j.heroi.nivel, "conquistas": _j.mundo.conquistas()})


## A luta de agora: {onde, t, dano, min, lacaios (perdidos), quedas}. Uma luta acaba com 3 s de sossego ou na morte.
var _da_luta := {}
var _lutas: Array = []
var _de_pe := 0


func _contar_luta() -> void:
	if _j.sem_luta < 0.1 and not _da_luta.has("t"):
		_da_luta = {"t": _j.tempo, "onde": _onde(), "dano": _da_luta.get("dano", 0.0), "min": 100.0, "perdeu": 0, "quedas": _j.quedas}
	if _da_luta.has("t"):
		_da_luta["min"] = minf(_da_luta["min"], 100.0 * _j.frade.vida / _j.frade.vida_maxima)
		_da_luta["perdeu"] += maxi(_de_pe - _j.lacaios.size(), 0)
		if _j.sem_luta > 3.0 or not _j.frade.vivo():
			_lutas.append([_da_luta["onde"], roundi(_da_luta["dano"]), roundi(_da_luta["min"]), _da_luta["perdeu"], _j.quedas - int(_da_luta["quedas"]), snappedf(_j.tempo - float(_da_luta["t"]), 0.1), not _j.frade.vivo()])
			_da_luta = {}
	_de_pe = _j.lacaios.size()


## O hábito depois de cada conquista.
var _habitos: Array = []
var _calor_antes := 100
## [segundo, onde] de cada gole; cidade -> poções ao chegar ao chefe; a maior espera sem ninguém cair [segundos, x, z, onde, até quando].
var _goles: Array = []
var _no_chefe := {}
var _espera: Array = [0.0]
var _sem_queda := 0.0
## Segundos de luta, e quantos deles sem mana para o Estilhaço.
var _em_luta := [0.0, 0.0]


## Por cidade (e "campo"): vida perdida em % da máxima, poções, a vida mais baixa, segundos com menos de 35%, e o que lhe atiraram.
## Uma morte em 16 jornadas é sorte; isto separa um caso do outro.
var _cidades := {}


func _conta(o_que: String, quanto: float) -> void:
	var onde := _onde().get_slice(" ", 0)
	if not _cidades.has(onde):
		_cidades[onde] = {"perdeu": 0.0, "pocoes": 0.0, "minima": 100.0, "baixa_s": 0.0, "flechas": 0.0, "investidas": 0.0, "luta_s": 0.0, "tempo_s": 0.0, "elites": 0.0, "pecas": 0.0}
	if o_que == "minima":
		_cidades[onde][o_que] = minf(_cidades[onde][o_que], quanto)
	else:
		_cidades[onde][o_que] += quanto


func _forcar_arma(familia: String) -> void:
	var a: Dictionary = _j.heroi.equipado.get("arma", {})
	if a.is_empty() or a["familia"] == familia:
		return
	a["familia"] = familia
	a["fixa"] = Itens.feita("arma", int(a["poder"]), familia)["fixa"]
	_j.aplicar_heroi()


func _forcar_conjunto(familia: String) -> void:
	for e: String in ["cabeca", "peito", "bracos"]:
		if _j.heroi.equipado.has(e):
			_j.heroi.equipado[e]["familia"] = familia


## Ofícios acesos, e que parte da vida de um chefe cada um tirou.
var _oficios := 0
var _no_chefe_pct: Array = []
var _chefes_vistos := {}


## Alvos por golpe, por habilidade: {com: [golpes que acertaram, alvos, golpes com 4 ou mais, os que caíram]}. Um alvo conta uma vez por golpe. `à mão` = quantos lutavam a até 8 m
## em cada golpe, para saber se havia em quem acertar. No fim, os golpes dados com 4 ou mais por perto e os alvos deles.
var _alvos := {}
var _golpe_visto := {"golpe": -1, "com": "", "quem": {}}


func _contar_alvos(quem: Node3D, alvo: Node3D, _d: int) -> void:
	if not alvo is Campones or quem != _j.frade and not _j.estourando:
		return
	var com: String = (alvo as Campones).ultimo_com
	if com in ["brasa_funda", "vela_posta", "oficio_de_trevas"]:
		return
	com = {"golpe_em_volta": "golpe", "lamina_fria": "golpe"}.get(com, com)
	var g := _j.meu.golpe
	if g != _golpe_visto["golpe"]:
		_golpe_visto = {"golpe": g, "com": com, "quem": {}}
		if not _alvos.has(com):
			_alvos[com] = [0, 0, 0, 0, 0, 0, 0]
		_alvos[com][0] += 1
		var perto := _j.camponeses.filter(func(c: Campones) -> bool: return c.na_luta() and c.distancia(_j.frade) <= 8.0).size()
		_alvos[com][4] += perto
		_golpe_visto["grupo"] = perto >= 4
		_alvos[com][5] += int(perto >= 4)
	if _golpe_visto["quem"].has(alvo.get_instance_id()):
		return
	_golpe_visto["quem"][alvo.get_instance_id()] = true
	var conta: Array = _alvos[_golpe_visto["com"]]
	conta[1] += 1
	conta[6] += int(_golpe_visto["grupo"])
	conta[2] += int((_golpe_visto["quem"] as Dictionary).size() == 4)
	conta[3] += int((alvo as Campones).vida == 0)


func _que_servem() -> Array:
	return _j.heroi.poderes_vestidos().keys().filter(_j.heroi.serve_o_poder)


## O ouro que ganhou: o que tem e o que gastou, menos o das vendas.
func _ganho() -> int:
	var p: Dictionary = _p.get("pateo")
	return _j.heroi.ouro + int(p["ouro_compras"]) + int(p["ouro_melhorias"]) + int(p["ouro_gravar"]) - int(p["ouro_vendas"])


func _contar_recursos(caiu: bool) -> void:
	var tem := 100.0 * _j.frade.vida / _j.frade.vida_maxima
	_conta("minima", tem)
	_conta("tempo_s", 1.0 / 60.0)
	if tem < 35.0 and _j.frade.vivo():
		_conta("baixa_s", 1.0 / 60.0)
	if _j.sem_luta < 0.1:
		_conta("luta_s", 1.0 / 60.0)
	var c := _j.conquista_aqui()
	if c and c.etapa == Conquista.Etapa.CHEFE and not _no_chefe.has(c.planta.id):
		_no_chefe[c.planta.id] = (_j.frade as Frade).pocoes
	_sem_queda = 0.0 if caiu else _sem_queda + 1.0 / 60.0
	if _sem_queda > _espera[0]:
		_espera = [snappedf(_sem_queda, 0.1), roundi(_j.frade.position.x), roundi(-_j.frade.position.z), _onde(), roundi(_j.tempo)]
	if _j.sem_luta < 0.1:
		_em_luta[0] += 1.0 / 60.0
		_em_luta[1] += 1.0 / 60.0 if (_j.frade as Frade).mana < 25.0 else 0.0
var _pior := 100.0


func _jogar(regiao: Regiao, op: Dictionary, semente: int) -> void:
	seed(semente)
	_etapas = []
	_ouro_ate = {}
	_mortes_ate = {}
	_lutas = []
	_feridas = []
	_mortes_vistas = []
	_da_luta = {}
	_de_pe = 0
	_habitos = []
	_goles = []
	_cidades = {}
	_no_chefe = {}
	_oficios = 0
	_alvos = {}
	_golpe_visto = {"golpe": -1, "com": "", "quem": {}}
	_no_chefe_pct = []
	_espera = [0.0]
	_sem_queda = 0.0
	_em_luta = [0.0, 0.0]
	_j = Jornada.nova({"regiao": regiao, "semente": semente, "cenario": false, "dificuldade": op["dificuldade"]})
	add_child(_j)
	_p = (load("res://testes/piloto_mundo.gd" if op["lugares"] == "0" else "res://testes/piloto_lugares.gd") as GDScript).new()
	if op["lugares"] not in ["0", "1"]:
		_p.set("quais", Array(String(op["lugares"]).split(",")))
	_p.set("ordem", Array(String(op["ordem"]).split(",")))
	_p.set("build", op.get("build", ""))
	_p.set("so_osso", op.get("build", "") == "")
	_p.set("gasta", op["gasta"] == "1")
	_p.set("sem_ossario", op["ossario"] == "0")
	if op.get("arma", "") != "":  # toda arma que ele vestir passa a ser desta família, com o Poder e o elemento que tinha
		_j.heroi.mudou.connect(_forcar_arma.bind(String(op["arma"])))
	if op.get("conjunto", "") != "":  # o piloto não junta conjuntos: as três primeiras peças de armadura que veste passam a ser deste
		_j.heroi.mudou.connect(_forcar_conjunto.bind(String(op["conjunto"])))
	add_child(_p)
	_p.call("preparar", _j, op["estrategia"], semente, float(op["esquiva"]), float(op["vagar"]))
	var limite := float(op["limite"])
	var alvo: int = String(op["ordem"]).split(",").size()
	var trava := 0.0
	var antes := 0
	var fechou := {}  # tempo, mortes e poderes ao tomar a última: a visita que falta ao pátio não entra na conta
	while _j.tempo < limite:
		if fechou.is_empty() and _j.mundo.conquistas() >= alvo:
			fechou = {"t": _j.tempo, "mortes": _j.mortes, "nivel": _j.heroi.nivel, "poderes": _que_servem()}
		if not fechou.is_empty() and (op["gasta"] != "1" or _j.tempo - fechou["t"] > 240.0 or (_p.get("gravou_em") as Array).any(func(v: Array) -> bool: return v[0] >= alvo)):
			break
		_calor_antes = _j.frade.vida
		_pior = minf(_pior, 100.0 * _j.frade.vida / _j.frade.vida_maxima)
		await get_tree().physics_frame
		_contar_luta()
		_contar_recursos(_j.quedas != antes)
		trava = trava + 1.0 / 60.0 if _j.quedas == antes and _j.sem_luta > 1.0 else 0.0
		antes = _j.quedas
		if op.get("rasto", "0") == "1" and Engine.get_physics_frames() % 1800 == 0:
			print("RASTO %d s %.0f em %s, destino '%s', sem luta %.0f, tomadas %d, bolsa %d, ouro %d, visitas %d, evento %s, pendente %s, quer o pátio %s" % [semente, _j.tempo, _j.frade.position.snappedf(1.0), _j.destino, _j.sem_luta, _j.mundo.conquistas(),
				_j.heroi.bolsa.size(), _j.heroi.ouro, _p.get("pateo")["visitas"], _j.regente.agora != null, _j.despojos.pendente.keys(), _p.get("_ir_ao_patio")])
		if trava > 150.0 and fechou.is_empty():
			break
	if not fechou.is_empty():
		trava = 0.0
	elif _j.tempo >= limite:
		trava = 999.0
	else:
		fechou = {"t": _j.tempo, "mortes": _j.mortes, "nivel": _j.heroi.nivel, "poderes": _que_servem()}
	var a := _j.atividades.aqui()
	if trava >= 150.0 and a:
		print("TRAVOU NO LUGAR %s: %s, '%s', botão '%s', lacaios %s" % [a.id, Atividade.Estado.keys()[a.estado], a.frase(), _j.uso_aqui(), _j.lacaios.map(func(l: Lacaio) -> String: return "%s posto %s pronto %s" % [l.position.snappedf(0.1), l.posto.snappedf(0.1) if l.posto != Vector3.INF else "-", l.pronto])])
	if trava >= 150.0:
		var d := _j.proximo_destino()
		print("PAROU semente %d em %s: destino '%s' = %s, rumo %s, buscando exército %s, lacaios %d (cheio: %s), santuário mais perto %s, uso '%s', evento %s, preso %s, vida %d, poções %d, tomadas %s" % [semente, _j.frade.position.snappedf(0.1), _j.destino, d, _p.get("_direcao"), _p.get("_buscando"), _j.lacaios.size(), _j.contas_maximas,
				(_p.call("_marco_mais_perto") as Vector3).snappedf(0.1), _j.uso_aqui(), _j.regente.agora.frase() if _j.regente.agora and _j.regente.agora.has_method("frase") else _j.regente.agora, _j.frade.preso(), _j.frade.vida, (_j.frade as Frade).pocoes, _j.mundo.conquistas()])
		var cq := _j.conquista_aqui()
		if cq:
			print("  cerco: %s, dobre %.2f, no círculo %d, ondas %s, corpos %s, lacaios %s" % [Conquista.Etapa.keys()[cq.etapa], cq.dobre, cq.no_circulo, cq.ondas.map(func(b: Bando) -> String: return "%s %s faltam %d" % [b.id, Bando.Fase.keys()[b.fase], b.restam()]),
					_j.corpos.map(func(c: Corpo) -> float: return snappedf(c.position.distance_to(_j.frade.position), 0.1)), _j.lacaios.map(func(l: Lacaio) -> String: return "%s%s a %.0f m" % ["emprestado " if l.emprestado else "", "pronto" if l.pronto else "por erguer", l.position.distance_to(cq.praca())])])
		print("  rota ", _p.get("_rota"), " no chão ", _j.despojos.no_chao.map(func(n: Dictionary) -> Vector3: return n["onde"]))
	if op.has("salvo"):  # um save de verdade, para os testes dos saves antigos
		var salvo := _j.to_dict()
		salvo.merge({"conselhos": [], "venceu": _j.mundo.vale_inteiro()})
		var arquivo := FileAccess.open(String(op["salvo"]) % semente, FileAccess.WRITE)
		arquivo.store_string(JSON.stringify(Guardar.arrumar(salvo, {})))
	print("JORNADA ", JSON.stringify({"s": semente, "ordem": op["ordem"], "t": roundi(fechou.get("t", _j.tempo)), "tomadas": _j.mundo.conquistas(), "mortes": fechou.get("mortes", _j.mortes), "nivel": fechou.get("nivel", _j.heroi.nivel), "gravou_em": _p.get("gravou_em"), "antes_da_visita": fechou.get("poderes", []),
		"travou": [] if trava < 150.0 else [snappedf(_j.frade.position.x, 0.1), snappedf(-_j.frade.position.z, 0.1), _onde(), _j.lacaios.size(), _j.camponeses.map(func(c: Campones) -> String: return "%s %s %.0f" % [c.tipo, Campones.Estado.keys()[c.estado], c.distancia(_j.frade)])],
		"goles": _goles, "cidades": _cidades, "no_chefe": _no_chefe, "espera": _espera, "em_luta": _em_luta, "alvos": _alvos, "fez": _p.get("contagem"), "tentou_s": roundi(_j.tempo),
		"ouro": {"ganho": _ganho(), "resta": _j.heroi.ouro, "ferro": _j.heroi.ferro, "patio": _p.get("pateo"), "por_cidade": _ouro_ate, "mortes_ate": _mortes_ate},
		"poderes": {"vestidos": _que_servem(), "livro": _j.heroi.livro.keys(), "oficios": _oficios, "no_chefe_pct": _no_chefe_pct},
		"equip": _j.heroi.equipado.values().map(func(i: Dictionary) -> int: return int(i["poder"])), "etapas": _etapas,
		"lutas": _lutas, "como_morreu": _mortes_vistas, "lugares": _p.get("diario"),
		"habitos": _habitos, "arvore": _j.heroi.nos, "valeram": _j.meu.valeram,
		"defesas": _j.conquistas.keys().map(func(id: String) -> String: return (_j.conquistas[id] as Conquista).cartao)}))
	_p.queue_free()
	_j.queue_free()
	await get_tree().process_frame
	await get_tree().process_frame
