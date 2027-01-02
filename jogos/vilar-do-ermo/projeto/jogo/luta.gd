class_name Luta
extends Palco
## As regras da luta que valem em qualquer lugar: corpos, exército, habilidades e o espaço entre
## as pessoas. Não sabe de grupos, tranqueiras nem vitória: isso é da `Partida` (fase da ponte) ou de
## quem cuidar do mundo. Quem herda chama `passo_da_luta(delta)` a cada passo de física.

## Os poderes das elites de bando e o chão que elas marcam.
var elites := Elites.new(self)
var _escolhas: Dictionary = Dados.tabela("combate")["escolhas"]
var _exercito: Dictionary = Dados.tabela("rpg")["exercito"]
var _do_exercito: Dictionary = Dados.tabela("regras")["exercito"]
## O dano de agora vem do estouro, e não da lâmina de um lacaio.
var estourando := false
## Quanto vale, sem crítico, o estouro que está a acontecer; e quem estourou: {onde, elite}.
var _dano_do_estouro := 0
var _estalado: Dictionary = {}
## Como se ergueu o corpo de agora, para os efeitos: "sozinho" ou "".
var _ergueu_com := ""
## Quanto dois lacaios se afastam um do outro: no mundo é menos, para caber em beco.
var entre_lacaios: float = Dados.tabela("regras")["separacao"]["mesma_equipe"]


## Mais um herói na luta: o registro dele aprende a mexer nela. O deste aparelho entra sozinho.
func receber_comando(c: Comando) -> void:
	if c not in comandos:
		comandos.append(c)
	var i := comandos.find(c)  # pelo número, e não por ele: guardado no próprio registro, nunca sairia da memória
	var r := c.heroi.registro
	r.ensinar("mana", func(p: Dictionary, _x: Dictionary) -> void: _mana_de_efeito(p, comandos[i]))
	r.ensinar("recarga", func(p: Dictionary, _x: Dictionary) -> void: (comandos[i].quem as Frade).devolver_recarga(p["de"], float(p.get("volta_pct", 0.0)), float(p.get("menos_s", 0.0))))
	r.ensinar("marca", func(p: Dictionary, x: Dictionary) -> void: (x["alvo"] as Campones).marcar(float(p["pct"]), float(p["por_s"])))
	r.ensinar("gira", func(p: Dictionary, _x: Dictionary) -> void: (comandos[i].quem as Frade).girar_agora(p))
	r.ensinar("critico_certo", func(p: Dictionary, _x: Dictionary) -> void: (comandos[i].quem as Frade).acertar_em_cheio(float(p.get("mais_depressa_pct", 0.0))))
	r.ensinar("erguer", func(p: Dictionary, x: Dictionary) -> void: _erguer_de_efeito(p, x, comandos[i]))
	r.ensinar("lento", func(p: Dictionary, x: Dictionary) -> void: _lento_de_efeito(p, x, comandos[i]))
	r.ensinar("puxa", func(p: Dictionary, x: Dictionary) -> void: _puxar(float(p["m"]), x.get("pegos", []), comandos[i].quem))
	r.ensinar("tropeca", func(p: Dictionary, x: Dictionary) -> void: _tropecar_em_volta(float(p["raio"]), x))
	r.ensinar("queima", func(p: Dictionary, _x: Dictionary) -> void: _deixar_a_arder(p, comandos[i]))
	r.ensinar("animo", func(p: Dictionary, _x: Dictionary) -> void: comandos[i].animar(float(p["pct"]), float(p["por_s"])))
	r.ensinar("afia", func(p: Dictionary, _x: Dictionary) -> void: comandos[i].afiar(p))
	r.ensinar("elite", func(p: Dictionary, x: Dictionary) -> void: _promover(x["quem"], float(p["por_s"]), comandos[i]))
	r.ensinar("velas", func(p: Dictionary, _x: Dictionary) -> void: (comandos[i].quem as Frade).por_velas(int(p["fica"])))
	r.ensinar("estouro", func(p: Dictionary, x: Dictionary) -> void: _estouro_de_efeito(p, x, comandos[i]))


## Golpe em volta de um ponto, nascido de um efeito. Leva parte do dano dele.
func _estouro_de_efeito(p: Dictionary, x: Dictionary, de: Comando) -> void:
	var onde: Vector3 = x.get("onde", de.quem.global_position)
	if not de.pode_estourar():
		return
	Eventos.lacaio_estourou.emit(onde, float(p["raio"]))
	for c: Campones in camponeses.duplicate():
		if c.na_luta() and c.global_position.distance_to(onde) <= float(p["raio"]):
			c.apanhar(maxi(roundi(float(x.get("dano", de.heroi.dano())) * float(p["dano_parte"])), 1), de.quem, p.get("elemento", ""), "estouro")


## O gelo de quem caiu passa aos vizinhos, com a força do Sopro dele.
func _lento_de_efeito(p: Dictionary, x: Dictionary, de: Comando) -> void:
	var pct := float((de.quem as Frade).regra_de("sopro")["lentidao_pct"])
	for c: Campones in _em_volta_de(x["onde"], float(p["raio"]), x.get("alvo")):
		c.por_estado("lentidao", 0, de.quem, float(p["por_s"]), pct)


## Traz para ele, sem encostar.
func _puxar(metros: float, quem: Array, para: Lutador) -> void:
	for c: Campones in quem:
		if is_instance_valid(c) and c.vivo():
			var d := para.global_position - c.global_position
			d.y = 0.0
			c.empurrar(d.normalized() * minf(metros * float(c.ficha["empurrao"]), maxf(d.length() - 1.2, 0.0)))


func _tropecar_em_volta(raio: float, x: Dictionary) -> void:
	for c: Campones in _em_volta_de(x["onde"], raio, x.get("alvo")):
		c.levar_a_carga()


func em_volta_de(onde: Vector3, raio: float, menos: Variant = null) -> Array[Campones]:
	return _em_volta_de(onde, raio, menos)


## Quem luta a até `raio` de um ponto, menos um.
func _em_volta_de(onde: Vector3, raio: float, menos: Variant = null) -> Array[Campones]:
	var saida: Array[Campones] = []
	for c: Campones in camponeses:
		if c != menos and c.na_luta() and Vector2(c.global_position.x - onde.x, c.global_position.z - onde.z).length() <= raio:
			saida.append(c)
	return saida


## Quem leva o dano todo de um estouro, sopro ou vela: os poucos mais perto do centro, e antes deles quem ele tem travado. Os outros levam
## uma parte, mas o estado, o tropeço e o puxão apanham todos. Devolve quem está fora da conta: {pessoa: a parte que leva}.
func _na_beira(pegos: Array, onde: Vector3, com: String, de: Comando, mais := 0) -> Dictionary:
	var a: Dictionary = Arvore.regras()["area"]
	var cabem := int(a["cheia_ate"]) + mais
	var beira := {}
	if com not in a["vale_em"] or pegos.size() <= cabem:
		return beira
	var ordem := pegos.duplicate()
	ordem.sort_custom(func(p: Campones, q: Campones) -> bool: return p != q and (p == de.foco or q != de.foco and p.global_position.distance_squared_to(onde) < q.global_position.distance_squared_to(onde)))
	for c: Campones in ordem.slice(cabem):
		beira[c] = float(a["resto_vezes"])
	return beira


## Quem se ergueu da cova fica de elite por um tempo, se ainda há lugar para mais um.
func _promover(l: Lacaio, segundos: float, de: Comando) -> void:
	if not l.elite and pode_ter_elite(de.quem):
		l.de_elite_por(segundos)


## Mana de um efeito: um tanto certo, ou uma parte do que rende um corpo aqui perto, que se desfaz.
func _mana_de_efeito(p: Dictionary, de: Comando) -> void:
	var f := de.quem as Frade
	if not p.has("em_volta_m"):
		f.devolver_mana(float(p.get("quanto", p.get("ganha", 0.0))))
		return
	var corpo := corpo_perto(f.global_position, float(p["em_volta_m"]))
	if corpo:
		_desfazer_em_mana(corpo, de, float(p["rende_parte"]))


## Um efeito ergue alguém: o que ele acabou de estalar, daqui a pouco, ou o corpo mais perto de quem se ergueu, já.
func _erguer_de_efeito(p: Dictionary, x: Dictionary, de: Comando) -> void:
	if p["quem"] == "o_estalado":
		if not _estalado.is_empty() and _estalado["ergue"]:
			_a_erguer.append({"falta": float(p["em_s"]), "de": de, "corpo": null, "onde": _estalado["onde"], "vida": 1.0, "elite": _estalado["elite"]})
		return
	var corpo := corpo_perto(x["onde"], float(p["raio"]), true)
	if corpo == null or contas(de.quem) >= de.contas_maximas:
		return
	var l := nascer_lacaio(corpo.position, de.quem.global_position, corpo.elite, de.quem) as Lacaio
	confirmar_lacaio(l, corpo)
	l.vida = maxi(roundi(l.vida_maxima * float(p["vida_parte"])), 1)


func _enter_tree() -> void:
	receber_comando(meu)


## O que uma habilidade ainda vai fazer daqui a pouco: {falta, de, golpe, faz}. Acaba com quem a lançou.
var _daqui_a_pouco: Array[Dictionary] = []


func _mais_tarde(segundos: float, de: Comando, faz: Callable) -> void:
	_daqui_a_pouco.append({"falta": segundos, "de": de, "golpe": de.golpe, "faz": faz})


func _passo_do_que_vem(delta: float) -> void:
	for a: Dictionary in _daqui_a_pouco.duplicate():
		a["falta"] = float(a["falta"]) - delta
		if float(a["falta"]) > 0.0:
			continue
		_daqui_a_pouco.erase(a)
		var de: Comando = a["de"]
		if de.quem.vivo() and not acabou():
			de.golpe = a["golpe"]
			(a["faz"] as Callable).call()


## Lugares guardados para quem vai sair de uma emboscada: quem dorme não os toma.
var vagas_reservadas := 0
## O que o botão do Estalar mostra. -1 = ainda não disse nada.
var _a_mao := -1


func passo_da_luta(delta: float) -> void:
	na_luta_agora = 0
	for c in camponeses:
		if c.na_luta():
			na_luta_agora += 1
	var da_vez := Dados.tabela("horda")["vez"] as Dictionary
	de_longe = Vez.por_vivos(da_vez["de_longe"], na_luta_agora) + miram_a_mais()
	vez.grandes = Vez.por_vivos(da_vez["grandes"], na_luta_agora)
	for c in comandos:
		c.passo(delta)
		_passo_dos_corpos(c)
		_passo_das_trevas(c, delta)
		_passo_das_velas(c, delta)
		_passo_das_brasas(c, delta)
		_passo_da_ordem(c)
		c.quem.max_atacantes = maxi(int(_exercito["sem_lacaio"]["atacantes_no_venancio"]), Vez.no_heroi(na_luta_agora)) if sem_exercito() \
			else Vez.no_heroi(na_luta_agora)
		c.quem.max_atacantes += int(medida()["atacantes_a_mais"]) + atacam_a_mais()
	_passo_do_que_vem(delta)
	_passo_das_correntes(delta)
	elites.passo(delta)
	_goles_do_chefe()
	_contar_corpos_a_mao()
	_passo_da_terra(delta)
	_separar(delta)


func _contar_corpos_a_mao() -> void:
	var ate := float((frade as Frade).comando.heroi.habilidades()["estalar"]["corpo_a_ate_m"])
	var n := corpos.filter(func(o: Corpo) -> bool: return o.usavel() and o.position.distance_to(frade.position) <= ate).size()
	if n != _a_mao:
		_a_mao = n
		Eventos.corpos_a_mao.emit(n)


## De tempo em tempo o corpo mais perto se ergue sozinho, enquanto houver lugar. A Procissão faz isso mais depressa.
## Com o exército cheio, passar por cima de um corpo recolhe a mana dele.
func _passo_dos_corpos(c: Comando) -> void:
	var procissao := c.heroi.muda("voto_procissao")
	if Frade.corpo_no_botao() and procissao.is_empty() or not c.quem.vivo() or acabou():
		return
	var s: Dictionary = regras["erguer"]["sozinho"]
	var de_pe := contas(c.quem)
	if de_pe >= c.contas_maximas and not tem_emprestado(c.quem):
		_recolher_por_cima(c, float(s["por_cima_m"]))
		return
	if de_pe >= int(c.heroi.muda("voto_pira").get("contas_ate", c.contas_maximas + 1)):
		return
	var ate := float(s["raio_m"])
	for p in c.heroi.registro.valem("muda"):
		if p["campo"] == "ergue_raio_m":
			ate = maxf(ate, float(p["valor"]))
	var corpo := corpo_perto(c.quem.global_position, ate, true)
	if corpo and c.pode("ergue", float(procissao.get("ergue_a_cada_s", s["a_cada_s"])) * espera_vezes()):
		_ergueu_com = "sozinho"
		confirmar_lacaio(nascer_lacaio(corpo.position, c.quem.global_position, corpo.elite, c.quem), corpo)


func _recolher_por_cima(c: Comando, ate: float) -> void:
	var f := c.quem as Frade
	if f.mana >= f.mana_maxima or corpos.is_empty():
		return
	var corpo := corpo_perto(f.global_position, ate)
	if corpo:
		_desfazer_em_mana(corpo, c, 1.0)
	c.heroi.registro.aconteceu("corpo_virou_mana", {"onde": f.global_position})


func _desfazer_em_mana(corpo: Corpo, c: Comando, parte: float) -> void:
	var f := c.quem as Frade
	var ganho := f.devolver_mana(mana_de(corpo, f) * parte)
	corpo.afundar(float(regras["colher"]["corpo_afunda_s"]))
	c.heroi.registro.aconteceu("colheu", {"onde": corpo.global_position})
	Eventos.corpo_recolhido.emit(corpo.global_position, ganho)


## Chefe ferido devolve um gole de cada vez que passa de uma marca.
func _goles_do_chefe() -> void:
	var marcas: Array = regras["vida"]["pocao"]["chefe_com_vida"]
	for c: Campones in camponeses:
		if c.ficha.get("chefe", false) and c.goles_dados < marcas.size() and c.vida <= c.vida_maxima * float(marcas[c.goles_dados]):
			c.goles_dados += 1
			for h in herois():
				(h as Frade).ganhar_pocoes(1)


## O que a terra ainda deve: a cova que ergue o seu corpo e o lacaio teimoso que volta.
var _a_erguer: Array[Dictionary] = []


func _passo_da_terra(delta: float) -> void:
	for e: Dictionary in _a_erguer.duplicate():
		e["falta"] = float(e["falta"]) - delta
		if float(e["falta"]) > 0.0:
			continue
		_a_erguer.erase(e)
		var c: Comando = e["de"]
		var corpo: Variant = e["corpo"]
		var cheio := contas(c.quem) >= c.contas_maximas
		var passa := float(e.get("fora_do_limite_s", 0.0))
		if not c.quem.vivo() or cheio and passa <= 0.0:
			continue
		if is_instance_valid(corpo):
			if (corpo as Corpo).usavel():
				var dela := nascer_lacaio((corpo as Corpo).position, c.quem.global_position, false, c.quem) as Lacaio
				if cheio and not tem_emprestado(c.quem):
					dela.dura = passa
				confirmar_lacaio(dela, corpo)
				c.valeu("cova_que_ergue")
		elif float(e["vida"]) > 0.0:
			var l := nascer_lacaio(e["onde"], c.quem.global_position, e["elite"], c.quem) as Lacaio
			l.vida = maxi(roundi(l.vida_maxima * float(e["vida"])), 1)
			lacaios.append(l)
			Eventos.contas_mudaram.emit(contas())
			Eventos.lacaio_erguido.emit(l.global_position)


## Levantam outra vez: de tempo em tempo, quem cai lutando volta com parte da vida.
func lacaio_morreu(l: Lutador) -> void:
	var c := comando_de(l)
	var e := c.heroi.muda("erguer_teimosos")
	if e.is_empty() or (l as Lacaio).dura != INF or (l as Lacaio).emprestado:
		return
	if c.pode("teimosos", float(e["a_cada_s"])):
		_a_erguer.append({"falta": float(e["volta_s"]), "de": c, "corpo": null, "onde": Vector3(l.position.x, 0, l.position.z), "vida": float(e["volta_vida_pct"]) / 100.0, "elite": (l as Lacaio).elite})


func receber_campones(c: Lutador) -> void:
	super(c)
	if (c as Campones).ficha.get("chefe", false):
		Eventos.chefe_chegou.emit(c)
	elif not (c as Campones).poderes.is_empty():
		Eventos.elite_chegou.emit(c)


# --- exército ---

func definir_contas(n: int) -> void:
	contas_maximas = n
	Eventos.contas_maximas.emit(n)


func queda_na_vila(c: Lutador) -> void:
	quedas += 1
	camponeses.erase(c)
	elites.caiu(c as Campones)
	# quem ergueu o lacaio é quem recebe
	var de := comando_de(c.ultimo_golpe_de if is_instance_valid(c.ultimo_golpe_de) else null)
	c.caiu_por = de
	de.trevas.caiu_um()
	for quem_manda in comandos:
		quem_manda.caiu_na_ordem()
		(quem_manda.quem as Frade).viu_cair(c.global_position)
	if de.cabe_no_golpe("ao_abater", 1.0) > 0.0:  # vinte quedas num golpe não disparam vinte efeitos
		de.heroi.registro.aconteceu("inimigo_caiu", {"com": "golpe" if c.ultimo_com == "golpe_em_volta" else c.ultimo_com, "alvo": c, "onde": c.global_position, "estava": c.estava_ao_cair}.merged({"dano": _dano_do_estouro} if c.ultimo_com == "estalar" else {}))
	if de.quem.vivo() and not c.sem_premio:
		_pagar_a_queda(c, de)
	for outro: Campones in camponeses:
		outro.ver_queda(c.global_position)


## O que uma queda devolve: mana, por linha de peça ou passiva, e um gole se era de elite.
func _pagar_a_queda(c: Campones, de: Comando) -> void:
	var f := de.quem as Frade
	if c.de_elite():
		f.ganhar_pocoes(int(regras["vida"]["pocao"]["por_elite"]))
	var quanto := de.heroi.soma("mana_por_abate")
	if c.ultimo_golpe_de is Lacaio:
		quanto += de.heroi.dos_caminhos("mana_por_queda_deles") + de.heroi.soma("mana_por_queda_deles")
		f.curar_dos_mortos()
	var mana := f.devolver_mana(quanto)
	if mana > 0:
		Eventos.abate_deu_mana.emit(c.global_position, mana)


func virar_corpo(l: Lutador) -> void:
	var c := l as Campones
	_abrir_lugar_no_chao()
	var corpo := Corpo.de(c, c.tipo)
	corpo.elite = c.de_elite()
	_por_no_chao(corpo)


func _por_no_chao(corpo: Corpo) -> void:
	corpo.sumiu.connect(func(qual: Corpo) -> void: corpos.erase(qual))
	corpos.append(corpo)
	add_child(corpo)


## Um corpo novo tira o lugar do mais velho quando o chão está cheio.
func _abrir_lugar_no_chao() -> void:
	var no_chao := corpos.filter(func(o: Corpo) -> bool: return not o.em_uso)
	# cada lacaio além das contas (cortejo) tira o lugar de um corpo: o total de figuras em cena não passa do teto
	var cabem := maxi(int(regras["limites"]["corpos_no_chao"]) - maxi(contas() - int(regras["limites"]["lacaios_vivos"]), 0), 1)
	for i in mini(corpos.size() - cabem + 1, no_chao.size()):
		(no_chao[i] as Corpo).afundar()


# --- a terra dá ---

## A Puxada: arrasta para a cova quem está em volta e deixa ali um corpo que ninguém derrubou. Com Duas covas, a mesma puxa outra vez.
func abrir_cova(onde: Vector3, regra: Dictionary, de: Lutador = null) -> void:
	var c := comando_de(de)
	_cova_puxa(onde, regra, c, 0)
	if regra.has("outra_em_s"):
		_mais_tarde(float(regra["outra_em_s"]), c, _cova_puxa.bind(onde, regra, c, 1))


func _cova_puxa(onde: Vector3, regra: Dictionary, c: Comando, vez_dela: int) -> void:
	var lado := Vector3(vez_dela * 1.3 - 0.65, 0, 0) if int(regra["corpos"]) > 1 else Vector3.ZERO
	var corpo := _corpo_antigo(terreno.limitar(onde, onde + lado, 0.3) if terreno else onde + lado, c)
	corpo.da_cova = true
	corpo.forca_pct = float(regra.get("forca_pct", 0.0))
	if regra.has("ergue_em_s"):
		_a_erguer.append({"falta": float(regra["ergue_em_s"]), "de": c, "corpo": corpo, "vida": 0.0, "fora_do_limite_s": float(regra["fora_do_limite_s"])})
	var vieram := _puxar_para(onde, regra)
	for alvo in vieram:
		if regra.has("prende_s"):
			alvo.por_estado("atordoamento", 0, c.quem, float(regra["prende_s"]))
		if regra.has("lentidao_pct"):
			alvo.por_estado("lentidao", 0, c.quem, float(regra["lentidao_s"]), float(regra["lentidao_pct"]))
		if regra.has("marca_pct"):
			alvo.ceder(float(regra["marca_pct"]), float(regra["por_s"]))
	if vez_dela == 1:
		c.valeu("cova_de_dois")
	elif regra.has("dano_ao_puxar") and not vieram.is_empty():
		_mais_tarde(float(_escolhas["puxao_chega_s"]), c, _ferir_os_puxados.bind(vieram, onde, regra, c))


func _ferir_os_puxados(vieram: Array[Campones], onde: Vector3, regra: Dictionary, c: Comando) -> void:
	var pegos: Array = vieram.filter(func(q: Variant) -> bool: return is_instance_valid(q) and (q as Campones).na_luta())
	var beira := _na_beira(pegos, onde, "cova_longe", c)
	(c.quem as Frade).ferir_a_todos(pegos, func(alvo: Campones, saiu: bool) -> int: return c.habilidade_em(alvo, float(regra["dano_ao_puxar"]) * float(beira.get(alvo, 1.0)), saiu),
		"", regra["id"], c.critico.sai(c.heroi.chance_de_critico()))
	c.valeu("cova_longe")


## Chefe não se mexe; gente pesada e elite vêm só parte do caminho. Devolve quem veio.
func _puxar_para(onde: Vector3, regra: Dictionary) -> Array[Campones]:
	var vieram: Array[Campones] = []
	for alvo in _em_volta_de(onde, float(regra["puxa_m"])):
		if alvo.ficha.get("chefe", false):
			continue
		var d := onde - alvo.global_position
		d.y = 0.0
		var pesado := alvo.de_elite() or float(alvo.ficha["empurrao"]) <= float(regra["pesado_e_empurrao_ate"])
		alvo.empurrar(d.normalized() * maxf(d.length() - float(regra["puxada_para_a_m"]), 0.0) * (float(regra["pesado_vem_vezes"]) if pesado else 1.0))
		vieram.append(alvo)
	Eventos.cova_puxou.emit(onde, float(regra["puxa_m"]))
	return vieram


func desenterrar(onde: Vector3, de: Lutador) -> bool:
	var c := comando_de(de)
	if not c.pode("corpo_criado", 1.0 / float(Dados.tabela("combate")["por_segundo"]["corpos_criados"])):
		return false
	_corpo_antigo(terreno.limitar(c.quem.position, onde, 0.3) if terreno else onde, c)
	return true


## Uma campa abre-se sem ninguém a chamar, e o corpo é de quem o usar.
func abrir_campa(onde: Vector3, para: Lutador) -> void:
	_corpo_antigo(terreno.limitar(onde, onde, 0.3) if terreno else onde, comando_de(para))


func _corpo_antigo(onde: Vector3, c: Comando) -> Corpo:
	_abrir_lugar_no_chao()
	var corpo := Corpo.da_terra(self, onde)
	_por_no_chao(corpo)
	Eventos.cova_abriu.emit(corpo.position)
	return corpo


## A lasca de osso: sai da ponta do cajado, corre em linha e atravessa alguns.
func lancar_estilhaco(de: Lutador, regra: Dictionary, critico: bool, virada := 0.0) -> void:
	var l := Estilhaco.novo(self, de as Frade, regra, critico)
	if virada != 0.0:
		l.em_leque(virada, [] as Array[Lutador])
	add_child(l)
	Eventos.estilhaco_saiu.emit(l)


func atirar_bola(de: Lutador, golpe: Dictionary, vezes: float, critico: bool) -> void:
	var b := BolaDoCajado.atirar(self, de as Frade, golpe, vezes, critico)
	add_child(b)
	Eventos.bola_saiu.emit((de as Frade).ponto("cajado"), b.cor)
	b.sair()


func atirar_da_varinha(de: Lutador, golpe: Dictionary, vezes: float, critico: bool, forte: bool) -> void:
	var t := TiroDaVarinha.novo(self, de as Frade, golpe, vezes, critico, forte)
	add_child(t)
	Eventos.tiro_saiu.emit((de as Frade).ponto("cajado"), forte, t.cor)
	t.sair()


func lancar_lamina(de: Lutador, regra: Dictionary, vezes: float, critico: bool, leque := {}) -> void:
	var l := LaminaFria.nova(self, de as Frade, regra, vezes, critico)
	if not leque.is_empty():
		l.em_leque(leque["virada"], leque["ja"])
	add_child(l)
	Eventos.lamina_saiu.emit(l)


## Começa a sair da terra; só vira lacaio de verdade em `confirmar_lacaio`. `de` = o herói que o ergue.
func nascer_lacaio(onde: Vector3, olhando: Vector3, elite := false, de: Lutador = null) -> Lutador:
	var l := _novo_lacaio(onde, elite and pode_ter_elite(de), comando_de(de))
	add_child(l)
	l.olhar_para(olhando)
	return l


func _novo_lacaio(onde: Vector3, elite: bool, de: Comando) -> Lacaio:
	return Lacaio.novo(self, onde, elite, de)


func pode_ter_elite(de: Lutador = null) -> bool:
	return lacaios_de(comando_de(de).quem).filter(func(l: Lacaio) -> bool: return l.elite).size() < int(_exercito["lacaio_de_elite"]["maximo"])


## Contas cheias: o emprestado de menos vida dá o lugar e afunda. Devolve se havia um.
func dispensar_emprestado(de: Lutador = null) -> bool:
	var fora: Lacaio = null
	for l: Lacaio in lacaios_de(comando_de(de).quem):
		if l.emprestado and l.pronto and (fora == null or l.vida < fora.vida):
			fora = l
	if fora == null:
		return false
	perder_lacaio(fora)
	fora.remove_from_group(Lutador.GRUPO)
	fora.desistir(0.6)
	return true


func tem_emprestado(de: Lutador = null) -> bool:
	return lacaios_de(comando_de(de).quem).any(func(l: Lacaio) -> bool: return l.emprestado and l.pronto)


func confirmar_lacaio(l: Lutador, corpo: Corpo) -> void:
	var de := comando_de(l)
	if contas(de.quem) >= de.contas_maximas and (l as Lacaio).dura == INF:
		dispensar_emprestado(de.quem)
	lacaios.append(l)
	if corpo.forca_pct > 0.0:
		(l as Lacaio).da_cova_pct = corpo.forca_pct
		(l as Lacaio).aplicar_heroi()
	corpo.afundar()
	Eventos.contas_mudaram.emit(contas())
	Eventos.lacaio_erguido.emit(l.global_position)
	var como := _ergueu_com
	_ergueu_com = ""
	de.heroi.registro.aconteceu("ergueu", {"com": como, "onde": l.global_position, "quem": l, "estava": ["cova_antiga"] if corpo.da_cova else []})
	_espantar(l.global_position)


func perder_lacaio(l: Lutador) -> void:
	if l in lacaios:
		lacaios.erase(l)
		comando_de(l).heroi.registro.aconteceu("lacaio_caiu", {"onde": l.global_position if l.is_inside_tree() else l.position})
		Eventos.contas_mudaram.emit(contas())


func _espantar(onde: Vector3) -> void:
	var e: Dictionary = regras["erguer"]
	for c: Campones in camponeses:
		if c.global_position.distance_to(onde) <= float(e["espanto_raio"]):
			c.espantar(onde, float(e["espanto_s"]), float(e["espanto_intervalo_s"]))


# --- comandos ---

func mirar_em(alvo: Lutador, de: Lutador = null) -> void:
	comando_de(de).foco = alvo
	comando_de(de).foco_s = float(_do_exercito["foco_s"])


## Quem atira de longe é o alvo que importa: a ordem vai nele, sem pedir mira fina. Direcional para outro lado, vale o direcional.
func mira_da_ordem(alvo: Lutador, ponto: Vector3, de: Lutador = null) -> Dictionary:
	var quem := comando_de(de).quem
	var melhor: Campones = null
	for c: Campones in camponeses:
		if c.ficha.has("tiro") and c.na_luta() and c.distancia(quem) <= float(_do_exercito["ordem_na_flecha_ate"]) \
				and (quem.direcao == Vector3.ZERO or quem.direcao.dot(c.position - quem.position) > 0.0) \
				and (melhor == null or c.distancia(quem) < melhor.distancia(quem)):
			melhor = c
	return {"alvo": melhor, "ponto": melhor.position} if melhor else super(alvo, ponto, de)


func mandar_avancar(ponto: Vector3, alvo: Lutador, regra: Dictionary, de: Lutador = null) -> void:
	var c := comando_de(de)
	c.ordem = {"resta": regra["dura_s"], "ponto": ponto, "alvo": alvo, "raio": regra["raio"],
		"dano_pct": float(regra["dano_pct"]), "velocidade": regra["velocidade_vezes"], "habilidade": regra.get("id", ""),
		"carga": float(regra.get("primeiro_golpe_vezes", 0.0)), "vez": int(c.ordem["vez"]) + 1}
	for campo: String in ["lacaio_reducao_pct", "marca_pct", "vizinhos", "vizinho_parte", "provoca_s", "provoca_raio_m"]:
		if regra.has(campo):
			c.ordem[campo] = regra[campo]
	if regra.has("volta"):  # Roda: fecham-se em volta dele
		c.ordem.merge({"roda": true, "ponto": c.quem.global_position, "alvo": c.quem, "raio": regra["lento_no_raio"], "roda_reducao_pct": regra["roda_reducao_pct"]}, true)
		ponto = c.quem.global_position
	Eventos.exercito_avancou.emit(ponto, float(c.ordem["raio"]), float(regra["dura_s"]))


func _passo_da_ordem(c: Comando) -> void:
	if not c.avancando():
		return
	if c.ordem.has("marca_pct"):
		_marcar_na_ordem(c)
	if c.ordem.has("provoca_s"):
		_cercar_o_ponto(c)
	if c.ordem.has("roda"):  # quem entra na Roda fica lento enquanto ela dura
		for quem in _em_volta_de(c.quem.global_position, float(c.ordem["raio"])):
			if quem.estados.resta("lentidao") < 0.5:
				quem.por_estado("lentidao", 0, c.quem)


## A pessoa mais perto do ponto leva mais dos lacaios; se cai, a marca passa à mais perto dela.
func _marcar_na_ordem(c: Comando) -> void:
	var quem: Variant = c.ordem.get("marcado")
	if not is_instance_valid(quem) or not (quem as Campones).na_luta():
		quem = null
		var daqui: Vector3 = c.ordem.get("marcado_em", c.ordem["ponto"])
		for outro in _em_volta_de(daqui, float(c.ordem["raio"]) * 2.0):
			if quem == null or outro.global_position.distance_to(daqui) < (quem as Campones).global_position.distance_to(daqui):
				quem = outro
		c.ordem["marcado"] = quem
		if quem != null:
			c.valeu("avancar_marca")
	if quem != null:
		c.ordem["marcado_em"] = (quem as Campones).global_position
		(quem as Campones).marcar(float(c.ordem["marca_pct"]), 0.2)


## Cerco: quando o primeiro chega ao ponto, quem está ali só olha para os mortos.
func _cercar_o_ponto(c: Comando) -> void:
	if c.ordem.has("cercou"):
		return
	var alvo: Variant = c.ordem["alvo"]
	var ponto: Vector3 = (alvo as Lutador).global_position if is_instance_valid(alvo) and (alvo as Lutador).vivo() else c.ordem["ponto"]
	if not lacaios_de(c.quem).any(func(l: Lacaio) -> bool: return l.pronto and l.global_position.distance_to(ponto) <= float(_escolhas["chega_m"])):
		return
	c.ordem["cercou"] = true
	for quem in _em_volta_de(ponto, float(c.ordem["provoca_raio_m"])):
		quem.provocar(float(c.ordem["provoca_s"]))
		c.valeu("cerco")


## Um corpo no chão estoura no meio deles, e na Pira outro ali ao pé. Gasta os corpos.
func estalar_corpo(regra: Dictionary, de: Lutador = null) -> int:
	var com := comando_de(de)
	_estalado = {}
	if not com.pode_estourar():
		return 0
	var corpo := _corpo_que_estoura(float(regra["raio"]), com.quem.global_position, float(regra["corpo_a_ate_m"]))
	if corpo == null:
		return 0
	var onde := corpo.global_position
	_estalado = {"onde": Vector3(onde.x, 0, onde.z), "elite": corpo.elite, "ergue": corpo.ergue, "raio": float(regra["raio"])}
	corpo.afundar(0.1)
	var pegos := _estourar_em(onde, regra, com, 1.0)
	if regra.has("segundo_em_s") and com.pode_estourar():  # a mesma força, no mesmo ponto: quem saiu não leva
		_mais_tarde(float(regra["segundo_em_s"]), com, func() -> void:
			if not _estourar_em(onde, regra, com, 1.0).is_empty():
				com.valeu("estouro_duplo"))
	var pira := com.heroi.muda("voto_pira")
	var outro: Corpo = null if pira.is_empty() else _corpo_que_estoura(float(regra["raio"]), onde, float(pira["segundo_m"]))
	if outro and com.pode_estourar():
		outro.afundar(0.1)
		_estourar_em(outro.global_position, regra, com, float(pira["segundo_vezes"]))
		com.valeu("voto_pira")
	if regra.has("estalar_mana") and pegos.size() >= int(regra["estalar_mana"]["pegou"]):
		(com.quem as Frade).devolver_mana(float(regra["estalar_mana"]["mana"]))
		com.valeu("estalar_mana")
	if regra.has("ergue_a_cada_s") and _estalado["ergue"] and contas(com.quem) < com.contas_maximas and com.pode("estalar_corpo", float(regra["ergue_a_cada_s"])):
		_a_erguer.append({"falta": float(_escolhas["estalar_ergue_em_s"]), "de": com, "corpo": null, "onde": _estalado["onde"], "vida": 1.0, "elite": _estalado["elite"]})
		com.valeu("estalar_corpo")
	return pegos.size()


## O estouro. `parte` = quanto vale do dano dele.
func _estourar_em(onde: Vector3, regra: Dictionary, com: Comando, parte: float) -> Array[Lutador]:
	var raio := float(regra["raio"])
	Eventos.lacaio_estourou.emit(onde, raio)
	if regra["elemento"] == "fogo":
		Eventos.pira_acendeu.emit(onde, raio)
	var critico: bool = regra.get("critico_certo", false) or com.critico.sai(com.heroi.chance_de_critico())
	_dano_do_estouro = com.habilidade_em(null, float(regra["dano"]) * parte, false)
	abalar(onde, raio, float(regra["dano"]) * parte, com)
	var pegos: Array[Lutador] = []
	var da_vez: Array = camponeses.filter(func(c: Campones) -> bool: return c.na_luta() and c.global_position.distance_to(onde) <= raio)
	var beira := _na_beira(da_vez, onde, "estalar", com, int(regra.get("cheia_mais", 0)))
	estourando = true
	Conta.abrir()
	for c: Campones in da_vez:
		if c.na_luta():  # o gelo de um vizinho pode tê-lo derrubado neste mesmo estouro
			var fora := c.global_position - onde
			fora.y = 0.0
			c.empurrar(fora.normalized() * float(regra["empurra_m"]) * float(c.ficha["empurrao"]))
			pegos.append(c)
			var antes := c.antes_do_golpe()
			var elemento: String = regra.get("elemento", "")
			var saiu := com.critico_em(c, critico, "estalar")
			var forca := float(regra["dano"]) * parte * float(beira.get(c, 1.0)) * c.cede_vezes()
			if regra.has("centro_m") and fora.length() <= float(regra["centro_m"]):
				forca *= float(regra["centro_dano_vezes"])
				com.valeu("estouro_seco")
			_estado_inteiro(com, beira, c)
			if c.apanhar(com.habilidade_em(c, forca, saiu, elemento), com.quem, elemento, regra.get("id", "")):
				(com.quem as Frade).roubar_vida(int(antes["vida"]) - c.vida, c.global_position)
				if saiu:
					Eventos.critico.emit(c)
				depois_do_golpe(c, antes, com, com.quem, elemento, "estalar", saiu)
				if regra.has("prende_s"):
					c.por_estado("atordoamento", 0, com.quem, float(regra["prende_s"]))
			com.no_estado = {}
	Conta.largar()
	estourando = false
	estouro_pegou(pegos, float(regra.get("linha_nao_reabre_s", 0.0)))
	return pegos


## Quem está na beira leva parte do golpe, mas a chama e a ferida que ele deixa são as do golpe inteiro.
static func _estado_inteiro(com: Comando, beira: Dictionary, c: Campones) -> void:
	var v := {"vezes": 1.0 / float(beira.get(c, 1.0))}
	com.no_estado = {"queimadura": v, "sangramento": v} if beira.has(c) else {}


## Entre os corpos ao alcance, o que pega mais gente; empate, o mais perto dela.
func _corpo_que_estoura(raio: float, de: Vector3, ate: float) -> Corpo:
	var melhor: Corpo = null
	var nota := -INF
	for corpo in corpos:
		if not corpo.usavel() or corpo.position.distance_to(de) > ate:
			continue
		var pega := 0
		var perto := 90.0
		for c: Campones in camponeses:
			if c.na_luta():
				var d := c.position.distance_to(corpo.position)
				perto = minf(perto, d)
				pega += 1 if d <= raio else 0
		if pega * 100.0 - perto > nota:
			nota = pega * 100.0 - perto
			melhor = corpo
	return melhor


func acender_trevas(regra: Dictionary, de: Lutador) -> void:
	comando_de(de).trevas.acender(regra, de)


func _passo_das_trevas(c: Comando, delta: float) -> void:
	if not c.trevas.ativas():
		return
	var vela := c.trevas.passo(delta)
	if vela.is_empty():
		return
	var onde := c.quem.global_position
	var ultima := not c.trevas.ativas()
	if ultima:
		Eventos.trevas_estrondo.emit(onde, float(vela["raio"]))
	else:
		Eventos.vela_apagou.emit(onde, c.trevas.acesas, float(vela["raio"]))
	_ferir_com_a_vela(c, vela)
	if c.trevas.regra.has("trevas_mana"):
		(c.quem as Frade).devolver_mana(float(c.trevas.regra["trevas_mana"]["mana"]))
		c.valeu("trevas_mana")
	if ultima:
		Eventos.trevas_acabaram.emit(true)
		(c.quem as Frade).recarregar_a_ultimate()


func _ferir_com_a_vela(de: Comando, vela: Dictionary) -> void:
	var f := de.quem as Frade
	var t := de.trevas
	de.novo_golpe()
	var elemento: String = t.regra["elemento"]
	abalar(f.global_position, float(vela["raio"]), float(vela["dano"]), de)
	var pegos := _em_volta_de(f.global_position, float(vela["raio"]))
	var beira := _na_beira(pegos, f.global_position, t.regra["id"], de, int(t.regra.get("cheia_mais", 0)))
	f.ferir_a_todos(pegos, func(c: Campones, saiu: bool) -> int:
		c.cabe = t.teto.cabe(c.get_instance_id(), c.vida_maxima, "chefe" if c.ficha.get("chefe", false) else ("forte" if c.de_elite() else ""))
		return de.habilidade_em(c, float(vela["dano"]) * float(beira.get(c, 1.0)), saiu, elemento),
	elemento, t.regra["id"], de.critico.sai(de.heroi.chance_de_critico()), func(c: Campones, tirou: int) -> void:
		c.cabe = -1
		t.teto.tirou(c.get_instance_id(), tirou)
		if vela["estado"] != "":
			c.por_estado(vela["estado"], 0, f))


# --- a Besta do Ossário ---

## Ergue-se à frente dele. Os lacaios de quem ela toma o lugar afundam, sem cair: voltam com ela desfeita.
func erguer_a_besta(regra: Dictionary, de: Lutador) -> void:
	var c := comando_de(de)
	var onde := de.global_position + de.global_basis.z * float(regras["besta"]["nasce_a_m"])
	var b := Besta.nova(self, regra, c, terreno.limitar(de.global_position, onde, float(regras["besta"]["raio_m"])) if terreno else onde)
	while contas(c.quem) > c.contas_maximas - b.lugares():
		var sai := _o_que_menos_faz_falta(c)
		b.guardados.append({"vida": float(sai.vida) / sai.vida_maxima, "elite": sai.elite and sai._elite_s == INF, "emprestado": sai.emprestado, "dura": sai.dura})
		recolher_calado(sai)
	c.besta = b
	b.rotation.y = de.rotation.y
	add_child(b)
	SombraSimples.vestir(b, float(regras["besta"]["sombra_vezes"]))
	Eventos.besta_ergueu.emit(de, b)
	Eventos.contas_mudaram.emit(contas())
	_espantar(b.position)


## O emprestado primeiro, depois o comum de menos vida; os de elite por fim.
func _o_que_menos_faz_falta(c: Comando) -> Lacaio:
	var melhor: Lacaio = null
	var nota := INF
	for l: Lacaio in lacaios_de(c.quem):
		var n := float(l.vida) - (10000.0 if l.dura != INF else 0.0) - (5000.0 if l.emprestado else 0.0) + (5000.0 if l.elite else 0.0)
		if n < nota:
			nota = n
			melhor = l
	return melhor


## Sai de cena sem ninguém dar por queda.
func recolher_calado(l: Lacaio) -> void:
	lacaios.erase(l)
	l.remove_from_group(Lutador.GRUPO)
	l.desistir(0.6)


func besta_pisou(b: Besta, centro: Vector3, qual: int) -> void:
	var de := b.comando
	var f := de.quem as Frade
	var r := b.regra
	de.novo_golpe()
	var pegos := _em_volta_de(centro, float(r["raio_m"]))
	abalar(centro, float(r["raio_m"]), float(r["dano"]), de)
	Eventos.besta_pisou.emit(centro, float(r["raio_m"]), b.punho(qual), pegos.size())
	if pegos.is_empty():
		return
	_ferir_com_a_besta(b, pegos, centro, float(r["dano"]))
	if b.pisadas == 1:
		if r.has("agarra_s"):  # antes do atordoamento: quem já está parado não se para outra vez
			_abracar(pegos, f, float(r["agarra_s"]))
		for c in pegos:
			c.por_estado(r["estado_do_primeiro"], 0, f)
	if r.has("besta_mana"):
		f.devolver_mana(float(r["besta_mana"]["mana"]))
		de.valeu("besta_mana")


func besta_rugiu(b: Besta) -> void:
	var r := b.regra
	for c in _em_volta_de(b.global_position, float(r["ruge_m"])):
		c.provocar(float(r["ruge_s"]), b)
	Eventos.besta_rugiu.emit(b, float(r["ruge_m"]), float(r["ruge_s"]))


## O de mais vida fica preso nos braços dela.
func _abracar(pegos: Array[Campones], f: Frade, segundos: float) -> void:
	var melhor: Campones = null
	for c in pegos:
		if c.vivo() and (melhor == null or c.vida > melhor.vida):
			melhor = c
	if melhor and melhor.por_estado("atordoamento", 0, f, segundos):
		f.comando.valeu("besta_que_abraca")


func _ferir_com_a_besta(b: Besta, pegos: Array[Campones], onde: Vector3, dano: float) -> void:
	var de := b.comando
	var com: String = b.regra["id"]
	var elemento: String = b.regra["elemento"]
	var beira := _na_beira(pegos, onde, com, de, int(b.regra.get("cheia_mais", 0)))
	(de.quem as Frade).ferir_a_todos(pegos, func(c: Campones, saiu: bool) -> int:
		c.cabe = b.teto.cabe(c.get_instance_id(), c.vida_maxima, "chefe" if c.ficha.get("chefe", false) else ("forte" if c.de_elite() else ""))
		return de.habilidade_em(c, dano * float(beira.get(c, 1.0)), saiu, elemento),
	elemento, com, de.critico.sai(de.heroi.chance_de_critico()), func(c: Campones, tirou: int) -> void:
		c.cabe = -1
		b.teto.tirou(c.get_instance_id(), tirou))


## Os lacaios saem da terra onde ela se desfez, com a vida que tinham, e a recarga começa.
func besta_caiu(b: Besta) -> void:
	var c := b.comando
	c.besta = null
	Eventos.besta_caiu.emit(b.global_position)
	(c.quem as Frade).recarregar_a_ultimate()
	if c.quem.vivo() and not acabou():
		for i in b.guardados.size():
			if contas(c.quem) < c.contas_maximas:
				_devolver(b.guardados[i], b.global_position + Vector3(1.3, 0, 0).rotated(Vector3.UP, TAU * i / b.guardados.size() + 0.6), c)
	Eventos.contas_mudaram.emit(contas())


func _devolver(g: Dictionary, onde: Vector3, c: Comando) -> void:
	var l := nascer_lacaio(terreno.limitar(c.quem.global_position, onde, 0.3) if terreno else onde, c.quem.global_position, g["elite"], c.quem) as Lacaio
	l.vida = maxi(roundi(l.vida_maxima * float(g["vida"])), 1)
	l.dura = float(g["dura"])
	if g["emprestado"]:
		l.emprestar()
	lacaios.append(l)


## Besta que desaba: a queda fere numa faixa à frente dela.
func besta_desabou(b: Besta) -> void:
	if not b.regra.has("queda_dano") or not b.dono.vivo():
		return
	var rumo := b.global_basis.z
	var comprida := float(b.regra["faixa_m"])
	var meia := float(b.regra["faixa_meia_m"])
	var pegos: Array[Campones] = []
	for c in _em_volta_de(b.global_position, comprida + meia):
		var v := c.global_position - b.global_position
		v.y = 0.0
		var frente := v.dot(rumo)
		if frente > -0.5 and frente <= comprida and (v - rumo * frente).length() <= meia:
			pegos.append(c)
	Eventos.besta_desabou.emit(b.global_position, b.global_position + rumo * comprida, meia)
	b.comando.novo_golpe()
	if not pegos.is_empty():
		_ferir_com_a_besta(b, pegos, b.global_position + rumo * comprida / 2.0, float(b.regra["queda_dano"]))
		b.comando.valeu("besta_que_desaba")


## Todo corpo em volta se ergue de uma vez. Quem passa das contas dura pouco.
func erguer_cortejo(regra: Dictionary, de: Lutador = null) -> void:
	var c := comando_de(de)
	var onde := c.quem.global_position
	var ergueu := 0
	for corpo: Corpo in corpos.duplicate():
		if ergueu >= int(regra.get("corpos_maximos", 99)):
			break
		if not corpo.usavel() or not corpo.ergue or corpo.global_position.distance_to(onde) > float(regra["raio"]):
			continue
		if contas(c.quem) >= c.contas_maximas + int(regra["extras_maximos"]) and not tem_emprestado(c.quem):
			break
		var l := nascer_lacaio(corpo.position, onde, corpo.elite, c.quem) as Lacaio
		if contas(c.quem) >= c.contas_maximas and not tem_emprestado(c.quem):
			l.dura = float(regra["extra_dura_s"])
			l.despede = regra.get("no_fim_estoura", {})
		l.vida_a_mais_pct = float(regra.get("vida_pct", 0.0))
		l.aplicar_heroi()
		confirmar_lacaio(l, corpo)
		ergueu += 1
	if regra.has("escudo_por_corpo_pct") and ergueu > 0:
		var escudo := c.quem.vida_maxima * minf(ergueu * float(regra["escudo_por_corpo_pct"]), float(regra["escudo_teto_pct"])) / 100.0
		(c.quem as Frade).ganhar_escudo(escudo, escudo, float(regra["por_s"]))
		c.valeu("cortejo_escudo")
	if regra.has("lacaio_dano_pct"):
		c.valeu("cortejo_de_guerra")
		c.animar(float(regra["lacaio_dano_pct"]), float(regra["por_s"]))
	Eventos.cortejo_erguido.emit(onde, float(regra["raio"]))


## Despedida: o que veio a mais acaba a estourar, com parte da força de um Estalar.
func despedir(l: Lacaio) -> void:
	var c := l.comando
	var onde := l.global_position
	var parte := float(l.despede["dano_parte"])
	l.estourar()
	c.valeu("despedida")
	if not c.pode_estourar():
		return
	var r := (c.quem as Frade).regra_de("estalar")
	Eventos.lacaio_estourou.emit(onde, float(r["raio"]))
	var pegos := _em_volta_de(onde, float(r["raio"]))
	var beira := _na_beira(pegos, onde, "despedida", c, int(r.get("cheia_mais", 0)))
	for alvo in pegos:
		alvo.apanhar(c.habilidade_em(alvo, float(r["dano"]) * parte * float(beira.get(alvo, 1.0)), false), c.quem, "", "estouro")


# --- frio ---

func soprar(regra: Dictionary, de: Lutador) -> Array[Campones]:
	var f := de as Frade
	var c := f.comando
	var pegos: Array[Campones] = []
	Eventos.sopro_saiu.emit(f, float(regra["alcance"]), float(regra["cone"]), regra["elemento"])
	for alvo in _em_volta_de(f.global_position, float(regra["alcance"])):
		if f.no_cone(alvo, float(regra["cone"])) and (terreno == null or f.distancia(alvo) < Frade.PERTO or terreno.em_reta(f.position, alvo.position)):
			pegos.append(alvo)
	var critico: bool = regra.get("critico_certo", false) or c.critico.sai(c.heroi.chance_de_critico())
	var lentos := pegos.filter(func(alvo: Campones) -> bool: return alvo.estados.esta("lentidao"))
	var beira := _na_beira(pegos, f.global_position, "sopro", c, int(regra.get("cheia_mais", 0)))
	var forca := func(alvo: Campones) -> float: return float(regra["dano"]) * (float(regra["perto_dano_vezes"]) if regra.has("perto_m") and f.distancia(alvo) <= float(regra["perto_m"]) else 1.0)
	var mais_gelo := float(regra.get("prende_mais_s", 0.0))
	var quanto := func(alvo: Campones, saiu: bool) -> int: return c.habilidade_em(alvo, float(forca.call(alvo)) * float(beira.get(alvo, 1.0)), saiu, regra["elemento"])
	var estado := func(alvo: Campones, _tirou: int) -> void:
		if regra["elemento"] == "fogo":  # Sopro de brasa: a chama é a do golpe inteiro
			alvo.por_estado("queimadura", roundi(c.habilidade_em(alvo, forca.call(alvo), false, "fogo") * (1.0 + float(regra.get("queimadura_pct", 0.0)) / 100.0)), f)
		elif regra.has("prende_s"):  # Geada
			alvo.por_estado("congelamento", 0, f, float(regra["prende_s"]) + mais_gelo)
		elif alvo not in lentos or not alvo.por_estado("congelamento", 0, f, float(Dados.tabela("elementos")["estados"]["congelamento"]["dura_s"]) + mais_gelo):
			alvo.por_estado("lentidao", 0, f, float(regra["lentidao_s"]) + float(regra.get("lentidao_mais_s", 0.0)), float(regra["lentidao_pct"]))
	f.ferir_a_todos(pegos, quanto, regra["elemento"], regra["id"], critico, estado)
	if regra.has("corpo_vira_mana"):
		_recolher_no_cone(f, regra)
	return pegos


## Sopro que recolhe: cada corpo à frente desfaz-se em mana.
func _recolher_no_cone(f: Frade, regra: Dictionary) -> void:
	for corpo: Corpo in corpos.duplicate():
		if corpo.usavel() and corpo.position.distance_to(f.position) <= float(regra["alcance"]) and f.no_cone(corpo, float(regra["cone"])):
			var ganho := f.devolver_mana(float(regra["corpo_vira_mana"]))
			f.comando.valeu("sopro_que_colhe")
			corpo.afundar(float(regras["colher"]["corpo_afunda_s"]))
			Eventos.corpo_recolhido.emit(corpo.global_position, ganho)


# --- velas ---

func por_vela(onde: Vector3, regra: Dictionary, de: Lutador) -> void:
	var c := comando_de(de)
	while c.velas.size() >= int(regra["maximo"]):  # a terceira tira a mais velha
		_tombar(c.velas[0], c)
	var v := VelaPosta.nova(Vector3(onde.x, 0, onde.z), regra, _o_mais_forte(de) if regra.has("presa_em") else null)
	v.golpe = c.golpe
	c.velas.append(v)
	Eventos.vela_cravada.emit(v)
	if regra.has("ao_cravar_m"):  # Vela acesa: queima logo quem está à volta
		_queimar_a_volta(c, v, "vela_acende", float(regra["dano"]) * float(regra["ao_cravar_vezes"]), float(regra["ao_cravar_m"]))
		Eventos.vela_acendeu.emit(v.onde(), float(regra["ao_cravar_m"]), regra["elemento"])


## O que uma vela faz de uma vez a todos em volta dela.
func _queimar_a_volta(c: Comando, v: VelaPosta, com: String, dano: float, raio: float) -> void:
	c.golpe = v.golpe
	var pegos := _em_volta_de(v.onde(), raio)
	var beira := _na_beira(pegos, v.onde(), com, c)
	for alvo in pegos:
		_estado_inteiro(c, beira, alvo)
		_chamuscar(c, alvo, v.regra, dano * float(beira.get(alvo, 1.0)))
		c.no_estado = {}
		c.valeu(com)


## O de elite primeiro; entre iguais, o de mais vida que ainda não leva nenhuma.
func _o_mais_forte(de: Lutador) -> Lacaio:
	var melhor: Lacaio = null
	var nota := -INF
	for l: Lacaio in lacaios_de(de):
		if not l.pronto:
			continue
		var n := l.vida + (1000.0 if l.elite else 0.0) - (5000.0 if comando_de(de).velas.any(func(v: VelaPosta) -> bool: return v.nas_costas == l) else 0.0)
		if n > nota:
			nota = n
			melhor = l
	return melhor


func _passo_das_velas(c: Comando, delta: float) -> void:
	for v: VelaPosta in c.velas.duplicate():
		var onde := v.onde()
		if v.caiu_quem_a_levava:  # passa ao mais forte que ficou; sem nenhum, crava-se ali
			v.caiu_quem_a_levava = false
			v.nas_costas = _o_mais_forte(c.quem)
		var ritmo := 1.0
		var mais := c.heroi.registro.fontes("vela_ritmo", {"corpo_a_m": _corpo_mais_perto_a(onde)})
		if not mais.is_empty():
			ritmo += Conta.soma(mais) / 100.0
		if v.passo(delta, ritmo):
			var alvos := _alvos_da_vela(onde, float(v.regra["raio_m"]), int(v.regra["pessoas"]))
			if alvos.is_empty():
				v.esperar()
			for alvo in alvos:
				v.atirou_ha = 0.0
				Eventos.vela_atirou.emit(onde, alvo.global_position, v.regra["elemento"])
				c.golpe = v.golpe
				_chamuscar(c, alvo, v.regra, float(v.regra["dano"]))
		if v.resta <= 0.0:
			_tombar(v, c)


func _chamuscar(c: Comando, alvo: Campones, regra: Dictionary, dano: float) -> void:
	var saiu := c.critico_em(alvo, c.critico.sai(c.heroi.chance_de_critico()))
	(c.quem as Frade).ferir_com(alvo, c.habilidade_em(alvo, dano, saiu, regra["elemento"]), regra["elemento"], regra["id"], saiu)


func _corpo_mais_perto_a(onde: Vector3) -> float:
	var perto := INF
	for corpo in corpos:
		if corpo.usavel():
			perto = minf(perto, corpo.position.distance_to(onde))
	return perto


## Primeiro quem ainda não arde; entre iguais, o mais perto. Não atira através de parede.
func _alvos_da_vela(onde: Vector3, raio: float, quantos: int) -> Array[Campones]:
	var notas := {}
	for c in _em_volta_de(onde, raio):
		if terreno == null or terreno.em_reta(onde, c.position):
			notas[c] = c.position.distance_to(onde) + (100.0 if c.estados.esta("queimadura") else 0.0)
	var saida: Array[Campones] = []
	saida.assign(notas.keys())
	saida.sort_custom(func(a: Campones, b: Campones) -> bool: return float(notas[a]) < float(notas[b]))
	return saida.slice(0, quantos)


## A vela acaba. Com "Vela que cai", tomba e queima quem está por perto.
func _tombar(v: VelaPosta, c: Comando) -> void:
	c.velas.erase(v)
	var t: Dictionary = v.regra.get("tomba", {})
	Eventos.vela_tombou.emit(v, float(t.get("raio_m", 0.0)))
	if not t.is_empty():
		_queimar_a_volta(c, v, "vela_que_cai", float(t["dano"]), float(t["raio_m"]))


# --- apagar ---

## Quem o Apagar cobra: quem arde e, com a escolha, quem sangra.
func quem_arde(regra: Dictionary, de: Lutador) -> Array[Campones]:
	var cobra: Array = regra.get("cobra", ["queimadura"])
	return _em_volta_de(de.global_position, float(regra["raio_m"])).filter(func(c: Campones) -> bool: return cobra.any(c.estados.esta))


func apagar_todos(regra: Dictionary, de: Lutador) -> int:
	var f := de as Frade
	var c := f.comando
	var pegos := quem_arde(regra, f)
	var critico: bool = regra.get("critico_certo", false) or c.critico.sai(c.heroi.chance_de_critico())
	var de_onde: Array[Vector3] = []
	var tirou: Array[int] = []
	var vezes := 1.0
	if regra.has("por_pessoa_pct"):
		vezes += minf(pegos.size() * float(regra["por_pessoa_pct"]), float(regra["teto_pct"])) / 100.0
	if regra.has("so_um_vezes") and pegos.size() == 1:
		vezes *= float(regra["so_um_vezes"])
		c.valeu("apagar_um")
	f.ferir_a_todos(pegos, func(alvo: Campones, saiu: bool) -> int:
		de_onde.append(alvo.global_position)
		if alvo.estados.esta("sangramento"):
			c.valeu("apagar_feridas")
		# o que faltava arder já foi descontado pela matéria dele: não se desconta outra vez
		var resto := alvo.apagar_se() * float(regra["resto_vezes"]) / Estados.vezes(regra["elemento"], alvo.tipo)
		return roundi((c.habilidade_em(alvo, float(regra["dano"]), saiu, regra["elemento"]) + resto) * vezes),
	regra["elemento"], regra["id"], critico, func(alvo: Campones, quanto: int) -> void:
		tirou.append(quanto)
		if regra.has("prende_s"):
			alvo.por_estado("atordoamento", 0, f, float(regra["prende_s"]))
		if regra.has("lentidao_pct"):  # o fumo: só gente pequena tropeça
			alvo.levar_a_carga()
			alvo.por_estado("lentidao", 0, f, float(regra["lentidao_s"]), float(regra["lentidao_pct"])))
	Eventos.chamas_apagadas.emit(de_onde, f.global_position)
	if regra.has("pilha"):
		c.guardar_lume(pegos.size(), regra)
		c.valeu("apagar_e_guardar")
	var volta := roundi(mini(pegos.size() * int(regra["mana_por_pessoa"]), int(regra["mana_devolvida_maximo"])) * float(regra.get("mana_vezes", 1.0)))
	f.ganhar_mana(volta)
	Eventos.abate_deu_mana.emit(f.global_position, volta)
	if regra.has("acende_m"):
		for i in pegos.size():
			if _passar_o_lume(pegos[i], tirou[i], float(regra["acende_m"]), c, pegos):
				c.valeu("apagar_em_corrente")
	return pegos.size()


## Alguém que se apagou, ou caiu a arder, acende o vizinho mais perto que não ardia. Devolve se acendeu.
func _passar_o_lume(de_quem: Campones, golpe: int, ate: float, c: Comando, ardiam: Array[Campones] = []) -> bool:
	var melhor: Campones = null
	for outro in _em_volta_de(de_quem.global_position, ate, de_quem):
		if outro not in ardiam and not outro.estados.esta("queimadura") and (melhor == null or outro.distancia(de_quem) < melhor.distancia(de_quem)):
			melhor = outro
	if melhor:
		melhor.por_estado("queimadura", golpe, c.quem)
		Eventos.vela_atirou.emit(de_quem.global_position, melhor.global_position, "fogo")
	return melhor != null


# --- a Corrente ---

## As que ainda saltam: {de, regra, critico, golpe, forca (a da próxima pessoa), em (onde vai), quem (a última), ja, saltos, falta}.
var _correntes: Array[Dictionary] = []


func _ao_alcance_da_corrente(regra: Dictionary, f: Lutador) -> Array[Campones]:
	return _em_volta_de(f.global_position, float(regra["alcance"])).filter(func(c: Campones) -> bool: return terreno == null or f.distancia(c) < Frade.PERTO or terreno.em_reta(f.position, c.position))


func tem_para_a_corrente(regra: Dictionary, de: Lutador) -> bool:
	return not _ao_alcance_da_corrente(regra, de).is_empty()


## Quem ele tem travado, se está perto; senão, quem estiver mais em frente dele, dentro do cone.
func primeiro_da_corrente(regra: Dictionary, de: Lutador) -> Campones:
	var perto := _ao_alcance_da_corrente(regra, de)
	var foco := comando_de(de).foco as Campones
	if foco in perto:
		return foco
	var melhor: Campones = null
	var nota := cos(deg_to_rad(float(regra["cone_graus"]) / 2.0))
	for c in perto:
		var d := c.global_position - de.global_position
		d.y = 0.0
		var em_frente := d.normalized().dot(de.global_basis.z) if d.length() > 0.05 else 1.0
		if em_frente >= nota:
			nota = em_frente
			melhor = c
	return melhor


func soltar_corrente(regra: Dictionary, de: Lutador, critico: bool) -> void:
	var com := comando_de(de)
	var quem := primeiro_da_corrente(regra, de)
	if quem == null:
		return
	mirar_em(quem, de)
	var c := {"de": com, "regra": regra, "critico": critico, "golpe": com.golpe, "forca": float(regra["dano_vezes"]), "em": (de as Frade).ponto(regra["sai_de"]),
		"quem": quem, "ja": [] as Array[Campones], "saltos": int(regra["saltos"]), "falta": float(regra["salto_s"])}
	_corrente_pega(c, quem, float(regra["dano_vezes"]) * float(regra.get("primeiro_vezes", 1.0)))
	_correntes.append(c)


func _corrente_pega(c: Dictionary, quem: Campones, forca: float) -> void:
	var com: Comando = c["de"]
	var regra: Dictionary = c["regra"]
	var ali := quem.global_position + Vector3(0, LaminaFria.ALTURA, 0)
	Eventos.corrente_saltou.emit(c["em"], ali)
	c["em"] = ali
	c["quem"] = quem
	if quem not in c["ja"]:
		(c["ja"] as Array[Campones]).append(quem)
	com.golpe = c["golpe"]
	var saiu := com.critico_em(quem, c["critico"], regra["id"])
	var base := float(com.heroi.da_classe()["dano_base"]) * forca * quem.cede_vezes()
	(com.quem as Frade).ferir_com(quem, com.habilidade_em(quem, base, saiu, regra["elemento"]), regra["elemento"], regra["id"], saiu)
	if regra.has("lentidao_pct"):
		quem.por_estado("lentidao", 0, com.quem, float(regra["lentidao_s"]), float(regra["lentidao_pct"]))


func _passo_das_correntes(delta: float) -> void:
	for c: Dictionary in _correntes.duplicate():
		c["falta"] = float(c["falta"]) - delta
		if float(c["falta"]) <= 0.0 and not _corrente_salta(c):
			_correntes.erase(c)


## O próximo salto: quem ainda não levou, o mais perto. Devolve se ela continua.
func _corrente_salta(c: Dictionary) -> bool:
	var com: Comando = c["de"]
	var regra: Dictionary = c["regra"]
	c["falta"] = float(c["falta"]) + float(regra["salto_s"])
	if not com.quem.vivo():
		return false
	if int(c["saltos"]) > 0:
		var daqui: Vector3 = c["em"]
		var outro := _mais_perto_por_pegar(daqui, c)
		if outro == null and regra.has("por_lacaio"):
			var osso := _osso_no_caminho(daqui, c)
			if osso:
				var nele := osso.global_position + Vector3(0, LaminaFria.ALTURA, 0)
				Eventos.corrente_saltou.emit(daqui, nele)
				c["em"] = nele
				outro = _mais_perto_por_pegar(nele, c)
				com.valeu("corrente_no_osso")
		if outro:
			c["saltos"] = int(c["saltos"]) - 1
			c["forca"] = float(c["forca"]) * (1.0 - float(regra["perde_por_salto"]))
			_corrente_pega(c, outro, float(c["forca"]))
			return true
		var ultimo: Variant = c["quem"]
		if regra.has("repete_vezes") and is_instance_valid(ultimo) and (ultimo as Campones).na_luta():  # não há mais ninguém: volta a ele
			c["saltos"] = int(c["saltos"]) - 1
			_corrente_pega(c, ultimo, float(regra["dano_vezes"]) * float(regra["repete_vezes"]))
			com.valeu("corrente_presa")
			return true
	if regra.has("escudo_por_pessoa_pct"):
		var f := com.quem as Frade
		Eventos.corrente_saltou.emit(c["em"], f.global_position + Vector3(0, LaminaFria.ALTURA, 0))
		var escudo := f.vida_maxima * float(regra["escudo_por_pessoa_pct"]) * (c["ja"] as Array).size() / 100.0
		f.ganhar_escudo(escudo, escudo, float(regra["por_s"]))
		com.valeu("corrente_que_volta")
	return false


func _mais_perto_por_pegar(daqui: Vector3, c: Dictionary) -> Campones:
	var melhor: Campones = null
	for q in _em_volta_de(daqui, float(c["regra"]["salto_m"])):
		if q not in c["ja"] and (melhor == null or q.global_position.distance_to(daqui) < melhor.global_position.distance_to(daqui)) and (terreno == null or terreno.em_reta(Vector3(daqui.x, 0, daqui.z), q.position)):
			melhor = q
	return melhor


## Um lacaio a meio caminho, de onde ela já alcança alguém.
func _osso_no_caminho(daqui: Vector3, c: Dictionary) -> Lacaio:
	var melhor: Lacaio = null
	for l: Lacaio in lacaios_de((c["de"] as Comando).quem):
		if l.pronto and l.vivo() and Vector2(l.global_position.x - daqui.x, l.global_position.z - daqui.z).length() <= float(c["regra"]["salto_m"]) \
				and (melhor == null or l.global_position.distance_to(daqui) < melhor.global_position.distance_to(daqui)) and _mais_perto_por_pegar(l.global_position, c) != null:
			melhor = l
	return melhor


## Brasa funda: o chão onde estourou continua a arder.
func _deixar_a_arder(p: Dictionary, c: Comando) -> void:
	if _estalado.is_empty():
		return
	c.brasas.append({"onde": _estalado["onde"], "raio": _estalado["raio"], "resta": float(p["por_s"]), "dano": float(p["dano_por_s"]), "bate": 1.0, "golpe": c.golpe})
	Eventos.chao_ardeu.emit(_estalado["onde"], float(_estalado["raio"]), float(p["por_s"]))


func _passo_das_brasas(c: Comando, delta: float) -> void:
	for b: Dictionary in c.brasas.duplicate():
		b["resta"] = float(b["resta"]) - delta
		b["bate"] = float(b["bate"]) - delta
		if float(b["bate"]) <= 0.0:
			b["bate"] = float(b["bate"]) + 1.0
			c.golpe = b["golpe"]
			for alvo in _em_volta_de(b["onde"], float(b["raio"])):
				var quanto := c.habilidade_em(alvo, float(b["dano"]), false, "fogo")
				(c.quem as Frade).ferir_com(alvo, quanto, "fogo", "brasa_funda", false)
				if not alvo.estados.esta("queimadura"):
					alvo.por_estado("queimadura", quanto, c.quem)
		if float(b["resta"]) <= 0.0:
			c.brasas.erase(b)


# --- gelo, ferida e lasca ---

func depois_do_golpe(c: Campones, antes: Dictionary, de: Comando, autor: Lutador, elemento: String, com: String, critico: bool) -> void:
	var tirou := int(antes["vida"]) - c.vida
	var gelo: Dictionary = Dados.tabela("elementos")["gelo_parte"]
	if antes["gelo"] and (critico or com in gelo["com"]) and c.partir_o_gelo():
		Eventos.gelo_partiu.emit(c.global_position, float(gelo["raio_m"]))
		for outro in _em_volta_de(c.global_position, float(gelo["raio_m"]), c):
			outro.apanhar(maxi(roundi(tirou * float(gelo["parte"])), 1), autor, "", "gelo")
	if elemento == "" and (critico or com in Dados.tabela("elementos")["sangra_com"]):
		c.sangrar(tirou, autor)
	if antes["lasca"] and (critico or com == "estalar"):
		var dela := c.arrancar_lasca()
		if dela > 0:
			Eventos.estilhaco_pegou.emit(c.global_position + Vector3(0, LaminaFria.ALTURA, 0), Vector3.FORWARD)
			c.apanhar(dela, autor, "", "lasca")
	if critico and autor == de.quem:
		de.heroi.registro.aconteceu("critico", {"com": com, "alvo": c, "onde": c.global_position})


## Descarga: o raio em quem está Molhado salta para os Molhados mais perto. Quem recebe o salto não o passa, e só leva um de cada vez.
func descarregar(de: Lutador, golpe: int, autor: Lutador) -> void:
	var r: Dictionary = Dados.tabela("elementos")["descarga"]
	var perto := _em_volta_de(de.global_position, float(r["a_m"]), de as Campones).filter(func(c: Campones) -> bool: return c.estados.molhado > 0.0 and c.descarga_s <= 0.0)
	perto.sort_custom(func(a: Campones, b: Campones) -> bool: return a.distancia(de) < b.distancia(de))
	var alto := Vector3(0, LaminaFria.ALTURA, 0)
	for c: Campones in perto.slice(0, int(r["saltos"])):
		c.descarga_s = float(r["a_cada_s"])
		Eventos.corrente_saltou.emit(de.global_position + alto, c.global_position + alto)
		c.apanhar(maxi(roundi(golpe * float(r["parte"])), 1), autor, "raio", "descarga")


# --- a vila manda e chama ---

func ordenar(quem: Lutador, regra: Dictionary) -> void:
	for c: Campones in camponeses:
		if c != quem and c.na_luta() and c.distancia(quem) <= float(regra["raio"]):
			c.receber_ordem(float(regra["vale_s"]), float(regra["pausa_vezes"]))
	var perto := camponeses.filter(func(c: Campones) -> bool: return c != quem and c.na_luta() and c.distancia(quem) <= float(regra["raio"]))
	var f := heroi_perto(quem.position)
	perto.sort_custom(func(a: Campones, b: Campones) -> bool: return a.distancia(f) < b.distancia(f))
	for c: Campones in perto.slice(0, int(regra.get("manda", 0))):
		c.ir_ja()
	Eventos.ordem_dada.emit(quem.global_position, float(regra["raio"]))


## Um nome certo solta um morto: ele larga a arma e cai.
func chamar_pelo_nome(quem: Lutador, regra: Dictionary) -> void:
	var perto: Array[Lutador] = lacaios.filter(func(l: Lacaio) -> bool: return l.pronto and l.vivo() and l.distancia(quem) <= float(regra["raio"]))
	perto.sort_custom(func(a: Lutador, b: Lutador) -> bool: return a.distancia(quem) < b.distancia(quem))
	for l in perto.slice(0, int(regra["solta_lacaios"])):
		Eventos.nome_soltou.emit(l.global_position)
		l.morrer()


# --- espaço ---

## Ninguém fica dentro de ninguém. Lacaio não atrapalha o Venâncio: é ele quem sai do caminho.
func _separar(delta: float) -> void:
	var s: Dictionary = regras["separacao"]
	var passo := float(s["velocidade"]) * delta
	var todos := herois()
	for l: Lacaio in lacaios:
		if l.pronto:
			todos.append(l)
	for c: Campones in camponeses:
		if c.estado not in [Campones.Estado.ENTRA, Campones.Estado.FOGE]:
			todos.append(c)
	# da esquerda para a direita: quem está mais longe do que a maior folga já não se compara, e com sessenta isso são quase todos
	var maior := maxf(float(s["mesma_equipe"]), float(s["equipes_diferentes"]))
	for c: Campones in camponeses:
		maior = maxf(maior, c.espaco())
	todos.sort_custom(func(p: Lutador, q: Lutador) -> bool: return p.position.x < q.position.x)
	for i in todos.size():
		for j in range(i + 1, todos.size()):
			var a := todos[i]
			var b := todos[j]
			if b.position.x - a.position.x > maior:
				break
			if absf(b.position.z - a.position.z) > maior:
				continue
			if e_heroi(b):
				a = b
				b = todos[i]
			var minimo := entre_lacaios if a is Lacaio and b is Lacaio else float(s["mesma_equipe"] if a.equipe == b.equipe else s["equipes_diferentes"])
			if a is Campones and b is Campones:
				minimo = maxf(minimo, minf((a as Campones).espaco(), (b as Campones).espaco()))
			if e_heroi(a):
				if (a as Frade).esquivando():  # passa por gente
					continue
				minimo = float(s["frade_e_lacaio"] if b is Lacaio else s["frade_e_campones"])
			var d := b.position - a.position
			d.y = 0.0
			var falta := minimo - d.length()
			if falta <= 0.0:
				continue
			var lado := d.normalized() if d.length() > 0.01 else Vector3.RIGHT.rotated(Vector3.UP, i + j)
			var parte_a := 0.5
			if e_heroi(a):
				parte_a = 0.0 if b is Lacaio else float(s["frade_cede"])
			elif a.ator.acao == "attack" or b.ator.acao == "attack":
				parte_a = 0.0 if a.ator.acao == "attack" else 1.0
			a.mover(-lado * minf(falta * parte_a, passo))
			b.mover(lado * minf(falta * (1.0 - parte_a), passo))
