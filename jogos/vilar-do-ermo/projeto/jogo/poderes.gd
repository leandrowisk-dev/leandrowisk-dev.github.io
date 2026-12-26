class_name Poderes
extends RefCounted
## Os poderes lendários, como estão em dados/poderes.json. A peça guarda poder_lendario = {id, sorte}, de 0 (o pior) a 1 (o melhor); o número
## sai daí e não cresce com o Poder da peça. O que o poder faz é um efeito do `Registro`: quem o liga e desliga é o `Heroi`, quando muda de peça. Quem sorteia é `Premios`.

## Prefixo do efeito no `Registro`.
const LIGADO := "poder:"


static func itens() -> Dictionary:
	return _r()["itens"]


static func existe(id: Variant) -> bool:
	return id is String and itens().has(id)


static func de(id: String) -> Dictionary:
	return itens()[id]


static func nome(id: String) -> String:
	return de(id)["nome"]


## O poder que a peça traz. "" = nenhum.
static func da_peca(item: Dictionary) -> String:
	return item["poder_lendario"]["id"] if item.has("poder_lendario") else ""


static func sorte_da_peca(item: Dictionary) -> float:
	return float(item["poder_lendario"]["sorte"]) if item.has("poder_lendario") else 0.0


## Vai em peça deste encaixe?
static func cabe(id: String, encaixe: String) -> bool:
	return encaixe in (_r()["vai_em"][de(id)["vai_em"]] as Array)


static func por(item: Dictionary, id: String, sorte: float) -> Dictionary:
	item["poder_lendario"] = {"id": id, "sorte": snappedf(sorte, 0.01)}
	return item


# --- o número ---

## Onde está a faixa do poder: [verbo, campo, pior, melhor]. Há sempre uma e só uma.
static func _faixa(id: String) -> Array:
	for p: Dictionary in de(id)["efeito"]["faz"]:
		for verbo: String in p:
			for campo: String in p[verbo]:
				if p[verbo][campo] is Array:
					return [verbo, campo, float(p[verbo][campo][0]), float(p[verbo][campo][1])]
	return []


## O número que vale, com as casas da faixa: parte e vezes ao centésimo, metros e segundos ao décimo, o resto inteiro.
static func numero(id: String, sorte: float) -> float:
	var f := _faixa(id)
	var campo: String = f[1]
	var passo := 0.01 if _em_partes(campo) else (0.1 if campo.ends_with("_s") or campo in ["m", "raio"] else 1.0)
	return clampf(snappedf(lerpf(f[2], f[3], clampf(sorte, 0.0, 1.0)), passo), minf(f[2], f[3]), maxf(f[2], f[3]))


## Vale 0,5 e diz-se 50%.
static func _em_partes(campo: String) -> bool:
	return campo.ends_with("_parte") or campo.ends_with("_vezes")


## O efeito já com o número no lugar da faixa.
static func efeito(id: String, sorte: float) -> Dictionary:
	var e: Dictionary = de(id)["efeito"].duplicate(true)
	var f := _faixa(id)
	for p: Dictionary in e["faz"]:
		if p.has(f[0]) and p[f[0]].get(f[1]) is Array:
			p[f[0]][f[1]] = numero(id, sorte)
	return e


## O poder por extenso, com o número da peça no lugar da faixa; `com_faixa` diz também entre que números podia vir.
static func texto(id: String, sorte: float, com_faixa := false) -> String:
	var t: String = de(id)["texto"]
	var acha := RegEx.create_from_string("([\\d,]+) a ([\\d,]+)(%?)").search(t)
	var v := numero(id, sorte) * (100.0 if _em_partes(_faixa(id)[1]) else 1.0)
	return t.substr(0, acha.get_start()) + Itens.numero(v) + acha.get_string(3) + (" (%s a %s)" % [acha.get_string(1), acha.get_string(2)] if com_faixa else "") + t.substr(acha.get_end())


static func _r() -> Dictionary:
	return Dados.tabela("poderes")
