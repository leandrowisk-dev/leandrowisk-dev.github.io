class_name Voz
extends RefCounted
## Um texto grande de cada vez, por ordem: perigo, guerra, lugar, conselho. Os outros esperam a vez, ou vencem à espera.
## Só decide quem fala; quem desenha é o `Hud`.

enum Ordem { PERIGO, GUERRA, LUGAR, CONSELHO }

## Interrompido com menos do que isto por ler, não volta.
const VALE_A_PENA_S := 1.0
const CABEM := 3

## Por ordem: [{texto, cor, resta, vence}]. O primeiro é o que fala ou falará.
var filas: Array[Array] = [[], [], [], []]
## O pedido que está na tela agora. Vazio = ninguém.
var agora: Dictionary = {}


## `vence` = quanto pode esperar. No perigo só o último interessa.
func pedir(ordem: Ordem, texto: String, cor: Color, segundos: float, vence: float) -> void:
	if ordem == Ordem.PERIGO:
		filas[ordem].clear()
	for p: Dictionary in filas[ordem]:
		if p["texto"] == texto:
			return
	filas[ordem].append({"ordem": ordem, "texto": texto, "cor": cor, "resta": segundos, "vence": vence})
	if filas[ordem].size() > CABEM:
		filas[ordem].pop_front()


## O que começa assim já não é verdade (o nível de antes, quando sobe outro).
func esquecer(ordem: Ordem, comeco: String) -> void:
	filas[ordem] = filas[ordem].filter(func(p: Dictionary) -> bool: return not (p["texto"] as String).begins_with(comeco))


## De quem é a vez. `cartaz`: o recado da guerra quer a tela. `sossego`: não há luta nem barra aberta. {} = do cartaz, ou de ninguém.
func passo(delta: float, cartaz: bool, sossego: bool) -> Dictionary:
	var vez: Dictionary = {}
	for ordem in filas.size():
		if ordem == Ordem.GUERRA and cartaz:
			break
		if not filas[ordem].is_empty() and (ordem != Ordem.CONSELHO or sossego):
			vez = filas[ordem][0]
			break
	if not agora.is_empty() and not is_same(agora, vez) and float(agora["resta"]) < VALE_A_PENA_S:
		filas[agora["ordem"]].erase(agora)
	agora = vez
	for fila in filas:
		for i in range(fila.size() - 1, -1, -1):
			if is_same(fila[i], vez):
				continue
			fila[i]["vence"] -= delta
			if fila[i]["vence"] <= 0.0:
				fila.remove_at(i)
	return vez


## Esteve à vista mais este tempo.
func leu(delta: float) -> void:
	if agora.is_empty():
		return
	agora["resta"] -= delta
	if agora["resta"] <= 0.0:
		filas[agora["ordem"]].erase(agora)


func quer(ordem: Ordem) -> bool:
	return not filas[ordem].is_empty()


func calada() -> bool:
	return filas.all(func(f: Array) -> bool: return f.is_empty())


func calar() -> void:
	for f in filas:
		f.clear()
	agora = {}
