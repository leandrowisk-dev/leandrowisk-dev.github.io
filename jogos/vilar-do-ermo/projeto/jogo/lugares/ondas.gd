class_name Ondas
extends Atividade
## As Ondas no adro da Ermida (`dados/ondas.json`): cinco ondas com relógio e um chefe sem ele, uma escolha entre cada duas e os baús no
## fim. Só a regra: quem entra, quando param, as Brasas e as ofertas. O que os baús dão e a volta de quem cai são da `Jornada`; o que se vê
## é do HUD. O que fica escrito no herói (`Heroi.ondas`) basta para pagar, uma vez só, a quem fechou o jogo no meio.

enum Fase { FORA, ONDA, RESPIRO, ESCOLHA, CHEFE, VITORIA, BAUS }

const ID := "ondas"

var fase := Fase.FORA
## O degrau desta partida, e o que ele pediu para a próxima.
var degrau := 1
## Há quantos segundos o chefe veio.
var chefe_s := 0.0
var _pedido := 1
## 1 a 5; uma a mais = o chefe.
var onda := 0
var resta := 0.0
var almas := 0
## Tudo o que ganhou nesta partida, antes de perder metade ou de gastar.
var ganhas := 0
var ofertas: Array[String] = []
var na_mesa: Array[String] = []
var quedas := 0
## Quantos caíram em cada onda já jogada, para medir.
var quedas_por_onda: Array[int] = []
var lacaios_ao_entrar := 0
var elites_ao_entrar := 0
## O teto de gente deste aparelho (40, 24 ou 14): a `Jornada` diz.
var aparelho := 40
var fora_s := 0.0
var rendeu := 0
var _elites_em: Array = []
var _meia_alma := 0.0
var _das_quedas := 0
var _grupo := 0
var _lado := 0.0
var _do_chefe: Bando
## Os que têm de cair para a partida acabar: um, ou a dupla.
var _chefes: Array[String] = []
var _desde_a_rezadeira := 0
var _respiro := 0.0


func _init(da_luta: Luta, o_mundo: EstadoDoMundo, o_local: Dictionary) -> void:
	super(da_luta, o_mundo, o_local)
	id = ID
	_r = Dados.tabela("ondas")


## O lugar do mapa onde se jogam.
func id_do_lugar() -> String:
	return local["id"]


## A regra não muda com o dono do chão.
func regra() -> Dictionary:
	return _r


func quantas() -> int:
	return (_r["ondas"] as Array).size()


## Com o vale todo dele, as campas abrem-se.
func aberta() -> bool:
	return _r["ligado"] and mundo.vale_inteiro()


## A andar, é tudo dela; parada, só no meio do adro, e as velas à volta continuam a ser da Ermida.
func perto() -> bool:
	return andando() or aberta() and distancia() <= float(_r["comeca_a_m"])


func rotulo() -> String:
	return "Ondas" if fase == Fase.FORA and aberta() and distancia() <= float(_r["comeca_a_m"]) else ""


func valer() -> void:
	Eventos.ondas_abriram.emit()


func frase() -> String:
	match fase:
		Fase.ONDA:
			return "Aguente até acabar o tempo"
		Fase.CHEFE:
			return "Derrube o chefe" if _chefes.is_empty() or _chefes[0] in _r["chefe"]["quem"] else "Falta %s" % Campones.ficha_de(_chefes[0])["nome"]
		Fase.FORA:
			return "Toque em Ondas para jogar"
	return ""


## O feixe no meio do adro convida enquanto não se joga.
func marcas() -> Array[Dictionary]:
	return [{"c": centro, "raio": 1.5, "cor": CERTO, "alto": 9.0}] if aberta() and fase == Fase.FORA else ([] as Array[Dictionary])


func _heroi() -> Heroi:
	return luta.comando_de(luta.heroi_perto(centro)).heroi


# --- o degrau ---

func degrau_aberto() -> int:
	return _heroi().degrau_aberto()


## 0 = o mais alto que ele abriu. Nenhum fechado.
func pedir_degrau(qual := 0) -> void:
	_pedido = clampi(qual, 1, degrau_aberto()) if qual > 0 else degrau_aberto()


## Vencido, ou saltado por ter vencido depressa um mais abaixo: conta o mesmo. É isto que abre os Tormentos.
func vencido(qual: int) -> bool:
	return qual < degrau_aberto()


## Quantos degraus a vitória de agora abre. Só no mais alto que ele tem: repetir um fácil não abre nada.
func quantos_abre() -> int:
	return por_tempo(chefe_s) if degrau == degrau_aberto() else 0


static func por_tempo(s: float) -> int:
	for q: Dictionary in Dados.tabela("ondas")["degraus"]["salto"]:
		if s <= float(q["ate_s"]):
			return int(q["abre"])
	return 1


## Os degraus que esta partida abriu, e em quanto tempo caiu o chefe: {abriu, chefe_s}. Vazio = nenhum.
func salto() -> Dictionary:
	var p: Dictionary = _heroi().ondas["partida"]
	return {"abriu": int(p["abriu"]), "chefe_s": int(p["chefe_s"])} if int(p.get("abriu", 0)) > 0 else {}


## O que "outra vez" joga: vencido, o mais alto que abriu, ou o de cima se era um dos de baixo; de outro modo, o mesmo.
func degrau_a_seguir() -> int:
	return degrau_aberto() if not salto().is_empty() else mini(degrau + int(venceu()), degrau_aberto())


## O que o degrau `d` faz a quem entra: {vida, dano, teto_pct}, em vezes.
static func do_degrau(d: int) -> Dictionary:
	var r: Dictionary = Dados.tabela("ondas")["degraus"]
	var subiu := maxi(d, 1) - 1
	var teto := float(paga_como(d)["teto_do_golpe_pct"]) + maxi(d - int(r["teto_sobe_do"]) + 1, 0)
	return {"vida": pow(float(r["vida_por"]), subiu), "dano": float(Dados.tabela("ondas")["dano_deles"]) * pow(float(r["dano_por"]), subiu), "teto_pct": minf(teto, float(r["teto_ate_pct"]))}


## As Brasas a mais que o chefe dá neste degrau.
static func almas_do_degrau(d: int) -> int:
	var r: Dictionary = Dados.tabela("ondas")["degraus"]
	return mini((d - 1) * int(r["almas_por"]), int(r["almas_ate"]))


## O degrau paga pela faixa dele (Normal, Tormento 1, 2 ou 3), seja qual for a dificuldade do mundo.
static func paga_como(d: int) -> Dictionary:
	return Dificuldade.de(Dificuldade.do_degrau(d))


## A medida de quem entra: vida e dano são os do Normal, porque o degrau já os faz crescer; da faixa vêm a experiência e a vida
## prevista do herói, por onde se mede o teto de um golpe. Nos primeiros degraus, quem joga na mais leve fica com ela.
func _medida_deles() -> Dictionary:
	var leve := Dificuldade.mais_leve(Dificuldade.padrao())
	if luta.dificuldade == leve and degrau <= int(_r["degraus"]["facil_ate"]):
		return Dificuldade.de(leve)
	var m := Dificuldade.de(Dificuldade.padrao()).duplicate()
	for campo: String in ["experiencia", "nivel_previsto"]:
		if paga_como(degrau).has(campo):
			m[campo] = paga_como(degrau)[campo]
	return m


# --- uma partida ---

func comecar() -> void:
	largar()
	degrau = mini(_pedido, degrau_aberto())
	_desde_a_rezadeira = 0
	chefe_s = 0.0
	almas = 0
	ganhas = 0
	onda = 0
	ofertas.clear()
	na_mesa.clear()
	quedas_por_onda.clear()
	fora_s = 0.0
	_meia_alma = 0.0
	_grupo = 0
	_chefes.clear()
	_lado = luta.sorte.randf_range(-PI, PI)
	estado = Estado.ANDANDO
	_heroi().ondas["partida"] = {}
	_nova_onda()


func _nova_onda() -> void:
	onda += 1
	quedas = 0
	rendeu = 0
	_das_quedas = 0
	_elites_em.clear()
	Eventos.ondas_onda.emit(onda, quantas())
	if soma("corpos") > 0:
		_abrir_campas(int(soma("corpos")))
	if onda > quantas():
		fase = Fase.CHEFE
		resta = 0.0
		_por_o_chefe()
		return
	fase = Fase.ONDA
	resta = float(_r["onda_s"])
	var vem := int(_dela()["elites"]) + int(soma("elites"))
	_elites_em = (_r["elite_em_s"] as Array).slice(0, vem)


func _dela() -> Dictionary:
	return _r["ondas"][clampi(onda, 1, quantas()) - 1]


## Quantos cabem de pé agora, sem contar com o teto do aparelho.
func em_cena() -> int:
	return int(_r["chefe"]["em_cena"]) if fase in [Fase.CHEFE, Fase.VITORIA] else int(_dela()["em_cena"])


## O que as ofertas em vigor somam neste campo.
func soma(campo: String) -> float:
	var total := 0.0
	for o in ofertas:
		total += float(_r["ofertas"][o].get(campo, 0.0))
	return total


func pocao_volta_vezes() -> float:
	var v: Variant = _tem("pocao_volta_vezes")
	return float(v) if v != null else 1.0


func _tem(campo: String) -> Variant:
	for o in ofertas:
		if (_r["ofertas"][o] as Dictionary).has(campo):
			return _r["ofertas"][o][campo]
	return null


func passo(delta: float, sem_luta: float) -> void:
	if not andando():
		return
	for b: Bando in chamados.duplicate():
		if b.fase == Bando.Fase.ACORDADO:
			b.passo(delta, sem_luta)
		if b.fase != Bando.Fase.ACORDADO:
			chamados.erase(b)
	match fase:
		Fase.ONDA:
			_ver_o_limite(delta)
			resta = maxf(resta - delta, 0.0)
			if andando() and resta <= 0.0:
				_acabar_onda()
			elif andando():
				_mandar_vir()
		Fase.RESPIRO:
			_respiro -= delta
			if _respiro <= 0.0:
				if onda >= quantas():
					_nova_onda()
				else:
					_por_na_mesa()
		Fase.CHEFE:
			chefe_s += delta
			_ver_o_limite(delta)
		Fase.VITORIA:
			_respiro -= delta
			if _respiro <= 0.0:
				acabar_partida("venceu")


## Longe demais do adro: o aviso conta, e depois é como sair.
func _ver_o_limite(delta: float) -> void:
	if distancia() <= float(_r["limite"]["raio_m"]):
		if fora_s > 0.0:
			fora_s = 0.0
			Eventos.ondas_fora.emit(0.0)
		return
	fora_s += delta
	var falta := float(_r["limite"]["volta_s"]) - fora_s
	if falta <= 0.0:
		fora_s = 0.0
		acabar_partida("saiu")
	else:
		Eventos.ondas_fora.emit(falta)


# --- quem entra ---

func elites_vivas() -> int:
	return luta.camponeses.filter(func(c: Campones) -> bool: return not c.poderes.is_empty() and c.na_luta()).size()


func _mandar_vir() -> void:
	if luta.camponeses.is_empty():  # caíram todos: ninguém espera
		for b in chamados:
			b.esperar(0.0)
	var passou := float(_r["onda_s"]) - resta
	if not _elites_em.is_empty() and passou >= float(_elites_em[0]) and elites_vivas() < int(_r["elites_vivas"]):
		_elites_em.pop_front()
		_vem_grupo(true)
	elif chamados.all(func(b: Bando) -> bool: return b.por_entrar() == 0):
		_vem_grupo(false)


## Um bando de uma receita da onda; o da elite passa à frente dos outros e entra de uma vez.
func _vem_grupo(com_elite: bool) -> void:
	var por_vez := int(_r["entrada"]["de_cada_vez"]) + int(soma("a_mais"))
	var receitas: Array = _dela()["receitas"]
	var nome: String = receitas[_grupo % receitas.size()]
	if com_elite:  # quem manda é gente, não um lobo
		nome = receitas.filter(func(n: String) -> bool: return n != "matilha")[0]
	else:
		_grupo += 1
	var receita: Dictionary = Dados.tabela("horda")["receitas"][nome]
	var gente := Bando.de_receita(receita, luta.sorte, int(_r["forca"]), por_vez * (1 if com_elite else int(_r["entrada"]["entradas_por_grupo"])))
	var um_em: Variant = _tem("lobo_um_em")
	if um_em != null and nome != "matilha":
		var n := 0
		for g in gente:
			if g["papel"] == "fraco":
				n += 1
				if n % maxi(int(um_em) - 1, 1) == 0:  # os do meio da receita não contam: dá um terço do todo
					g["tipo"] = "lobo"
	_por_rezadeira(gente)
	_poucas_a_atirar(gente)
	var b := _bando(nome, gente, por_vez)
	if com_elite:
		_trazer_elite(b)
		chamados.push_front(b)
	else:
		chamados.append(b)
	b.despertar(true)


## Quem atira fica atrás e é quem sobra de cada grupo: sem isto juntavam-se quatro ou cinco, e metade do dano vinha delas.
func _poucas_a_atirar(gente: Array[Dictionary]) -> void:
	var a: Dictionary = _r["atiram"]
	var ha := luta.camponeses.filter(func(c: Campones) -> bool: return c.tipo == a["tipo"] and c.na_luta()).size()
	for b in chamados:
		ha += b.faltam_entrar_de(a["tipo"])
	for g in gente:
		if g["tipo"] == a["tipo"]:
			ha += 1
			if ha > int(a["no_maximo"]) + int(soma("miram")):
				g["tipo"] = a["da_lugar_a"]


## Reza alta: uma em cada tantas entradas, no lugar de um dos fracos. Nunca duas de pé ao mesmo tempo.
func _por_rezadeira(gente: Array[Dictionary]) -> void:
	var um_em: Variant = _tem("rezadeira_um_em")
	if um_em == null:
		return
	_desde_a_rezadeira += int(_r["entrada"]["entradas_por_grupo"])
	if _desde_a_rezadeira < int(um_em) or gente.any(func(g: Dictionary) -> bool: return g["tipo"] == "rezadeira"):
		return
	if luta.camponeses.any(func(c: Campones) -> bool: return c.tipo == "rezadeira" and c.na_luta()):
		return
	for g in gente:
		if g["papel"] == "fraco":
			g["tipo"] = "rezadeira"
			_desde_a_rezadeira = 0
			return


## Os sorteados, com os que as ofertas obrigam no lugar dos primeiros: duas que obrigam dão as duas.
func _poderes() -> Array[String]:
	var saida: Array[String] = []
	for o in ofertas:
		var tem: String = _r["ofertas"][o].get("elite_tem", "")
		if tem != "":
			saida.append(tem)
	var sorteados := Elites.sortear(luta.sorte, int(_dela()["elite_forca"]))
	for p in sorteados:
		if saida.size() < sorteados.size() and p not in saida:
			saida.append(p)
	return saida


func _trazer_elite(b: Bando) -> void:
	b.trazer_elite(_poderes())
	for m in b.membros:
		if m.has("elite") and soma("elite_vida_pct") > 0.0:
			m["vida_vezes"] = 1.0 + soma("elite_vida_pct") / 100.0


func _bando(nome: String, gente: Array[Dictionary], por_vez: int) -> Bando:
	var anterior: Bando = chamados[-1] if not chamados.is_empty() else null
	var b := Bando.novo(luta, "%s_%s" % [ID, nome], Vector2(centro.x, centro.z), int(_r["forca"]))
	b.chama_vizinhos = false
	b.formar(gente, luta.sorte)
	b.de_cada_vez = por_vez
	var pressa: Variant = _tem("entre_s")
	b.entre_s = float(pressa if pressa != null else _r["entrada"]["entre_s"])
	b.xp_vezes = float(_r["xp"]["parte"])
	b.do_lugar = do_degrau(degrau).merged({"medida": _medida_deles()})
	b.nao_vem = {"de": centro, "rumo": Regiao.em3(Planta.para_fora(local, Vector2(0, -1))) - centro, "graus": float(_r["entrada"]["nao_vem_graus"])}
	if anterior:
		b.esperar(anterior.falta_para_entrar())
		_lado = anterior.proximo_lado()
	b.onda_de(_lado, float(_r["entrada"]["chega_a_m"]))
	_lado = wrapf(_lado + Bando.volta_da_onda() * int(_r["entrada"]["entradas_por_grupo"]), -PI, PI)
	return b


func _por_o_chefe() -> void:
	var c: Dictionary = _r["chefe"]
	var podem: Array = c["quem"].filter(func(t: String) -> bool: return t != _heroi().ondas["ultimo_chefe"]) if (c["quem"] as Array).size() > 1 else c["quem"]
	var qual: String = podem[luta.sorte.randi() % podem.size()]
	_heroi().ondas["ultimo_chefe"] = qual
	_chefes.assign([qual])
	var gente := Bando.de_receita(Dados.tabela("horda")["receitas"][c["receita"]], luta.sorte, int(_r["forca"]), int(c["ajudantes"]))
	_do_chefe = _bando("chefe", gente, int(c["em_cena"]))
	if _tem("chefe_elite") != null:
		_trazer_elite(_do_chefe)
	_do_chefe.por(qual, Vector2(centro.x, centro.z))
	var i := _do_chefe.membros.size() - 1
	var junto: Dictionary = Dados.tabela("rpg")["inimigos"][qual].get("junto", {})
	if not junto.is_empty():  # a dupla: quando um cai, o outro bate mais seguido
		_chefes.append(junto["tipo"])
		_do_chefe.por(junto["tipo"], Vector2(centro.x, centro.z))
		_do_chefe.membros[i].merge({"par": i + 1, "ao_cair_um": junto["ao_cair_um"]})
		_do_chefe.membros[i + 1].merge({"par": i, "ao_cair_um": junto["ao_cair_um"]})
	for m in _do_chefe.membros.slice(i):
		m["vida_vezes"] = float(c["vida_vezes"][qual])  # o da dupla vale para os dois
	chamados.append(_do_chefe)
	_do_chefe.despertar(true)


## O chefe chamou: vem gente dos lados, enquanto ele está de pé.
func reforcar(quem: Lutador) -> bool:
	if fase != Fase.CHEFE or _do_chefe == null or quem not in _do_chefe.vivos:
		return false
	_do_chefe.reforcar(Bando.compor(luta.sorte, int(_r["chefe"]["reforco"]), int(_r["forca"]), false))
	return true


## As campas dão corpos, à volta dele.
func _abrir_campas(quantos: int) -> void:
	var h := luta.heroi_perto(centro)
	for i in quantos:
		luta.abrir_campa(centro + Vector3(3.2, 0, 0).rotated(Vector3.UP, TAU * i / quantos + 0.6), h)


# --- o que rende ---

## Caiu um. A `Jornada` pergunta depois se ainda paga experiência.
func queda(c: Campones) -> void:
	if fase not in [Fase.ONDA, Fase.CHEFE]:
		return
	quedas += 1
	if fase == Fase.ONDA and _das_quedas < int(_r["almas"]["das_quedas_ate"]):
		_meia_alma += 1.0 / _quedas_por_alma()
		if _meia_alma >= 0.999:
			_meia_alma = 0.0
			_das_quedas += 1
			_ganhar(1, c.global_position)
	if not c.poderes.is_empty():
		_ganhar(int(_r["almas"]["elite"]) + int(soma("elite_almas")), c.global_position)
		var h := luta.heroi_perto(centro) as Frade
		if h.vivo() and soma("elite_pocoes") > 0.0:
			h.ganhar_pocoes(int(soma("elite_pocoes")))
		if soma("elite_ferro") > 0.0:
			_heroi().ganhar_ferro(int(soma("elite_ferro")))
			Eventos.ferro_ganho.emit(int(soma("elite_ferro")), c.global_position)
	if fase == Fase.CHEFE and c.tipo in _chefes:
		_chefes.erase(c.tipo)
		if not _chefes.is_empty():
			return
		_ganhar(int(_r["almas"]["chefe"]) + int(soma("chefe_almas")) + almas_do_degrau(degrau), c.global_position)
		quedas_por_onda.append(quedas)
		_dispersar()
		fase = Fase.VITORIA
		_respiro = float(_r["vitoria_s"])
		Eventos.ondas_venceu.emit(c.global_position, degrau, quantos_abre())


func _quedas_por_alma() -> float:
	var t: Dictionary = _r["almas"]["quedas_por_alma"]
	var melhor := 40
	for k: String in t:
		if int(k) >= aparelho and int(k) < melhor:
			melhor = int(k)
	return float(t[str(melhor)])


func paga_xp() -> bool:
	return fase == Fase.CHEFE or quedas <= int(_r["xp"]["quedas_que_pagam"])


func _ganhar(quantas_almas: int, onde: Vector3) -> void:
	almas += quantas_almas
	ganhas += quantas_almas
	rendeu += quantas_almas
	Eventos.almas_mudaram.emit(almas, quantas_almas, onde)


## O tempo acabou: ninguém mais entra e quem está de pé larga tudo e foge, sem pagar. Corpos e lacaios ficam.
func _acabar_onda() -> void:
	quedas_por_onda.append(quedas)
	_dispersar()
	fase = Fase.RESPIRO
	_respiro = float(_r["fim_de_onda_s"])
	_ganhar(int(_r["almas"]["onda"]) + int(soma("onda_almas")), luta.heroi_perto(centro).global_position)
	_heroi().ondas["partida"] = {"degrau": degrau, "onda": onda, "almas": almas}
	(luta.heroi_perto(centro) as Frade).descansar_da_onda(float(_r["fim_de_onda_vida_pct"]), int(_r["fim_de_onda_pocoes"]))
	Eventos.ondas_onda_acabou.emit(onda, rendeu, centro)


func _dispersar() -> void:
	for b in chamados:
		for c in b.vivos.duplicate():
			c.fugir(float(_r["foge_s"]))
		b.vivos.clear()
		b.dar_por_vencido()
	chamados.clear()
	_do_chefe = null
	luta.elites.limpar()


# --- a escolha ---

## Uma de Brasas, uma de ajuda e outra qualquer; acabadas as de um tipo, as que houver. Nenhuma volta.
func sortear_ofertas(sorte := luta.sorte) -> Array[String]:
	var livres: Array = (_r["ofertas"] as Dictionary).keys().filter(func(o: String) -> bool: return o not in ofertas)
	var saida: Array[String] = []
	for tipo: String in ["almas", "ajuda", ""]:
		var podem := livres.filter(func(o: String) -> bool: return o not in saida and (tipo == "" or _r["ofertas"][o]["tipo"] == tipo))
		if not podem.is_empty():
			saida.append(podem[sorte.randi() % podem.size()])
	while saida.size() < mini(int(_r["ofertas_na_mesa"]), livres.size()):
		var sobram := livres.filter(func(o: String) -> bool: return o not in saida)
		saida.append(sobram[sorte.randi() % sobram.size()])
	return saida


func _por_na_mesa() -> void:
	na_mesa = sortear_ofertas()
	fase = Fase.ESCOLHA
	Eventos.ondas_escolha.emit()


func escolher(i: int) -> void:
	if fase != Fase.ESCOLHA or i < 0 or i >= na_mesa.size():
		return
	var qual := na_mesa[i]
	na_mesa.clear()
	ofertas.append(qual)
	if _r["ofertas"][qual].get("enche_pocoes", false):
		(luta.heroi_perto(centro) as Frade).encher_pocoes()
	Eventos.ondas_oferta.emit(qual)
	_nova_onda()


# --- o fim ---

## Vencida, as Brasas ficam todas; de outro modo, `caiu_parte`. A partida passa a dever os baús.
func acabar_partida(como: String) -> void:
	if not andando():
		return
	largar()
	if como != "venceu":
		almas = _o_que_fica(almas)
	fase = Fase.BAUS
	var h := _heroi()
	h.recordes["ondas_almas"] = maxi(int(h.recordes.get("ondas_almas", 0)), ganhas)
	var abriu := quantos_abre() if como == "venceu" else 0
	if como == "venceu":
		h.recordes["ondas_degrau"] = maxi(int(h.recordes.get("ondas_degrau", 0)), degrau)
		h.ondas["degrau_aberto"] = degrau_aberto() + abriu
	h.ondas["partida"] = {"degrau": degrau, "onda": onda, "almas": almas, "baus": true, "venceu": como == "venceu", "abertos": [], "abriu": abriu, "chefe_s": ceili(chefe_s)}
	Eventos.ondas_acabaram.emit(como)


func _o_que_fica(quantas_almas: int) -> int:
	return floori(quantas_almas * float(_r["caiu_parte"]))


## Ninguém fica e nada do que marcaram no chão; as Brasas não se tocam.
func largar() -> void:
	for b in chamados:
		b.dormir_de_novo()
	chamados.clear()
	_do_chefe = null
	luta.elites.limpar()
	fora_s = 0.0
	estado = Estado.LIVRE
	if fase != Fase.BAUS:
		fase = Fase.FORA


## Ao abrir o jogo: quem o fechou no meio recebe como quem caiu; quem já estava nos baús, o que lá restava.
func retomar() -> void:
	var p: Dictionary = _heroi().ondas["partida"]
	if p.is_empty():
		return
	if not p.get("baus", false):
		ganhas = int(p["almas"])
		p.merge({"almas": _o_que_fica(int(p["almas"])), "baus": true, "venceu": false, "abertos": []}, true)
		_heroi().recordes["ondas_almas"] = maxi(int(_heroi().recordes.get("ondas_almas", 0)), ganhas)
	degrau = int(p["degrau"])
	onda = int(p["onda"])
	almas = int(p["almas"])
	fase = Fase.BAUS


# --- os baús ---

func deve() -> bool:
	return fase == Fase.BAUS


func venceu() -> bool:
	return bool((_heroi().ondas["partida"] as Dictionary).get("venceu", false))


## "" = pode abrir; senão, porquê, em poucas palavras.
func falta_para_o_bau(qual: String) -> String:
	var b: Dictionary = _r["baus"][qual]
	if b.get("so_vencendo", false) and not venceu():
		return "Só abre para quem vence o chefe"
	if b.get("um_por_partida", false) and qual in ((_heroi().ondas["partida"] as Dictionary).get("abertos", []) as Array):
		return "Já abriu o desta partida"
	return "Faltam %d Brasas" % (int(b["almas"]) - almas) if almas < int(b["almas"]) else ""


## Paga o baú. O que ele dá é com quem chama, no mesmo instante: o save leva os dois ou nenhum.
func pagar_o_bau(qual: String) -> bool:
	if not deve() or falta_para_o_bau(qual) != "":
		return false
	almas -= int(_r["baus"][qual]["almas"])
	var p: Dictionary = _heroi().ondas["partida"]
	p["almas"] = almas
	(p["abertos"] as Array).append(qual)
	Eventos.almas_mudaram.emit(almas, 0, centro)
	return true


## Fecha a conta e devolve o ouro do que sobrou.
func fechar_a_conta() -> int:
	if not deve():
		return 0
	var ouro := almas * int(_r["sobra_ouro"])
	almas = 0
	fase = Fase.FORA
	_heroi().ondas["partida"] = {}
	return ouro
