class_name Precos
extends RefCounted
## Quanto cada peça vale, custa e rende, e quanto ouro dá cada coisa do vale. Só contas: os números estão em ouro.json.

static func _r() -> Dictionary:
	return Dados.tabela("ouro")


# --- o que entra ---

## O ouro de "comum", "elite", "chefe", "bau_de_campo", "bau_de_quarteirao" ou "evento", num lugar desta força.
static func da_queda(o_que: String, forca: int, medida: Dictionary, heroi: Heroi) -> float:
	return float(_r()["queda"][o_que]) * _vezes(forca, medida, heroi)


static func da_cidade(peso: float, forca: int, medida: Dictionary, heroi: Heroi) -> float:
	return float(_r()["queda"]["conquista_por_peso"]) * peso * _vezes(forca, medida, heroi)


static func _vezes(forca: int, medida: Dictionary, heroi: Heroi) -> float:
	return (1.0 + float(_r()["queda"]["por_forca"]) * forca) * float(medida["ouro"]) * heroi.vezes("xp_e_ouro_pct")


# --- a loja ---

static func venda(item: Dictionary) -> int:
	return maxi(roundi(float(_r()["venda_por_10"][Itens.nascida(item)]) * int(item["poder"]) / 10.0), 1)


static func compra(item: Dictionary) -> int:
	return venda(item) * int(_r()["compra_vezes_a_venda"])


# --- o Ferreiro ---

## Pela raridade, e metade do Ferro já gasto nela.
static func desmancha(item: Dictionary) -> int:
	return int(_r()["desmanchar_da_ferro"][Itens.nascida(item)]) + floori(int(item.get("ferro", 0)) * float(_r()["melhorar"]["ao_desmanchar_devolve_do_ferro"]))


## x = ouro, y = Ferro da próxima melhoria.
static func melhorar(item: Dictionary) -> Vector2i:
	var m: Dictionary = _r()["melhorar"]
	var n := mini(int(item.get("melhorias", 0)), int(m["vezes"]) - 1)
	var poder := int(item["poder"]) / 10.0
	return Vector2i(maxi(roundi(float(m["ouro_por_10"][n]) * poder * _raridade(item)), 1), maxi(_para_cima(float(m["ferro_por_10"][n]) * poder), 1))


## x = ouro, y = Ferro de trocar a linha: sobe metade a cada troca, até o teto.
static func trocar(item: Dictionary) -> Vector2i:
	var t: Dictionary = _r()["trocar_linha"]
	var vezes := minf(pow(float(t["sobe_vezes"]), int(item.get("trocas", 0))), float(t["teto_vezes"])) * int(item["poder"]) / 10.0
	return Vector2i(maxi(roundi(float(t["ouro_por_10"]) * _raridade(item) * vezes), 1), maxi(_para_cima(float(t["ferro_por_10"]) * vezes), 1))


## x = ouro, y = Ferro de gravar um poder do Livro nesta peça.
static func gravar(item: Dictionary) -> Vector2i:
	var g: Dictionary = Dados.tabela("poderes")["gravar"]
	var poder := int(item["poder"]) / 10.0
	return Vector2i(maxi(roundi(float(g["ouro_por_10"]) * poder), 1), maxi(_para_cima(float(g["ferro_por_10"]) * poder), 1))


static func _raridade(item: Dictionary) -> float:
	return float(_r()["melhorar"]["raridade_vezes"][Itens.nascida(item)])


## 6,0000001 é 6.
static func _para_cima(v: float) -> int:
	return ceili(v - 0.0001)
