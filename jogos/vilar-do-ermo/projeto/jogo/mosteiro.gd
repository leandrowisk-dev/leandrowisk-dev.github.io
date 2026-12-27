class_name Mosteiro
extends RefCounted
## O pátio e as fortalezas vencidas: quem está onde, a banca e o relógio dela, e o que cada um tem para dizer nesta visita.

const GENTE: Array[String] = ["aldara", "rui"]
const BAU := "bau"

var banca := Banca.new()
## A última visita a cada um: {quem: {cidades, mortes}}. Quem não está aqui ainda não o conheceu.
var visitas: Dictionary = {}
var _jornada: Jornada
## Onde cada um fica em cada fortaleza vencida: {lugar: {quem: Vector3}}.
var _la: Dictionary = {}
var _r: Dictionary = Dados.tabela("ouro")["mosteiro"]


func _init(da_jornada: Jornada) -> void:
	_jornada = da_jornada


## Onde ele atende, no mosteiro ou numa fortaleza vencida.
func onde(quem: String, casa := Jornada.MOSTEIRO) -> Vector3:
	if casa == Jornada.MOSTEIRO:
		return Regiao.em3(_jornada.regiao.inicio + Vector2(_r[quem]["x"], _r[quem]["y"]))
	if not _la.has(casa):
		_la[casa] = _lugares_em(_jornada.regiao.lugar(casa))
	return _la[casa][quem]


## O lugar seguro mais perto: é lá que eles esperam por ele.
func casa(de: Vector3) -> String:
	var melhor := Jornada.MOSTEIRO
	for id: String in _jornada.mundo.forcas_tomadas:
		if _jornada.mundo.destino_de_viagem(id).distance_to(de) < _jornada.mundo.destino_de_viagem(melhor).distance_to(de):
			melhor = id
	return melhor


## Chão livre à volta de onde a viagem o deixa, com cada um longe dos outros o bastante para o botão saber com quem ele fala.
func _lugares_em(l: Planta) -> Dictionary:
	var f: Dictionary = _r["na_fortaleza"]
	var t := _jornada.terreno as TerrenoMundo
	var chegada := Regiao.em3(l.quarteiroes[0]["bau"])
	var postos: Array[Vector3] = [Regiao.em3(l.quarteiroes[0]["c"])]
	var saida := {}
	for quem: String in GENTE + [BAU]:
		var melhor := chegada
		var longe := float(f["de_m"])
		while melhor == chegada and longe <= float(f["ate_m"]):
			for i in 24:
				var p := chegada + Vector3(0, 0, longe).rotated(Vector3.UP, TAU * i / 24.0)
				if t.livre(p, float(f["folga_m"])) and l.retangulo().has_point(Vector2(p.x, p.z)) and t.em_reta(chegada, p) \
						and postos.all(func(o: Vector3) -> bool: return o.distance_to(p) >= float(f["entre_eles_m"])):
					melhor = p
					break
			longe += 0.4
		postos.append(melhor)
		saida[quem] = melhor
	return saida


## Quem está ao alcance: o mais perto. "" = ninguém.
func perto(de: Vector3) -> String:
	var melhor := ""
	var ate := float(_r["alcance_m"])
	var aqui := casa(de)
	for quem: String in GENTE + [BAU]:
		var longe := onde(quem, aqui).distance_to(de)
		if longe <= ate:
			ate = longe
			melhor = quem
	return melhor


func passo(delta: float) -> void:
	_nao_atravessar()
	banca.falta_s -= delta
	if banca.falta_s <= 0.0 or banca.pecas.is_empty():
		renovar()


## No mosteiro o chão deles é sólido; na fortaleza, que já estava construída, é daqui que ele não passa por cima.
func _nao_atravessar() -> void:
	var f := _jornada.frade
	var aqui := casa(f.position)
	if aqui == Jornada.MOSTEIRO:
		return
	for quem: String in GENTE + [BAU]:
		var c := onde(quem, aqui)
		var fora := f.position - c
		fora.y = 0.0
		if fora.length() < float(_r["na_fortaleza"]["corpo_m"]):
			var lado := fora.normalized() if fora.length() > 0.01 else Vector3.BACK
			f.position = _jornada.terreno.limitar(f.position, Vector3(c.x, f.position.y, c.z) + lado * float(_r["na_fortaleza"]["corpo_m"]), 0.35)


## Peças novas: a cada dez minutos de jogo e a cada cidade tomada pela primeira vez.
func renovar() -> void:
	banca.renovar(acaso(), _jornada.heroi.ja_tomou.size(), _jornada.heroi.nivel, _jornada.dificuldade)


## Um número que muda de vez para vez sem gastar o sorteio da jornada.
func acaso() -> int:
	return hash([_jornada.sorte.state, roundi(_jornada.tempo * 60.0), _jornada.heroi.ouro, _jornada.heroi.ferro])


## A fala desta visita, uma só. Conta a visita: a próxima já compara com esta.
func receber(quem: String) -> String:
	var agora := {"cidades": _jornada.heroi.ja_tomou.size(), "mortes": _jornada.mortes}
	var antes: Dictionary = visitas.get(quem, {})
	visitas[quem] = agora
	var qual := "chegar"
	if antes.is_empty():
		qual = "primeira"
	elif int(agora["cidades"]) > int(antes.get("cidades", 0)):
		qual = "tomou"
	elif int(agora["mortes"]) > int(antes.get("mortes", 0)):
		qual = "caiu"
	elif _sem_nada(quem):
		qual = "sem_nada"
	return TextosDoMosteiro.FALAS[quem][qual]


## Não chega para a peça mais barata, nem para nada que o Ferreiro faça.
func _sem_nada(quem: String) -> bool:
	var h := _jornada.heroi
	if quem == "aldara":
		return h.ouro < banca.mais_barata()
	for item: Dictionary in h.equipado.values() + h.bolsa:
		var troca := Precos.trocar(item)
		if Oficina.pode_melhorar(h, item) or not Oficina.a_escolher(item).is_empty() or not Oficina.trocaveis(item).is_empty() and h.pode_pagar(troca.x, troca.y):
			return false
	return true


func to_dict() -> Dictionary:
	return {"banca": banca.to_dict(), "mosteiro": {"visitas": visitas.duplicate(true)}}


func from_dict(d: Dictionary) -> void:
	banca.from_dict(d.get("banca", {}))
	var v: Variant = (d.get("mosteiro", {}) as Dictionary).get("visitas")
	visitas = {}
	for quem: String in v if v is Dictionary else {}:
		if quem in GENTE and v[quem] is Dictionary:
			visitas[quem] = {"cidades": _numero(v[quem].get("cidades")), "mortes": _numero(v[quem].get("mortes"))}


static func _numero(v: Variant) -> int:
	return int(v) if v is int or v is float else 0
