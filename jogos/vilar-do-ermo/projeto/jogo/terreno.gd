class_name Terreno
extends RefCounted
## Onde se pode pisar: faixas (zonas) em fila ao longo do avanço, com tranqueiras entre elas.
## Mundo: posição = (x, 0, -avanço).

const FOLGA_TRANQUEIRA := 0.45

var zonas: Array = []
var passagens: Array = []
## Avanço de cada tranqueira ainda fechada, por id.
var fechadas: Dictionary = {}


func _init(bairro: Dictionary = {}) -> void:
	zonas = bairro.get("zonas", [])
	passagens = bairro.get("passagens", [])
	for t: Dictionary in bairro.get("tranqueiras", []):
		fechadas[t["id"]] = float(t["avanco"])


static func ponto(x: float, avanco: float) -> Vector3:
	return Vector3(x, 0.0, -avanco)


func abrir(id: String) -> void:
	fechadas.erase(id)


func indice(avanco: float) -> int:
	for i in zonas.size():
		if avanco <= float(zonas[i]["avanco"][1]):
			return i
	return zonas.size() - 1


func zona(avanco: float) -> String:
	return zonas[indice(avanco)]["id"] if not zonas.is_empty() else ""


## Leva o passo de `de` para `ate` a um lugar permitido; quem encosta na borda escorrega por ela.
func limitar(de: Vector3, ate: Vector3, raio: float) -> Vector3:
	if zonas.is_empty():
		return ate
	var i := indice(-de.z)
	var x := ate.x
	var avanco := -ate.z
	var meia := _meia(i) - raio
	var inicio: float = zonas[i]["avanco"][0]
	var fim: float = zonas[i]["avanco"][1]
	# passar para a zona vizinha só pela abertura; já dentro dela, não sai pelo lado
	for lado: int in [-1, 1]:
		var borda := inicio if lado < 0 else fim
		if (avanco - (borda - lado * raio)) * lado <= 0.0:
			continue
		var j := i + lado
		var folga := _barreira(borda)
		if j < 0 or j >= zonas.size() or folga > 0.0:
			avanco = borda - lado * maxf(raio, folga)
			continue
		var vao := minf(_meia(i), _meia(j)) - raio
		if absf(x) > vao:
			if (-de.z - (borda - lado * raio)) * lado > 0.001:
				x = clampf(x, -vao, vao)
			else:
				avanco = borda - lado * raio
	return Vector3(clampf(x, -meia, meia), ate.y, -avanco)


## Até onde vai um tiro neste passo: o mesmo que um corpo fininho.
func onde_para_o_tiro(de: Vector3, ate: Vector3) -> Vector3:
	return limitar(de, ate, 0.05)


## Nada no meio do caminho? Aqui não há parede; o mundo aberto responde de verdade.
func em_reta(_de: Vector3, _ate: Vector3) -> bool:
	return true


## Para onde andar agora para chegar em `ate`: o próprio ponto ou a passagem no caminho.
func rumo(de: Vector3, ate: Vector3) -> Vector3:
	if zonas.is_empty():
		return ate
	var i := indice(-de.z)
	var j := indice(-ate.z)
	if i == j:
		return ate
	var p: Dictionary = passagens[i if j > i else i - 1]
	var lado := 1.0 if j > i else -1.0
	# um pouco além da borda, para a passagem não virar um ponto de parada
	return ponto(float(p["x"]) + clampf(de.x, -1.2, 1.2), float(p["avanco"]) + lado * 0.6)


func _meia(i: int) -> float:
	return float(zonas[i]["largura"]) / 2.0


func _barreira(borda: float) -> float:
	for id: String in fechadas:
		if absf(fechadas[id] - borda) < 0.1:
			return FOLGA_TRANQUEIRA
	return 0.0
