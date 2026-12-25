class_name EstadoDoMundo
extends Node
## O que já foi tomado e descoberto na região. A luta conversa com o mundo por aqui:
## `corromper(lugar, quarteirao)` quando o quarteirão cai e `tomar(lugar, escolha)` quando o dobre acaba.

signal quarteirao_tomado(lugar: String, quarteirao: int)
signal lugar_tomado(lugar: String)
signal lugar_perdido(lugar: String)
signal local_descoberto(local: Dictionary)
## Pisou dentro do raio do local (ou saiu dele). A atividade do lugar começa por aqui.
signal entrou_no_local(local: Dictionary)
signal saiu_do_local(local: Dictionary)
## Apertou o botão perto de um ponto de uso: `ponto` = "cova", "vela", "bau"... e a posição dele.
signal usou_no_local(local: Dictionary, ponto: String, onde: Vector2)

enum Visita { OCULTO, DESCOBERTO, VISITADO }

const NEVOA_M := 10.0

var regiao: Regiao
var corrupcao: Corrupcao
var ceu: Ceu
var terreno: TerrenoMundo
## Quarteirões tomados de cada lugar: {id: [bool]}
var quarteiroes: Dictionary = {}
var escolha: Dictionary = {}
var arrancados := 0
## O jeito dele que as cidades livres já conhecem (`Habito`); "" = nenhum.
var habito := ""
## Os lugares que são dele agora: {id: força com que caiu}, na ordem.
var forcas_tomadas: Dictionary = {}
## Os que ele já tomou alguma vez neste mundo, mesmo que tenham caído depois: é o que a dificuldade conta.
var ja_tomou: Dictionary = {}
## A força com que cada cidade perdida o espera agora: {id: F}. Não entra na conta da próxima cidade.
var forcas_da_retomada: Dictionary = {}
var visitas: Dictionary = {}
var local_atual: Dictionary = {}
var _nevoa := PackedByteArray()
var _nevoa_x := 0
var _m: Dictionary = Dados.tabela("mundo")


func _init(da_regiao: Regiao, a_mancha: Corrupcao, o_ceu: Ceu) -> void:
	regiao = da_regiao
	corrupcao = a_mancha
	ceu = o_ceu
	terreno = regiao.terreno
	_nevoa_x = ceili(regiao.tamanho.x / NEVOA_M)
	_nevoa.resize(_nevoa_x * ceili(regiao.tamanho.y / NEVOA_M))
	for l in regiao.lugares:
		var q: Array[bool] = []
		q.resize(l.quarteiroes.size())
		quarteiroes[l.id] = q
	for l in regiao.locais.lista:
		visitas[l["id"]] = Visita.OCULTO


# --- conquista ---

func faltam(lugar: String) -> int:
	return (quarteiroes[lugar] as Array[bool]).count(false)


## É dele agora?
func tomado(lugar: String) -> bool:
	return forcas_tomadas.has(lugar)


## "dele", "retomada" (já foi, a vila tomou de volta) ou "livre".
func dono_de(lugar: String) -> String:
	return "dele" if tomado(lugar) else ("retomada" if ja_tomou.has(lugar) else "livre")


func quantos_dele() -> int:
	return forcas_tomadas.size()


## A maior força que ele já venceu.
func maior_forca() -> int:
	return ja_tomou.values().reduce(func(m: int, f: int) -> int: return maxi(m, f), 0)


func vale_inteiro() -> bool:
	return quantos_dele() == regiao.lugares.size()


## Quantos já caíram alguma vez (o `n` das tabelas). Cidade perdida continua contando: a vila não fica mais fraca por ter vencido uma.
func conquistas() -> int:
	return ja_tomou.size()


## O quarteirão caiu: marco, chão e janelas mudam. Devolve falso se já era dele.
func corromper(lugar: String, quarteirao: int, na_hora := false) -> bool:
	var q: Array[bool] = quarteiroes[lugar]
	if q[quarteirao]:
		return false
	q[quarteirao] = true
	corrupcao.tomar_quarteirao(regiao.lugar(lugar), quarteirao, na_hora)
	quarteirao_tomado.emit(lugar, quarteirao)
	return true


## O dobre acabou: o lugar é dele, a mancha passa da borda e o céu acompanha.
func tomar(lugar: String, qual_escolha := "tributo", na_hora := false) -> void:
	if tomado(lugar):
		return
	forcas_tomadas[lugar] = forca(lugar)
	forcas_da_retomada.erase(lugar)
	if not ja_tomou.has(lugar):
		ja_tomou[lugar] = forcas_tomadas[lugar]
	escolha[lugar] = qual_escolha
	(quarteiroes[lugar] as Array[bool]).fill(true)
	corrupcao.tomar_lugar(regiao.lugar(lugar), na_hora)
	ceu.mudar(corrupcao_do_mundo(), na_hora)
	lugar_tomado.emit(lugar)


## Já ninguém ali se lembrava; entrou gente nova. A cidade continua dele, sem tributo, e volta a contar na guerra.
func soltar_nomes(lugar: String) -> void:
	if escolha.get(lugar, "") == "arrancar":
		escolha[lugar] = "solta"
		arrancados = maxi(arrancados - 1, 0)


## A retomada venceu: o lugar volta a ser da gente dele, e espera-o com esta força.
func perder(lugar: String, com_forca: int) -> void:
	if not tomado(lugar):
		return
	forcas_da_retomada[lugar] = com_forca
	forcas_tomadas.erase(lugar)
	escolha.erase(lugar)
	(quarteiroes[lugar] as Array[bool]).fill(false)
	corrupcao.limpar(regiao.lugar(lugar))
	ceu.mudar(corrupcao_do_mundo())
	lugar_perdido.emit(lugar)


## Parte do mundo já tomada, de 0 a 1, contando o peso de cada lugar.
func corrupcao_do_mundo() -> float:
	var tudo := 0.0
	var meu := 0.0
	for l in regiao.lugares:
		var peso := float(l.regra["peso_corrupcao"])
		tudo += peso
		meu += peso if tomado(l.id) else 0.0
	return meu / tudo


## F do lugar agora: maior entre (conquistas + força do tipo + arrancados) e (maior F já tomada + 1).
func forca(lugar: String) -> int:
	if tomado(lugar):
		return forcas_tomadas[lugar]
	if forcas_da_retomada.has(lugar):
		return forcas_da_retomada[lugar]
	var f := conquistas() + int(regiao.lugar(lugar).regra["forca"]) + arrancados
	for outro: String in ja_tomou:
		if outro != lugar:
			f = maxi(f, int(ja_tomou[outro]) + 1)
	return f


## O aviso do mapa: "fácil", "justo", "perigoso" ou "muito perigoso". `contas_ganhas` = quantas acima das iniciais.
func aviso(lugar: String, contas_ganhas := 0) -> String:
	var a: Dictionary = _m["dificuldade"]["aviso_no_mapa"]
	var n := forca(lugar) + int(regiao.lugar(lugar).regra["forca"]) - contas_ganhas
	if n <= int(a["facil_ate"]):
		return "fácil"
	if n <= int(a["justo_ate"]):
		return "justo"
	return "perigoso" if n <= int(a["perigoso_ate"]) else "muito perigoso"


# --- andar pelo mundo ---

func quarteirao_e_dele(c: Vector2) -> bool:
	var l := regiao.lugar_em(c)
	return l != null and (quarteiroes[l.id] as Array[bool])[l.quarteirao_em(c)]


## Chame com a posição do Venâncio a cada passo: abre a névoa, descobre e entra nos locais.
func andar(onde: Vector3) -> void:
	var c := Vector2(onde.x, onde.z)
	var alcance := float(_m["mapa"]["nevoa_abre_m"])
	_abrir_nevoa(c, alcance)
	var dentro: Dictionary = {}
	for l in regiao.locais.lista:
		var d := c.distance_to(l["c"])
		if d <= alcance and visitas[l["id"]] == Visita.OCULTO:
			visitas[l["id"]] = Visita.DESCOBERTO
			local_descoberto.emit(l)
		if d <= float(l["raio"]):
			dentro = l
	if dentro.get("id") == local_atual.get("id"):
		return
	if not local_atual.is_empty():
		saiu_do_local.emit(local_atual)
	local_atual = dentro
	if not dentro.is_empty():
		visitas[dentro["id"]] = Visita.VISITADO
		entrou_no_local.emit(dentro)


## O ponto de uso ao alcance da mão: {nome, onde}, ou vazio.
func ponto_de_uso(onde: Vector3) -> Dictionary:
	if local_atual.is_empty():
		return {}
	var c := Vector2(onde.x, onde.z)
	var melhor := {}
	var menor := float(Dados.tabela("locais")["uso"]["alcance"])
	for nome: String in local_atual["pontos"]:
		if nome in ["vigia", "ronda"]:
			continue
		for p: Vector2 in local_atual["pontos"][nome]:
			if p.distance_to(c) < menor:
				menor = p.distance_to(c)
				melhor = {"nome": nome, "onde": p}
	return melhor


func usar(onde: Vector3) -> bool:
	var p := ponto_de_uso(onde)
	if p.is_empty():
		return false
	usou_no_local.emit(local_atual, p["nome"], p["onde"])
	return true


func na_nevoa(c: Vector2) -> bool:
	var i := floori(-c.y / NEVOA_M) * _nevoa_x + floori(c.x / NEVOA_M)
	return i >= 0 and i < _nevoa.size() and _nevoa[i] == 0


func _abrir_nevoa(c: Vector2, raio: float) -> void:
	var n := ceili(raio / NEVOA_M)
	var o := Vector2i(floori(c.x / NEVOA_M), floori(-c.y / NEVOA_M))
	for y in range(maxi(o.y - n, 0), mini(o.y + n + 1, _nevoa.size() / _nevoa_x)):
		for x in range(maxi(o.x - n, 0), mini(o.x + n + 1, _nevoa_x)):
			if Vector2((x + 0.5) * NEVOA_M, -(y + 0.5) * NEVOA_M).distance_to(c) <= raio:
				_nevoa[y * _nevoa_x + x] = 1


## Dá para viajar para lá? (mosteiro ou lugar tomado)
func destino_de_viagem(para: String) -> Vector3:
	if para == "mosteiro":
		return Regiao.em3(regiao.inicio)
	return Regiao.em3(regiao.lugar(para).quarteiroes[0]["bau"]) if tomado(para) else Vector3.INF


# --- guardar ---

func to_dict() -> Dictionary:
	return {"regiao": regiao.id, "semente": regiao.semente, "quarteiroes": quarteiroes.duplicate(true), "escolha": escolha.duplicate(), "arrancados": arrancados, "habito": habito,
		"forcas": forcas_tomadas.duplicate(), "ja_tomou": ja_tomou.duplicate(), "visitas": visitas.duplicate(), "nevoa": Marshalls.raw_to_base64(_nevoa), "abertas": regiao.lugares.reduce(_abertas_de, [])}


func _abertas_de(ate_aqui: Array, l: Planta) -> Array:
	for t in l.tranqueiras:
		if not terreno.fechadas.has(t["id"]):
			ate_aqui.append(t["id"])
	return ate_aqui


## Repõe o que foi salvo (aceita o que voltou do JSON, com os números em float).
func from_dict(d: Dictionary) -> void:
	arrancados = int(d.get("arrancados", 0))
	habito = d.get("habito", "")
	for id: String in d.get("abertas", []):
		terreno.abrir(id)
	for id: String in d.get("visitas", {}):
		if visitas.has(id):
			visitas[id] = int(d["visitas"][id])
	var nevoa := Marshalls.base64_to_raw(d.get("nevoa", ""))
	if nevoa.size() == _nevoa.size():
		_nevoa = nevoa
	for id: String in d.get("quarteiroes", {}):
		if not quarteiroes.has(id):
			continue
		var salvos: Array = d["quarteiroes"][id]
		for i in mini(salvos.size(), quarteiroes[id].size()):
			if salvos[i]:
				corromper(id, i, true)
	for id: String in d.get("forcas", {}):
		if quarteiroes.has(id):
			tomar(id, d.get("escolha", {}).get(id, "tributo"), true)
			forcas_tomadas[id] = int(d["forcas"][id])
			ja_tomou[id] = forcas_tomadas[id]
	for id: String in d.get("ja_tomou", {}):  # cidade retomada guarda aqui a força da primeira vez
		if quarteiroes.has(id):
			ja_tomou[id] = int(d["ja_tomou"][id])
