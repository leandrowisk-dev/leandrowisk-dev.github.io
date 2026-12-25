class_name Heroi
extends RefCounted
## O que o herói tem e é, fora da luta: nível, pontos, habilidades, treinos, peças vestidas e bolsa.
## Todo número que cresce sai daqui; a luta só pergunta. Números em rpg.json; o que é da classe, em classes/<id>.json; a conta, em `Conta`.

signal mudou
signal subiu(nivel: int)

const FATIA := 2

var nivel := 1
var xp := 0
var pontos := 0
## Grau de cada habilidade (1 a 3) além do primeiro, que vem de graça.
var graus: Dictionary = {}
var treinos: Dictionary = {}
var equipado: Dictionary = {}
var bolsa: Array[Dictionary] = []
## Calor máximo que não vem de nível nem de peça: nomes arrancados, velas da ermida.
var calor_fixo := 0
## Contas que as cidades deram. Só sobe: cidade perdida não leva a conta embora.
var contas_ganhas := 0
## Cidades que já pagaram a conta dele. Tomar de novo a mesma não paga outra vez.
var ja_tomou: Array[String] = []
var classe := Classe.inicial():
	set(v):
		classe = v
		_c = Classe.de(v)
## A habilidade de cada espaço da barra, na ordem da classe. "" = vazio.
var espacos: Array[String] = []
## Parados no valor inicial até a árvore entrar.
var atributos: Dictionary = {}
## Quedas longe de chão frio: cheia, ele pode soltar o Transbordo. Não se perde.
var fome := 0
## O melhor que já fez de cada coisa ("nomes" = num Transbordo só).
var recordes: Dictionary = {}
## Efeitos das peças, da árvore e das joias.
var registro := Registro.new()
## Peças que este jogo não sabe ler (nome mudou, versão mais nova): esperam aqui, nunca somem.
var guardadas: Array = []
var _r: Dictionary = Dados.tabela("rpg")
var _c: Dictionary = Classe.atual()
var _atributos: Dictionary = Dados.tabela("combate")["atributos"]


func _init() -> void:
	for e: Dictionary in _c["espacos"]:
		espacos.append(e["habilidade"])
	for a: String in _atributos["lista"]:
		atributos[a] = int(_atributos["comeca_em"])


# --- classe ---

## A ficha da classe: modelo, corpo, recurso, arma e habilidades.
func da_classe() -> Dictionary:
	return _c


func habilidades() -> Dictionary:
	return _c["habilidades"]


## A habilidade do espaço `i`, ou "" se ele está vazio.
func no_espaco(i: int) -> String:
	return espacos[i] if i >= 0 and i < espacos.size() else ""


## Como ele bate: a ficha do tipo de arma vestida. Sem tipo na peça, a da classe.
func arma() -> Dictionary:
	var tipo: String = equipado["arma"].get("tipo", "") if equipado.has("arma") else ""
	return Dados.tabela("armas").get(tipo, Dados.tabela("armas")[_c["arma"]])


## O elemento do golpe: o da peça, senão o do tipo de arma. Vazio = osso.
func elemento_da_arma() -> String:
	var da_peca: String = equipado["arma"].get("elemento", "") if equipado.has("arma") else ""
	return da_peca if da_peca != "" else arma()["elemento"]


# --- números ---

## Tudo o que soma num campo, cada coisa com a sua parte da conta e o seu tipo.
func fontes(campo: String) -> Array[Dictionary]:
	var saida: Array[Dictionary] = []
	_por(saida, "nivel", float(_r["nivel"]["por_nivel"].get(campo, 0.0)) * (nivel - 1))
	for t: String in treinos:
		_por(saida, "treino", float(_r["treinos"][t].get(campo, 0.0)) * int(treinos[t]))
	_por(saida, "conta_alem", float(_r["exercito"]["conta_alem_do_teto"].get(campo, 0.0)) * contas_alem())
	for e: String in equipado:
		_por(saida, "peca", Itens.valor(equipado[e], campo))
	for a: String in atributos:
		var alem := mini(int(atributos[a]), int(_atributos["teto"])) - int(_atributos["comeca_em"])
		_por(saida, "atributo", float((_atributos["lista"][a]["ponto"] as Dictionary).get(campo, 0.0)) * alem)
	saida.append_array(registro.fontes(campo))
	return saida


func _por(em: Array[Dictionary], de: String, quanto: float) -> void:
	if quanto != 0.0:
		em.append(Conta.fonte(de, quanto))


## Quanto se soma num campo, já com o teto dele.
func soma(campo: String) -> float:
	return Conta.campo(campo, fontes(campo))


func vezes(campo: String) -> float:
	return 1.0 + soma(campo) / 100.0


## Contas acima das iniciais: as das cidades e as de nível.
func contas_a_mais() -> int:
	var n := contas_ganhas
	for q: float in _r["exercito"]["conta_no_nivel"]:
		n += int(nivel >= int(q))
	return n


func contas() -> int:
	return mini(int(_r["exercito"]["contas_iniciais"]) + contas_a_mais(), int(_r["exercito"]["teto_contas"]))


func contas_alem() -> int:
	return maxi(int(_r["exercito"]["contas_iniciais"]) + contas_a_mais() - int(_r["exercito"]["teto_contas"]), 0)


## A cidade caiu nas mãos dele: a conta vem na primeira vez.
func ganhar_conta_de(lugar: String) -> void:
	if lugar not in ja_tomou:
		ja_tomou.append(lugar)
		contas_ganhas += int(_r["exercito"]["conta_por_conquista"])


func calor_maximo() -> int:
	return int(_c["recurso"]["maximo"]) + calor_fixo + roundi(soma("calor_maximo"))


func dano() -> int:
	return roundi(Conta.fechar(float(_c["dano_base"]), fontes("dano_pct")))


func dizimo() -> int:
	return int(_r["exercito"]["dizimo_calor"]) + roundi(soma("dizimo_calor"))


# --- experiência ---

func xp_para_subir() -> int:
	var c: Dictionary = _r["nivel"]["xp_para_subir"]
	return roundi(float(c["base"]) * pow(nivel, float(c["expoente"])))


func no_topo() -> bool:
	return nivel >= int(_r["nivel"]["maximo_fatia_2"])


## Devolve o que entrou, já com os bônus.
func ganhar_xp(quanto: float) -> int:
	if no_topo():
		return 0
	var ganho := roundi(quanto * vezes("xp_pct"))
	xp += ganho
	while not no_topo() and xp >= xp_para_subir():
		xp -= xp_para_subir()
		nivel += 1
		pontos += int(_r["nivel"]["por_nivel"]["pontos"])
		subiu.emit(nivel)
	if no_topo():
		xp = 0
	mudou.emit()
	return ganho


## Morrer custa parte do que já andou neste nível; nunca desce de nível.
func perder_xp_da_morte() -> int:
	var perda := floori(xp * float(_r["morte"]["perde_xp_do_nivel_atual_pct"]) / 100.0)
	xp -= perda
	mudou.emit()
	return perda


# --- habilidades e treinos ---

func aberta(habilidade: String) -> bool:
	var h: Dictionary = habilidades()[habilidade]
	return int(h["fatia"]) <= FATIA and nivel >= int(h["nivel"])


func abertas() -> Array[String]:
	var saida: Array[String] = []
	for h in espacos:
		if h != "" and aberta(h):
			saida.append(h)
	return saida


func grau(habilidade: String) -> int:
	return int(graus.get(habilidade, 1)) if aberta(habilidade) else 0


## Dá para pôr um ponto nisto (habilidade ou treino)?
func pode_por_ponto(em: String) -> bool:
	if pontos <= 0:
		return false
	if _r["treinos"].has(em):
		return int(treinos.get(em, 0)) < int(_r["treinos"][em]["graus"])
	return aberta(em) and grau(em) < 3


func por_ponto(em: String) -> bool:
	if not pode_por_ponto(em):
		return false
	pontos -= 1
	if _r["treinos"].has(em):
		treinos[em] = int(treinos.get(em, 0)) + 1
	else:
		graus[em] = grau(em) + 1
	mudou.emit()
	return true


# --- peças ---

func nivel_vestido(encaixe: String) -> int:
	return int(equipado[encaixe]["nivel"]) if equipado.has(encaixe) else 0


func linha_vestida(encaixe: String) -> String:
	return Itens.linha(equipado[encaixe]) if equipado.has(encaixe) else ""


func cabe_na_bolsa() -> bool:
	return bolsa.size() < int(_r["bolsa"]["espacos"])


func guardar(item: Dictionary) -> bool:
	if not cabe_na_bolsa():
		return false
	bolsa.append(item)
	mudou.emit()
	return true


## Veste a peça da bolsa; a que estava no corpo vai para o lugar dela.
func vestir(i: int) -> void:
	if i < 0 or i >= bolsa.size():
		return
	var novo := bolsa[i]
	var encaixe: String = novo["encaixe"]
	if equipado.has(encaixe):
		bolsa[i] = equipado[encaixe]
	else:
		bolsa.remove_at(i)
	equipado[encaixe] = novo
	mudou.emit()


## Desfaz a peça em experiência. Devolve quanto deu.
func desfazer(i: int) -> int:
	if i < 0 or i >= bolsa.size():
		return 0
	var item := bolsa[i]
	bolsa.remove_at(i)
	mudou.emit()
	return ganhar_xp(Itens.vale_em_xp(item))


## A peça é melhor que a vestida? Conta grosseira, só para a seta e para o convite de vestir.
func ganho_ao_vestir(item: Dictionary) -> float:
	var antes := Itens.nota(equipado[item["encaixe"]]) if equipado.has(item["encaixe"]) else 0.0
	return Itens.nota(item) - antes


# --- guardar ---

func to_dict() -> Dictionary:
	return {"nivel": nivel, "xp": xp, "pontos": pontos, "graus": graus.duplicate(), "treinos": treinos.duplicate(),
		"equipado": equipado.duplicate(true), "bolsa": bolsa.duplicate(true), "calor_fixo": calor_fixo, "contas_ganhas": contas_ganhas,
		"ja_tomou": ja_tomou.duplicate(), "classe": classe, "espacos": espacos.duplicate(), "atributos": atributos.duplicate(), "guardadas": guardadas.duplicate(true), "fome": fome, "recordes": recordes.duplicate()}


func from_dict(d: Dictionary) -> void:
	if Classe.existe(d.get("classe", "")):
		classe = d["classe"]
	var salvos: Array = d.get("espacos", [])
	for i in mini(salvos.size(), espacos.size()):
		if habilidades().has(salvos[i]):  # nome que não existe mais: o espaço volta ao da classe
			espacos[i] = salvos[i]
	for a: String in d.get("atributos", {}):
		if atributos.has(a) and (d["atributos"][a] is float or d["atributos"][a] is int):
			atributos[a] = clampi(int(d["atributos"][a]), int(_atributos["comeca_em"]), int(_atributos["teto"]))
	nivel = clampi(int(d.get("nivel", 1)), 1, int(_r["nivel"]["maximo_fatia_2"]))
	xp = maxi(int(d.get("xp", 0)), 0)
	pontos = maxi(int(d.get("pontos", 0)), 0)
	calor_fixo = int(d.get("calor_fixo", 0))
	contas_ganhas = maxi(int(d.get("contas_ganhas", 0)), 0)
	fome = clampi(int(d.get("fome", 0)), 0, int(Dados.tabela("eventos")["fome"]["cheia"]))
	recordes = (d.get("recordes", {}) as Dictionary).duplicate()
	ja_tomou.assign((d.get("ja_tomou", []) as Array).map(func(x: Variant) -> String: return str(x)))
	graus = {}
	treinos = {}
	_repor_pontos(d.get("graus", {}), habilidades(), graus, 1, func(_h: Dictionary) -> int: return 3)
	_repor_pontos(d.get("treinos", {}), _r["treinos"], treinos, 0, func(t: Dictionary) -> int: return int(t["graus"]))
	equipado = {}
	bolsa = []
	guardadas = []
	for e: String in d.get("equipado", {}):
		var peca: Variant = d["equipado"][e]
		if Itens.serve(peca) and peca["encaixe"] == e:
			equipado[e] = peca
		else:
			guardadas.append(peca)
	for item: Variant in d.get("bolsa", []):
		if Itens.serve(item):
			bolsa.append(item)
		else:
			guardadas.append(item)
	for item: Variant in d.get("guardadas", []):  # a que voltou a ter nome volta para a bolsa
		if Itens.serve(item) and cabe_na_bolsa():
			bolsa.append(item)
		else:
			guardadas.append(item)
	mudou.emit()


## Ponto gasto no que não existe mais (ou acima do máximo) volta para a mão.
func _repor_pontos(salvos: Dictionary, regra: Dictionary, destino: Dictionary, de_graca: int, maximo: Callable) -> void:
	for id: String in salvos:
		if not (salvos[id] is int or salvos[id] is float):
			continue
		var n := maxi(int(salvos[id]), de_graca)
		var fica := mini(n, maximo.call(regra[id])) if regra.has(id) else de_graca
		if regra.has(id):
			destino[id] = fica
		pontos += n - fica
