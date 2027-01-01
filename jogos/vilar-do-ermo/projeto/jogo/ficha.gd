class_name Ficha
extends RefCounted
## Os números do herói como a tela os mostra, e o que muda ao vestir uma peça. Saem das mesmas contas que a luta usa, e a
## comparação é a mesma ficha feita duas vezes: o que ela promete é o que se vê depois. Ordem e nomes em pecas.json, `ficha`.

## Que linhas entram na conta de cada número do alto.
const DE_ONDE := {"dano": ["dano_pct", "critico_chance_pct", "critico_dano_pct", "velocidade_ataque_pct"], "vida": ["vida_maxima"],
	"resistir": ["vida_maxima", "armadura", "menos_dano"], "exercito": ["lacaio_dano_pct"]}
## O que só existe na ficha: [nome, texto, casas].
const SO_DA_FICHA := {"menos_dano": ["Menos dano", "{v}%", 1], "guarda": ["Guarda, de perto", "{v}%", 0],
	"mana_por_s": ["Mana por segundo", "{v}", 1], "mana_do_golpe": ["Mana por golpe", "{v}", 1]}
## Totais, e não bônus: escrevem-se sem sinal.
const SEM_SINAL: Array[String] = ["critico_chance_pct", "critico_dano_pct", "armadura", "roubo_de_vida_pct", "mana_maxima", "recarga_pct", "custo_menor_pct"]


## {id: valor}: os quatro do alto, os primários e as linhas de todas as famílias, já com a precisão que se lê.
static func numeros(h: Heroi) -> Dictionary:
	var n := do_alto(h)
	n.merge({"critico_chance_pct": h.chance_de_critico(), "critico_dano_pct": h.dano_de_critico(), "menos_dano": h.menos_dano(),
		"guarda": float(Dados.tabela("regras")["vida"]["guarda"]["menos_dano_pct"]) if h.tem_guarda() else 0.0,
		"mana_maxima": h.mana_maxima(), "mana_por_s": h.da_classe()["recurso"]["volta_por_s"], "mana_do_golpe": h.mana_do_golpe()})
	for a: String in _f()["primarios"]:
		n[a] = h.atributo(a)
	for familia: String in _f()["familias"]:
		for id: String in _f()["familias"][familia]["linhas"]:
			if not n.has(id):
				n[id] = h.soma(id)
	for id: String in n:
		n[id] = snappedf(float(n[id]), pow(10.0, -casas(id)))
	return n


## Só os quatro do alto, com a precisão que se lê: a conta toda é cara, e o baú Lendário prova muitas peças.
static func do_alto(h: Heroi) -> Dictionary:
	var arma := h.arma()
	var combo: Array = arma["combo"]
	var golpe: Dictionary = arma["golpe"]
	var por_golpe: float = Conta.fechar(float(h.da_classe()["dano_base"]), h.fontes("dano_pct")) * float(combo.reduce(func(s: float, v: float) -> float: return s + v, 0.0)) / combo.size()
	var ciclo := float(golpe["livre_anim_s"]) / float(golpe["ritmo"])
	var n := {
		"dano": por_golpe * (1.0 + h.chance_no_golpe() / 100.0 * h.dano_de_critico() / 100.0) * h.vezes("velocidade_ataque_pct") / ciclo,
		"vida": h.vida_maxima(),
		"resistir": h.vida_maxima() / (1.0 - h.menos_dano() / 100.0),
		"exercito": h.contas() * Conta.fechar(float(Dados.tabela("regras")["lacaio"]["dano"]), h.fontes("lacaio_dano_pct"))}
	for id: String in n:
		n[id] = snappedf(float(n[id]), pow(10.0, -casas(id)))
	return n


static func casas(id: String) -> int:
	if SO_DA_FICHA.has(id):
		return SO_DA_FICHA[id][2]
	return int(_p()["linhas"][id]["casas"]) if _p()["linhas"].has(id) else 0


static func nome(id: String) -> String:
	if id == "exercito":  # cada classe tem a sua gente, e o seu nome para ela
		return Classe.atual()["cara"]["tropa"]
	if _f()["no_alto"].has(id):
		return _f()["no_alto"][id]["nome"]
	if id in _f()["primarios"]:
		return Dados.tabela("combate")["atributos"]["lista"][id]["nome"]
	return SO_DA_FICHA[id][0] if SO_DA_FICHA.has(id) else _p()["linhas"][id]["nome"]


## O valor como se lê na ficha: "+12%", "7,2%", "22".
static func escrito(id: String, v: float) -> String:
	if SO_DA_FICHA.has(id):
		return String(SO_DA_FICHA[id][1]).format({"v": Itens.numero(v)})
	var cento := "%" if id.ends_with("_pct") else ""
	if _f()["no_alto"].has(id) or id in _f()["primarios"] or id in SEM_SINAL:
		return Itens.numero(v) + cento
	return ("−" if v < 0.0 else "+") + Itens.numero(absf(v)) + cento


## O que um primário já deu: "Dano das habilidades +1,8%".
static func do_primario(h: Heroi, a: String) -> String:
	var r: Dictionary = Dados.tabela("combate")["atributos"]
	var alem := h.atributo(a) - int(r["comeca_em"])
	var partes: Array[String] = []
	var vezes := maxi(alem, 1)  # quem ainda não tem nenhum a mais vê o que um ponto daria
	for campo: String in r["lista"][a]["ponto"]:
		var de := "Vida máxima" if campo == "vida_maxima_pct" else nome(campo)
		partes.append("%s +%s%%" % [de, Itens.numero(float(r["lista"][a]["ponto"][campo]) * vezes)])
	return ("" if alem > 0 else "cada ponto: ") + ", ".join(partes)


## Parou no máximo que a regra deixa?
static func no_teto(id: String, v: float) -> bool:
	var c: Dictionary = Dados.tabela("combate")
	var campo: String = {"menos_dano": "reducao_dano_pct"}.get(id, id)
	var teto := float(c["tetos"]["campos"].get(campo, INF))
	match id:
		"critico_chance_pct":
			teto = float(c["critico"]["chance_teto_pct"])
		"critico_dano_pct":
			teto = float(c["critico"]["dano_teto_pct"])
	return v >= teto - 0.001


## As linhas de uma família que se mostram: as que têm número e as de sempre.
static func a_mostra(familia: String, n: Dictionary) -> Array:
	return (_f()["familias"][familia]["linhas"] as Array).filter(func(id: String) -> bool: return n[id] != 0.0 or id in _f()["sempre_a_vista"])


## A conta feita como se ele vestisse `item`.
static func _com(h: Heroi, item: Dictionary, conta: Callable) -> Dictionary:
	var encaixe: String = item["encaixe"]
	var tinha: Variant = h.equipado.get(encaixe)
	h.equipado[encaixe] = item  # sem avisar ninguém: só para fazer a conta
	var depois: Dictionary = conta.call(h)
	if tinha == null:
		h.equipado.erase(encaixe)
	else:
		h.equipado[encaixe] = tinha
	return depois


## O que muda na ficha ao vestir `item`: [{id, era, fica}], os do alto primeiro. Vazio = nada muda.
static func mudancas(h: Heroi, item: Dictionary) -> Array[Dictionary]:
	var antes := numeros(h)
	var depois := _com(h, item, numeros)
	var saida: Array[Dictionary] = []
	for id: String in antes:
		if not is_equal_approx(antes[id], depois[id]):
			saida.append({"id": id, "era": antes[id], "fica": depois[id]})
	return saida


## Quanto a peça sobe, menos o que desce, nos quatro números do alto. `antes` = os de agora, para quem prova muitas.
static func saldo(h: Heroi, item: Dictionary, antes := do_alto(h)) -> float:
	var depois := _com(h, item, do_alto)
	var s := 0.0
	for id: String in antes:
		s += (float(depois[id]) - float(antes[id])) / maxf(float(antes[id]), 1.0)
	return s


## "Melhor que a sua": a mesma conta nas telas e no baú Lendário.
static func melhora(h: Heroi, item: Dictionary) -> bool:
	return saldo(h, item) > 0.001


## "Dano 25 (+3)"
static func mudanca_escrita(m: Dictionary) -> String:
	var dif := snappedf(float(m["fica"]) - float(m["era"]), 0.1)
	var cento := "%" if String(m["id"]).ends_with("_pct") or m["id"] in ["menos_dano", "guarda"] else ""
	var como := "Dano a mais" if m["id"] == "dano_pct" else nome(m["id"])  # "Dano" já é o número do alto
	return "%s %s (%s%s%s)" % [como, escrito(m["id"], m["fica"]), "+" if dif > 0.0 else "−", Itens.numero(absf(dif)), cento]


static func _p() -> Dictionary:
	return Dados.tabela("pecas")


static func _f() -> Dictionary:
	return Dados.tabela("pecas")["ficha"]
