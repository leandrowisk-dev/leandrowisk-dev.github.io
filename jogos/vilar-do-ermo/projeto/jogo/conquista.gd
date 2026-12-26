class_name Conquista
extends RefCounted
## Tomar um lugar: tranqueiras, quarteirões, sino, chefe, dobre com ondas. Um destes por cidade.
## Só regra e só dados enquanto o Venâncio está longe. Avisa por sinais; quem premia e desenha é de fora.

signal quarteirao_caiu(conquista: Conquista, qual: int)
signal tranqueira_caiu(id: String)
signal dobre_completo(conquista: Conquista)
## Entrou num quarteirão retomado que ninguém guarda: é dele, sem baú.
signal quarteirao_vazio(conquista: Conquista, qual: int)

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
## O plano próprio do lugar.
var defesa: Defesa
## Tempo dele aqui dentro, da primeira luta até agora.
var tempo := 0.0
## O que o livro guarda depois da conquista.
var cartao := ""
## Quantos de cada quarteirão caíram na estrada, na coluna. Não voltam nem com a morte dele.
var baixas: Array[int] = []
## Quantas vezes ele já caiu em cada quarteirão: a vila se dá por salva e parte da gente volta para casa.
var derrotas: Array[int] = []
## O mesmo com o chefe: cada queda tira 1 de força dele e da guarda, até `chefe_ate`.
var derrotas_no_chefe := 0
## Dano feito aqui por fonte (`Habito.FONTES`).
var golpes: Dictionary = {}
## A cidade já foi dele e a vila tomou de volta: como ela o espera (`Guerra.preparo_de`). Vazio = nunca caiu.
var retomada: Dictionary = {}
var _socorro := 0.0
var _socorros := 0
## Vida de cada lenha sem um golpe.
var lenha_inteira: Dictionary = {}
var _sinos: Dictionary = {}
var _sino_tocado: Dictionary = {}
var _ondas_dadas := 0
var _espera := 0.0
var _r: Dictionary = Dados.tabela("mundo")["conquista"]
var _regra_dobre: Dictionary = {}
var _folga: Dictionary = Dados.tabela("defesas")["folga"]
var _dif: Dictionary = Dados.tabela("mundo")["dificuldade"]
var _sorte := RandomNumberGenerator.new()


func _init(da_luta: Luta, a_planta: Planta, o_mundo: EstadoDoMundo) -> void:
	luta = da_luta
	planta = a_planta
	mundo = o_mundo
	_regra_dobre = planta.regra["dobre"]
	for t in planta.tranqueiras:
		tranqueiras[t["id"]] = float(t["vida"])
	baixas.resize(planta.quarteiroes.size())
	derrotas.resize(planta.quarteiroes.size())
	defesa = _plano()
	refazer()


## Lugar sem os pontos marcados (outra semente), ou com a defesa desligada, luta como grupo comum.
func _plano() -> Defesa:
	var d := Dados.tabela("defesas")
	if d.has(planta.tipo) and d[planta.tipo]["ligada"]:
		if planta.tipo == "casal" and planta.defesa.has("ferro"):
			return DefesaDoCasal.new(luta, planta)
		if planta.tipo == "vila_de_ponte" and planta.defesa.has("linhas"):
			return DefesaDaPonte.new(luta, planta)
		if planta.tipo == "vila_de_mercado" and planta.defesa.has("trechos"):
			return DefesaDaFeira.new(luta, planta)
	return Defesa.new(luta, planta)


## A cidade é da vila outra vez (`do_zero`), ou a vila teve mais tempo para a preparar.
func retomar(preparo: Dictionary, do_zero := true) -> void:
	retomada = preparo
	if do_zero:
		_soltar_tudo()
		etapa = Etapa.QUARTEIROES
		defesa = _plano()
		_regra_dobre = _dobre_curto()
		tempo = 0.0
		dobre = 0.0
		cartao = ""
		golpes = {}
		baixas.fill(0)
		derrotas.fill(0)
		derrotas_no_chefe = 0
		_sinos.clear()
		_sino_tocado.clear()
		lenha_inteira.clear()
		for t in planta.tranqueiras:
			tranqueiras[t["id"]] = defesa.vida_da_lenha(t)
	refazer()


func _dobre_curto() -> Dictionary:
	var r := (planta.regra["dobre"] as Dictionary).duplicate()
	r["segundos"] = Dados.tabela("resistencia")["retomada"]["dobre_s"]
	r["ondas"] = Dados.tabela("resistencia")["retomada"]["ondas"]
	return r


## Ninguém ficou neste quarteirão: basta entrar.
func sem_guarda(q: int) -> bool:
	return not retomada.is_empty() and q not in retomada["quarteiroes"]


## Quantas conquistas valem para o preparo daqui.
func _n() -> int:
	return int(retomada["n"]) if not retomada.is_empty() else mundo.conquistas()


func _vida_da_lenha(t: Dictionary) -> float:
	var v := defesa.vida_da_lenha(t)
	if retomada.is_empty():
		return v
	var r: Dictionary = Dados.tabela("resistencia")["retomada"]
	if t["id"] == retomada["entrada"]:
		v = maxf(v, float(r["entrada_usada_vida"]))
	return v * (float(r["tranqueira_vezes"]) if int(retomada["nivel"]) > 0 else 1.0)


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
	var extras := roundi(planta.defensores() * float(_dif["defensores_por_conquista"]) * _n())
	var a_mais := forca / int(_dif["grupo_mais_1_a_cada_forca"])
	var de_casa := int(_r["reforco_de_porta"]["gente_de_casa"][planta.tipo])
	var aperto := Defesa.aperto(planta.tipo)
	de_casa += int(Defesa.por_n(aperto.get("de_casa_mais_por_n", [0]), _n()))
	for q in planta.quarteiroes:
		var grupos: Array[Bando] = []
		for g: Dictionary in q["grupos"]:
			var b := _bando(g["id"], g["posto"], g["portas"])
			var membros: Array = g["membros"]
			var capataz := membros.any(func(m: Dictionary) -> bool: return m["capataz"])
			var tipos := Bando.compor(_sorte, membros.size(), forca, capataz, [], false)
			for i in membros.size():
				b.por(tipos[i], membros[i]["c"])
			for i in mini(de_casa + a_mais, int(_dif["grupo_maximo"]) - membros.size()):
				b.por(Bando.sortear_de(_sorte, _r["reforco_de_porta"]["tipos"]), g["posto"], true)
			grupos.append(b)
		quarteiroes.append(grupos)
	var antes := {}
	for t in planta.tranqueiras:
		antes[t["id"]] = lenha_inteira.get(t["id"], defesa.vida_da_lenha(t))
	defesa.compor(quarteiroes, _n(), forca, _sorte, _bando)
	for t in planta.tranqueiras:  # lenha reforçada: só a que está inteira
		if tranqueiras[t["id"]] >= float(antes[t["id"]]):
			tranqueiras[t["id"]] = _vida_da_lenha(t)
		lenha_inteira[t["id"]] = _vida_da_lenha(t)
	if not retomada.is_empty():
		_um_capataz_em_cada()
	_abrigar(extras)
	Habito.trocar(mundo.habito, quarteiroes)
	for q: Array in quarteiroes:
		for b: Bando in q:
			b.misturar_membros()
	for i in quarteiroes.size():
		for k in baixas[i]:
			_tirar_um(i)
	for i in quarteiroes.size():
		_relaxar(i, derrotas[i])
	_por_quem_atira()
	_dispensar_especiais()
	for i in quarteiroes.size():
		if (mundo.quarteiroes[planta.id] as Array[bool])[i] or sem_guarda(i):
			for b: Bando in quarteiroes[i]:
				b.dar_por_vencido()
	if etapa == Etapa.QUARTEIROES and mundo.faltam(planta.id) == 0:
		etapa = Etapa.CHEFE
	if etapa == Etapa.CHEFE:
		_chamar_chefe()


## Do segundo tipo de lugar em diante, cada quarteirão tem quem responda de longe a quem atira de longe.
func _por_quem_atira() -> void:
	var r: Dictionary = Dados.tabela("defesas")["quem_atira"]
	if not r["ligada"] or planta.tipo in r["menos_em"]:
		return
	for i in quarteiroes.size():
		if not (mundo.quarteiroes[planta.id] as Array[bool])[i] and not sem_guarda(i):
			Bando.garantir(r["tipo"], quarteiroes[i])


## Mais de quatro minutos deles: cada quarteirão com guarda ganha quem mande.
func _um_capataz_em_cada() -> void:
	if int(retomada["nivel"]) < 1:
		return
	for q: Array in quarteiroes:
		if not q.any(func(b: Bando) -> bool: return b.membros.any(func(m: Dictionary) -> bool: return m["tipo"] == "capataz")):
			for b: Bando in q:
				if not b.escondido and b.trocar_um_comum("capataz"):
					break


## Refugiados das cidades tomadas: um por grupo, e outra volta enquanto couber.
func _abrigar(quantos: int) -> void:
	var cabia := true
	while quantos > 0 and cabia:
		cabia = false
		for q: Array in quarteiroes:
			for b: Bando in q:
				if quantos > 0 and b.membros.size() < int(_dif["grupo_maximo"]) and defesa.aceita_refugiado(b):
					b.por(Bando.sortear_de(_sorte, _r["reforco_de_porta"]["tipos"]), Vector2(b.posto.x, b.posto.z), true)
					quantos -= 1
					cabia = true


## Alguém daqui caiu na estrada: falta no quarteirão com mais gente. Devolve se havia quem faltar.
func perder_um_na_estrada() -> bool:
	var ordem := range(quarteiroes.size())
	var gente := ordem.map(func(q: int) -> int: return (quarteiroes[q] as Array).reduce(func(s: int, b: Bando) -> int: return s + b.restam(), 0))
	ordem.sort_custom(func(a: int, b: int) -> bool: return gente[a] > gente[b] or gente[a] == gente[b] and a < b)
	for q: int in ordem:
		if _tirar_um(q):
			baixas[q] += 1
			return true
	return false


## Primeiro quem está nas casas, no grupo mais cheio; depois quem guarda o posto.
func _tirar_um(q: int) -> bool:
	var grupos := (quarteiroes[q] as Array).duplicate()
	grupos.sort_custom(func(a: Bando, b: Bando) -> bool: return a.restam() > b.restam() or a.restam() == b.restam() and a.id < b.id)
	for de_casa: bool in [true, false]:
		for b: Bando in grupos:
			if b.perder_na_estrada(de_casa):
				return true
	return false


func na_estrada() -> int:
	return baixas.reduce(func(s: int, n: int) -> int: return s + n, 0)


## Ele caiu aqui, contra a gente daqui. Devolve quantos não estarão lá na próxima vez.
func venceram(q: int) -> int:
	if etapa == Etapa.CHEFE:
		derrotas_no_chefe = mini(derrotas_no_chefe + 1, int(_folga["chefe_ate"]))
		_dispensar_especiais()
		return 0
	if etapa != Etapa.QUARTEIROES or q < 0 or (mundo.quarteiroes[planta.id] as Array[bool])[q] or derrotas[q] >= int(_folga["ate_derrotas"]):
		return 0
	derrotas[q] += 1
	_dispensar_especiais()
	return _relaxar(q, 1)


## Quem já caiu nesta cidade, ou algumas vezes no vale, enfrenta só gente comum: vara, garça e fornada são o aperto de quem está de pé.
func _sem_especiais() -> bool:
	return not luta.quer_especiais() or derrotas.reduce(func(s: int, k: int) -> int: return s + k, 0) + derrotas_no_chefe >= int(_folga["sem_especiais_com"])


func _dispensar_especiais() -> void:
	if _sem_especiais():
		for b in todos():
			b.so_comuns()


## Gente sorteada para o chefe e para o dobre.
func _gente(quantos: int) -> Array[String]:
	return Bando.compor(_sorte, quantos, forca, false, [], not _sem_especiais())


func _relaxar(q: int, vezes: int) -> int:
	var foram := 0
	for b: Bando in quarteiroes[q]:
		foram += b.relaxar(vezes * int(_folga["vao_por_grupo"]))
		if vezes > 0:
			b.entram_com = mini(b.entram_com, int(_folga["entram_com"]))
			if derrotas[q] >= int(_folga["forca_menos_com"]):
				b.forca = maxi(forca - (derrotas[q] - int(_folga["forca_menos_com"]) + 1), 0)
	return foram


## Quantos defendem o lugar: {total, casas}. Antes da conquista, a conta de chefe e ondas é a da regra.
func contar() -> Dictionary:
	var total := 0
	var casas := 0
	for q: Array in quarteiroes:
		for b: Bando in q:
			var aqui := b.membros.filter(func(m: Dictionary) -> bool: return not m.has("na_estrada") and not m.has("foi_para_casa"))
			total += aqui.size()
			casas += aqui.size() if b.escondido else aqui.filter(func(m: Dictionary) -> bool: return m["de_casa"]).size()
	total += chefes.membros.size() if chefes else ((retomada["cabos"] as Array).size() if not retomada.is_empty() else 1 + int(_r["chefe"]["guarda"]))
	var das_ondas := int(_regra_dobre["ondas"]) * int(_regra_dobre["onda"])
	if etapa == Etapa.TOMADA:
		das_ondas = ondas.reduce(func(s: int, b: Bando) -> int: return s + b.membros.size(), 0)
	return {"total": total + das_ondas, "casas": casas + das_ondas}


func _bando(id: String, onde: Vector2, portas: Array) -> Bando:
	var b := Bando.novo(luta, id, onde, forca)
	b.portas = portas
	b.entram_com = int(Defesa.por_n(Defesa.aperto(planta.tipo).get("entram_com_por_n", [b.entram_com]), _n()))
	b.peso = retomada.get("peso", Vector2.ONE)
	b.xp_vezes = float(retomada.get("xp_vezes", 1.0))
	if mundo.habito == "estalar":
		var h := Habito.regra("estalar")
		b.espalha = Vector2(float(h["cerco_mais_m"]), float(h["entre_eles_m"]))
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
	if em_luta() or tempo > 0.0 and planta.retangulo().has_point(Vector2(_heroi().position.x, _heroi().position.z)):
		tempo += delta
	defesa.passo(delta)
	_entrar_no_vazio()
	for b in todos():
		b.passo(delta, sem_luta)
	_dar_lugar_a_quem_acordou()
	_passo_do_sino(delta)
	if _espera > 0.0:
		_espera -= delta
	if etapa == Etapa.DOBRANDO:
		_dobrar(delta)


func _entrar_no_vazio() -> void:
	if retomada.is_empty() or etapa != Etapa.QUARTEIROES:
		return
	var p := Vector2(_heroi().position.x, _heroi().position.z)
	if not planta.retangulo().has_point(p):
		return
	var q := planta.quarteirao_em(p)
	if q >= 0 and sem_guarda(q) and mundo.corromper(planta.id, q):
		quarteirao_vazio.emit(self, q)


## Acordados que não cabem porque a cena está cheia de gente dormindo: o grupo parado mais longe volta para casa.
## Sem isto, dois grupos à espera seguravam as 8 vagas e o terceiro nunca saía: ninguém para bater, e a seta ali.
func _dar_lugar_a_quem_acordou() -> void:
	if luta.ha_vaga():
		return
	for b in todos():
		if b.fase == Bando.Fase.ACORDADO and b.vivos.is_empty() and b.restam() > 0:
			var longe: Bando = null
			for o in todos():
				if o.fase == Bando.Fase.DORMINDO and (longe == null or o.posto.distance_to(_heroi().position) > longe.posto.distance_to(_heroi().position)):
					longe = o
			if longe:
				longe.dormir_de_novo()
				b.passo(0.0, 0.0)
			return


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
	var carro := defesa.carro_perto(de, ate)
	return melhor if carro.is_empty() else carro


func ferir_tranqueira(id: String, quanto: int) -> void:
	if defesa.ferir_carro(id, quanto * float(_r["tranqueira"]["dano_do_lacaio_vezes"])) or float(tranqueiras.get(id, 0.0)) <= 0.0:
		return
	tranqueiras[id] = maxf(float(tranqueiras[id]) - quanto * float(_r["tranqueira"]["dano_do_lacaio_vezes"]), 0.0)
	for t in planta.tranqueiras:
		if t["id"] == id:
			Eventos.tranqueira_ferida.emit(id, Regiao.em3(t["c"]), float(tranqueiras[id]) / _vida_da_lenha(t))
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
	defesa.acordou(b)
	if defesa.fora_do_sino(b):
		return
	if forca >= 5 and not b.has_meta("chamado"):  # ronda dupla: o vizinho acorda junto
		var par := _dormindo_perto(b, q)
		if par:
			par.set_meta("chamado", true)
			par.despertar(true)
	if planta.quarteiroes[q]["sino"] != Vector2.INF and not _sino_tocado.has(q) and not _sinos.has(q):
		_sinos[q] = [float(_r["sino_de_rebate"]["atraso_s"]), b]


func _dormindo_perto(de: Bando, q: int) -> Bando:
	var melhor: Bando = null
	for b: Bando in quarteiroes[q]:
		if b != de and b.fase in [Bando.Fase.LONGE, Bando.Fase.DORMINDO] and b.restam() > 0 and not b.escondido and not defesa.fora_do_sino(b) \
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
		if range(quarteiroes.size()).all(func(i: int) -> bool: return sem_guarda(i) or (mundo.quarteiroes[planta.id] as Array[bool])[i]):
			for i in quarteiroes.size():  # os vazios vão com os outros
				mundo.corromper(planta.id, i)
		if mundo.faltam(planta.id) == 0:
			etapa = Etapa.CHEFE
			_espera = float(_r["chefe"]["espera_s"])
			_chamar_chefe()


# --- chefe ---

func _chamar_chefe() -> void:
	chefes = _bando("%s_chefe" % planta.id, planta.chefe["c"], _portas_da_praca())
	chefes.forca = maxi(forca - derrotas_no_chefe, 0)
	if not retomada.is_empty():
		var lugares: Array = [planta.chefe["c"]] + (planta.chefe["guarda"] as Array)
		var cabos: Array = retomada["cabos"]
		for k in cabos.size():
			chefes.por(cabos[k] if not (cabos[k] in Bando.especiais() and _sem_especiais()) else str(retomada["cabo_na_folga"]), lugares[k % lugares.size()])
		return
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
	for t in _gente(int(_r["chefe"]["guarda"]) - i):
		# a pá e o golpe do chefe varrem os dois: juntos, não sobra exército
		chefes.por("ajudante" if t in Dados.tabela("rpg")["composicao_por_forca"]["_por_grupo"]["fora_da_guarda_do_chefe"] else t, guarda[i % guarda.size()])
		i += 1


func _portas_da_praca() -> Array:
	var portas: Array = planta.casas.map(func(c: Dictionary) -> Vector2: return Planta.porta_de(c))
	var meio: Vector2 = planta.praca["c"]
	portas.sort_custom(func(a: Vector2, b: Vector2) -> bool: return a.distance_squared_to(meio) < b.distance_squared_to(meio))
	return portas.slice(0, 14)


## O chefe ferido pediu ajuda: vem gente das casas.
func reforcar(quem: Lutador) -> bool:
	if chefes and quem in chefes.vivos:
		chefes.reforcar(_gente(int(_regra_dobre["onda"])))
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
	_socorro = 0.0
	ondas.clear()


func _dobrar(delta: float) -> void:
	var c := praca()
	var raio := float(_regra_dobre["raio"])
	no_circulo = luta.lacaios.filter(func(l: Lacaio) -> bool: return l.pronto and l.vivo() and _ouve(l) and l.position.distance_to(c) <= raio).size()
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
		for t in _gente(int(_regra_dobre["onda"])):
			b.por(t, planta.praca["c"])
		ondas.append(b)
		b.despertar()
	_socorrer(delta)
	if dobre >= 1.0:
		etapa = Etapa.TOMADA
		_fechar_a_conta()
		_soltar_tudo(true)
		Eventos.dobre_acabou.emit(true)
		dobre_completo.emit(self)
	elif _heroi().position.distance_to(c) > 40.0:
		parar_dobre()


## O sino só ouve quem ele ergueu: os emprestados do ossário não contam.
func _ouve(l: Lacaio) -> bool:
	return not l.emprestado or bool(Dados.tabela("defesas")["dobre"]["emprestado_conta"])


## Sem inimigo, sem corpo e sem lacaio dele na praça, ninguém terminaria: vem uma pessoa, que não dá prêmio.
func _socorrer(delta: float) -> void:
	var s: Dictionary = Dados.tabela("defesas")["dobre"]["socorro"]
	if no_circulo > 0 or not luta.corpos.is_empty() or em_luta():
		_socorro = 0.0
		return
	_socorro += delta
	if _socorro >= float(s["a_cada_s"]):
		_socorro = 0.0
		_socorros += 1
		var b := _bando("%s_socorro_%d" % [planta.id, _socorros], planta.praca["c"], _portas_da_praca())
		b.por(s["tipo"], planta.praca["c"])
		b.membros[0]["sem_premio"] = true
		ondas.append(b)
		b.despertar()


func _fechar_a_conta() -> void:
	var c := contar()
	var partes: Array[String] = ["Eram %d" % c["total"], "%d estavam nas casas" % c["casas"], "%d min %d s" % [int(tempo) / 60, int(tempo) % 60]]
	if na_estrada() > 0:
		partes.insert(1, "%d já tinham ido para o mato" % na_estrada() if na_estrada() > 1 else "1 já tinha ido para o mato")
	if defesa.frase_do_fim() != "":
		partes.append(defesa.frase_do_fim())
	cartao = ". ".join(partes)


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
	if etapa == Etapa.TOMADA:
		return
	_sinos.clear()
	parar_dobre()
	for i in quarteiroes.size():
		if not (mundo.quarteiroes[planta.id] as Array[bool])[i]:
			_sino_tocado.erase(i)
			for b: Bando in quarteiroes[i]:
				b.repovoar()
				b.remove_meta("chamado")
	defesa.repovoar()
	if etapa == Etapa.CHEFE:
		chefes.dormir_de_novo()
		_chamar_chefe()


# --- guardar ---

func to_dict() -> Dictionary:
	return {"etapa": etapa if etapa != Etapa.DOBRANDO else Etapa.DOBRE, "tranqueiras": tranqueiras.duplicate(),
		"tempo": tempo, "cartao": cartao, "surpreendeu": defesa.surpreendeu, "baixas": baixas.duplicate(), "derrotas": derrotas.duplicate(), "derrotas_no_chefe": derrotas_no_chefe, "golpes": golpes.duplicate(), "defesa": defesa.to_dict()}


func from_dict(d: Dictionary) -> void:
	etapa = int(d.get("etapa", 0)) as Etapa
	tempo = float(d.get("tempo", 0.0))
	cartao = d.get("cartao", "")
	golpes = d.get("golpes", {})
	var salvas: Array = d.get("baixas", [])
	for i in mini(salvas.size(), baixas.size()):
		baixas[i] = int(salvas[i])
	derrotas_no_chefe = int(d.get("derrotas_no_chefe", 0))
	var caiu_aqui: Array = d.get("derrotas", [])
	for i in mini(caiu_aqui.size(), derrotas.size()):
		derrotas[i] = int(caiu_aqui[i])
	defesa.surpreendeu = d.get("surpreendeu", false)
	defesa.from_dict(d.get("defesa", {}))
	for id: String in d.get("tranqueiras", {}):
		if tranqueiras.has(id):
			tranqueiras[id] = float(d["tranqueiras"][id])
	if not retomada.is_empty():
		_regra_dobre = _dobre_curto()
	if mundo.tomado(planta.id):
		etapa = Etapa.TOMADA
		_soltar_tudo()
	refazer()


## O herói que interessa a esta cidade: o mais perto da praça.
func _heroi() -> Lutador:
	return luta.heroi_perto(praca())
