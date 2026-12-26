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
	return 1.0 - float(_r["estados"]["lentidao"]["lento"]) if esta("lentidao") else 1.0


func leva_mais_pct() -> float:
	return float(_r["estados"]["vulneravel"]["leva_mais"]) * 100.0 if esta("vulneravel") else 0.0


## O golpe comum só pega no 2º acerto em pouco tempo; habilidade pega na hora. Devolve o estado que o elemento põe agora, ou "".
func acertar(elemento: String, com: String) -> String:
	if not (_r["elementos"] as Dictionary).has(elemento):
		return ""
	if com in ["golpe", "golpe_em_volta", "lamina_fria"]:
		var a: Array = _acertos.get(elemento, [0, INF])
		var n := int(a[0]) + 1 if float(a[1]) <= float(_r["acertos_em_s"]) else 1
		_acertos[elemento] = [n, 0.0]
		if n < int(_r["acertos_do_golpe"]):
			return ""
	return _r["elementos"][elemento]["poe"]


## Põe um estado; o novo toma o lugar do velho do mesmo grupo. `golpe` = o dano que o trouxe. Devolve se pegou.
## Fogo em quem está lento derrete: acaba a Lentidão e fica molhado, que corta a queima a metade.
func por(id: String, golpe := 0, dura := 0.0) -> bool:
	var e: Dictionary = _r["estados"][id]
	var segundos := dura if dura > 0.0 else float(e["dura_s"])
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
	if esta("atordoamento") and e["grupo"] == "trava":  # não se troca quem está parado por quem está lento
		return false
	var novo := {"id": id, "resta": segundos * (float(_r["chefe"]["enfraquece_dura_vezes"]) if _chefe and e["grupo"] == "enfraquece" else 1.0)}
	if id == "queimadura":
		for gelo: String in _r["derrete"]:
			if esta(gelo):
				tem.erase(_r["estados"][gelo]["grupo"])
				molhado = float(_r["molhado"]["dura_s"])
		novo["por_s"] = golpe * float(e["parte"]) / segundos * (float(_r["molhado"]["queimadura_vezes"]) if molhado > 0.0 else 1.0)
		novo["sobra"] = 0.0
		novo["bate_em"] = float(e["a_cada_s"])
	tem[e["grupo"]] = novo
	return true


## Quem parou descansa: não para outra vez antes de tanto tempo, contado do começo.
func _parar(id: String, segundos: float) -> bool:
	if _desde_parar < float(_r["parar_de_novo_s"]):
		return false
	_desde_parar = 0.0
	var e: Dictionary = _r["estados"][id]
	tem[e["grupo"]] = {"id": id, "resta": segundos}
	var abre: String = e["abre"]
	tem[_r["estados"][abre]["grupo"]] = {"id": abre, "resta": segundos}
	return true


## O tempo passa. Devolve quanto a queima tira neste passo (quase sempre 0).
func passo(delta: float) -> int:
	_desde_parar += delta
	molhado = maxf(molhado - delta, 0.0)
	_duraria = maxf(_duraria - delta, 0.0)
	for e: String in _acertos:
		_acertos[e][1] = float(_acertos[e][1]) + delta
	var tira := 0
	for grupo: String in tem.keys():
		var t: Dictionary = tem[grupo]
		t["resta"] = float(t["resta"]) - delta
		if t["id"] == "queimadura":
			t["sobra"] = float(t["sobra"]) + float(t["por_s"]) * delta
			t["bate_em"] = float(t["bate_em"]) - delta
			if float(t["bate_em"]) <= 0.0 or float(t["resta"]) <= 0.0:
				t["bate_em"] = float(_r["estados"]["queimadura"]["a_cada_s"])
				tira = floori(float(t["sobra"])) if float(t["resta"]) > 0.0 else roundi(float(t["sobra"]))
				t["sobra"] = float(t["sobra"]) - tira
		if float(t["resta"]) <= 0.0:
			tem.erase(grupo)
	return tira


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


## Quanto vale um golpe deste elemento nesta gente. Osso (vazio) = 1, sempre.
static func vezes(elemento: String, tipo: String) -> float:
	if elemento == "" or not (Dados.tabela("elementos")["elementos"] as Dictionary).has(elemento):
		return 1.0
	var m := materia(tipo)
	return float(Dados.tabela("elementos")["preco"]) * Conta.fechar(1.0, [Conta.do_elemento(elemento, m.get("fraco", ""), m.get("resiste", ""))] as Array[Dictionary])
