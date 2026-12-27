extends Jeito
## Fica atrás dos escudos e reza: com feridos por perto, cura-os; senão, chama um morto pelo nome e ele larga a luta. As duas têm
## roda no chão e tempo para a calar: qualquer dano interrompe. Sem ninguém à frente dela nem morto para soltar, luta como as outras.

var _cura := 1.5
var _nome := 3.0
## O que está a rezar: "curar" ou "nome".
var _reza := ""


func pensar(quem: Lutador, delta: float) -> bool:
	var c := quem as Campones
	_cura -= delta
	_nome -= delta
	var f := c.partida.heroi_perto(c.position)
	if _cura <= 0.0 and _feridos(c).size() > 0:
		_rezar(c, "curar")
		Eventos.cura_anunciada.emit(c, float(c.ficha["curar"]["raio"]), _dura(c))
		return true
	if _nome <= 0.0 and _morto(c) != null:
		_rezar(c, "nome")
		c.olhar_para(_morto(c).global_position)
		Eventos.nome_anunciado.emit(c, float(c.ficha["chamar_pelo_nome"]["raio"]), _dura(c))
		return true
	var meio := _os_seus(c)
	if meio == Vector3.INF:
		return false
	# os seus entre ela e ele
	var r: Dictionary = c.ficha["reza"]
	var fora := meio - f.position
	fora.y = 0.0
	fora = fora.normalized() if fora.length() > 0.5 else c.para_longe(f.position)
	var ali := c.terreno.limitar(c.position, f.position + fora * clampf(meio.distance_to(f.position) + 2.0, float(r["atras_de_m"][0]), float(r["atras_de_m"][1])), 0.35)
	if c.position.distance_to(ali) > 0.8 and (c.distancia(f) > float(r["foge_de_m"]) or c.terreno.em_reta(c.position, ali)):
		c.andar_ate(ali)
	else:
		c.olhar_para(f.global_position)
	return true


func terminou(quem: Lutador, acao: String) -> bool:
	if acao == "call":
		(quem as Campones).agir("call_end", 1.0, INF, {"solta": float((quem as Campones).ficha["reza"]["solta_anim_s"])})
		return true
	return false


func marco(quem: Lutador, nome: String) -> void:
	var c := quem as Campones
	if nome != "solta":
		return
	if _reza == "nome":
		c.partida.chamar_pelo_nome(c, c.ficha["chamar_pelo_nome"])
		return
	var r: Dictionary = c.ficha["curar"]
	var curados: Array[Node3D] = []
	for outro in _feridos(c).slice(0, int(r["quantos"])):
		outro.vida = mini(outro.vida + roundi(outro.vida_maxima * float(r["parte"])), outro.vida_maxima)
		curados.append(outro)
	if not curados.is_empty():
		Eventos.curou.emit(curados)


func _rezar(c: Campones, o_que: String) -> void:
	_reza = o_que
	_cura = maxf(_cura, float(c.ficha["curar"]["recarga_s"]) if o_que == "curar" else 2.0)
	_nome = maxf(_nome, float(c.ficha["chamar_pelo_nome"]["recarga_s"]) if o_que == "nome" else 2.0)
	c.partida.vez.soltar(c)
	c.estado = Campones.Estado.NOMEIA
	c.olhar_para(c.partida.heroi_perto(c.position).global_position)
	c.agir("call", float(c.ficha["reza"]["ritmo"]))


## Do começo da reza até valer.
func _dura(c: Campones) -> float:
	return c.ator.duracao_de("call") / float(c.ficha["reza"]["ritmo"]) + float(c.ficha["reza"]["solta_anim_s"])


## Os seus que ainda estão de pé e perderam vida, o pior primeiro.
func _feridos(c: Campones) -> Array[Campones]:
	var r: Dictionary = c.ficha["curar"]
	var saida: Array[Campones] = []
	for outro: Campones in c.partida.camponeses:
		if outro != c and outro.na_luta() and not outro.ficha.get("chefe", false) and outro.vida < outro.vida_maxima * float(r["ferido_abaixo_de"]) and c.distancia(outro) <= float(r["raio"]):
			saida.append(outro)
	saida.sort_custom(func(a: Campones, b: Campones) -> bool: return a.vida * b.vida_maxima < b.vida * a.vida_maxima)
	return saida


func _morto(c: Campones) -> Lutador:
	var melhor: Lutador = null
	for l in c.partida.lacaios:
		if c.alvejavel(l) and c.distancia(l) <= float(c.ficha["chamar_pelo_nome"]["raio"]) and (melhor == null or c.distancia(l) < c.distancia(melhor)):
			melhor = l
	return melhor


## O meio da gente que luta com ela.
func _os_seus(c: Campones) -> Vector3:
	var soma := Vector3.ZERO
	var n := 0
	for outro: Campones in c.partida.camponeses:
		if outro != c and outro.na_luta() and c.distancia(outro) <= 12.0:
			soma += outro.position
			n += 1
	return soma / n if n > 0 else Vector3.INF
