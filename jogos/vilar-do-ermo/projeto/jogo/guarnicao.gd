class_name Guarnicao
extends RefCounted
## A guarda de uma cidade dele: os lacaios que ficaram lá e a raiz que ela cria com o tempo. Só conta: longe, ninguém é
## figura. Não há sorte: a mesma conta que o mapa mostra é a que decide.

var lacaios := 0
var raiz := 0
## Quanto falta para o próximo, em segundos já andados.
var lacaios_t := 0.0
var raiz_t := 0.0
var _r: Dictionary = Dados.tabela("resistencia")["guarda"]


## O tributo junta lacaio até `tributo_ate`; a raiz vem com qualquer cidade dele. `vezes` = o tributo da trégua.
func passo(delta: float, com_tributo: bool, vezes := 1.0) -> void:
	if com_tributo and lacaios < int(_r["tributo_ate"]):
		lacaios_t += delta * vezes
		if lacaios_t >= float(Dados.tabela("mundo")["conquista"]["escolha"]["tributo"]["lacaio_a_cada_s"]):
			lacaios_t = 0.0
			lacaios += 1
	if raiz < int(_r["raiz_ate"]):
		raiz_t += delta
		if raiz_t >= float(_r["raiz_a_cada_s"]):
			raiz_t = 0.0
			raiz += 1


## Quantas pessoas ela detém sem ele.
func segura() -> int:
	return lacaios * int(_r["segura_cada"]) + raiz


## A maior trama que não toma a cidade: o número do mapa.
func aguenta_ate() -> int:
	return segura() + int(_r["cai_se_sobram"]) - 1


func cabe_mais() -> bool:
	return lacaios < int(_r["maximo"])


## Aguentou sozinha: parte dela ficou pelo caminho.
func depois_da_luta() -> void:
	lacaios = floori(lacaios * (1.0 - float(_r["se_aguenta_perde"])))


func encher() -> void:
	lacaios = int(_r["tributo_ate"])
	raiz = int(_r["raiz_ate"])


func to_dict() -> Dictionary:
	return {"lacaios": lacaios, "raiz": raiz, "lacaios_t": snappedf(lacaios_t, 0.1), "raiz_t": snappedf(raiz_t, 0.1)}


func from_dict(d: Dictionary) -> void:
	lacaios = clampi(int(d.get("lacaios", 0)), 0, int(_r["maximo"]))
	raiz = clampi(int(d.get("raiz", 0)), 0, int(_r["raiz_ate"]))
	lacaios_t = float(d.get("lacaios_t", 0.0))
	raiz_t = float(d.get("raiz_t", 0.0))
