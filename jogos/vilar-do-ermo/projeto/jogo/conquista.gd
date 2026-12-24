class_name Conquista
extends RefCounted
## Tomar um lugar: tranqueiras, quarteirões, sino, chefe, dobre com ondas. Um destes por cidade.
## Só regra e só dados enquanto o Venâncio está longe. Avisa por sinais; quem premia e desenha é de fora.

signal quarteirao_caiu(conquista: Conquista, qual: int)
signal tranqueira_caiu(id: String)
signal dobre_completo(conquista: Conquista)

enum Etapa { QUARTEIROES, CHEFE, DOBRE, DOBRANDO, TOMADA }

var luta: Luta
var planta: Planta
var mundo: EstadoDoMundo
var etapa := Etapa.QUARTEIROES
var forca := 0
## Grupos de cada quarteirão.
var quarteiroes: Array = []
var chefes: Bando
var ondas: Array[Bando] = []
## De 0 a 1.
var dobre := 0.0
var tranqueiras: Dictionary = {}
var no_circulo := 0
var _sinos: Dictionary = {}
var _sino_tocado: Dictionary = {}
var _ondas_dadas := 0
var _espera := 0.0
var _r: Dictionary = Dados.tabela("mundo")["conquista"]
var _regra_dobre: Dictionary = {}
var _dif: Dictionary = Dados.tabela("mundo")["dificuldade"]
var _sorte := RandomNumberGenerator.new()


func _init(da_luta: Luta, a_planta: Planta, o_mundo: EstadoDoMundo) -> void:
	luta = da_luta
	planta = a_planta
	mundo = o_mundo
	_regra_dobre = planta.regra["dobre"]
	for t in planta.tranqueiras:
		tranqueiras[t["id"]] = float(t["vida"])
	refazer()


## Gente e força de novo, conforme o mundo está agora. Só com o Venâncio longe daqui.
func refazer() -> void:
	if etapa == Etapa.TOMADA:
		return
	forca = mundo.forca(planta.id)
	_sorte.seed = planta.semente * 31 + forca
	_soltar_tudo()
	quarteiroes.clear()
	ondas.clear()
	chefes = null
	var extras := roundi(planta.defensores() * float(_dif["defensores_por_conquista"]) * mundo.conquistas())
	var a_mais := forca / int(_dif["grupo_mais_1_a_cada_forca"])
	var de_casa := int(_r["reforco_de_porta"]["gente_de_casa"][planta.tipo])
	for q in planta.quarteiroes:
		var grupos: Array[Bando] = []
		for g: Dictionary in q["grupos"]:
			var b := _bando(g["id"], g["posto"], g["portas"])
			var membros: Array = g["membros"]
			var capataz := membros.any(func(m: Dictionary) -> bool: return m["capataz"])
			var tipos := Bando.compor(_sorte, membros.size(), forca, capataz)
			for i in membros.size():
				b.por(tipos[i], membros[i]["c"])
			var casa := de_casa + a_mais + int(extras > 0)
			extras -= 1
			for i in mini(casa, int(_dif["grupo_maximo"]) - membros.size()):
				b.por(Bando.sortear_de(_sorte, _r["reforco_de_porta"]["tipos"]), g["posto"], true)
			grupos.append(b)
		quarteiroes.append(grupos)
	for i in quarteiroes.size():
		if (mundo.quarteiroes[planta.id] as Array[bool])[i]:
			for b: Bando in quarteiroes[i]:
				b.dar_por_vencido()
	if etapa == Etapa.QUARTEIROES and mundo.faltam(planta.id) == 0:
		etapa = Etapa.CHEFE
	if etapa == Etapa.CHEFE:
		_chamar_chefe()


func _bando(id: String, onde: Vector2, portas: Array) -> Bando:
	var b := Bando.novo(luta, id, onde, forca)
	b.portas = portas
	b.acordou.connect(_acordou)
	b.vencido.connect(_vencido)
	return b


func todos() -> Array[Bando]:
	var saida: Array[Bando] = []
	for q: Array in quarteiroes:
		saida.append_array(q)
	if chefes:
		saida.append(chefes)
	saida.append_array(ondas)
	return saida


func em_luta() -> bool:
	return todos().any(func(b: Bando) -> bool: return b.fase == Bando.Fase.ACORDADO)


func praca() -> Vector3:
	return Regiao.em3(planta.praca["c"])


func passo(delta: float, sem_luta: float) -> void:
	if etapa == Etapa.TOMADA:
		return
	for b in todos():
		b.passo(delta, sem_luta)
	_passo_do_sino(delta)
	if _espera > 0.0:
		_espera -= delta
	if etapa == Etapa.DOBRANDO:
		_dobrar(delta)


# --- tranqueira ---

## A lenha fechada mais perto, ou vazio.
func tranqueira_perto(de: Vector3, ate: float) -> Dictionary:
	var melhor := {}
	for t in planta.tranqueiras:
		if tranqueiras[t["id"]] > 0.0 and luta.terreno.fechadas.has(t["id"]):
			var d := de.distance_to(Regiao.em3(t["c"]))
			if d <= ate:
				ate = d
				melhor = t
	return melhor


func ferir_tranqueira(id: String, quanto: int) -> void:
	if float(tranqueiras.get(id, 0.0)) <= 0.0:
		return
	tranqueiras[id] = maxf(float(tranqueiras[id]) - quanto * float(_r["tranqueira"]["dano_do_lacaio_vezes"]), 0.0)
	for t in planta.tranqueiras:
		if t["id"] == id:
			Eventos.tranqueira_ferida.emit(id, Regiao.em3(t["c"]), float(tranqueiras[id]) / float(t["vida"]))
	if tranqueiras[id] <= 0.0:
		tranqueira_caiu.emit(id)


# --- quarteirões e sino ---

func _quarteirao_de(b: Bando) -> int:
	for i in quarteiroes.size():
		if b in quarteiroes[i]:
			return i
	return -1


func _acordou(b: Bando) -> void:
	var q := _quarteirao_de(b)
	if q < 0:
		return
	if forca >= 5 and not b.has_meta("chamado"):  # ronda dupla: o vizinho acorda junto
		var par := _dormindo_perto(b, q)
		if par:
			par.set_meta("chamado", true)
			par.despertar()
	if planta.quarteiroes[q]["sino"] != Vector2.INF and not _sino_tocado.has(q) and not _sinos.has(q):
		_sinos[q] = [float(_r["sino_de_rebate"]["atraso_s"]), b]


func _dormindo_perto(de: Bando, q: int) -> Bando:
	var melhor: Bando = null
	for b: Bando in quarteiroes[q]:
		if b != de and b.fase in [Bando.Fase.LONGE, Bando.Fase.DORMINDO] and b.restam() > 0 \
				and (melhor == null or b.posto.distance_to(de.posto) < melhor.posto.distance_to(de.posto)):
			melhor = b
	return melhor


func _passo_do_sino(delta: float) -> void:
	for q: int in _sinos.keys():
		var b: Bando = _sinos[q][1]
		if b.fase != Bando.Fase.ACORDADO:  # caíram antes dos 6 s, ou ele fugiu
			_sinos.erase(q)
			continue
		_sinos[q][0] -= delta
		if _sinos[q][0] <= 0.0:
			_sinos.erase(q)
			_sino_tocado[q] = true
			var outro := _dormindo_perto(b, q)
			if outro:
				Eventos.sino_tocou.emit(Regiao.em3(planta.quarteiroes[q]["sino"]))
				outro.set_meta("chamado", true)
				outro.despertar()


func _vencido(b: Bando) -> void:
	Eventos.grupo_vencido.emit(b.id)
	if b == chefes:
		etapa = Etapa.DOBRE
		dobre = 0.0
		Eventos.aviso.emit("Toque a campainha no meio da praça", 6.0)
		return
	var q := _quarteirao_de(b)
	if q >= 0 and (quarteiroes[q] as Array).all(func(o: Bando) -> bool: return o.fase == Bando.Fase.VENCIDO):
		_sinos.erase(q)
		mundo.corromper(planta.id, q)
		quarteirao_caiu.emit(self, q)
		if mundo.faltam(planta.id) == 0:
			etapa = Etapa.CHEFE
			_espera = float(_r["chefe"]["espera_s"])
			_chamar_chefe()


# --- chefe ---

func _chamar_chefe() -> void:
	chefes = _bando("%s_chefe" % planta.id, planta.chefe["c"], _portas_da_praca())
	var tipo: String = planta.regra["chefe"]
	chefes.por(tipo, planta.chefe["c"])
	var ficha: Dictionary = Dados.tabela("rpg")["inimigos"][tipo]
	var guarda: Array = planta.chefe["guarda"]
	var i := 0
	if ficha.has("junto"):
		var junto: Dictionary = ficha["junto"]
		chefes.por(junto["tipo"], guarda[0])
		chefes.membros[0].merge({"par": 1, "ao_cair_um": junto["ao_cair_um"]})
		chefes.membros[1].merge({"par": 0, "ao_cair_um": junto["ao_cair_um"]})
		i = 1
	for t in Bando.compor(_sorte, int(_r["chefe"]["guarda"]) - i, forca, false):
		chefes.por(t, guarda[i % guarda.size()])
		i += 1


func _portas_da_praca() -> Array:
	var portas: Array = planta.casas.map(func(c: Dictionary) -> Vector2: return Planta.porta_de(c))
	var meio: Vector2 = planta.praca["c"]
	portas.sort_custom(func(a: Vector2, b: Vector2) -> bool: return a.distance_squared_to(meio) < b.distance_squared_to(meio))
	return portas.slice(0, 14)


## O chefe ferido pediu ajuda: vem gente das casas.
func reforcar(quem: Lutador) -> bool:
	if chefes and quem in chefes.vivos:
		chefes.reforcar(Bando.compor(_sorte, int(_regra_dobre["onda"]), forca, false))
		return true
	return false


# --- dobre ---

func pode_dobrar(de: Vector3) -> bool:
	return etapa == Etapa.DOBRE and de.distance_to(praca()) <= float(_r["dobre"]["comeca_a"]) and not luta.lacaios.is_empty()


func comecar_dobre() -> void:
	if etapa != Etapa.DOBRE:
		return
	etapa = Etapa.DOBRANDO
	dobre = 0.0
	_ondas_dadas = 0
	ondas.clear()


func _dobrar(delta: float) -> void:
	var c := praca()
	var raio := float(_regra_dobre["raio"])
	no_circulo = luta.lacaios.filter(func(l: Lacaio) -> bool: return l.pronto and l.vivo() and l.position.distance_to(c) <= raio).size()
	var precisa := int(_regra_dobre["lacaios"])
	if no_circulo > 0:
		dobre += delta / float(_regra_dobre["segundos"]) * minf(float(no_circulo) / precisa, float(_r["dobre"]["ganho_maximo"]))
	else:
		dobre = maxf(dobre - delta * float(_r["dobre"]["sem_lacaio_perde_por_s"]) / float(_regra_dobre["segundos"]), 0.0)
	Eventos.dobre_andou.emit(minf(dobre, 1.0), no_circulo, precisa)
	var quando: Array = _r["dobre"]["ondas_em"][str(int(_regra_dobre["ondas"]))]
	if _ondas_dadas < quando.size() and dobre >= float(quando[_ondas_dadas]):
		_ondas_dadas += 1
		var b := _bando("%s_onda_%d" % [planta.id, _ondas_dadas], planta.praca["c"], _portas_da_praca())
		for t in Bando.compor(_sorte, int(_regra_dobre["onda"]), forca, false):
			b.por(t, planta.praca["c"])
		ondas.append(b)
		b.despertar()
	if dobre >= 1.0:
		etapa = Etapa.TOMADA
		_soltar_tudo(true)
		Eventos.dobre_acabou.emit(true)
		dobre_completo.emit(self)
	elif luta.frade.position.distance_to(c) > 40.0:
		parar_dobre()


func parar_dobre() -> void:
	if etapa != Etapa.DOBRANDO:
		return
	etapa = Etapa.DOBRE
	dobre = 0.0
	for b in ondas:
		b.dormir_de_novo()
	ondas.clear()
	Eventos.dobre_acabou.emit(false)


## Todos somem (ou, na tomada, viram as costas e correm).
func _soltar_tudo(correndo := false) -> void:
	for b in todos():
		if correndo:
			for c in b.vivos:
				c.fugir(float(_r["sobreviventes_fogem_s"]))
			b.vivos.clear()
		b.dar_por_vencido()


## O Venâncio caiu: o que estava pela metade se refaz.
func repovoar() -> void:
	_sinos.clear()
	parar_dobre()
	for i in quarteiroes.size():
		if not (mundo.quarteiroes[planta.id] as Array[bool])[i]:
			_sino_tocado.erase(i)
			for b: Bando in quarteiroes[i]:
				b.repovoar()
				b.remove_meta("chamado")
	if etapa == Etapa.CHEFE:
		chefes.dormir_de_novo()
		_chamar_chefe()


# --- guardar ---

func to_dict() -> Dictionary:
	return {"etapa": etapa if etapa != Etapa.DOBRANDO else Etapa.DOBRE, "tranqueiras": tranqueiras.duplicate()}


func from_dict(d: Dictionary) -> void:
	etapa = int(d.get("etapa", 0)) as Etapa
	for id: String in d.get("tranqueiras", {}):
		if tranqueiras.has(id):
			tranqueiras[id] = float(d["tranqueiras"][id])
	if mundo.tomado(planta.id):
		etapa = Etapa.TOMADA
		_soltar_tudo()
	refazer()
