class_name Elites
extends RefCounted
## Os poderes das elites de bando (`dados/elites.json`): chão que arde, paliçada, laço de vida e estouro ao cair. Só as regras; o que se
## vê é de `ElitesAVista`. O chão marcado vive aqui, e não em quem o marcou: continua depois de ela cair.

var palco: Palco
## {n, que, onde, raio, aviso, dura, bate, dano, lacaio, de}. `aviso` > 0 = ainda não faz mal.
var areas: Array[Dictionary] = []
## {n, pontos, raio, aviso, dura}
var muros: Array[Dictionary] = []
var _d: Dictionary = Dados.tabela("elites")["poderes"]
var _n := 0


func _init(do_palco: Palco) -> void:
	palco = do_palco


func passo(delta: float) -> void:
	for c: Campones in palco.camponeses:
		if not c.poderes.is_empty() and c.na_luta() and not c.parado and not c.estados.parado():
			for p in c.poderes:
				_usar(c, p, delta)
	_passo_das_areas(delta)
	_passo_dos_muros(delta)


## Mudou de lugar, caiu ou acabou a luta: nada do que marcaram fica.
func limpar() -> void:
	if areas.is_empty() and muros.is_empty():
		return
	areas.clear()
	for m in muros:
		_abrir_o_muro(m)
	muros.clear()
	Eventos.areas_apagadas.emit()


func _usar(c: Campones, p: String, delta: float) -> void:
	var r: Dictionary = _d[p]
	c.poder_em[p] = float(c.poder_em.get(p, r.get("primeiro_s", 0.0))) - delta
	if float(c.poder_em[p]) > 0.0 or p == "estouro":
		return
	var f := palco.heroi_perto(c.position)
	if p == "elo":
		c.poder_em[p] = float(r["refaz_s"])
		_ligar(c, r)
		return
	if not f.vivo() or c.distancia(f) > float(r["ate_m"]):
		return
	c.poder_em[p] = float(r["recarga_s"])
	if p == "brasa":
		marcar(p, f.position, r, c)
	else:
		_erguer_muro(f, c, r)


## Caiu uma elite, ou alguém do séquito de uma.
func caiu(c: Campones) -> void:
	if "estouro" in c.poderes:
		marcar("estouro", c.position, _d["estouro"], c)
	if not c.ligados.is_empty():
		c.ligados.clear()
		Eventos.elo_mudou.emit(c, c.ligados)
	for p in c.sequito_de:
		marcar(p, c.position, (_d[p] as Dictionary).merged(_d[p]["sequito"], true), c)


func marcar(que: String, onde: Vector3, r: Dictionary, de: Campones) -> void:
	_n += 1
	areas.append({"n": _n, "que": que, "onde": Vector3(onde.x, 0, onde.z), "raio": float(r["raio_m"]), "aviso": float(r["aviso_s"]), "dura": float(r["dura_s"]),
		"bate": 0.0, "a_cada": float(r.get("bate_a_cada_s", INF)), "dano": float(de.dano) * float(r["dano_vezes"]), "lacaio": float(r["lacaio_vezes"]), "de": weakref(de)})
	Eventos.area_anunciada.emit(_n, que, areas[-1]["onde"], areas[-1]["raio"], areas[-1]["aviso"], areas[-1]["dura"])


func _passo_das_areas(delta: float) -> void:
	for a in areas.duplicate():
		if float(a["aviso"]) > 0.0:
			a["aviso"] = float(a["aviso"]) - delta
			if float(a["aviso"]) > 0.0:
				continue
			if a["que"] == "estouro":
				Eventos.area_rebentou.emit(a["onde"], a["raio"])
		a["bate"] = float(a["bate"]) - delta
		if float(a["bate"]) <= 0.0:
			a["bate"] = float(a["a_cada"])
			_ferir_na(a)
		a["dura"] = float(a["dura"]) - delta
		if float(a["dura"]) <= 0.0:
			areas.erase(a)


## A água chegou aqui: o chão que arde apaga-se, e o que só avisava já não pega. Devolve onde eram.
func apagar_em(molha: Callable) -> Array[Vector3]:
	var eram: Array[Vector3] = []
	for a in areas.duplicate():
		if a["que"] == "brasa" and molha.call(a["onde"]):
			areas.erase(a)
			eram.append(a["onde"])
			Eventos.area_apagou.emit(a["n"])
	return eram


func _ferir_na(a: Dictionary) -> void:
	var de: Campones = (a["de"] as WeakRef).get_ref()
	for quem: Lutador in palco.herois() + palco.mortos():
		if quem.vivo() and Vector2(quem.position.x - a["onde"].x, quem.position.z - a["onde"].z).length() <= float(a["raio"]):
			quem.apanhar(maxi(roundi(float(a["dano"]) * (1.0 if palco.e_heroi(quem) else float(a["lacaio"]))), 1), de)


# --- o laço ---

func _ligar(c: Campones, r: Dictionary) -> void:
	var perto: Array[Campones] = []
	for outro: Campones in palco.camponeses:
		if outro != c and outro.na_luta() and not outro.de_elite() and c.distancia(outro) <= float(r["ate_m"]):
			perto.append(outro)
	perto.sort_custom(func(a: Campones, b: Campones) -> bool: return c.distancia(a) < c.distancia(b))
	# quem já está ligado continua, se ainda está ao alcance: o fio não salta de um para o outro
	var ficam: Array[Campones] = []
	for outro in c.ligados:
		if is_instance_valid(outro) and outro in perto:
			ficam.append(outro)
	for outro in perto:
		if ficam.size() < int(r["quantos"]) and outro not in ficam:
			ficam.append(outro)
	if ficam != c.ligados:
		c.ligados = ficam
		c.ligados_parte = float(r["parte"])
		Eventos.elo_mudou.emit(c, ficam)


# --- a paliçada ---

func _erguer_muro(f: Lutador, c: Campones, r: Dictionary) -> void:
	if palco.terreno is not TerrenoMundo:
		return
	var para := f.direcao if f.direcao.length() > 0.3 else f.position - c.position
	para.y = 0.0
	para = para.normalized() if para.length() > 0.05 else Vector3.BACK
	var meio := f.position + para * float(r["a_m"])
	var ao_lado := para.rotated(Vector3.UP, PI / 2.0)
	var pontos: Array[Vector3] = []
	for i in int(r["estacas"]):
		var lado := i - (int(r["estacas"]) - 1) / 2.0
		pontos.append(Vector3(meio.x, 0, meio.z) + ao_lado * float(r["entre_m"]) * lado - para * 0.16 * lado * lado)
	_n += 1
	muros.append({"n": _n, "pontos": pontos, "raio": float(r["raio_m"]), "aviso": float(r["aviso_s"]), "dura": float(r["dura_s"])})
	Eventos.muro_anunciado.emit(_n, pontos, float(r["raio_m"]), float(r["aviso_s"]), float(r["dura_s"]))


func _passo_dos_muros(delta: float) -> void:
	for m in muros.duplicate():
		if float(m["aviso"]) > 0.0:
			m["aviso"] = float(m["aviso"]) - delta
			if float(m["aviso"]) <= 0.0:
				(palco.terreno as TerrenoMundo).fincar(m["n"], m["pontos"], m["raio"])
				Eventos.muro_subiu.emit((m["pontos"] as Array)[0])
			continue
		m["dura"] = float(m["dura"]) - delta
		if float(m["dura"]) <= 0.0:
			_abrir_o_muro(m)
			muros.erase(m)


func _abrir_o_muro(m: Dictionary) -> void:
	(palco.terreno as TerrenoMundo).arrancar(m["n"])


# --- quem é elite ---

## Este posto tem elite nesta força? O mesmo posto responde sempre o mesmo.
static func ha(posto: String, f: int) -> bool:
	var r: Dictionary = Dados.tabela("elites")["campo"]
	return f >= int(r["desde"]) and absi(hash(["elite", posto])) % int(r["um_em"]) == 0


## Os poderes dela, sorteados.
static func sortear(sorte: RandomNumberGenerator, f: int) -> Array[String]:
	var todos: Array = (Dados.tabela("elites")["poderes"] as Dictionary).keys()
	var saida: Array[String] = []
	for linha: Array in Dados.tabela("elites")["campo"]["quantos_poderes"]:
		if f <= int(linha[0]):
			for i in int(linha[1]):
				var p: String = todos.pop_at(sorte.randi() % todos.size())
				saida.append(p)
			break
	return saida
