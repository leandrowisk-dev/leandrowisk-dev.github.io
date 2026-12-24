class_name Heroi
extends RefCounted
## O que o Venâncio tem e é, fora da luta: nível, pontos, habilidades, treinos, peças vestidas e bolsa.
## Todo número que cresce sai daqui; a luta só pergunta. Números em rpg.json.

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
var conquistas := 0
var _r: Dictionary = Dados.tabela("rpg")
var _base: Dictionary = Dados.tabela("regras")


# --- números ---

## Soma dos pontos percentuais (ou do valor fixo) de um campo: nível, treinos, contas além do teto e peças.
func soma(campo: String) -> float:
	var total := float(_r["nivel"]["por_nivel"].get(campo, 0.0)) * (nivel - 1)
	for t: String in treinos:
		total += float(_r["treinos"][t].get(campo, 0.0)) * int(treinos[t])
	total += float(_r["exercito"]["conta_alem_do_teto"].get(campo, 0.0)) * contas_alem()
	for e: String in equipado:
		total += Itens.valor(equipado[e], campo)
	var tetos: Dictionary = _r["itens"]["tetos"]
	return minf(total, float(tetos[campo])) if tetos.has(campo) else total


func vezes(campo: String) -> float:
	return 1.0 + soma(campo) / 100.0


func contas_ganhas() -> int:
	var n := conquistas * int(_r["exercito"]["conta_por_conquista"])
	for q: float in _r["exercito"]["conta_no_nivel"]:
		n += int(nivel >= int(q))
	return n


func contas() -> int:
	return mini(int(_r["exercito"]["contas_iniciais"]) + contas_ganhas(), int(_r["exercito"]["teto_contas"]))


func contas_alem() -> int:
	return maxi(int(_r["exercito"]["contas_iniciais"]) + contas_ganhas() - int(_r["exercito"]["teto_contas"]), 0)


func calor_maximo() -> int:
	return int(_base["venancio"]["calor_maximo"]) + calor_fixo + roundi(soma("calor_maximo"))


func dano() -> int:
	return roundi(float(_base["venancio"]["ataque"]["dano"]) * vezes("dano_pct"))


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
	var h: Dictionary = _r["habilidades"][habilidade]
	return int(h["fatia"]) <= FATIA and nivel >= int(h["nivel"])


func abertas() -> Array[String]:
	var saida: Array[String] = []
	for h: String in _r["habilidades"]:
		if aberta(h):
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
		"equipado": equipado.duplicate(true), "bolsa": bolsa.duplicate(true), "calor_fixo": calor_fixo, "conquistas": conquistas}


func from_dict(d: Dictionary) -> void:
	nivel = clampi(int(d.get("nivel", 1)), 1, int(_r["nivel"]["maximo_fatia_2"]))
	xp = maxi(int(d.get("xp", 0)), 0)
	pontos = maxi(int(d.get("pontos", 0)), 0)
	calor_fixo = int(d.get("calor_fixo", 0))
	conquistas = int(d.get("conquistas", 0))
	graus = d.get("graus", {})
	treinos = d.get("treinos", {})
	equipado = {}
	bolsa = []
	for e: String in d.get("equipado", {}):
		if e in Itens.ENCAIXES and Itens.serve(d["equipado"][e]):
			equipado[e] = d["equipado"][e]
	for item: Variant in d.get("bolsa", []):
		if Itens.serve(item):
			bolsa.append(item)
	mudou.emit()
