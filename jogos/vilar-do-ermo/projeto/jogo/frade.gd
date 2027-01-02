class_name Frade
extends Lutador
## O herói: anda, golpeia, ergue, colhe e comanda. O que é da classe vem de `comando.heroi`. A vida só volta por poção ou por atributo de item; a mana paga as habilidades e quem a enche é o golpe.
## Quem comanda (toque, teclado ou piloto) preenche `direcao` e `segurando` e chama `pedir()`.

## A esta distância não há parede no meio nem alvo fora da tela.
const PERTO := 1.6
## Fere sem ele bater: não conta como acerto dele para os poderes.
const SEM_A_MAO: Array[String] = ["vela_posta", "brasa_funda"]

var partida: Palco
## A ficha, as contas e a ordem dele.
var comando: Comando
## Quem deu o último golpe: aparece no painel de derrota.
var ultimo_agressor := ""
var corpo_mirado: Corpo
var protegido := false
## Atacar está apertado: repete o golpe e vai até quem está perto.
var segurando := false
## Habilidades que ele leva na barra e quanto falta para poder de novo.
var habilidades: Array[String] = []
var recargas: Dictionary = {}
## A ficha da classe e, nela, os números do corpo. O golpe é da arma, e muda com ela.
var _c: Dictionary = {}
var _r: Dictionary = {}
var _golpe: Dictionary = {}
var _arma: Dictionary = {}
## O golpe que está a sair: o da arma, ou o cabo do cajado em quem encostou.
var golpe_de_agora: Dictionary = {}
var _cabo_s := 0.0
## Quem o tiro da Varinha persegue até sair da ponta.
var _alvo_do_tiro: Lutador
## Mão Fria: como a lâmina sai com esta arma. Vazio = golpe comum.
var _mao_fria: Dictionary = {}
## Pancada: em quem foi a última, quantas seguidas, há quanto tempo; e quantos golpes acertaram desde o último corpo.
var _batido: Lutador
var _batidas := 0
var _desde_batida := 0.0
var _acertos := 0
var _desde_dano := INF
## Vida a mais (escudo) e quanto ela ainda dura.
var escudo := 0.0
var _escudo_s := 0.0
var mana := 0.0
var mana_maxima := 100
var _recurso: Dictionary = {}
var pocoes := 0
var _pocao_volta := 0.0
var _entre_goles := 0.0
var _sobra_de_cura := 0.0
## Quanto falta para a Guarda acabar.
var _guarda_s := 0.0
var _esquiva_s := 0.0
## O da poção, pendurado: some do cinto enquanto está na mão.
var frasco_no_cinto: Node3D
var _rumo_da_esquiva := Vector3.ZERO
var _vida: Dictionary = Dados.tabela("regras")["vida"]
var _esquiva: Dictionary = Dados.tabela("regras")["esquiva"]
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
var _podia: Array = []
var _habilidade := ""
var _entre_golpes := 0.0
var _vestido: Dictionary = {}
## Quantos golpes emendados e há quanto tempo saiu o último: só escolhe o gesto que se vê.
var _emendado := 0
var _desde_golpe := INF
# --- três peças da mesma armadura (conjuntos.json) ---
## Copista: golpes que acertaram desde o último que rendeu a dobrar.
var _golpes_certos := 0
## Cristal: quanto falta para poder haver outro escudo.
var _cristal_s := 0.0
## Cova: o passo que o golpe ainda está a dar, e por quanto tempo.
var _passo_do_golpe := Vector3.ZERO
var _passo_s := 0.0
## Finados: quanto dura a promessa da esquiva, quanto falta para haver outra, e a habilidade que já a leva.
var _finados_s := 0.0
var _finados_volta := 0.0
var _meio_custo := ""
# --- poderes lendários ---
## Terceira badalada: este golpe gira em volta. Vazio = golpe comum.
var _giro: Dictionary = {}
## Passo de claustro: a próxima habilidade sai crítica, e quanto mais depressa.
var _certeiro := false
var _pressa_pct := 0.0
# --- Tenebrário ---
## As velas acesas na arma. Só muda acertando, ou depois de muito tempo sem acertar ninguém.
var velas_acesas := 0
var _sem_acertar := 0.0
# --- escolhas do Golpe da arma ---
var _protege_s := 0.0
## Acertos seguidos na mesma pessoa.
var _seguido: Campones
var _seguidos := 0
var _desde_seguido := 0.0
## Quedas perto dele: o braço vai mais depressa.
var _ceifas := 0
var _ceifas_s := 0.0
## Este golpe sopra as sete.
var _sopra := false


static func novo(da_partida: Palco, onde: Vector3, com: Comando = null) -> Frade:
	var f := Frade.new()
	f.name = "Venancio"
	f.partida = da_partida
	f.comando = com if com else da_partida.meu
	f.terreno = da_partida.terreno
	f.position = onde
	f.equipe = "frade"
	f.ritmo_queda = 1.0
	f.max_atacantes = Vez.no_heroi(0)
	f._c = f.comando.heroi.da_classe()
	f._r = f._c["corpo"]
	f.habilidades = Classe.a_mostra(f._c)
	f.ator.slug = f._c["slug"]
	f._recurso = f._c["recurso"]
	f.vida_maxima = f.comando.heroi.vida_maxima()
	f.mana_maxima = f.comando.heroi.mana_maxima()
	f.mana = f.mana_maxima
	f.pocoes = int(f._vida["pocao"]["cargas"])
	f.dano = f.comando.heroi.dano()
	f._empunhar()
	return f


## A arma diz como se bate.
func _empunhar() -> void:
	_arma = comando.heroi.arma()
	_golpe = _arma["golpe"]
	golpe_de_agora = _golpe
	var r := comando.heroi.mao_fria()
	_mao_fria = r.merged(_arma["mao_fria"], true) if not r.is_empty() and not _golpe.has("forte") else {}  # a Varinha não lança lâmina: gela o próprio tiro
	alcance = float(_golpe["alcance"])
	cone = float(_golpe["cone"])
	ritmo_ataque = float(_golpe["ritmo"])


## Uma armadura inteira e uma arma, só no desenho (fotos e medidas de peso).
func mostrar(armadura: String, arma: String) -> void:
	for encaixe in Itens.ENCAIXES:
		ator.equipar(encaixe, Itens.modelo(Itens.feita(encaixe, 10, arma if encaixe == "arma" else armadura)))


## Nível, peça ou árvore mudou: números e corpo acompanham. O máximo cresce; a vida que ele tem fica como está.
func aplicar_heroi() -> void:
	var h := comando.heroi
	vida_maxima = h.vida_maxima()
	mana_maxima = h.mana_maxima()
	dano = h.dano()
	_empunhar()
	_trocou_de_suprema()
	if vivo():
		vida = clampi(vida, 1, vida_maxima)
	for encaixe in Itens.ENCAIXES:
		var veste := Itens.modelo(h.equipado[encaixe]) if h.equipado.has(encaixe) else Ator.DE_BAIXO
		if veste != _vestido.get(encaixe, Ator.DE_BAIXO):
			_vestido[encaixe] = veste
			ator.equipar(encaixe, veste)
	if frasco_no_cinto == null and not Ator.so_regras and _c["beber"].has("no_cinto"):
		frasco_no_cinto = ator.pendurar(_c["beber"]["no_cinto"]["id"], _c["beber"]["no_cinto"])
	mudar_vida(0)
	_por_mana(0.0)
	avisar_mana()


## A Suprema que ele leva; sem nenhuma aberta, a de sempre.
func ultimate() -> String:
	var u := comando.heroi.ultimate()
	return u if u != "" else _c["ultimate"]["habilidade"]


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


## O botão Corpo só existe quando os corpos não se erguem sozinhos (regras.json, erguer.modo).
static func corpo_no_botao() -> bool:
	return Dados.tabela("regras")["erguer"]["modo"] == "botao"


func pode_erguer() -> bool:
	return corpo_no_botao() and corpo_mirado != null and corpo_mirado.ergue and (partida.contas(self) < comando.contas_maximas or partida.tem_emprestado(self))


func pode_colher() -> bool:
	return corpo_no_botao() and corpo_mirado != null and mana < mana_maxima


func chamando() -> bool:
	return ator.acao == "summon" and preso()


var _regras_da_arvore: Dictionary = {}


## A habilidade como a árvore a deixa: a ficha dela, os graus e as escolhas escritas. A conta só se refaz quando os nós mudam.
func _da_arvore(nome_dela: String) -> Dictionary:
	var heroi := comando.heroi
	var g := maxi(heroi.grau(nome_dela), 1)
	var de := [g, heroi.nos.hash()]
	var feita: Array = _regras_da_arvore.get(nome_dela, [])
	if not feita.is_empty() and feita[0] == de:
		return (feita[1] as Dictionary).duplicate()
	var h: Dictionary = heroi.habilidades()[nome_dela]
	var r := h.duplicate()
	r["id"] = nome_dela
	if Arvore.existe(nome_dela):
		for campo: String in Arvore.item(nome_dela)["valores"]:
			_por_no_campo(r, campo, Arvore.valor(nome_dela, campo, g))
		var delas := heroi.escolhas_de(nome_dela)
		for id in delas:  # primeiro o que troca um número por outro; depois o que lhe soma e o multiplica
			if id in COM_NOME:
				r[id] = heroi.muda(id)
			else:
				_variar(r, heroi.muda(id), true)
		for id in delas:
			if id not in COM_NOME:
				_variar(r, heroi.muda(id), false)
		if float(h["mana"]) > 0.0:
			r["mana"] = maxf(float(r["mana"]), 1.0)
	_regras_da_arvore[nome_dela] = [de, r]
	return r.duplicate()


## Números da habilidade no grau que ele tem, com as escolhas escritas.
func regra_de(nome_dela: String) -> Dictionary:
	var heroi := comando.heroi
	var h: Dictionary = heroi.habilidades()[nome_dela]
	var r := _da_arvore(nome_dela)
	if nome_dela == ultimate():  # nenhuma linha nem poder encurta a Suprema
		return r
	for campo: String in ["raio", "raio_m"]:
		if r.has(campo):
			r[campo] = float(r[campo]) * heroi.vezes("area_pct")
	if h["faz"] == "por_vela":
		r["dura_s"] = float(r["dura_s"]) * heroi.vezes("duracao_pct")
	if h.get("principal", false):
		r["mana"] = float(r["mana"]) * heroi.principal_custa_vezes()
	r["mana"] = float(r["mana"]) * (1.0 - heroi.soma("custo_menor_pct") / 100.0)
	if pela_metade(nome_dela):
		r["mana"] = float(r["mana"]) * float(heroi.com_3("manto_de_finados")["mana_vezes"])
	if float(r["recarga_s"]) > 0.0:  # sem recarga continua sem recarga
		var minima := minf(float(Dados.tabela("combate")["recarga_minima_s"]), float(r["recarga_s"]))  # a que já nasce mais curta não encurta mais
		r["recarga_s"] = maxf(float(r["recarga_s"]) * heroi.demora_a_mais(nome_dela) * (1.0 - heroi.soma("recarga_pct") / 100.0), minima)
	return r


## Manto de Finados: esta habilidade sai agora por metade da mana? A Ultimate não.
func pela_metade(nome_dela: String) -> bool:
	return (_finados_s > 0.0 or _meio_custo == nome_dela) and not Classe.e_suprema(nome_dela) and not comando.heroi.com_3("manto_de_finados").is_empty()


## "ultima.dano" é o campo dano dentro de ultima.
static func _por_no_campo(r: Dictionary, campo: String, valor: float) -> void:
	var partes := campo.split(".")
	if partes.size() == 1:
		r[campo] = valor
	else:
		r[partes[0]] = (r[partes[0]] as Dictionary).merged({partes[1]: valor}, true)


## Estas escolhas falam de mana que entra, e não do preço da habilidade: ficam com o nome delas em `regra_de`.
const COM_NOME: Array[String] = ["estalar_mana", "trevas_mana", "besta_mana"]
## Como o campo se chama em `muda` e como se chama na habilidade.
const CAMPO := {"recarga": "recarga_s", "dura": "dura_s", "a_cada": "a_cada_s", "puxa": "puxa_m", "salto": "salto_m", "extras": "extras_maximos", "extra_dura": "extra_dura_s"}


## `x_vezes` multiplica o campo x, `x_mais` soma; o resto é regra nova, que o verbo da habilidade lê.
static func _variar(r: Dictionary, muda: Dictionary, trocas: bool) -> void:
	for m: String in muda:
		if trocas == (m.ends_with("_vezes") or m.ends_with("_mais")):
			continue
		var nome := m.trim_suffix("_vezes").trim_suffix("_mais")
		var campo: String = CAMPO.get(nome, nome)
		var numero: bool = r.get(campo) is float or r.get(campo) is int
		if m == "ultima_dano_vezes":
			_por_no_campo(r, "ultima.dano", float(r["ultima"]["dano"]) * float(muda[m]))
		elif m == "mana_vezes" and float(r["mana"]) == 0.0:  # a que não custa mana: é a que ela devolve
			r[m] = muda[m]
		elif m.ends_with("_vezes") and numero:
			r[campo] = float(r[campo]) * float(muda[m])
		elif m == "dano_vezes" and r.has(m):  # as principais contam em vezes o golpe dele
			r[m] = float(r[m]) * float(muda[m])
		elif m.ends_with("_mais") and numero:
			r[campo] = float(r[campo]) + float(muda[m])
		else:
			r[m] = muda[m]


## Um efeito devolve parte da recarga que falta contar, sobre a recarga inteira, ou uns segundos.
func devolver_recarga(nome_dela: String, volta_pct: float, segundos := 0.0) -> void:
	if float(recargas.get(nome_dela, 0.0)) <= 0.0:
		return
	recargas[nome_dela] = maxf(float(recargas[nome_dela]) - float(regra_de(nome_dela)["recarga_s"]) * volta_pct / 100.0 - segundos, 0.0)
	if _neste_aparelho():
		Eventos.recarga_mudou.emit(nome_dela, recargas[nome_dela])


func pode_usar(nome_dela: String) -> bool:
	if nome_dela not in habilidades or float(recargas.get(nome_dela, 0.0)) > 0.0:
		return false
	if nome_dela == ultimate() and comando.suprema_em_curso():
		return false
	var h := regra_de(nome_dela)
	if not cabe_o_custo(float(h["mana"])):
		return false
	if h.has("minimo_lacaios") and partida.lacaios_de(self).filter(func(l: Lacaio) -> bool: return l.pronto).size() < int(h["minimo_lacaios"]):
		return false
	if h.has("recusa_sem") and partida.quem_arde(h, self).is_empty():
		return false
	if h.has("corpo_a_ate_m"):
		return partida.corpo_perto(global_position, float(h["corpo_a_ate_m"])) != null
	if h.has("cone_graus"):
		return partida.tem_para_a_corrente(h, self)
	return not h.has("minimo_corpos") or h.has("lacaio_dano_pct") or partida.corpo_perto(global_position, float(h["raio"]), true) != null


## Na vitória ele toca a campainha uma vez, e o bairro inteiro se ergue.
func celebrar() -> void:
	direcao = Vector3.ZERO
	agir("summon", float(_erguer["ritmo"]), INF, {"campainha": _erguer["campainha_anim_s"], "cortejo": _erguer["efeito_anim_s"]})


func morrer() -> void:
	largar_a_suprema()
	comando.apagar_o_chao()
	por_velas(0)
	_largar_corpo()
	super()


## De pé outra vez, com a vida, a mana e as poções cheias: a volta ao Santuário.
func reviver() -> void:
	vida = vida_maxima
	escudo = 0.0
	_guarda_s = 0.0
	Eventos.guarda_ligou.emit(0.0)
	mana = mana_maxima
	_esquiva_s = 0.0
	encher_pocoes()
	avisar_mana()
	_valeu = false
	_corpo = null
	_nascendo = null
	_habilidade = ""
	_guardado_s = 0.0
	_imune = 1.0
	agarrado = 0.0
	var da_ultimate := falta_a_ultimate()
	recargas.clear()
	repor_a_ultimate(da_ultimate)
	_certeiro = false
	_cristal_s = 0.0
	_finados_s = 0.0
	_finados_volta = 0.0
	_meio_custo = ""
	_passo_s = 0.0
	add_to_group(GRUPO)
	ator.levantar()
	mudar_vida(0)


# --- a Ultimate ---

## A última vela apagou-se: a recarga começa agora, inteira.
func recarregar_a_ultimate() -> void:
	repor_a_ultimate(float(da_ultimate()["recarga_s"]))


func da_ultimate() -> Dictionary:
	return _c["habilidades"][ultimate()]


## Do toque ao estrondo: o gesto e as velas.
func faz_o_oficio() -> bool:
	return comando.trevas.ativas() or _habilidade == ultimate() and da_ultimate()["faz"] == "acender_trevas" and preso()


## Ele caiu ou a cidade já é dele: as velas apagam-se sem ferir, a Besta desfaz-se, e a recarga começa na mesma.
func largar_a_suprema() -> void:
	if comando.besta:
		comando.besta.cair()
	if comando.trevas.ativas():
		comando.trevas.largar()
		recarregar_a_ultimate()


## Trocou de Suprema na árvore: a que estava em cena acaba, e a recarga passa para a nova. Trocar não a encurta.
func _trocou_de_suprema() -> void:
	if comando.besta and ultimate() != comando.besta.regra["id"]:
		comando.besta.cair()
	for u in Classe.supremas(_c):
		if u != ultimate() and float(recargas.get(u, 0.0)) > 0.0:
			var falta := float(recargas[u])
			recargas.erase(u)
			repor_a_ultimate(maxf(falta, falta_a_ultimate()))


func falta_a_ultimate() -> float:
	return float(recargas.get(ultimate(), 0.0))


## O que se guarda no save: a meio da contagem, a recarga inteira.
func ultimate_a_salvar() -> float:
	return float(da_ultimate()["recarga_s"]) if comando.suprema_em_curso() else falta_a_ultimate()


func repor_a_ultimate(falta: float) -> void:
	if falta <= 0.0:
		return
	recargas[ultimate()] = falta
	if _neste_aparelho():
		Eventos.recarga_comecou.emit(ultimate(), float(da_ultimate()["recarga_s"]))
		Eventos.recarga_mudou.emit(ultimate(), falta)


## Terceira badalada: o golpe que está a acertar gira em volta toda.
func girar_agora(como: Dictionary) -> void:
	_giro = como


## Passo de claustro.
func acertar_em_cheio(mais_depressa_pct: float) -> void:
	_certeiro = true
	_pressa_pct = mais_depressa_pct


func _tentar(acao: String) -> bool:
	if acao == "beber":  # andando, batendo ou esquivando
		if pode_beber():
			beber()
		elif pocoes > 0 and _entre_goles > 0.0:
			return false
		elif _neste_aparelho():
			Eventos.recusou.emit(acao)
		return true
	if acao == "esquivar" and pode_esquivar():
		_esquivar()
		return true
	if esquivando():
		return false
	if acao == "atacar":
		if preso() and not _pode_desistir() or _entre_golpes > 0.0:
			return false
		_largar_corpo()
		_golpear()
		return true
	if preso():
		return false
	if acao == "usar" and partida.usar_aqui():
		pass
	elif acao == "erguer" and pode_erguer():
		_comecar_a_erguer()
	elif acao == "colher" and pode_colher():
		_comecar_a_colher()
	elif acao in habilidades and pode_usar(acao):
		_comecar_habilidade(acao)
	elif float(recargas.get(acao, 0.0)) > 0.0 and float(recargas[acao]) < float(_controle["botao_guardado_s"]):
		return false  # falta um nada: o botão fica guardado
	else:
		if _neste_aparelho():
			_recusar(acao)
	return true


func _recusar(acao: String) -> void:
	Eventos.recusou.emit(acao)
	if acao in habilidades and float(recargas.get(acao, 0.0)) <= 0.0:
		var h := regra_de(acao)
		if h.has("recusa_diz") and cabe_o_custo(float(h["mana"])):
			Eventos.recusou_porque.emit(acao, h["recusa_diz"])


## A mira é do jogo, não do dedo: o mais perto, com preferência para o lado do direcional.
## `a_vista` = só quem está na tela e sem parede no meio (o que sai em linha reta).
## `area` = o golpe pega mais de um: cada pessoa a mais que ele apanharia vale uns metros de distância (regras.json, mira).
## {"raio"} = estouro em volta do alvo; {"largura", "comprido"} = linha que passa por ele.
func _mirar_golpe(ate: float, a_vista := false, area := {}) -> Lutador:
	var melhor: Lutador = null
	var nota := INF
	for c: Lutador in partida.camponeses:
		if not rival(c) or distancia(c) > ate or (c as Campones).estado in [Campones.Estado.ENTRA, Campones.Estado.FOGE]:
			continue
		if a_vista and distancia(c) > PERTO and not ve(c):
			continue
		var d := c.global_position - global_position
		d.y = 0.0
		var n := d.length()
		if direcao != Vector3.ZERO:
			n -= float(_golpe["mira_pelo_direcional"]) * d.normalized().dot(direcao)
		if not area.is_empty():
			var mira: Dictionary = Dados.tabela("regras")["mira"]
			n -= float(mira["cada_um_a_mais_vale_m"]) * mini(_pega_a_mais(c, area), int(mira["conta_ate"]))
		if n < nota:
			nota = n
			melhor = c
	return melhor


## O que o golpe da arma pega de uma vez, para a mira escolher o meio deles. Só o que sai de longe: de perto, bate no mais perto.
func _area_do_golpe() -> Dictionary:
	if _golpe.has("forte"):  # só o quarto tiro quer gente em fila
		return {"largura": float(_golpe["tiro"]["largura"]), "comprido": alcance} if _e_o_forte(_a_seguir()) else {}
	if atira():
		return {"raio": float(_golpe["tiro"]["raio"])}
	return {"largura": float(_mao_fria["largura"]), "comprido": ate_onde_bate()} if lanca() else {}


func _area_de(h: Dictionary) -> Dictionary:
	if h.has("puxa_m"):
		return {"raio": float(h["puxa_m"])}
	return {"largura": float(h["largura"]), "comprido": float(h["alcance"])} if h.has("largura") else {}


## Quantos mais um golpe em `alvo` apanharia.
func _pega_a_mais(alvo: Lutador, area: Dictionary) -> int:
	var n := 0
	var rumo := alvo.global_position - global_position
	rumo.y = 0.0
	rumo = rumo.normalized()
	for c: Campones in partida.camponeses:
		if c == alvo or not c.na_luta():
			continue
		if area.has("raio"):
			n += int(c.distancia(alvo) <= float(area["raio"]))
		else:
			var d := c.global_position - global_position
			var frente := d.dot(rumo)
			n += int(frente > 0.0 and frente <= float(area["comprido"]) and absf(d.dot(rumo.cross(Vector3.UP))) <= float(area["largura"]) / 2.0 + LaminaFria.CORPO)
	return n


## Está na tela, e o caminho até lá é livre.
func ve(c: Lutador) -> bool:
	return partida.no_quadro(c.position) and (terreno == null or terreno.em_reta(position, c.position))


func atira() -> bool:
	return _golpe.has("tiro")


## Até onde o golpe dele chega, de perto ou de longe.
func ate_onde_bate() -> float:
	return float(_mao_fria["alcance"]) if lanca() else alcance


## Alguém encostou e o cabo já pode sair outra vez.
func _alvo_do_cabo() -> Lutador:
	if not _golpe.has("cabo") or _cabo_s > 0.0:
		return null
	return _mirar_golpe(float(_golpe["cabo"]["a_ate_m"]))


func _golpear() -> void:
	var alvo := _alvo_do_cabo()
	golpe_de_agora = _golpe
	if alvo:
		golpe_de_agora = _golpe["cabo"]
		_cabo_s = float(golpe_de_agora["a_cada_s"])
	else:
		alvo = _mirar_golpe(maxf(float(_golpe["alcance_mira"]), ate_onde_bate() + _passo_a_dar() if not atira() else 0.0), atira() or lanca(), _area_do_golpe())
	var regra := golpe_de_agora
	_alvo_do_tiro = alvo
	if alvo:
		olhar_para(alvo.global_position)
	else:
		var lenha := partida.lenha_em(global_position, float(Dados.tabela("mundo")["conquista"]["tranqueira"]["heroi_vira_a_m"]))
		if not lenha.is_empty():
			olhar_para(Palco.na_tranqueira(lenha, global_position))
		elif direcao != Vector3.ZERO:
			olhar_para(global_position + direcao)
	# depois do acerto já pode andar ou usar outro botão; só o golpe seguinte espera o fim
	var ritmo := float(regra["ritmo"]) * (comando.heroi.vezes("velocidade_ataque_pct") + _ceifas * float(comando.heroi.muda("golpe_que_ceifa").get("ritmo_pct", 0.0)) / 100.0)
	_sopra = _arma.has("velas") and velas_acesas >= int(_arma["velas"]["quantas"])
	agir("attack", ritmo, float(regra["anda_anim_s"]), {}, _arma["velas"]["gesto"] if _sopra else _gesto_do_golpe())
	_entre_golpes = float(_arma["velas"]["livre_anim_s"] if _sopra else regra["livre_anim_s"]) / ritmo
	_dar_o_passo(alvo)
	Eventos.golpe_no_ar.emit(self)


## Couro da Cova: quanto o golpe de perto se adianta (0 = não veste três, ou bate de longe).
func _passo_a_dar() -> float:
	return float(comando.heroi.com_3("couro_da_cova").get("passo_m", 0.0)) if not atira() and not lanca() else 0.0


## Só se o alvo está fora do alcance por menos do que o passo, e sem parede no meio. Para antes de encostar nele.
func _dar_o_passo(alvo: Lutador) -> void:
	var passo := _passo_a_dar()
	if passo <= 0.0 or alvo == null:
		return
	var longe := distancia(alvo)
	if longe <= alcance or longe > alcance + passo or terreno and not terreno.em_reta(position, alvo.position):
		return
	_passo_s = float(comando.heroi.com_3("couro_da_cova")["passo_s"])
	var d := alvo.global_position - global_position
	d.y = 0.0
	_passo_do_golpe = d.normalized() * passo / _passo_s


func _seguir_o_passo(delta: float) -> void:
	if _passo_s <= 0.0:
		return
	var agora := minf(delta, _passo_s)
	_passo_s -= agora
	for c: Lutador in partida.camponeses:  # não atravessa ninguém
		if c.vivo() and distancia(c) < PERTO * 0.6 and (c.global_position - global_position).dot(_passo_do_golpe) > 0.0:
			_passo_s = 0.0
			return
	mover(_passo_do_golpe * agora)


## Três gestos seguidos, um emendado no outro. Demorou, recomeça no primeiro. Dano e tempo são os mesmos nos três.
func _gesto_do_golpe() -> Dictionary:
	var g: Dictionary = golpe_de_agora["gestos"]
	var nomes: Array = g["anims"]
	var emenda := _desde_golpe <= float(g["emenda_ate_s"])
	_emendado = _a_seguir()
	var seco := emenda and ator.gesto != "" and ator.gesto_em() <= float(g["corte_seco_ate_anim_s"])
	_desde_golpe = 0.0
	return {"anim": nomes[_emendado], "depois": float(g["depois"]), "por_cima": g.get("por_cima", false),
		"mistura": 0.0 if seco else float(g["mistura_emenda_s"] if emenda else g["mistura_s"])}


## O lugar do próximo golpe na série: demorou, recomeça.
func _a_seguir() -> int:
	var g: Dictionary = golpe_de_agora["gestos"]
	return (_emendado + 1) % (g["anims"] as Array).size() if _desde_golpe <= float(g["emenda_ate_s"]) else 0


## Na Varinha, o último da série é o que atravessa.
func _e_o_forte(qual: int) -> bool:
	return _golpe.has("forte") and qual == (_golpe["gestos"]["anims"] as Array).size() - 1


## O elemento do tiro da Varinha: o da arma; de osso, a Mão Fria gela-o.
func elemento_do_tiro() -> String:
	var e := comando.heroi.elemento_da_arma()
	return "frio" if e == "" and not comando.heroi.mao_fria().is_empty() else e


## O da habilidade que está a fazer. Vazio = o da classe.
func elemento_da_habilidade() -> String:
	return String(comando.heroi.habilidades().get(_habilidade, {}).get("elemento", ""))


## O golpe que atira, do Cajado ou da Varinha. A mão segue quem ele mirou até ao instante de atirar.
func _atirar(vezes: float) -> void:
	var critico := comando.critico.sai(comando.heroi.chance_no_golpe())
	if not _golpe.has("forte"):
		partida.atirar_bola(self, _golpe, vezes, critico)
		return
	if is_instance_valid(_alvo_do_tiro) and _alvo_do_tiro.vivo():
		olhar_para(_alvo_do_tiro.global_position)
	var forte := _e_o_forte(_emendado)
	var golpe := _golpe
	if forte and not comando.heroi.mao_fria().is_empty():
		golpe = _golpe.merged({"forte": (_golpe["forte"] as Dictionary).merged(_arma["mao_fria"], true)}, true)
	partida.atirar_da_varinha(self, golpe, vezes, critico, forte)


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
	return ator.ponto(_arma["ponta"] if nome_dele == "cajado" and _arma.has("ponta") else _c["pontos"][nome_dele])


## Mão Fria: a lâmina sai da mão.
func lanca() -> bool:
	return not _mao_fria.is_empty()


## O golpe de agora é o que apaga as velas da arma.
func sopra() -> bool:
	return _sopra


## Quanto vale o golpe de agora, sobre a base: o passo do combo.
func _passo_do_combo() -> float:
	var combo: Array = _arma["combo"]
	return float(combo[_emendado % combo.size()])


## O cajado atira, e com o cabo joga para trás quem encostou. A pá pesa num só, e um pouco nos do lado.
func _golpe_no_ponto() -> void:
	var regra := golpe_de_agora
	var no_cabo := regra.has("a_cada_s")
	comando.novo_golpe()
	_giro = {}
	if _sopra:
		_apagar_as_sete()
		return
	comando.heroi.registro.aconteceu("golpe_saiu", {"com": "golpe", "onde": global_position})
	if not _giro.is_empty() and _girar(regra):
		return
	if not no_cabo and lanca():
		_lancar()
		return
	if not no_cabo and atira():
		_atirar(_passo_do_combo())
		return
	var pegos := alvos_a_frente(float(regra["alcance"]), float(regra["cone"])).slice(0, int(regra["alvos"]))
	if pegos.is_empty():
		partida.golpe_no_vazio(global_position + global_basis.z * float(regra["alcance"]) * 0.8)
		return
	partida.mirar_em(pegos[0], self)
	if not no_cabo:
		golpe_pegou(pegos[0])
	var vezes := float(regra["vezes"]) if no_cabo else _passo_do_combo()
	var critico := comando.critico.sai(comando.heroi.chance_no_golpe())
	var elemento := comando.heroi.elemento_da_arma()
	var certo := "pancada" if _arma.get("pancada", false) else ""
	if regra.has("fagulhas"):
		Eventos.fagulhou.emit(self, elemento)
	var outros := float(regra.get("outros_vezes", 1.0))
	ferir_a_todos(pegos, func(c: Campones, saiu: bool) -> int: return comando.golpe_em(c, vezes * (1.0 if c == pegos[0] else outros), saiu, elemento),
		elemento, "golpe", critico, func(c: Campones, _tirou: int) -> void: _afastar(c, regra), certo)
	if not no_cabo:
		_pesar(pegos[0] as Campones)


## O golpe que gira: todos os que estão em volta, ao alcance da arma. Com Mão Fria, três lâminas em leque. O cajado sem ninguém ao pé atira a
## bola com a mesma força. Devolve se foi ele que resolveu o golpe.
func _girar(regra: Dictionary) -> bool:
	var vezes := _passo_do_combo() * float(_giro["dano_vezes"])
	var critico := comando.critico.sai(comando.heroi.chance_no_golpe())
	if lanca():
		var ja: Array[Lutador] = []
		for lado: float in [-0.5, 0.0, 0.5]:
			partida.lancar_lamina(self, _mao_fria, vezes * float(_mao_fria["dano_vezes"]), critico, {"virada": deg_to_rad(float(_giro["leque_da_lamina_graus"])) * lado, "ja": ja})
		return true
	var ate := float((_golpe["cabo"] if _golpe.has("cabo") else _golpe).get("gira_m", (_golpe["cabo"] if _golpe.has("cabo") else _golpe)["alcance"]))
	var pegos := alvos_a_frente(ate, -1.0)
	if pegos.is_empty():
		if atira():
			_atirar(vezes)
		return atira()
	Eventos.girou.emit(self, ate)
	partida.mirar_em(pegos[0], self)
	golpe_pegou(pegos[0])
	var elemento := comando.heroi.elemento_da_arma()
	ferir_a_todos(pegos, func(c: Campones, saiu: bool) -> int: return comando.golpe_em(c, vezes, saiu, elemento), elemento, "golpe", critico,
		func(c: Campones, _tirou: int) -> void: _afastar(c, regra))
	return true


## O golpe da arma empurra quem apanha; quem cai vai mais longe.
func _afastar(c: Campones, regra: Dictionary) -> void:
	var fora := c.global_position - global_position
	fora.y = 0.0
	c.empurrar(fora.normalized() * float(regra["empurra_m"] if c.vivo() else regra["empurra_na_queda_m"]) * float(c.ficha["empurrao"]))


## Um golpe só em muita gente: o sorteio do crítico já saiu e vale para todos, e a conta do herói faz-se uma vez.
## `quanto(alvo, saiu) -> int`. `depois(alvo, tirou)` = o que o golpe ainda lhe faz: estado, empurrão. `certo` = ver `Comando.critico_em`.
func ferir_a_todos(alvos: Array, quanto: Callable, elemento: String, com: String, critico: bool, depois := Callable(), certo := "") -> void:
	Conta.abrir()
	for c: Campones in alvos:
		var antes := c.vida
		if c.vivo():  # pode ter caído com o gelo de um vizinho, neste mesmo golpe
			var saiu := comando.critico_em(c, critico, certo)
			ferir_com(c, quanto.call(c, saiu), elemento, com, saiu)
		if depois.is_valid():
			depois.call(c, antes - c.vida)
	Conta.largar()


## Um golpe ou uma habilidade dele em alguém, com o que os efeitos esperam.
func ferir_com(c: Campones, quanto: int, elemento: String, com: String, critico: bool) -> void:
	var com_a_arma := com in ["golpe", "golpe_em_volta", "lamina_fria"]
	var antes := c.antes_do_golpe()
	var estava := c.como_esta()
	if not c.apanhar(quanto, self, elemento, com):
		return
	roubar_vida(int(antes["vida"]) - c.vida, c.global_position)
	if critico:
		Eventos.critico.emit(c)
	partida.depois_do_golpe(c, antes, comando, self, elemento, "pancada" if com == "golpe" and _arma.get("pancada", false) else com, critico)
	if com not in SEM_A_MAO:
		comando.heroi.registro.aconteceu("golpe_acertou", {"com": "golpe" if com_a_arma else com, "alvo": c, "onde": c.global_position, "estava": estava})


## O que só a pancada faz: a segunda na mesma pessoa a deixa no lugar, e de tantas em tantas a terra devolve um corpo.
func _pesar(em: Campones) -> void:
	if _golpe.has("segunda_na_mesma"):
		_batidas = _batidas + 1 if _batido == em and _desde_batida <= float(Dados.tabela("elementos")["acertos_em_s"]) else 1
		_batido = em
		_desde_batida = 0.0
		if _batidas >= 2:
			_batidas = 0
			em.por_estado(_golpe["segunda_na_mesma"], 0, self)
	if _golpe.has("corpo_a_cada"):
		_acertos += 1
		if _acertos >= int(_golpe["corpo_a_cada"]) and partida.desenterrar(global_position + global_basis.z * 0.9 + global_basis.x * 0.7, self):
			_acertos = 0


## Mão Fria: uma lâmina de frio corre em linha reta. Se pega alguém, gera mana como o golpe.
func _lancar() -> void:
	var critico := comando.critico.sai(comando.heroi.chance_no_golpe())
	partida.lancar_lamina(self, _mao_fria, _passo_do_combo() * float(_mao_fria["dano_vezes"]), critico)


func _comecar_habilidade(nome_dela: String) -> void:
	_largar_corpo()
	_valeu = false
	_habilidade = nome_dela
	var h := regra_de(nome_dela)
	_meio_custo = nome_dela if pela_metade(nome_dela) else ""  # começou a tempo: vale, ainda que o gesto acabe depois
	var alvo := _mirar_golpe(float(h.get("alcance", 10.0)), false, _area_de(h))
	if alvo and h["mira"]:
		olhar_para(alvo.global_position)
	var marcos := {"habilidade": h["efeito_anim_s"]}
	if h["animacao"] == "summon":
		marcos["campainha"] = _erguer["campainha_anim_s"]
	_pressa_pct = 0.0
	if nome_dela != ultimate():
		comando.heroi.registro.aconteceu("habilidade_vai", {"habilidade": nome_dela, "sem_apanhar_s": _desde_dano})
	agir(h["animacao"], float(h["ritmo"]) / float(h.get("gesto_vezes", 1.0)) * (1.0 + _pressa_pct / 100.0), float(h["livre_anim_s"]), marcos, _como(h))


func _valer_habilidade() -> void:
	var qual := _habilidade
	if qual == "" or not pode_usar(qual) or comando.heroi.habilidades()[qual].has("cone_graus") and partida.primeiro_da_corrente(regra_de(qual), self) == null:  # o lacaio caiu ou o corpo sumiu no meio do gesto
		_habilidade = ""
		ator.soltar()
		if _neste_aparelho():
			Eventos.recusou.emit(qual)
		return
	_valeu = true
	comando.novo_golpe()
	var h := regra_de(qual)
	if qual != ultimate():  # a dela só começa a contar depois da última vela
		recargas[qual] = float(h["recarga_s"])
		if _neste_aparelho() and float(h["recarga_s"]) > 0.0:
			Eventos.recarga_comecou.emit(qual, float(h["recarga_s"]))
	pagar(float(h["mana"]))
	if pela_metade(qual):
		_finados_s = 0.0
		_finados_volta = float(comando.heroi.com_3("manto_de_finados")["a_cada_s"])
	_meio_custo = ""
	if h.has("sai_de"):
		Eventos.habilidade_saiu.emit(qual, ponto(h["sai_de"]))
	var pegou := 0
	var pegos: Array[Campones] = []
	h["critico_certo"] = _certeiro and qual != ultimate()
	match h["faz"]:
		"soprar":
			pegos = partida.soprar(h, self)
			pegou = pegos.size()
		"por_vela":
			var perto := _mirar_golpe(float(h["alcance"]) + float(h["raio_m"]))
			partida.por_vela(_ate_onde_crava(perto, h), h, self)
		"apagar_todos":
			pegou = partida.apagar_todos(h, self)
		"mandar_avancar":
			var alvo := _mirar_golpe(float(h["alcance"]))
			var ponto := alvo.global_position if alvo else global_position + global_basis.z * float(h["sem_alvo_a_frente"])
			var mira := partida.mira_da_ordem(alvo, ponto, self)
			partida.mandar_avancar(mira["ponto"], mira["alvo"], h, self)
		"lancar_estilhaco":
			var critico: bool = h["critico_certo"] or comando.critico.sai(comando.heroi.chance_de_critico())
			for i in int(h.get("lascas", 1)):
				partida.lancar_estilhaco(self, h, critico, deg_to_rad(float(h.get("leque_graus", 0.0))) * (i / maxf(float(h.get("lascas", 1)) - 1.0, 1.0) - (0.5 if h.has("lascas") else 0.0)))
		"soltar_corrente":
			partida.soltar_corrente(h, self, h["critico_certo"] or comando.critico.sai(comando.heroi.chance_de_critico()))
			pegou = 1
		"erguer_a_besta":
			partida.erguer_a_besta(h, self)
		"acender_trevas":
			partida.acender_trevas(h, self)
		"estalar_corpo":
			pegou = partida.estalar_corpo(h, self)
		"erguer_cortejo":
			partida.erguer_cortejo(h, self)
		"abrir_cova":
			var perto := _mirar_golpe(float(h["alcance"]), false, _area_de(h))
			partida.abrir_cova(perto.global_position if perto else global_position + global_basis.z * float(h["sem_alvo_a_frente"]), h, self)
	if qual != ultimate():
		_certeiro = false
	for id in comando.heroi.escolhas_de(qual):
		comando.valeu(id + ".usada")
	comando.heroi.registro.aconteceu("habilidade_valeu", {"com": qual, "habilidade": qual, "onde": global_position, "pegou": pegou, "pegos": pegos})


## Um pouco antes do alvo, para o apanhar logo; sem ninguém, à frente dele. Nunca além do braço, nem dentro da parede.
func _ate_onde_crava(alvo: Lutador, h: Dictionary) -> Vector3:
	var onde := global_position + global_basis.z * float(h["sem_alvo_a_frente"])
	if alvo:
		var d := alvo.global_position - global_position
		d.y = 0.0
		onde = global_position + d.normalized() * clampf(d.length() - 1.0, 0.8, float(h["alcance"]))
	return terreno.limitar(global_position, onde, 0.3) if terreno else onde


# --- Tenebrário ---

func por_velas(quantas: int) -> void:
	if quantas != velas_acesas:
		velas_acesas = quantas
		Eventos.velas_da_arma.emit(self, velas_acesas)


## Onde está a ponta de cada vela da arma, no mundo.
func pontas_das_velas() -> Array[Vector3]:
	var saida: Array[Vector3] = []
	for em: Array in _arma["velas"]["bicos"]:
		saida.append(ator.ponto({"osso": _c["pontos"]["cajado"]["osso"], "em": em}))
	return saida


## O golpe depois da sétima: tudo em volta, ou, com Mão Fria, um sopro em frente. Sem ninguém ao alcance as velas ficam.
func _apagar_as_sete() -> void:
	var v: Dictionary = _arma["velas"]
	var em_frente := lanca()
	var raio := float(v["sopro_m"] if em_frente else v["raio_m"])
	var pegos := alvos_a_frente(raio, float(v["sopro_cone"]) if em_frente else -1.0).filter(func(c: Campones) -> bool: return c.na_luta())
	if pegos.is_empty():
		partida.golpe_no_vazio(global_position + global_basis.z)
		return
	Eventos.tenebrario_soprou.emit(self, raio, em_frente)
	partida.mirar_em(pegos[0], self)
	golpe_pegou(pegos[0])
	por_velas(0)
	var elemento := comando.heroi.elemento_da_arma()
	var critico := comando.critico.sai(comando.heroi.chance_no_golpe())
	ferir_a_todos(pegos, func(c: Campones, saiu: bool) -> int: return comando.golpe_em(c, float(v["golpe_vezes"]), saiu, elemento), elemento, "golpe_em_volta", critico)
	comando.heroi.registro.aconteceu("apagou_as_velas", {"onde": global_position})


## Muito tempo sem acertar ninguém: apagam-se uma a uma.
func _passo_das_velas(delta: float) -> void:
	if velas_acesas == 0:
		return
	if not _arma.has("velas"):
		por_velas(0)
		return
	_sem_acertar += delta
	if _sem_acertar >= float(_arma["velas"]["sem_acertar_s"]) + float(_arma["velas"]["apaga_uma_a_cada_s"]):
		_sem_acertar -= float(_arma["velas"]["apaga_uma_a_cada_s"])
		por_velas(velas_acesas - 1)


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
		_meio_custo = ""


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
		_valeu = true
		partida.confirmar_lacaio(_nascendo, _corpo)


func _ao_impacto(acao: String) -> void:
	if acao == "attack":
		_golpe_no_ponto()
	elif acao == "cast" and _corpo:
		_valeu = true
		var ganho := devolver_mana(partida.mana_de(_corpo, self))
		_corpo.afundar(float(_colher["corpo_afunda_s"]))
		comando.heroi.registro.aconteceu("colheu", {"onde": _corpo.global_position})
		Eventos.corpo_recolhido.emit(_corpo.global_position, ganho)


# --- vida ---
# A vida só sobe por poção (`beber`) ou por atributo de item (`curar_por_item`). Quem mexer nela passa por aqui.

## Tira ou põe vida, entre 0 e o máximo.
func mudar_vida(quanto: int) -> void:
	vida = clampi(vida + quanto, 0, vida_maxima)
	vida_mudou.emit(vida, vida_maxima)
	if _neste_aparelho():
		Eventos.vida_mudou.emit(vida, vida_maxima, roundi(escudo))


## O que os atributos das peças devolvem, com o teto por golpe e o da soma deles por segundo. Devolve quanto entrou.
func curar_por_item(quanto: float) -> int:
	if not vivo() or quanto <= 0.0:
		return 0
	_sobra_de_cura += comando.cura_de_item.deixar(comando.cabe_no_golpe("vida_pct", quanto, vida_maxima), vida_maxima * float(_vida["cura_por_item"]["teto_pct_por_s"]) / 100.0)
	var inteiro := floori(_sobra_de_cura + 0.001)  # três terços são um
	_sobra_de_cura = maxf(_sobra_de_cura - inteiro, 0.0)
	var entra := mini(inteiro, vida_maxima - vida)
	if entra > 0:
		mudar_vida(entra)
	return entra


## Roubo de vida: uma parte do que o golpe ou a habilidade dele tirou de verdade.
func roubar_vida(tirou: int, de: Vector3) -> void:
	var entrou := curar_por_item(tirou * comando.heroi.soma("roubo_de_vida_pct") / 100.0)
	if entrou > 0:
		Eventos.roubou_vida.emit(de, entrou)


## Vida a mais, por cima da barra: apanha primeiro e some sozinha.
func ganhar_escudo(quanto: float, teto: float, dura_s: float) -> void:
	escudo = maxf(minf(escudo + quanto, teto), escudo)
	_escudo_s = maxf(_escudo_s, dura_s)
	mudar_vida(0)


func _gastar_escudo(delta: float) -> void:
	if escudo <= 0.0:
		return
	_escudo_s -= delta
	if _escudo_s <= 0.0:
		escudo = 0.0
		mudar_vida(0)


# --- poção ---

func pode_beber() -> bool:
	return vivo() and pocoes > 0 and vida < vida_maxima and _entre_goles <= 0.0 and agarrado <= 0.0


## Um gole, andando ou no meio do golpe: não corta nada.
func beber() -> void:
	var p: Dictionary = _vida["pocao"]
	pocoes -= 1
	_entre_goles = float(p["entre_goles_s"])
	var cura := roundi(vida_maxima * float(p["cura_pct"]) / 100.0 * comando.heroi.vezes("cura_da_pocao_pct"))
	mudar_vida(cura)
	contar_pocoes()
	var como: Dictionary = _c["beber"]
	var g: Dictionary = como["a_correr"] if ator.acao == "run" else como["gesto"]
	ator.por_cima(g["anim"], g["raizes"], g["soltos"], float(como["entra_s"]), float(como["sai_s"]))
	Eventos.bebeu.emit(self, cura)


func ganhar_pocoes(quantas: int) -> void:
	var antes := pocoes
	pocoes = mini(pocoes + quantas, int(_vida["pocao"]["cargas"]))
	if pocoes == int(_vida["pocao"]["cargas"]):
		_pocao_volta = 0.0
	if pocoes != antes:
		contar_pocoes()


## Santuário, nível novo, bairro tomado, volta da morte. A vida não muda.
func encher_pocoes() -> void:
	ganhar_pocoes(int(_vida["pocao"]["cargas"]))


## O fôlego do fim de uma onda.
func descansar_da_onda(vida_pct: float, quantas_pocoes: int) -> void:
	if vivo():
		mudar_vida(roundi(vida_maxima * vida_pct / 100.0))
	ganhar_pocoes(quantas_pocoes)


## Vida, mana e poções cheias: é como se entra nas Ondas.
func ficar_inteiro() -> void:
	mudar_vida(vida_maxima)
	ganhar_mana(mana_maxima)
	encher_pocoes()


## Avisa a tela: quantas há e quanto falta para a próxima.
func contar_pocoes() -> void:
	if _neste_aparelho():
		Eventos.pocoes_mudaram.emit(pocoes, int(_vida["pocao"]["cargas"]), volta_da_pocao() - _pocao_volta, volta_da_pocao())


## Segundos por carga, na dificuldade de agora.
func volta_da_pocao() -> float:
	return float(partida.medida()["pocao_volta_s"]) * partida.pocao_volta_vezes()


## A opção do jogador; enquanto ele não mexer nela, a da dificuldade.
func bebe_sozinho() -> bool:
	return partida.medida()["pocao_automatica"] if comando.bebe_sozinho < 0 else comando.bebe_sozinho == 1


func _passo_da_pocao(delta: float) -> void:
	var p: Dictionary = _vida["pocao"]
	_entre_goles = maxf(_entre_goles - delta, 0.0)
	if pocoes < int(p["cargas"]):
		_pocao_volta += delta
		if _pocao_volta >= volta_da_pocao():
			_pocao_volta = 0.0
			ganhar_pocoes(1)
			contar_pocoes()
	if bebe_sozinho() and vida < vida_maxima * float(p["automatica_abaixo_de"]) and pode_beber():
		beber()


# --- mana ---

func cabe_o_custo(custo: float) -> bool:
	return mana >= custo


func pagar(custo: float) -> void:
	_por_mana(-custo)


func ganhar_mana(quanto: float) -> void:
	_por_mana(quanto)


## Mana que vem de um efeito (corpo, queda, passiva): há um teto por golpe e outro por segundo. Devolve quanto entrou.
func devolver_mana(quanto: float) -> int:
	var cabe := comando.mana_devolvida.deixar(comando.cabe_no_golpe("mana", minf(quanto, mana_maxima - mana)), float(_recurso["devolvida_por_s"]))
	_por_mana(cabe)
	return roundi(cabe)


func _por_mana(quanto: float) -> void:
	var antes := floori(mana)
	mana = clampf(mana + quanto, 0.0, mana_maxima)
	if floori(mana) != antes:
		avisar_mana()


func avisar_mana() -> void:
	if _neste_aparelho():
		Eventos.mana_mudou.emit(floori(mana), mana_maxima)


func _passo_da_mana(delta: float) -> void:
	var solta := partida.sossego_s() > float(_recurso["fora_da_luta_apos_s"])
	_por_mana(delta * float(_recurso["fora_da_luta_por_s" if solta else "volta_por_s"]))


## O golpe da arma pegou `quem`: enche a mana, uma vez por golpe, e liga a Guarda se foi de perto.
func golpe_pegou(quem: Lutador) -> void:
	if _arma.has("velas"):
		_sem_acertar = 0.0
		por_velas(mini(velas_acesas + 1, int(_arma["velas"]["quantas"])))
	var copista := comando.heroi.com_3("aco_do_copista")
	var vezes := 1.0
	_golpes_certos = 0 if copista.is_empty() else _golpes_certos + 1
	if not copista.is_empty() and _golpes_certos >= int(copista["a_cada_golpes"]):
		_golpes_certos = 0
		vezes = float(copista["mana_vezes"])
	ganhar_mana(comando.heroi.mana_do_golpe() * vezes)
	_escolhas_do_golpe(quem as Campones)
	var g: Dictionary = _vida["guarda"]
	if comando.heroi.tem_guarda() and distancia(quem) <= float(g["pessoa_ate_m"]):
		_guarda_s = float(g["dura_s"])
		if _neste_aparelho():
			Eventos.guarda_ligou.emit(_guarda_s)


## O que as escolhas do Golpe da arma fazem a cada acerto.
func _escolhas_do_golpe(quem: Campones) -> void:
	var h := comando.heroi
	if quem == null:
		return
	var protege := h.muda("golpe_protege")
	if not protege.is_empty():
		_protege_s = float(protege["por_s"])
		comando.valeu("golpe_protege")
	var abre := h.muda("golpe_que_abre")
	if not abre.is_empty():
		_seguidos = _seguidos + 1 if _seguido == quem and _desde_seguido <= float(abre["por_s"]) else 1
		_seguido = quem
		_desde_seguido = 0.0
		if _seguidos >= int(abre["acerto"]):
			_seguidos = 0
			quem.por_estado(abre["estado"], 0, self, float(abre["por_s"]))
			comando.valeu("golpe_que_abre")
	var manda := h.muda("golpe_que_manda")
	if not manda.is_empty():
		var s := float(manda["provoca_s"])
		quem.marcar(float(manda["lacaio_dano_pct"]), s)
		quem.provocar(s * (float(Dados.tabela("combate")["escolhas"]["elite_vira_vezes"]) if quem.de_elite() else 1.0))
		comando.mandado = quem
		comando.mandado_s = s
		comando.valeu("golpe_que_manda")


## Alguém caiu, de quem for: Golpe que ceifa conta os que caem perto dele.
func viu_cair(onde: Vector3) -> void:
	var c := comando.heroi.muda("golpe_que_ceifa")
	if c.is_empty() or not vivo() or onde.distance_to(global_position) > float(Dados.tabela("combate")["escolhas"]["ceifa_ate_m"]):
		return
	_ceifas = mini(_ceifas + 1, int(c["pilha"]))
	_ceifas_s = float(c["por_s"])
	comando.valeu("golpe_que_ceifa")


## Os mortos dele derrubam, ele fecha-se um pouco. Tem o seu teto por segundo.
func curar_dos_mortos() -> void:
	var c := comando.heroi.muda("erguer_cura")
	if c.is_empty() or not vivo():
		return
	_sobra_de_cura += comando.cura_dos_mortos.deixar(vida_maxima * float(c["cura_por_queda_deles_pct"]) / 100.0, vida_maxima * float(c["cura_teto_pct"]) / 100.0)
	var inteiro := floori(_sobra_de_cura + 0.001)
	_sobra_de_cura = maxf(_sobra_de_cura - inteiro, 0.0)
	if inteiro > 0 and vida < vida_maxima:
		comando.valeu("erguer_cura")
		mudar_vida(inteiro)


## Menos dano enquanto dura: o golpe que protege, uma vela dele por perto, as velas do Ofício, o lume guardado. Somam-se.
func _passo_das_escolhas(delta: float) -> void:
	_protege_s = maxf(_protege_s - delta, 0.0)
	_desde_seguido += delta
	_ceifas_s = maxf(_ceifas_s - delta, 0.0)
	if _ceifas_s == 0.0:
		_ceifas = 0
	var h := comando.heroi
	var menos := 0.0
	if _protege_s > 0.0:
		menos += float(h.muda("golpe_protege").get("reducao_dano_pct", 0.0))
	var guarda := h.muda("vela_guarda")
	if not guarda.is_empty() and comando.velas.any(func(v: VelaPosta) -> bool: return v.onde().distance_to(global_position) <= float(guarda["perto_m"])):
		menos += float(guarda["reducao_dano_pct"])
		comando.valeu("vela_guarda")
	if comando.trevas.ativas():
		menos += float(h.muda("trevas_guardam").get("reducao_dano_pct", 0.0))
	var dela := h.muda("besta_guarda")
	if not dela.is_empty() and comando.besta and distancia(comando.besta) <= float(dela["perto_m"]):
		menos += float(dela["reducao_dano_pct"])
		comando.valeu("besta_guarda")
	if comando.lume_s > 0.0:
		menos += comando.lumes * comando.lume_guarda_pct
	h.do_momento["reducao_dano_pct"] = menos


func em_guarda() -> bool:
	return _guarda_s > 0.0


func _passo_da_guarda(delta: float) -> void:
	if _guarda_s > 0.0:
		_guarda_s = maxf(_guarda_s - delta, 0.0)
		if _guarda_s == 0.0 and _neste_aparelho():
			Eventos.guarda_ligou.emit(0.0)


# --- esquiva ---

func pode_esquivar() -> bool:
	return vivo() and float(recargas.get("esquivar", 0.0)) <= 0.0 and agarrado <= 0.0 and not (ator.acao == "hit" and preso())


func esquivando() -> bool:
	return _esquiva_s > 0.0


## Corta qualquer gesto; o que ainda não valeu não é pago.
func _esquivar() -> void:
	_largar_corpo()
	_habilidade = ""
	_valeu = false
	_rumo_da_esquiva = direcao if direcao != Vector3.ZERO else -global_basis.z
	olhar_para(global_position + _rumo_da_esquiva)
	_esquiva_s = float(_esquiva["dura_s"])
	_entre_golpes = 0.0
	recargas["esquivar"] = float(_esquiva["recarga_s"])
	var finados := comando.heroi.com_3("manto_de_finados")
	if not finados.is_empty() and _finados_volta <= 0.0:
		_finados_s = float(finados["depois_da_esquiva_s"])
	_passo_s = 0.0
	ator.soltar()
	agir(_esquiva["animacao"], float(_esquiva["ritmo"]), float(_esquiva["livre_anim_s"]))
	if _neste_aparelho():
		Eventos.recarga_comecou.emit("esquivar", float(_esquiva["recarga_s"]))
	Eventos.esquivou.emit(self)


func _passo_da_esquiva(delta: float) -> void:
	if _esquiva_s <= 0.0:
		return
	var agora := minf(delta, _esquiva_s)
	_esquiva_s -= agora
	mover(_rumo_da_esquiva * float(_esquiva["distancia_m"]) / float(_esquiva["dura_s"]) * agora)


func _medir(quanto: int, de: Lutador) -> int:
	if _imune > 0.0 or protegido or esquivando():
		return 0
	quanto = Conta.receber(quanto, comando.heroi.menos_dano(em_guarda()))
	# golpe pequeno quase não protege do seguinte; pancada grande protege mais: de vida cheia, ninguém o derruba num instante
	_imune = clampf(float(_r["invulneravel_por_vida_s"]) * quanto / vida_maxima, float(_r["invulneravel_apos_dano_s"]), float(_r["invulneravel_maximo_s"]))
	var no_escudo := mini(quanto, ceili(escudo))
	escudo = maxf(escudo - no_escudo, 0.0)
	quanto -= no_escudo
	_ultimo_dano = quanto
	_desde_dano = 0.0
	if de:
		ultimo_agressor = de.nome
	return quanto


func apanhar(quanto: int, de: Lutador, elemento := "", com := "") -> bool:
	var valeu := super(quanto, de, elemento, com)
	if valeu and _neste_aparelho():
		Eventos.venancio_ferido.emit(quanto)
		Eventos.vida_mudou.emit(vida, vida_maxima, roundi(escudo))
	return valeu


## Linho do Claustro: conjura a andar. Golpe, esquiva e tropeço continuam a plantá-lo.
func anda_preso() -> float:
	if ator.acao == "attack":
		return float(golpe_de_agora.get("anda_a_atirar_vezes", 0.0))
	return float(comando.heroi.com_3("linho_do_claustro").get("anda_a_conjurar_vezes", 0.0)) if conjurando() else 0.0


## No meio do gesto de uma habilidade ou de um chamado.
func conjurando() -> bool:
	return preso() and (_habilidade != "" or ator.acao in ["summon", "cast"]) and ator.acao not in ["attack", "hit", "death", _esquiva["animacao"]]


func _deve_tropecar() -> bool:
	if conjurando() and comando.heroi.com_3("couro_do_coveiro").has("conjurar_nao_se_interrompe"):
		return false
	# golpe pequeno tira vida, mas não o controle: só tropeça com uma pancada de verdade
	return _imune_tropeco <= 0.0 and _ultimo_dano >= vida_maxima * float(_r["tropeca_com_parte_da_vida"]) and not (ator.acao in ["summon", "cast"] and _valeu and preso())


func tropecar() -> void:
	_imune_tropeco = float(_r["imunidade_tropeco_s"])
	_largar_corpo()
	agir("hit")


func _pensar(delta: float) -> void:
	_imune = maxf(_imune - delta, 0.0)
	_gastar_escudo(delta)
	_passo_da_pocao(delta)
	_passo_da_guarda(delta)
	_passo_das_escolhas(delta)
	_passo_da_mana(delta)
	_entre_golpes -= delta
	_cabo_s = maxf(_cabo_s - delta, 0.0)
	_desde_golpe += delta
	_desde_batida += delta
	_desde_dano += delta
	for qual: String in recargas:
		recargas[qual] = maxf(float(recargas[qual]) - delta, 0.0)
	velocidade = partida.passada() if direcao.length() > float(_controle["limiar_correr"]) \
		else float(_r["velocidade_andar"])
	if direcao.length() < float(_controle["zona_morta"]) or partida.acabou():
		direcao = Vector3.ZERO
	direcao = direcao.normalized()
	velocidade *= comando.heroi.vezes("velocidade_ao_andar_pct") * partida.passo_do_chao(self)
	_passo_da_esquiva(delta)
	_seguir_o_passo(delta)
	_passo_dos_conjuntos(delta)
	_passo_das_velas(delta)
	_mirar_corpo()
	if segurando and not preso() and not partida.acabou():
		_insistir()
	if _guardado_s > 0.0:
		_guardado_s -= delta
		if _tentar(_guardado):
			_guardado_s = 0.0


## Os relógios das armaduras: o escudo do Cristal nasce sozinho com a mana cheia; a promessa de Finados passa.
func _passo_dos_conjuntos(delta: float) -> void:
	_cristal_s = maxf(_cristal_s - delta, 0.0)
	_finados_volta = maxf(_finados_volta - delta, 0.0)
	_finados_s = maxf(_finados_s - delta, 0.0)
	var cristal := comando.heroi.com_3("cristal_dos_mortos")
	if cristal.is_empty() or _cristal_s > 0.0 or mana < mana_maxima:
		return
	_cristal_s = float(cristal["a_cada_s"])
	var quanto := vida_maxima * float(cristal["escudo_pct_da_vida"]) / 100.0
	ganhar_escudo(quanto, quanto, float(cristal["dura_s"]))


## Atacar apertado: golpeia quem está ao alcance; com o polegar solto, vai até quem está perto.
func _insistir() -> void:
	if direcao == Vector3.ZERO:
		var de_longe := atira() or lanca()
		var ate := maxf(float(_golpe["avanca_segurando_ate"]), ate_onde_bate())
		var alvo := _mirar_golpe(ate, de_longe)
		if alvo == null and de_longe:  # há gente, mas atrás de uma parede ou fora da tela
			alvo = _mirar_golpe(ate)
		if alvo and (distancia(alvo) > ate_onde_bate() * 0.9 and not _alcanca_com_o_passo(alvo) or de_longe and distancia(alvo) > PERTO and not ve(alvo)):
			var d := terreno.rumo(position, alvo.position) - position if terreno else alvo.position - position
			d.y = 0.0
			direcao = d.normalized()
			velocidade = float(_r["velocidade_correr"]) * comando.heroi.vezes("velocidade_ao_andar_pct") * partida.passo_do_chao(self)
			return
	_tentar("atacar")


func _alcanca_com_o_passo(alvo: Lutador) -> bool:
	return _passo_a_dar() > 0.0 and distancia(alvo) > alcance and distancia(alvo) <= alcance + _passo_a_dar() - 0.1


## Preso pela tenaz: a segunda batida vem logo depois da primeira e também vale.
func ferir_de_novo() -> void:
	_imune = 0.0


func _mirar_corpo() -> void:
	corpo_mirado = partida.corpo_perto(global_position, float(_erguer["alcance_corpo"])) if corpo_no_botao() else null
	for c: Corpo in partida.corpos:
		c.mirado = c == corpo_mirado or c == _corpo
	var agora := [pode_erguer(), pode_colher()]
	Conta.abrir()  # as mesmas somas servem às quatro
	for qual in habilidades:
		agora.append(pode_usar(qual))
	Conta.largar()
	if agora != _opcoes:
		_opcoes = agora
		if _neste_aparelho():
			Eventos.opcoes_mudaram.emit(agora[0], agora[1])
		for i in habilidades.size():
			if _neste_aparelho():
				Eventos.habilidade_pode.emit(habilidades[i], agora[2 + i])
	var pocao := pode_beber()
	var passo := pode_esquivar()
	if _neste_aparelho() and [pocao, passo] != _podia:
		_podia = [pocao, passo]
		Eventos.habilidade_pode.emit("beber", pocao)
		Eventos.habilidade_pode.emit("esquivar", passo)
