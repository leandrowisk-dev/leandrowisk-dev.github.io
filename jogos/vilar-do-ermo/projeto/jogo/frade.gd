class_name Frade
extends Lutador
## O herói: anda, golpeia, ergue, colhe e comanda. O que é da classe vem de `comando.heroi`. A vida dele é o calor, que também paga os chamados.
## Quem comanda (toque, teclado ou piloto) preenche `direcao` e `segurando` e chama `pedir()`.

var partida: Palco
## A ficha, as contas e a ordem dele.
var comando: Comando
## Quem deu o último golpe: aparece no painel de derrota.
var ultimo_agressor := ""
var corpo_mirado: Corpo
var protegido := false
## Atacar está apertado: repete o golpe e vai até quem está perto.
var segurando := false
## Habilidades que ele leva, o grau de cada uma (1 a 3) e quanto falta para poder de novo.
var habilidades: Array[String] = []
var graus: Dictionary = {}
var recargas: Dictionary = {}
## A ficha da classe e, nela, os números do corpo. O golpe é da arma, e muda com ela.
var _c: Dictionary = {}
var _r: Dictionary = {}
var _golpe: Dictionary = {}
var _erguer: Dictionary = Dados.tabela("regras")["erguer"]
var _colher: Dictionary = Dados.tabela("regras")["colher"]
var _controle: Dictionary = Dados.tabela("regras")["controle"]
var _imune := 0.0
var _ultimo_dano := 0
var _guardado := ""
var _guardado_s := 0.0
var _corpo: Corpo
var _nascendo: Lacaio
## O chamado ou a colheita já valeu: daí em diante não desiste nem falha.
var _valeu := false
var _opcoes: Array = []
var _habilidade := ""
var _entre_golpes := 0.0
var _vestido: Dictionary = {}
var _esfria := 0.0
## Quantos golpes emendados e há quanto tempo saiu o último: só escolhe o gesto que se vê.
var _emendado := 0
var _desde_golpe := INF


static func novo(da_partida: Palco, onde: Vector3, com: Comando = null) -> Frade:
	var f := Frade.new()
	f.name = "Venancio"
	f.partida = da_partida
	f.comando = com if com else da_partida.meu
	f.terreno = da_partida.terreno
	f.position = onde
	f.equipe = "frade"
	f.ritmo_queda = 1.0
	f.max_atacantes = int(da_partida.regras["medo"]["atacantes_no_venancio"])
	f._c = f.comando.heroi.da_classe()
	f._r = f._c["corpo"]
	f.habilidades = Classe.a_mostra(f._c)
	f.ator.slug = f._c["slug"]
	f.vida_maxima = f.comando.heroi.calor_maximo()
	f.dano = f.comando.heroi.dano()
	f._empunhar()
	return f


## A arma diz como se bate.
func _empunhar() -> void:
	_golpe = comando.heroi.arma()["golpe"]
	alcance = float(_golpe["alcance"])
	cone = float(_golpe["cone"])
	ritmo_ataque = float(_golpe["ritmo"])


## Todas as peças do mesmo nível (fotos e medidas de peso).
func vestir(kit: int) -> void:
	for encaixe: String in ator.ficha["kits"]:
		ator.equipar(encaixe, kit)


## Nível, peça ou treino mudou: números e corpo acompanham. O calor sobe junto com o máximo.
func aplicar_heroi() -> void:
	var h := comando.heroi
	var antes := vida_maxima
	vida_maxima = h.calor_maximo()
	dano = h.dano()
	_empunhar()
	if vivo():
		vida = clampi(vida + maxi(vida_maxima - antes, 0), 1, maxi(vida_maxima, vida))
	for encaixe in Itens.ENCAIXES:
		var n := h.nivel_vestido(encaixe)
		var veste := [n, h.linha_vestida(encaixe)]
		if veste != _vestido.get(encaixe, [0, ""]):
			_vestido[encaixe] = veste
			ator.equipar(encaixe, n, veste[1])
	mudar_calor(0)


## O jogador apertou um botão. Se não der agora, fica guardado por um instante.
func pedir(acao: String) -> void:
	if not vivo() or partida.acabou():
		return
	if not _tentar(acao):
		_guardado = acao
		_guardado_s = float(_controle["botao_guardado_s"])


## A tela só ouve o herói deste aparelho.
func _neste_aparelho() -> bool:
	return partida.meu == comando


func pode_erguer() -> bool:
	return corpo_mirado != null and (partida.contas(self) < comando.contas_maximas or partida.tem_emprestado(self)) \
		and vida - partida.custo_de_erguer() >= int(_erguer["calor_restante_minimo"])


func pode_colher() -> bool:
	return corpo_mirado != null and vida < vida_maxima


func chamando() -> bool:
	return ator.acao == "summon" and preso()


## Números da habilidade no grau que ele tem.
func regra_de(nome_dela: String) -> Dictionary:
	var h: Dictionary = comando.heroi.habilidades()[nome_dela]
	var r := h.duplicate()
	for campo: String in h["por_grau"]:
		r[campo] = h["por_grau"][campo][clampi(int(graus.get(nome_dela, 1)) - 1, 0, 2)]
	r["id"] = nome_dela
	r["recarga_s"] = float(h["recarga_s"]) * (1.0 - comando.heroi.soma("recarga_pct") / 100.0)
	return r


## Um efeito devolve parte da recarga que falta contar, sobre a recarga inteira.
func devolver_recarga(nome_dela: String, volta_pct: float) -> void:
	if float(recargas.get(nome_dela, 0.0)) <= 0.0:
		return
	recargas[nome_dela] = maxf(float(recargas[nome_dela]) - float(regra_de(nome_dela)["recarga_s"]) * volta_pct / 100.0, 0.0)
	if _neste_aparelho():
		Eventos.recarga_mudou.emit(nome_dela, recargas[nome_dela])


func pode_usar(nome_dela: String) -> bool:
	if nome_dela not in habilidades or float(recargas.get(nome_dela, 0.0)) > 0.0:
		return false
	var h: Dictionary = comando.heroi.habilidades()[nome_dela]
	if vida - int(h["calor"]) < int(_erguer["calor_restante_minimo"]):
		return false
	if h.has("minimo_lacaios") and partida.lacaios_de(self).filter(func(l: Lacaio) -> bool: return l.pronto).size() < int(h["minimo_lacaios"]):
		return false
	return not h.has("minimo_corpos") or partida.corpo_perto(global_position, float(h["raio"])) != null


## Sem calor guardado: na vitória ele toca a campainha uma vez, e o bairro inteiro se ergue.
func celebrar() -> void:
	direcao = Vector3.ZERO
	agir("summon", float(_erguer["ritmo"]), INF, {"campainha": _erguer["campainha_anim_s"], "cortejo": _erguer["efeito_anim_s"]})


func morrer() -> void:
	_largar_corpo()
	super()


## De pé outra vez, com o calor cheio: a volta ao marco.
func reviver() -> void:
	vida = vida_maxima
	_valeu = false
	_corpo = null
	_nascendo = null
	_habilidade = ""
	_guardado_s = 0.0
	_imune = 1.0
	agarrado = 0.0
	recargas.clear()
	add_to_group(GRUPO)
	ator.levantar()
	mudar_calor(0)


func _tentar(acao: String) -> bool:
	if acao == "atacar":
		if preso() and not _pode_desistir() or _entre_golpes > 0.0:
			return false
		_largar_corpo()
		_golpear()
		return true
	if preso():
		return false
	if acao in ["erguer", "usar"] and (acao == "usar" or corpo_mirado == null) and partida.usar_aqui():
		pass
	elif acao == "erguer" and pode_erguer():
		_comecar_a_erguer()
	elif acao == "colher" and corpo_mirado == null and partida.segurar_aqui():
		pass
	elif acao == "colher" and pode_colher():
		_comecar_a_colher()
	elif acao in habilidades and pode_usar(acao):
		_comecar_habilidade(acao)
	elif float(recargas.get(acao, 0.0)) > 0.0 and float(recargas[acao]) < float(_controle["botao_guardado_s"]):
		return false  # falta um nada: o botão fica guardado
	else:
		if _neste_aparelho():
			Eventos.recusou.emit(acao)
	return true


## A mira é do jogo, não do dedo: o mais perto, com preferência para o lado do direcional.
func _mirar_golpe(ate: float) -> Lutador:
	var melhor: Lutador = null
	var nota := INF
	for c: Lutador in partida.camponeses:
		if not rival(c) or distancia(c) > ate or (c as Campones).estado in [Campones.Estado.ENTRA, Campones.Estado.FOGE]:
			continue
		var d := c.global_position - global_position
		d.y = 0.0
		var n := d.length()
		if direcao != Vector3.ZERO:
			n -= float(_golpe["mira_pelo_direcional"]) * d.normalized().dot(direcao)
		if n < nota:
			nota = n
			melhor = c
	return melhor


func _golpear() -> void:
	var regra := _golpe
	var alvo := _mirar_golpe(float(regra["alcance_mira"]))
	if alvo:
		olhar_para(alvo.global_position)
	elif direcao != Vector3.ZERO:
		olhar_para(global_position + direcao)
	# depois do acerto já pode andar ou usar outro botão; só o golpe seguinte espera o fim
	agir("attack", ritmo_ataque, float(regra["anda_anim_s"]), {}, _gesto_do_golpe())
	_entre_golpes = float(regra["livre_anim_s"]) / ritmo_ataque
	Eventos.golpe_no_ar.emit(self)


## Três gestos seguidos, um emendado no outro. Demorou, recomeça no primeiro. Dano e tempo são os mesmos nos três.
func _gesto_do_golpe() -> Dictionary:
	var g: Dictionary = _golpe["gestos"]
	var nomes: Array = g["anims"]
	var emenda := _desde_golpe <= float(g["emenda_ate_s"])
	_emendado = (_emendado + 1) % nomes.size() if emenda else 0
	var seco := emenda and ator.gesto != "" and ator.gesto_em() <= float(g["corte_seco_ate_anim_s"])
	_desde_golpe = 0.0
	return {"anim": nomes[_emendado], "depois": float(g["depois"]),
		"mistura": 0.0 if seco else float(g["mistura_emenda_s"] if emenda else g["mistura_s"])}


## O gesto da habilidade, quando a classe tem um só dela.
static func _como(regra: Dictionary) -> Dictionary:
	if not regra.has("gesto"):
		return {}
	var como := {"anim": regra["gesto"], "depois": 1.0}
	if regra.has("efeito_anim_s"):
		como["efeito"] = float(regra["efeito_anim_s"])
	return como


## Um ponto do corpo dado pela classe ("mao", "cajado"), onde o efeito nasce ou acaba.
func ponto(nome_dele: String) -> Vector3:
	return ator.ponto(_c["pontos"][nome_dele])


## O báculo varre: pega todos no arco e joga para trás.
func _golpe_no_ponto() -> void:
	var regra := _golpe
	var pegos := alvos_a_frente(alcance, cone).slice(0, int(regra["alvos"]))
	if pegos.is_empty():
		partida.golpe_no_vazio(global_position + global_basis.z * alcance * 0.8)
	else:
		partida.mirar_em(pegos[0], self)
	for c: Campones in pegos:
		var fora := c.global_position - global_position
		fora.y = 0.0
		c.apanhar(dano, self, comando.heroi.elemento_da_arma(), "golpe")
		comando.heroi.registro.aconteceu("golpe_acertou", {"com": "golpe", "alvo": c, "onde": c.global_position})
		var quanto := float(regra["empurra_m"] if c.vivo() else regra["empurra_na_queda_m"])
		c.empurrar(fora.normalized() * quanto * float(c.ficha["empurrao"]))


func _comecar_habilidade(nome_dela: String) -> void:
	_largar_corpo()
	_valeu = false
	_habilidade = nome_dela
	var h := regra_de(nome_dela)
	var alvo := _mirar_golpe(float(h.get("alcance", 10.0)))
	if alvo and h["mira"]:
		olhar_para(alvo.global_position)
	var marcos := {"habilidade": h["efeito_anim_s"]}
	if h["animacao"] == "summon":
		marcos["campainha"] = _erguer["campainha_anim_s"]
	agir(h["animacao"], float(h["ritmo"]), float(h["livre_anim_s"]), marcos, _como(h))


func _valer_habilidade() -> void:
	var qual := _habilidade
	if qual == "" or not pode_usar(qual):  # o lacaio caiu ou o corpo sumiu no meio do gesto
		_habilidade = ""
		ator.soltar()
		if _neste_aparelho():
			Eventos.recusou.emit(qual)
		return
	_valeu = true
	var h := regra_de(qual)
	recargas[qual] = float(h["recarga_s"])
	if _neste_aparelho():
		Eventos.recarga_comecou.emit(qual, float(h["recarga_s"]))
	mudar_calor(-int(h["calor"]))
	comando.heroi.registro.aconteceu("habilidade_valeu", {"com": qual, "habilidade": qual, "onde": global_position})
	if h.has("sai_de"):
		Eventos.habilidade_saiu.emit(qual, ponto(h["sai_de"]))
	match h["faz"]:
		"mandar_avancar":
			var alvo := _mirar_golpe(float(h["alcance"]))
			var ponto := alvo.global_position if alvo else global_position + global_basis.z * float(h["sem_alvo_a_frente"])
			var mira := partida.mira_da_ordem(alvo, ponto, self)
			partida.mandar_avancar(mira["ponto"], mira["alvo"], h, self)
		"estalar_lacaio":
			partida.estalar_lacaio(h, roundi(float(h["dano"]) * dano / float(_c["dano_base"])), self)
		"erguer_cortejo":
			partida.erguer_cortejo(h, self)


## Um gesto que vale em `efeito_s` (dobre, viagem, usar um lugar): aí o Palco faz o que foi pedido.
## Apanhar antes interrompe e nada acontece.
func gesto(animacao: String, ritmo: float, efeito_s: float) -> void:
	_largar_corpo()
	_valeu = false
	var marcos := {"uso": efeito_s}
	if animacao == "summon":
		marcos["campainha"] = _erguer["campainha_anim_s"]
	agir(animacao, ritmo, efeito_s + 0.15, marcos)


func _comecar_a_erguer() -> void:
	_pegar_corpo()
	agir("summon", float(_erguer["ritmo"]), float(_erguer["livre_anim_s"]),
		{"campainha": _erguer["campainha_anim_s"], "efeito": _erguer["efeito_anim_s"]})
	_nascendo = partida.nascer_lacaio(_corpo.position, global_position, _corpo.elite, self) as Lacaio


func _comecar_a_colher() -> void:
	_pegar_corpo()
	agir("cast", float(_colher["ritmo"]), float(_colher["livre_anim_s"]), {}, _como(_colher))


func _pegar_corpo() -> void:
	_largar_corpo()
	_valeu = false
	_corpo = corpo_mirado
	_corpo.usar(self)
	olhar_para(_corpo.global_position)


## Desiste ou é interrompido antes da hora: nada é gasto e o corpo volta a contar.
func _largar_corpo() -> void:
	if _nascendo and is_instance_valid(_nascendo) and not _valeu:
		_nascendo.desistir(float(_erguer["afundar_lacaio_interrompido_s"]))
		Eventos.chamado_falhou.emit(_nascendo.global_position)
	if _corpo and is_instance_valid(_corpo) and not _valeu:
		_corpo.devolver()
	_nascendo = null
	_corpo = null
	if not _valeu:
		_habilidade = ""


func _pode_desistir() -> bool:
	return ator.acao in ["summon", "cast"] and not _valeu


func _ao_marco(nome: String) -> void:
	if nome == "campainha":
		Eventos.tocou_campainha.emit(global_position)
	elif nome == "cortejo":
		partida.erguer_todos()
	elif nome == "uso":
		_valeu = true
		partida.valer_uso()
	elif nome == "habilidade":
		_valer_habilidade()
	elif nome == "efeito":
		var custo := partida.custo_de_erguer()
		if vida - custo < int(_erguer["calor_restante_minimo"]):
			_largar_corpo()
			ator.soltar()
			if _neste_aparelho():
				Eventos.recusou.emit("erguer")
			return
		_valeu = true
		mudar_calor(-custo)
		partida.confirmar_lacaio(_nascendo, _corpo)


func _ao_impacto(acao: String) -> void:
	if acao == "attack":
		_golpe_no_ponto()
	elif acao == "cast" and _corpo:
		_valeu = true
		var ganho := mini(partida.calor_de(_corpo, self), maxi(vida_maxima - vida, 0))
		mudar_calor(ganho)
		_corpo.afundar(float(_colher["corpo_afunda_s"]))
		comando.heroi.registro.aconteceu("colheu", {"onde": _corpo.global_position})
		Eventos.calor_colhido.emit(_corpo.global_position, ganho)


## O que passou do máximo (brasa da carvoaria) não se perde quando ele ganha calor: só não sobe mais.
func mudar_calor(quanto: int) -> void:
	vida = clampi(vida + quanto, 0, maxi(vida_maxima, vida))
	vida_mudou.emit(vida, vida_maxima)
	if _neste_aparelho():
		Eventos.calor_mudou.emit(vida, vida_maxima)


## Calor que pode passar do máximo, até `a_mais` por cima. Esfria sozinho. Devolve quanto entrou.
func aquecer(quanto: int, a_mais: int) -> int:
	var antes := vida
	vida = maxi(mini(vida + quanto, vida_maxima + a_mais), vida)
	mudar_calor(0)
	return vida - antes


func brasa() -> int:
	return maxi(vida - vida_maxima, 0)


func _esfriar(delta: float) -> void:
	_esfria = _esfria + delta * float(Dados.tabela("locais")["tipos"]["carvoaria"]["brasa_cai_por_s"]) if brasa() > 0 else 0.0
	if _esfria >= 1.0:
		_esfria -= 1.0
		mudar_calor(-1)


func _medir(quanto: int, de: Lutador) -> int:
	if _imune > 0.0 or protegido:
		return 0
	_imune = float(_r["invulneravel_apos_dano_s"])
	quanto = Conta.receber(quanto, comando.heroi.soma("reducao_dano_pct"))
	_ultimo_dano = quanto
	if de:
		ultimo_agressor = de.nome
	return quanto


func apanhar(quanto: int, de: Lutador, elemento := "", com := "") -> bool:
	var valeu := super(quanto, de, elemento, com)
	if valeu and _neste_aparelho():
		Eventos.venancio_ferido.emit(quanto)
		Eventos.calor_mudou.emit(vida, vida_maxima)
	return valeu


func _deve_tropecar() -> bool:
	# golpe pequeno tira calor, mas não o controle: só tropeça com uma pancada de verdade
	return _imune_tropeco <= 0.0 and _ultimo_dano >= vida_maxima * float(_r["tropeca_com_parte_do_calor"]) and not (ator.acao in ["summon", "cast"] and _valeu and preso())


func tropecar() -> void:
	_imune_tropeco = float(_r["imunidade_tropeco_s"])
	_largar_corpo()
	agir("hit")


func _pensar(delta: float) -> void:
	_imune = maxf(_imune - delta, 0.0)
	_esfriar(delta)
	_entre_golpes -= delta
	_desde_golpe += delta
	for qual: String in recargas:
		recargas[qual] = maxf(float(recargas[qual]) - delta, 0.0)
	velocidade = partida.passada() if direcao.length() > float(_controle["limiar_correr"]) \
		else float(_r["velocidade_andar"])
	if direcao.length() < float(_controle["zona_morta"]) or partida.acabou():
		direcao = Vector3.ZERO
	direcao = direcao.normalized()
	_mirar_corpo()
	if segurando and not preso() and not partida.acabou():
		_insistir()
	if _guardado_s > 0.0:
		_guardado_s -= delta
		if _tentar(_guardado):
			_guardado_s = 0.0


## Atacar apertado: golpeia quem está ao alcance; com o polegar solto, vai até quem está perto.
func _insistir() -> void:
	var regra := _golpe
	if direcao == Vector3.ZERO:
		var alvo := _mirar_golpe(float(regra["avanca_segurando_ate"]))
		if alvo and distancia(alvo) > alcance * 0.9:
			var d := terreno.rumo(position, alvo.position) - position if terreno else alvo.position - position
			d.y = 0.0
			direcao = d.normalized()
			velocidade = float(_r["velocidade_correr"])
			return
	_tentar("atacar")


## Preso pela tenaz: a segunda batida vem logo depois da primeira e também vale.
func ferir_de_novo() -> void:
	_imune = 0.0


func _mirar_corpo() -> void:
	corpo_mirado = partida.corpo_perto(global_position, float(_erguer["alcance_corpo"]))
	for c: Corpo in partida.corpos:
		c.mirado = c == corpo_mirado or c == _corpo
	var agora := [pode_erguer(), pode_colher() or corpo_mirado == null and partida.pode_segurar_aqui()]
	for qual in habilidades:
		agora.append(pode_usar(qual))
	if agora != _opcoes:
		_opcoes = agora
		if _neste_aparelho():
			Eventos.opcoes_mudaram.emit(agora[0], agora[1])
		for i in habilidades.size():
			if _neste_aparelho():
				Eventos.habilidade_pode.emit(habilidades[i], agora[2 + i])
