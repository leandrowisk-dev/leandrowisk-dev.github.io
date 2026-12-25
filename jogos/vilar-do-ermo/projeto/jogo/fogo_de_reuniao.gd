class_name FogoDeReuniao
extends RefCounted
## O lume em que se juntam os que tramam: um ponto do campo com uma fogueira e duas tendas, e a gente à volta. Longe é só
## uma conta; perto, um `Bando`. Sem ninguém de pé, o Venâncio apaga o lume. Quando acende e o que muda é com a `Guerra`.

signal apagado(onde: Vector3)
signal perderam(quantos: int)

## O nome dele onde se marca destino.
const ID := "fogo"
## Folga à volta do lume: metros sem árvore nem pedra.
const CLAREIRA := 2.6

var luta: Luta
var regiao: Regiao
## A localidade, em resistencia.json. "" = não há fogo aceso.
var id := ""
var centro := Vector3.INF
var bando: Bando
## Onde ficam as tendas: [{c: Vector2, giro}].
var tendas: Array[Dictionary] = []
var _de_pe := 0
var _r: Dictionary = Dados.tabela("resistencia")["fogo"]
var _onde: Dictionary = Dados.tabela("resistencia")["localidades"]
static var _achados: Dictionary = {}


func _init(da_luta: Luta, da_regiao: Regiao) -> void:
	luta = da_luta
	regiao = da_regiao
	for qual: String in _onde:  # região reaproveitada: a tenda de outra partida não fica no caminho
		_liberar(qual)


func aceso() -> bool:
	return id != ""


func restam() -> int:
	return bando.restam() if bando else 0


func distancia() -> float:
	return luta.heroi_perto(centro).position.distance_to(centro) if aceso() else INF


## O meio da clareira mais perto do ponto marcado.
func lugar_de(qual: String) -> Vector3:
	var chave := "%d/%s" % [regiao.semente, qual]
	if not _achados.has(chave):
		var t := luta.terreno as TerrenoMundo
		var o := Regiao.em3(Vector2(float(_onde[qual]["x"]), -float(_onde[qual]["avanco"])))
		_achados[chave] = o
		for i in 220:
			var q := o + Vector3(0.55 * sqrt(i), 0, 0).rotated(Vector3.UP, i * 2.4)
			if t.folga(q) >= CLAREIRA and t.livre(q, CLAREIRA):
				_achados[chave] = q
				break
	return _achados[chave]


# --- acender e apagar ---

func acender(qual: String, tipos: Array, forca: int, peso := Vector2.ONE) -> void:
	id = qual
	centro = lugar_de(qual)
	var t := luta.terreno as TerrenoMundo
	tendas.clear()
	var meia := Vector2(float(_r["tenda_meia"][0]), float(_r["tenda_meia"][1]))
	for i in (_r["tendas"] as Array).size():
		var q: Array = _r["tendas"][i]
		for volta in 12:  # a tenda procura à volta do lume um chão que a receba
			var c := centro + Vector3(float(q[0]), 0, float(q[1])).rotated(Vector3.UP, TAU * volta / 12.0)
			if t.livre(c, meia.length()) and tendas.all(func(o: Dictionary) -> bool: return (o["c"] as Vector2).distance_to(Vector2(c.x, c.z)) > 4.0):
				tendas.append({"c": Vector2(c.x, c.z), "giro": atan2(centro.x - c.x, centro.z - c.z)})
				break
	var ids := _passagens(qual)
	if not t.tem_passagem(ids[0]):
		t.por_passagem(ids[0], Vector2(centro.x, centro.z), Vector2(0.6, 0.6), 0.0)
		for i in tendas.size():
			t.por_passagem(ids[i + 1], tendas[i]["c"], meia, tendas[i]["giro"])
	for p in ids:
		t.fechar(p)
	juntar(tipos, forca, peso)


func _passagens(qual: String) -> Array[String]:
	return ["%s_lume" % qual, "%s_tenda0" % qual, "%s_tenda1" % qual]


func _liberar(qual: String) -> void:
	for p in _passagens(qual):
		if luta.terreno.fechadas.has(p):
			luta.terreno.abrir(p)


## Quem está agora à volta do lume. Os que não cabem na roda esperam nas tendas.
func juntar(tipos: Array, forca: int, peso := Vector2.ONE) -> void:
	if bando and bando.fase != Bando.Fase.VENCIDO:
		bando.dar_por_vencido()
	bando = Bando.novo(luta, ID, Vector2(centro.x, centro.z), forca)
	bando.peso = peso
	bando.acorda_a = float(_r["acorda_a_m"])
	bando.entram_com = int(_r["entram_com"])
	for t in tendas:  # a boca da tenda
		var c: Vector2 = t["c"]
		var para := (Vector2(centro.x, centro.z) - c).normalized()
		bando.portas.append(c + para * 2.2)
	var roda := mini(tipos.size(), int(_r["posto"]))
	for i in tipos.size():
		var q := luta.terreno.limitar(centro, centro + Vector3(0, 0, float(_r["raio_do_posto_m"]) + 0.5 * (i % 2)).rotated(Vector3.UP, TAU * i / maxf(roda, 1)), 0.35)
		bando.por(tipos[i], Vector2(q.x, q.z), i >= roda)
		bando.membros[-1]["olha"] = Vector2(centro.x, centro.z)
	if tipos.is_empty():
		bando.fase = Bando.Fase.VENCIDO
	_de_pe = tipos.size()


func desfazer() -> void:
	if not aceso():
		return
	bando.dar_por_vencido()
	_liberar(id)
	id = ""
	bando = null


## A guerra acabou aqui: quem está de pé larga tudo e vai-se embora.
func debandar(segundos: float) -> void:
	if aceso():
		for c in bando.vivos:
			c.fugir(segundos)
		bando.vivos.clear()
		desfazer()


func passo(delta: float, sem_luta: float) -> void:
	if not aceso():
		return
	bando.passo(delta, sem_luta)
	if bando.restam() < _de_pe:
		var foram := _de_pe - bando.restam()
		_de_pe = bando.restam()
		perderam.emit(foram)


## Já não há ninguém para o defender, e ele está ao pé.
func pode_apagar(de: Vector3) -> bool:
	return aceso() and restam() == 0 and de.distance_to(centro) <= float(_r["alcance_m"])


func gesto(quem: Lutador) -> Dictionary:
	var c := float(quem.ator.ficha["impactos"]["cast"])
	return {"anim": "cast", "ritmo": c / float(_r["apagar_s"]), "efeito": c}


func apagar() -> void:
	if not aceso():
		return
	var onde := centro
	desfazer()
	Eventos.fogo_apagado.emit(onde)
	apagado.emit(onde)


func to_dict() -> Dictionary:
	return {"id": id, "forca": bando.forca, "peso": [bando.peso.x, bando.peso.y], "gente": bando.de_pe()} if aceso() else {}


func from_dict(d: Dictionary) -> bool:
	if not _onde.has(d.get("id", "")):
		return false
	var peso: Array = d.get("peso", [1.0, 1.0])
	acender(d["id"], (d.get("gente", []) as Array).filter(func(t: Variant) -> bool: return Campones.existe(t)), int(d.get("forca", 0)), Vector2(float(peso[0]), float(peso[1])))
	return true
