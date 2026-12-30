class_name Estados
extends RefCounted
## O que o elemento deixa numa pessoa da vila: no máximo um estado que fere, um que trava e um que enfraquece. Números em
## dados/elementos.json. Só guarda e conta o tempo; quem anda, para e perde vida é o `Campones`.

## {grupo: {id, resta, ...}}
var tem: Dictionary = {}
var molhado := 0.0
## Só do chefe: segundos de trava já juntos, e quantos enchem a barra agora.
var barra := 0.0
var cheia := 0.0
var _chefe := false
## Quanto ainda duraria nele o que não o trava: renovar só enche a barra do que passou.
var _duraria := 0.0
## Acertos do golpe comum, por elemento: [quantos, há quanto tempo foi o último].
var _acertos: Dictionary = {}
## Há quanto tempo parou pela última vez.
var _desde_parar := INF
var _r: Dictionary = Dados.tabela("elementos")


func _init(chefe := false) -> void:
	_chefe = chefe
	cheia = float(_r["chefe"]["barra_segundos"])


## Só do chefe: de 0 a 1, quanto falta para cambalear (1 = cambaleia).
func quanto_da_barra() -> float:
	return clampf(barra / cheia, 0.0, 1.0)


func vazio() -> bool:
	return tem.is_empty() and molhado <= 0.0


func esta(id: String) -> bool:
	return (tem.get(_r["estados"][id]["grupo"], {}) as Dictionary).get("id", "") == id


func resta(id: String) -> float:
	return float(tem[_r["estados"][id]["grupo"]]["resta"]) if esta(id) else 0.0


func ids() -> Array[String]:
	var saida: Array[String] = []
	for grupo: String in tem:
		saida.append(tem[grupo]["id"])
	return saida


## O que sobra da passada e do ritmo dele.
func passo_vezes() -> float:
	return 1.0 - float(tem["trava"]["lento"]) if esta("lentidao") else 1.0


func leva_mais_pct() -> float:
	return float(_r["estados"]["vulneravel"]["leva_mais"]) * 100.0 if esta("vulneravel") else 0.0


## O golpe comum só pega no 2º acerto em pouco tempo; habilidade pega na hora. Devolve o estado que o elemento põe agora, ou "".
func acertar(elemento: String, com: String) -> String:
	if not (_r["elementos"] as Dictionary).has(elemento):
		return ""
	if com in _r["poe_por_si"]:
		return ""
	if com in ["golpe", "golpe_em_volta", "lamina_fria"]:
		var a: Array = _acertos.get(elemento, [0, INF])
		var n := int(a[0]) + 1 if float(a[1]) <= float(_r["acertos_em_s"]) else 1
		_acertos[elemento] = [n, 0.0]
		if n < int(_r["acertos_do_golpe"]):
			return ""
	var do_elemento: Dictionary = _r["elementos"][elemento]
	return do_elemento["em_lento"] if do_elemento.has("em_lento") and esta("lentidao") and pode_parar() else do_elemento["poe"]


## Está no lugar, sem golpear: atordoado ou no gelo.
func parado() -> bool:
	return (_r["travas"] as Array).any(esta)


## Já descansou da última vez que parou?
func pode_parar() -> bool:
	return _desde_parar >= float(_r["parar_de_novo_s"])


## Põe um estado; o novo toma o lugar do velho do mesmo grupo. `golpe` = o dano que o trouxe. Devolve se pegou.
## Fogo em quem está lento derrete: acaba a Lentidão e fica molhado, que corta a queima a metade.
## `mais` = o que é de quem o pôs: {lento, vezes (o que fere), dura_vezes, mais_s, pilha}.
func por(id: String, golpe := 0, dura := 0.0, mais := {}) -> bool:
	var e: Dictionary = _r["estados"][id]
	var segundos := ((dura if dura > 0.0 else float(e["dura_s"])) + float(mais.get("mais_s", 0.0))) * float(mais.get("dura_vezes", 1.0))
	if e["grupo"] == "trava" and _chefe:
		barra = minf(barra + maxf(segundos - _duraria, 0.0), cheia)
		_duraria = maxf(_duraria, segundos)
		if barra >= cheia and _desde_parar >= float(_r["parar_de_novo_s"]):
			barra = 0.0
			cheia *= float(_r["chefe"]["cada_vez_vezes"])
			return _parar("atordoamento", float(_r["chefe"]["cheia_dura_s"]))
		return false
	if id in _r["travas"]:
		return _parar(id, segundos)
	if parado() and e["grupo"] == "trava":  # não se troca quem está parado por quem está lento
		return false
	if id == "sangramento":
		return _sangrar(golpe, segundos, mais)
	var novo := {"id": id, "resta": segundos * (float(_r["chefe"]["enfraquece_dura_vezes"]) if _chefe and e["grupo"] == "enfraquece" else 1.0)}
	if id == "queimadura":
		for gelo: String in _r["derrete"]:
			if esta(gelo):
				tem.erase(_r["estados"][gelo]["grupo"])
				molhado = float(_r["molhado"]["dura_s"])
		novo["golpe"] = golpe
		novo["por_s"] = golpe * float(e["parte"]) / float(e["dura_s"]) * float(mais.get("vezes", 1.0)) * (float(_r["molhado"]["queimadura_vezes"]) if molhado > 0.0 else 1.0)
		novo["sobra"] = 0.0
		novo["bate_em"] = float(e["a_cada_s"])
	elif id == "lentidao":
		novo["lento"] = maxf(float(mais.get("lento", e["lento"])), float(tem["trava"]["lento"]) if esta(id) else 0.0)
		novo["resta"] = maxf(float(novo["resta"]), resta(id))
	tem[e["grupo"]] = novo
	return true


## Cada ferida corre o seu tempo; cheia a pilha, a nova toma o lugar da que menos falta.
func _sangrar(golpe: int, segundos: float, mais: Dictionary) -> bool:
	var e: Dictionary = _r["estados"]["sangramento"]
	if not esta("sangramento"):
		tem[e["grupo"]] = {"id": "sangramento", "resta": segundos, "feridas": [], "sobra": 0.0, "bate_em": float(e["a_cada_s"])}
	var t: Dictionary = tem[e["grupo"]]
	var feridas: Array = t["feridas"]
	if feridas.size() >= int(mais.get("pilha", e["pilha"])):
		feridas.pop_front()
	feridas.append([golpe * float(e["parte"]) / float(e["dura_s"]) * float(mais.get("vezes", 1.0)), segundos])
	t["resta"] = maxf(float(t["resta"]), segundos)
	return true


## Quantas feridas abertas, para o ícone.
func feridas() -> int:
	return (tem["fere"]["feridas"] as Array).size() if esta("sangramento") else 0


## Tira um estado antes do tempo (gelo que parte, chama que se apaga).
func tirar(id: String) -> void:
	if esta(id):
		tem.erase(_r["estados"][id]["grupo"])


## O que a queima ainda lhe ia tirar.
func resto_da_queima() -> float:
	return float(tem["fere"]["por_s"]) * float(tem["fere"]["resta"]) + float(tem["fere"]["sobra"]) if esta("queimadura") else 0.0


## O que as feridas abertas ainda lhe iam tirar, parado.
func resto_das_feridas() -> float:
	if not esta("sangramento"):
		return 0.0
	var soma := float(tem["fere"]["sobra"])
	for f: Array in tem["fere"]["feridas"]:
		soma += float(f[0]) * float(f[1])
	return soma


## O golpe que o pôs a arder.
func golpe_da_queima() -> int:
	return int(tem["fere"]["golpe"]) if esta("queimadura") else 0


## Quem parou descansa: não para outra vez antes de tanto tempo, contado do começo.
func _parar(id: String, segundos: float) -> bool:
	if not pode_parar():
		return false
	_desde_parar = 0.0
	var e: Dictionary = _r["estados"][id]
	tem[e["grupo"]] = {"id": id, "resta": segundos}
	var abre: String = e["abre"]
	tem[_r["estados"][abre]["grupo"]] = {"id": abre, "resta": segundos}
	return true


## O tempo passa. Devolve quanto o que o fere tira neste passo (quase sempre 0). `a_mexer` = corre ou golpeia: a ferida abre mais.
func passo(delta: float, a_mexer := false) -> int:
	_desde_parar += delta
	molhado = maxf(molhado - delta, 0.0)
	_duraria = maxf(_duraria - delta, 0.0)
	for e: String in _acertos:
		_acertos[e][1] = float(_acertos[e][1]) + delta
	var tira := 0
	for grupo: String in tem.keys():
		var t: Dictionary = tem[grupo]
		t["resta"] = float(t["resta"]) - delta
		if grupo == "fere":
			t["sobra"] = float(t["sobra"]) + (float(t["por_s"]) if t["id"] == "queimadura" else _por_s_das_feridas(t, delta, a_mexer)) * delta
			t["bate_em"] = float(t["bate_em"]) - delta
			if float(t["bate_em"]) <= 0.0 or float(t["resta"]) <= 0.0:
				t["bate_em"] = float(_r["estados"][t["id"]]["a_cada_s"])
				tira = floori(float(t["sobra"])) if float(t["resta"]) > 0.0 else roundi(float(t["sobra"]))
				t["sobra"] = float(t["sobra"]) - tira
		if float(t["resta"]) <= 0.0:
			tem.erase(grupo)
	return tira


func _por_s_das_feridas(t: Dictionary, delta: float, a_mexer: bool) -> float:
	var soma := 0.0
	for f: Array in t["feridas"]:
		soma += float(f[0])
		f[1] = float(f[1]) - delta
	t["feridas"] = (t["feridas"] as Array).filter(func(f: Array) -> bool: return float(f[1]) > 0.0)
	return soma * (float(_r["estados"]["sangramento"]["movendo_vezes"]) if a_mexer else 1.0)


func limpar() -> void:
	tem.clear()
	molhado = 0.0


## A matéria de um tipo de gente: {fraco, resiste}. Vazia = nem uma coisa nem outra.
static func materia(tipo: String) -> Dictionary:
	var todas: Dictionary = Dados.tabela("elementos")["materia"]
	for m: String in todas:
		if tipo in (todas[m]["quem"] as Array):
			return todas[m]
	return {}


## Quanto vale um golpe deste elemento nesta gente. Osso (vazio) = 1, sempre. `com` = o que o deu: há habilidades sem o preço do elemento.
static func vezes(elemento: String, tipo: String, com := "") -> float:
	if elemento == "" or not (Dados.tabela("elementos")["elementos"] as Dictionary).has(elemento):
		return 1.0
	return Conta.uma_vez([elemento, tipo, com], _vezes.bind(elemento, tipo, com))


static func _vezes(elemento: String, tipo: String, com: String) -> float:
	var m := materia(tipo)
	return (1.0 if com in Dados.tabela("elementos")["sem_preco"] else float(Dados.tabela("elementos")["preco"])) * Conta.fechar(1.0, [Conta.do_elemento(elemento, m.get("fraco", ""), m.get("resiste", ""))] as Array[Dictionary])
