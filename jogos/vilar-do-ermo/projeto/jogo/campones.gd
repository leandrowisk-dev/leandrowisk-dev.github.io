class_name Campones
extends Lutador
## Gente da vila defendendo a casa. Cerca, hesita, espera a vez, golpeia e recua com medo.
## Cepo e Restolha são o mesmo código: só mudam os números de regras.json.

## Levou um golpe ou um tiro.
signal percebeu
signal terminou_o_aviso
signal chegou_ao_posto
signal caiu(quem: Lutador)
signal bateu_no_ferro

enum Estado { DORME, ENTRA, AVISA, OUVE, CERCA, CHEGA, HESITA, AVANCA, GOLPE, RECUA, OLHA, ESPANTO, TROPECA, CHAMA, ORDENA, NOMEIA, FOGE, GUARDA, CORRE, BATE, DE_COSTAS, INVESTE, CHAMADO }

var caiu_por: Comando  # de quem é a queda; o lacaio que a deu pode já não existir quando o corpo assenta
var partida: Palco
## Do grupo dele: quem dá o aviso, e se só sobrou este.
var voz: Lutador
var sozinho := false
var tipo := ""
var ficha: Dictionary = {}
var estado := Estado.DORME
## Boneco de teste: não pensa.
var parado := false
var _medo: Dictionary = Dados.tabela("regras")["medo"]
var _t := 0.0
var _pausa := 0.0
var _sem_susto := 0.0
var _sem_recuo := 0.0
var _recuar_depois := false
var _olhar := 0.0
var _distancia_cerco := 3.5
var _cerco: Array = []
var _fugindo := false
var _exposto_s := 0.0
var _exposto_vezes := 1.0
## A roda em que espera a vez quando há muita gente (`Horda`). 0 = a distância do tipo dele.
var anel := 0.0
## Quem ele procura agora: escolher outra vez a cada passo, com quarenta, é o que mais custa.
var _alvo_visto: Lutador
var _procura := 0.0
var _destino := Vector3.ZERO
var _alvo_golpe: Lutador
## O que este tipo faz do próprio jeito. Nulo = luta como todos.
var jeito: Jeito
## Chefe que corre para quem só atira de longe. Nulo = não corre.
var investida: Jeito
var _chamados := 0
## Veio só para o dobre não travar: não dá experiência nem peça.
var sem_premio := false
## Parte do prêmio que é dele, quando o grupo cresceu com o enxame.
var premio_vezes := 1.0
## A conta do bando dele, a mesma para todos (`Bando.conta`): o que só se paga quando cai o último. Vazia = paga logo.
var conta := {}
## Elite de bando (elites.json): os poderes dela, quanto falta para cada um, e com quem reparte agora o que leva.
var poderes: Array[String] = []
var poder_em := {}
var ligados: Array[Campones] = []
var ligados_parte := 0.0
## Do séquito de uma elite: ao cair, deixa uma versão fraca destes poderes.
var sequito_de: Array[String] = []
## Chefe: quantos goles de poção as feridas dele já devolveram.
var goles_dados := 0
var _vai_chamar := false
## Força do lugar com que esta pessoa nasceu.
var forca := 0
## Ronda: para onde anda enquanto não percebeu ninguém. INF = fica parado.
var passeio := Vector3.INF
## Passo certo de quem marcha até `passeio` (m/s); 0 = o vagar da ronda.
var passeio_m_s := 0.0
## Quanto vale a queda dele (na estrada, mais).
var xp_vezes := 1.0
## Já conhecem o estouro: quem espera a vez fica a isto do vizinho.
var _espalhado := 0.0
## O outro da dupla caiu: descansa menos entre os golpes.
var pausa_vezes := 1.0
## Ordem do Capataz: por quanto tempo ainda vale e quanto encurta a pausa.
var _mandado := 0.0
var _mandado_pausa := 1.0
var _volta := 0.0
var _volta_ponto := Vector3.ZERO
var _marco := Vector3.INF
var _no_marco := 0.0
## Lugar na linha: enquanto tem, volta para ele, não persegue nem recua. Quem manda golpear é a `Linha`.
var vaga := Vector3.INF
var vaga_n := -1
var vaga_olha := Vector3.INF
## Na linha fechada um cobre o outro: o golpe que o pega na vaga vale esta parte. 1 = não está coberto.
var cobertura := 1.0
## Da linha, mas fora do golpe junto: defende-se de quem chega perto (o Capataz).
var vaga_se_defende := false
## Vai primeiro em quem está nesta lista (os lacaios das lajes).
var prefere: Array[Lutador] = []
## No golpe junto, quem apanha dele: Callable(Campones) -> Array de Lutador. Vazio = golpe comum.
var _quem_pega := Callable()
## Saiu de casa de costas para o Venâncio: por este tempo não reage e apanha em dobro.
var _de_costas := 0.0
var _de_costas_vezes := 1.0
var _de_costas_olha := Vector3.ZERO
## O que os elementos lhe deixaram.
var estados: Estados
## O ritmo e a passada dele agora, por causa da Lentidão.
var _vagar := 1.0
## Ainda tem os pés na água (Cisterna): até quando, e que parte do passo ela lhe tira.
var agua_s := 0.0
var _na_agua := 0.0
## Chamado pelo Cerco: por este tempo só ataca lacaio.
var provocado := 0.0
## Quem o provocou, se foi um só (a Besta). Sem ele, vai ao morto mais perto.
var provocador: Lutador
## O que a dificuldade multiplica; `_base` = estes campos sem elas, já com a força do lugar.
const MEDIDOS: Array[String] = ["vida", "dano", "dano_segundo", "dano_em_lacaio"]
var _base: Dictionary = {}
## O que o lugar manda por cima da dificuldade (as Ondas): {medida, vida, dano, teto_pct}. Vazio = a dificuldade de agora e mais nada.
var _do_lugar := {}
## O tipo dele avisa sempre, doa quanto doer.
var _avisa := false
## Experiência vezes isto, da dificuldade com que nasceu.
var _xp_da_medida := 1.0


static func novo(da_partida: Palco, o_tipo: String, onde: Vector3, f := 0) -> Campones:
	var c := Campones.new()
	c.name = o_tipo.capitalize()
	c.partida = da_partida
	c.terreno = da_partida.terreno
	c.position = onde
	c.equipe = "vila"
	c.tipo = o_tipo
	c.forca = f
	c.ficha = _crescer(ficha_de(o_tipo), f)
	c._avisa = c.ficha.get("aviso", false)
	if o_tipo in Dados.tabela("rpg")["composicao_por_forca"]["_por_grupo"]["especiais"]:
		for campo: String in ["vida", "dano", "dano_em_lacaio"]:
			c.ficha[campo] = float(c.ficha[campo]) * da_partida.dureza_dos_especiais()
	for campo in MEDIDOS:
		if c.ficha.has(campo):
			c._base[campo] = float(c.ficha[campo])
	c.medir()
	c.ritmo_queda = float(Dados.tabela("regras")["corpo"]["ritmo_queda"])
	if c.em_multidao():
		c.ator.free()
		c.ator = AtorDeLote.new()
	c.ator.slug = c.ficha["slug"]
	c.nome = c.ficha["nome"]
	c.velocidade = float(c.ficha["velocidade"])
	c.alcance = float(c.ficha["alcance"])
	c.cone = float(c.ficha["cone"])
	c.ritmo_ataque = float(c.ficha["ritmo_ataque"])
	c._cerco = c.ficha.get("cerco_distancia", c._medo["cerco_distancia"])
	c.golpe_grande = c.ficha.get("aviso", false)
	c._distancia_cerco = da_partida.sorte.randf_range(c._cerco[0], c._cerco[1])
	c._olhar = c._sortear("olhar_vizinho_cada_s")
	c.jeito = Jeito.de(c.ficha)
	if c.ficha.get("investe", false):
		c.investida = Jeito.de({"jeito": "investida"})
	var espera: Dictionary = Dados.tabela("mundo")["dificuldade"]["pausa_por_forca"]
	c.pausa_vezes = maxf(1.0 - float(espera["menos"]) * f, float(espera["ao_menos"]))
	c.estados = Estados.new(c.de_elite())
	return c


## Vida e dano pela dificuldade de agora. Quem já luta fica como nasceu; quem dorme, ou só espera, é medido outra vez quando ela muda.
func medir() -> void:
	var m := medida()
	var inteiro := vida == vida_maxima
	for campo: String in _base:
		ficha[campo] = _base[campo]
	ficha["aviso"] = _avisa
	_com_teto(ficha, forca, m)
	ficha["vida"] = float(ficha["vida"]) * float(m["vida_deles"])
	if ficha.has("dano_em_lacaio"):
		ficha["dano_em_lacaio"] = float(ficha["dano_em_lacaio"]) * float(m["dano_em_lacaio"])
	if not _do_lugar.is_empty():
		ficha["vida"] *= float(_do_lugar["vida"])
		var teto := floorf(vida_prevista(forca, m) * float(_do_lugar["teto_pct"]) / 100.0)
		for campo: String in ["dano", "dano_segundo", "dano_em_lacaio"]:
			if ficha.has(campo):
				ficha[campo] = float(ficha[campo]) * float(_do_lugar["dano"])
				if campo != "dano_em_lacaio":
					ficha[campo] = minf(ficha[campo], teto)
	_xp_da_medida = float(m["experiencia"])
	vida_maxima = roundi(float(ficha["vida"]))
	dano = roundi(float(ficha["dano"]))
	if inteiro:
		vida = vida_maxima


## A dificuldade que conta para esta pessoa: a do lugar, se ele tem uma sua.
func medida() -> Dictionary:
	return _do_lugar["medida"] if not _do_lugar.is_empty() else partida.medida()


## Mais vida, à entrada e com qualquer dificuldade.
func engrossar(vezes: float) -> void:
	_base["vida"] = float(_base["vida"]) * vezes
	medir()
	vida = vida_maxima


## O degrau das Ondas. O dano conta depois do teto do golpe: quase todos já batem nele, e antes dele nada mudava. Tem o seu por cima.
func ser_do_lugar(regra: Dictionary) -> void:
	_do_lugar = regra
	medir()
	vida = vida_maxima


## Esta pessoa manda no bando: maior, mais dura e com estes poderes. Antes de entrar em cena.
func virar_elite(os_poderes: Array) -> void:
	var r: Dictionary = Dados.tabela("elites")["chefia"]
	poderes.assign(os_poderes)
	pausa_vezes *= float(r["pausa_vezes"])
	_base["vida"] = maxf(float(_base["vida"]) * _da_forca(r["vida_vezes"], forca), float(_crescer({"vida": r["vida_ao_menos"]}, forca)["vida"]))
	for campo: String in ["dano", "dano_em_lacaio"]:
		_base[campo] = float(_base[campo]) * float(r["dano_vezes"])
	ficha.merge({"elite": true, "recua": false, "tropeca_no_ataque": false, "tropeca_com_lacaio": false, "imunidade_tropeco_s": r["imunidade_tropeco_s"], "xp_de_elite": r["xp"],
		"escala": float(ficha.get("escala", 1.0)) * float(r["escala_vezes"]), "empurrao": float(ficha["empurrao"]) * float(r["empurrao_vezes"])}, true)
	medir()
	vida = vida_maxima
	# "Lenhador das Brasas e do Laço"
	nome = "%s %s" % [String(ficha["nome"]).left(1).to_upper() + String(ficha["nome"]).substr(1), " e ".join(poderes.map(func(p: String) -> String: return Dados.tabela("elites")["poderes"][p]["de"]))]
	estados = Estados.new(true)


## Com o laço, uma parte do que ela leva vai para os ligados que estão de pé.
func _repartir(quanto: int, de: Lutador) -> int:
	if ligados.is_empty() or quanto < 2:
		return quanto
	var de_pe := ligados.filter(func(c: Variant) -> bool: return is_instance_valid(c) and (c as Campones).na_luta())
	if de_pe.is_empty():
		return quanto
	var deles := roundi(quanto * ligados_parte)
	for c: Campones in de_pe:
		c.apanhar(maxi(roundi(deles / float(de_pe.size())), 1), de, "", "elo")
	return quanto - deles


## A ficha com a força do lugar, no Normal.
static func com_forca(f: Dictionary, quanto: int) -> Dictionary:
	return _com_teto(_crescer(f, quanto), quanto, Dificuldade.de("normal"))


## F do lugar: vida, dano no Venâncio e dano em lacaio crescem cada um pela sua conta. `vida_deles` e `dano_deles` valem para o mundo todo.
static func _crescer(f: Dictionary, quanto: int) -> Dictionary:
	var d: Dictionary = Dados.tabela("mundo")["dificuldade"]
	for par: Array in [["vida", "vida_por_forca", float(d["vida_deles"])], ["dano", "dano_por_forca", _da_forca(d["dano_deles"], quanto)],
			["dano_segundo", "dano_por_forca", _da_forca(d["dano_deles"], quanto)], ["dano_em_lacaio", "dano_em_lacaio_por_forca", 1.0]]:
		if f.has(par[0]):
			f[par[0]] = float(f[par[0]]) * (1.0 + float(d[par[1]]) * quanto) * float(par[2])
	return f


## O último da lista vale dali em diante.
static func _da_forca(lista: Array, quanto: int) -> float:
	return float(lista[clampi(quanto, 0, lista.size() - 1)])


## A vida de um Venâncio sem peças, do nível com que se chega a um lugar desta força, ou a este Tormento se for mais.
static func vida_prevista(quanto: int, medida := {}) -> float:
	var g: Dictionary = Dados.tabela("mundo")["dificuldade"]["golpe"]
	var nivel := maxf(_da_forca(g["nivel_previsto"], quanto), float(medida.get("nivel_previsto", 0)))
	return float(Classe.atual()["vida"]) + float(Dados.tabela("rpg")["nivel"]["por_nivel"]["vida_maxima"]) * (nivel - 1.0)


## Nenhum golpe sozinho o derruba de meia vida, e o que dói muito avisa no chão. O limite é o do Normal; a dificuldade multiplica
## o que passou por ele, e tem o seu próprio limite por cima: assim "+30%" é +30% também no golpe mais forte.
static func _com_teto(f: Dictionary, quanto: int, medida: Dictionary) -> Dictionary:
	var g: Dictionary = Dados.tabela("mundo")["dificuldade"]["golpe"]
	var vida_dele := vida_prevista(quanto, medida)
	var maior := 0.0
	for campo: String in ["dano", "dano_segundo"]:
		if f.has(campo):
			f[campo] = minf(float(f[campo]), floorf(vida_dele * float(Dificuldade.de("normal")["teto_do_golpe_pct"]) / 100.0))
			f[campo] = minf(float(f[campo]) * float(medida["dano_deles"]), floorf(vida_dele * float(medida["teto_do_golpe_pct"]) / 100.0))
			maior = maxf(maior, f[campo])
	if maior > vida_dele * float(g["aviso_pct"]) / 100.0:
		f["aviso"] = true
	return f


## Experiência que ele vale na queda.
func xp() -> float:
	if sem_premio:
		return 0.0
	return float(ficha.get("xp_de_elite", Dados.tabela("rpg")["inimigos"][tipo].get("xp", 0))) * (1.0 + float(Dados.tabela("mundo")["dificuldade"]["xp_por_forca"]) * forca) * xp_vezes * premio_vezes * _xp_da_medida


## Aprenderam com o Estalar: cercam mais longe e mais afastados uns dos outros.
func espalhar(mais_longe: float, entre_eles: float) -> void:
	_cerco = [float(_cerco[0]) + mais_longe, float(_cerco[1]) + mais_longe]
	_distancia_cerco += mais_longe
	_espalhado = entre_eles


func espaco() -> float:
	return _espalhado if estado == Estado.CERCA else 0.0


func de_elite() -> bool:
	return ficha.get("elite", false) or ficha.get("chefe", false)


## Gente comum vai num desenho só por tipo; elite e chefe têm corpo inteiro.
func em_multidao() -> bool:
	return not de_elite() and Assado.ha(ficha["slug"])


## Este jogo conhece este tipo? (nome vindo de um save)
static func existe(o_tipo: Variant) -> bool:
	return o_tipo is String and (Dados.tabela("regras")["inimigos"].has(o_tipo) or Dados.tabela("rpg")["inimigos"].has(o_tipo))


## Ficha completa: a de regras.json, por cima da base dela, e as variantes de rpg.json (campos _vezes multiplicam).
static func ficha_de(o_tipo: String) -> Dictionary:
	var basicas: Dictionary = Dados.tabela("regras")["inimigos"]
	var f: Dictionary = {}
	var extra: Dictionary = {}
	if basicas.has(o_tipo):
		extra = basicas[o_tipo]
	else:
		extra = Dados.tabela("rpg")["inimigos"][o_tipo]
	if extra.has("base"):
		f = ficha_de(extra["base"]).duplicate()
	for campo: String in extra:
		if campo.ends_with("_vezes") and campo not in ["dano_descoberto_vezes", "hesita_vezes"]:
			var qual := campo.trim_suffix("_vezes")
			f[qual] = float(f[qual]) * float(extra[campo])
			if qual == "dano":
				f["dano_em_lacaio"] = float(f["dano_em_lacaio"]) * float(extra[campo])
		else:
			f[campo] = extra[campo]
	return f


func _ready() -> void:
	super()
	ator.scale = Vector3.ONE * float(ficha.get("escala", 1.0))
	if ator is AtorDeLote:
		Lote.por(get_parent(), ator as AtorDeLote)
	if ficha.has("tom") or ficha.has("varia"):
		var tom := _tom_dele()
		if ator is AtorDeLote:
			(ator as AtorDeLote).tingir(tom)
		else:
			partida.tingir(ator.malhas[0], tipo, tom)


## A tinta do tipo; e, em quem aparece aos montes, uma das roupas dele e um nada de altura, para não haver dois iguais lado a lado.
func _tom_dele() -> Color:
	var tom := Color(String(ficha.get("tom", "#FFFFFF")))
	if ficha.has("varia") and ator is AtorDeLote:
		var n := absi(hash([tipo, get_instance_id()]))
		var tons: Array = ficha["varia"]["tons"]
		tom *= Color(String(tons[n % tons.size()]))
		var a: Array = ficha["varia"]["altura"]
		ator.scale *= lerpf(a[0], a[1], (n / 7 % 100) / 99.0)
	return tom


func acordado() -> bool:
	return estado != Estado.DORME


func na_luta() -> bool:
	return vivo() and estado not in [Estado.DORME, Estado.ENTRA, Estado.FOGE]


## Entra em cena andando de fora do bairro (de trás das árvores, pela porta) até o posto.
func entrar_por(fora: Vector3) -> void:
	_destino = position
	position = fora
	olhar_para(_destino)
	estado = Estado.ENTRA


func avisar() -> void:
	estado = Estado.AVISA
	olhar_para(partida.heroi_perto(position).global_position)
	agir("alert")


func ouvir() -> void:
	if estado != Estado.ENTRA:
		estado = Estado.OUVE


func lutar() -> void:
	if estado in [Estado.DORME, Estado.AVISA, Estado.OUVE, Estado.ENTRA]:
		if ator.acao == "alert":
			ator.soltar()
		_cercar()


# --- a linha da ponte ---

## Toma um lugar na linha e fica virado para `olhando`.
func guardar(onde: Vector3, n: int, olhando: Vector3, se_defende := false) -> void:
	vaga = onde
	vaga_n = n
	vaga_olha = olhando
	vaga_se_defende = se_defende
	if estado in [Estado.CERCA, Estado.CHEGA, Estado.HESITA, Estado.AVANCA, Estado.RECUA, Estado.OLHA]:
		partida.vez.soltar(self)
		estado = Estado.GUARDA


func deixar_a_vaga() -> void:
	cobertura = 1.0
	vaga = Vector3.INF
	vaga_n = -1
	if estado == Estado.GUARDA:
		_cercar()


## Só na vaga e à espera: golpeando, tropeçando ou empurrado para fora ele fica aberto.
func coberto() -> bool:
	return cobertura < 1.0 and estado == Estado.GUARDA and na_vaga()


func na_vaga() -> bool:
	return vaga != Vector3.INF and position.distance_to(vaga) < 0.7


## Todos de uma vez, no chão aceso. Devolve se ele entrou no golpe.
func golpear_junto(quem_pega: Callable, ritmo: float) -> bool:
	if estado != Estado.GUARDA or not na_vaga():
		return false
	estado = Estado.GOLPE
	_alvo_golpe = null
	_quem_pega = quem_pega
	olhar_para(vaga_olha)
	return agir("attack", ritmo)


func _guardar(_delta: float) -> void:
	var d := vaga - position
	d.y = 0.0
	if d.length() > 0.12:
		andar_ate(vaga)
		# de perto volta macio, no tempo pedido; de longe vai no passo dele
		direcao *= clampf(d.length() * 2.2 / float(Dados.tabela("defesas")["vila_de_ponte"]["volta_a_vaga_s"]) / velocidade, 0.3, 1.0)
		return
	olhar_para(vaga_olha)
	if jeito and jeito.na_vaga(self):
		return
	if vaga_se_defende and _pausa <= 0.0:
		var alvo := _escolher_alvo()
		if alvo and distancia(alvo) <= float(ficha["distancia_para_golpear"]) + 0.2 and partida.vez.pedir(self, alvo):
			golpear(alvo)


# --- a mensageira ---

## Larga a luta e corre até um ponto. Qualquer golpe a derruba.
func correr_ate(ponto: Vector3, passo: float) -> void:
	partida.vez.soltar(self)
	ator.soltar()
	vida = 1
	velocidade = passo
	_destino = ponto
	estado = Estado.CORRE


func bater_no_ferro(olhando: Vector3) -> void:
	olhar_para(olhando)
	estado = Estado.BATE
	agir("alert")


## Larga a luta, vai até ali sem correr e, lá chegado, repete o gesto de chamar até a mandarem voltar. Não toca na vida, e apanha como sempre.
func chamar_em(ponto: Vector3, passo: float, com_gesto := true) -> void:
	partida.vez.soltar(self)
	ator.soltar()
	velocidade = passo
	_destino = ponto
	_gesto_no_fim = com_gesto
	estado = Estado.CHAMADO


func chegou_ao_destino() -> bool:
	return Vector2(position.x - _destino.x, position.z - _destino.z).length() < 0.25


var _gesto_no_fim := true


func correndo() -> bool:
	return estado in [Estado.CORRE, Estado.BATE]


func voltar_a_luta() -> void:
	velocidade = float(ficha["velocidade"])
	if correndo() or estado == Estado.CHAMADO:
		ator.soltar()
		_cercar()


# --- a emboscada ---

func sair_de_costas(segundos: float, dano_vezes: float, olhando: Vector3) -> void:
	_de_costas = segundos
	_de_costas_vezes = dano_vezes
	_de_costas_olha = olhando
	partida.vez.soltar(self)
	estado = Estado.DE_COSTAS
	olhar_para(olhando)


## Anda sempre mais depressa, tantas vezes. À entrada.
func apressar(vezes: float) -> void:
	ficha["velocidade"] = float(ficha["velocidade"]) * vezes
	velocidade *= vezes


## Uma pedra apanhou-o: por uns segundos leva mais de tudo, faça ele o que fizer.
func expor(segundos: float, vezes: float) -> void:
	_exposto_s = segundos
	_exposto_vezes = vezes


func exposto() -> bool:
	return _exposto_s > 0.0


## Quantas vezes leva agora o que lhe dão, por estar exposto.
func exposto_vezes() -> float:
	return _exposto_vezes if exposto() else 1.0


func de_costas() -> bool:
	return _de_costas > 0.0


## A lâmina do machado está presa: o golpe do Venâncio dobra.
func descoberto() -> bool:
	var janela: Array = ficha["descoberto_anim_s"]
	return not janela.is_empty() and ator.acao == "attack" and ator.tempo >= janela[0] and ator.tempo <= janela[1]


## Solto na luta, sem lugar numa linha e sem gente para chamar antes.
func pode_investir() -> bool:
	return estado in [Estado.CERCA, Estado.CHEGA, Estado.HESITA, Estado.AVANCA, Estado.OLHA] and vaga == Vector3.INF and not _vai_chamar


func acabar_a_investida(descansa: float) -> void:
	_largar_a_investida()
	_pausa = descansa
	_cercar()


## A corrida acabou, ou alguém a cortou: volta ao passo dele.
func _largar_a_investida() -> void:
	velocidade = float(ficha["velocidade"])
	partida.vez.soltar(self)


## Que parte do passo de sempre ele dá agora (Lentidão).
func vagar() -> float:
	return _vagar


func golpeando() -> bool:
	return estado == Estado.GOLPE


## Um vizinho caiu por perto.
func ver_queda(onde: Vector3) -> void:
	if estado == Estado.FOGE:  # já não luta: recuar punha-o outra vez na luta, e fora do grupo ninguém o fere
		return
	# sem exército em pé, ninguém tem medo dele; e há quem nunca recue
	if partida.sem_exercito() or not ficha.get("recua", true) or _mandado > 0.0:
		return
	if vaga != Vector3.INF or correndo() or de_costas() or guardado:
		return
	if parado or not vivo() or _sem_recuo > 0.0 or estado == Estado.ENTRA or global_position.distance_to(onde) > float(_medo["recuar_raio"]):
		return
	_sem_recuo = float(_medo["recuar_intervalo_s"])
	if estado == Estado.GOLPE:
		_recuar_depois = true  # golpe já começado continua
	elif estado != Estado.TROPECA:
		_recuar()
	else:
		_recuar_depois = true


## Está atrás de uma parede de fardos por abrir: um susto ou um tropeço não o põe a andar contra ela.
var guardado := false


## Um vizinho foi erguido por perto. Golpe já começado continua.
func espantar(onde: Vector3, segundos: float, intervalo: float) -> void:
	if ficha.get("chefe", false) or correndo() or de_costas() or estado == Estado.FOGE or guardado or parado or not vivo() or _sem_susto > 0.0 or estado in [Estado.GOLPE, Estado.ENTRA, Estado.TROPECA, Estado.INVESTE]:
		return
	_sem_susto = intervalo
	ator.soltar()
	olhar_para(onde)
	estado = Estado.ESPANTO
	_t = segundos


## O Capataz mandou: por uns segundos bate mais seguido e não tem medo.
func receber_ordem(segundos: float, pausa: float) -> void:
	_mandado = segundos
	_mandado_pausa = pausa
	_pausa *= pausa


## O lugar caiu: larga tudo, corre para longe e some.
func fugir(segundos: float) -> void:
	partida.vez.soltar(self)
	remove_from_group(GRUPO)
	estados.limpar()
	ator.soltar()
	estado = Estado.FOGE
	_t = segundos


func parar() -> void:
	parado = true
	direcao = Vector3.ZERO
	partida.vez.soltar(self)
	ator.soltar()


## Acordado, mas do lado de lá de uma fila por abrir: espera no lugar. Quem ainda tropeçava deixa de tropeçar, senão ninguém lhe acabava o gesto.
func esperar_a_fila() -> void:
	parar()
	estado = Estado.DORME


## O Capataz deles caiu: param e olham, e a ordem dele acaba.
func perder_o_mando(onde: Vector3, segundos: float) -> void:
	_mandado = 0.0
	if ficha.get("chefe", false) or not vivo() or parado or estado not in [Estado.CERCA, Estado.CHEGA, Estado.HESITA, Estado.AVANCA, Estado.OLHA, Estado.RECUA]:
		return
	partida.vez.soltar(self)
	olhar_para(onde)
	estado = Estado.ESPANTO
	_t = segundos


## O Capataz apontou: este vai já, sem esperar o descanso nem hesitar.
func ir_ja() -> void:
	_pausa = 0.0


## Dá a ordem: o gesto da ficha, que vale a meio.
func mandar() -> void:
	var o: Dictionary = ficha["ordem"]
	partida.vez.soltar(self)
	estado = Estado.ORDENA
	olhar_para(partida.heroi_perto(position).global_position)
	agir(o["anim"], 1.0, INF, {"ordem": float(o["vale_anim_s"])})
	Eventos.ordem_anunciada.emit(self, float(o["raio"]), float(o["vale_anim_s"]))


func morrer() -> void:
	partida.vez.soltar(self)
	estava_ao_cair = como_esta()
	ardia_com = estados.golpe_da_queima()
	estados.limpar()
	_cravada = {}
	super()
	caiu.emit(self)
	partida.queda_na_vila(self)
	if jeito:  # depois do susto dos vizinhos: quem perde o mando para, em vez de recuar
		jeito.caiu(self)


func apanhar(quanto: int, de: Lutador, elemento := "", com := "") -> bool:
	if estado == Estado.FOGE:  # largou a arma: nada o atinge
		return false
	var na_lamina := descoberto() or de_costas()
	var na_guarda := coberto()
	var antes := vida
	var bruto := quanto
	var leva_choque := elemento == "raio" and com != "descarga" and estados.molhado > 0.0
	if elemento != "":
		quanto = maxi(roundi(quanto * Estados.vezes(elemento, tipo, com)), 1)
	if not super(quanto, de, elemento, com):
		return false
	partida.dano_na_vila(antes - vida, de)
	if leva_choque:
		partida.descarregar(self, bruto, de)
	if vivo():
		var pega := estados.acertar(elemento, com) if cabe < 0 or not de_elite() else ""  # a queima passaria do teto
		if pega != "":
			por_estado(pega, quanto, de)
	if na_guarda and partida.e_heroi(de):
		Eventos.golpe_na_guarda.emit(global_position)
	if na_lamina:
		Eventos.golpe_na_lamina_presa.emit(global_position)
	if ficha.has("chama_grupo_com_vida") and vivo():
		var partes: Array = ficha["chama_grupo_com_vida"]
		while _chamados < partes.size() and vida <= vida_maxima * float(partes[_chamados]):
			_chamados += 1
			_vai_chamar = true
	if vivo() and estado == Estado.NOMEIA:  # qualquer dano cala quem chama pelo nome
		tropecar()
	if vivo() and not parado:
		percebeu.emit()
		if estado in [Estado.DORME, Estado.AVISA, Estado.OUVE]:
			lutar()  # quem apanha durante o aviso vai lutar
	return true


## O primeiro golpe da Carga derruba o passo de quem é gente comum, mesmo vindo de um lacaio.
func levar_a_carga() -> void:
	if vivo() and na_luta() and not estados.parado() and not de_elite() and _imune_tropeco <= 0.0 and estado != Estado.TROPECA:
		tropecar()


func provocar(segundos: float, por: Lutador = null) -> void:
	if ficha.get("chefe", false):
		return
	provocado = maxf(provocado, segundos)
	if por == null:
		return
	provocador = por
	_pausa = 0.0
	if estado in [Estado.CHEGA, Estado.HESITA, Estado.AVANCA] and partida.vez.alvo_de(self) != por:  # golpe já no ar acaba
		partida.vez.soltar(self)
		_cercar()


## Quem o chama agora, se ainda lhe pode bater.
func quem_o_chama() -> Lutador:
	return provocador if provocado > 0.0 and is_instance_valid(provocador) and alvejavel(provocador) else null


## Um elemento, uma pancada ou uma cova o deixa assim. `golpe` = o dano que trouxe o estado. Devolve se pegou.
func por_estado(id: String, golpe := 0, de: Lutador = null, dura := 0.0, lento_pct := 0.0) -> bool:
	if not vivo() or estado in [Estado.ENTRA, Estado.FOGE] or correndo():
		return false
	var estava_no_gelo := congelado()
	var ja_atordoado := atordoado()
	var mais := partida.comando_de(de).heroi.nos_estados(id) if de else {}
	if de:
		mais.merge(partida.comando_de(de).no_estado.get(id, {}), true)
	if lento_pct > 0.0:
		mais["lento"] = lento_pct / 100.0
	if not estados.por(id, golpe, dura, mais):
		return false
	if de:
		_quem_queimou = de
	_ajustar_o_passo()
	if estava_no_gelo and not congelado():
		_soltar_do_gelo()
	if atordoado() and (not ja_atordoado or id == "atordoamento"):  # no chefe, qualquer trava que encha a barra
		_atordoar(estados.resta("atordoamento"))
	elif id == "congelamento":
		_congelar(estados.resta("congelamento"))
	Eventos.estado_pegou.emit(self, id)
	return true


## Fica no lugar, dobrado, sem ver nem ouvir, até passar.
func _atordoar(segundos: float) -> void:
	if estado == Estado.INVESTE:
		_largar_a_investida()
	partida.vez.soltar(self)
	estado = Estado.TROPECA
	_recuar_depois = false
	agir("hit", ator.duracao_de("hit") / segundos)


## No gelo: a pose para a meio de um passo atrás, e só volta quando ele acaba ou parte.
func _congelar(segundos: float) -> void:
	if estado == Estado.INVESTE:
		_largar_a_investida()
	partida.vez.soltar(self)
	estado = Estado.TROPECA
	_recuar_depois = false
	var g: Dictionary = Dados.tabela("elementos")["pose_no_gelo"]
	agir("hit", float(g["ritmo"]))
	ator.segurar(float(g["em_anim_s"]), maxf(segundos - ator.duracao_de("hit") / float(g["ritmo"]), 0.05))


func _soltar_do_gelo() -> void:
	if vivo() and estado == Estado.TROPECA:
		ator.soltar()
		_cercar()


## O gelo parte: acaba o estado e ele tropeça. Os cacos são da `Luta`. Devolve se partiu.
func partir_o_gelo() -> bool:
	if congelado():
		estados.tirar("congelamento")
		if vivo() and not parado:
			tropecar()
	elif vivo() or "congelamento" not in estava_ao_cair:
		return false
	if _gelo_partiu > 0.0:
		return false
	_gelo_partiu = float(Dados.tabela("elementos")["gelo_parte"]["a_cada_s"])
	return true


## O que é preciso lembrar dele para saber o que o golpe fez.
func antes_do_golpe() -> Dictionary:
	return {"vida": vida, "gelo": congelado(), "lasca": tem_lasca()}


## Todo crítico de osso, e a lasca, abrem uma ferida.
func sangrar(tirou: int, de: Lutador) -> void:
	if tirou > 0 and (cabe < 0 or not de_elite()):
		por_estado("sangramento", tirou, de)


## A chama apaga-se de uma vez, e a ferida fecha. Devolve quanto ainda lhe iam tirar.
func apagar_se() -> float:
	var resto := estados.resto_da_queima() + estados.resto_das_feridas()
	estados.tirar("queimadura")
	estados.tirar("sangramento")
	return resto


## Puxado para a cova que cede: leva mais do Estalar, do Estilhaço e da Corrente, por um tempo.
func ceder(pct: float, segundos: float) -> void:
	_cede = pct
	_cede_s = segundos


func cede_vezes() -> float:
	return 1.0 + _cede / 100.0 if _cede_s > 0.0 else 1.0


## Leva mais de alguém, agora? É o que o sinal por cima da cabeça diz.
func marcado() -> bool:
	return _marca_s > 0.0 or _cede_s > 0.0


## A lasca fica nele: o próximo Estalar ou crítico arranca-a.
func cravar(dano_dela: int, segundos: float) -> void:
	_cravada = {"dano": maxi(dano_dela, 1), "resta": segundos}


func tem_lasca() -> bool:
	return not _cravada.is_empty()


## Tira a lasca. Devolve o dano dela, ou 0.
func arrancar_lasca() -> int:
	var d := int(_cravada.get("dano", 0))
	_cravada = {}
	return d


## Podia levar agora um crítico certo de quem aproveita o que ele tem? Uma vez a cada tanto.
func acerto_certo(com: String) -> bool:
	if _certo_s > 0.0:
		return false
	var c: Dictionary = Dados.tabela("elementos")["critico_certo"]
	for id: String in estados.ids():
		if c.has(id) and com in (c[id] as Array):
			_certo_s = float(c["a_cada_s"])
			return true
	return false


## Mão que marca: os lacaios batem mais nele por um tempo. A mais forte manda.
func marcar(pct: float, segundos: float) -> void:
	_marca = maxf(pct, _marca) if _marca_s > 0.0 else pct
	_marca_s = segundos


func marca_pct() -> float:
	return _marca if _marca_s > 0.0 else 0.0


## O que se pode dizer dele agora, para os efeitos que perguntam pelo alvo.
func como_esta() -> Array[String]:
	var saida := estados.ids()
	if descoberto() or de_costas():
		saida.append("lamina_presa")
	return saida


## Um herói às escuras (Trevas no livro) só se vê de perto.
func nao_ve(l: Lutador) -> bool:
	return partida.e_heroi(l) and distancia(l) > partida.comando_de(l).trevas.ve_se_ate()


func atordoado() -> bool:
	return estados.esta("atordoamento")


func congelado() -> bool:
	return estados.esta("congelamento")


func leva_mais_pct() -> float:
	return estados.leva_mais_pct()


## O que tinha quando caiu, e o golpe que o pôs a arder (0 = não ardia).
var estava_ao_cair: Array[String] = []
var ardia_com := 0
var _cravada: Dictionary = {}
## Quanto falta para o gelo dele poder partir em cacos outra vez, e para outro crítico certo.
var _gelo_partiu := 0.0
var _certo_s := 0.0
var _quem_queimou: Lutador
var _marca := 0.0
var _marca_s := 0.0
var _cede := 0.0
var _cede_s := 0.0
## Quanto o golpe que vai a caminho ainda pode tirar dele (o teto da Ultimate). -1 = sem teto.
var cabe := -1


func _ajustar_o_passo() -> void:
	var novo := minf(estados.passo_vezes(), 1.0 - _na_agua if agua_s > 0.0 else 1.0)
	if novo != _vagar:
		ritmo_ataque *= novo / _vagar
		_vagar = novo


## Molhado: o raio salta dele, a queima fere metade. Sem nada que se veja além da água de onde saiu.
func molhar() -> void:
	estados.molhado = maxf(estados.molhado, float(Dados.tabela("elementos")["molhado"]["dura_s"]))


## Quando pode voltar a levar uma Descarga.
var descarga_s := 0.0


## Os pés na água, renovado enquanto lá estiver. Em quem é de elite não passa pelos estados: a Lentidão enchia-lhe a barra de atordoar.
func molhar_os_pes(segundos: float, lento: float) -> void:
	agua_s = segundos
	_na_agua = lento
	molhar()
	if de_elite():
		_ajustar_o_passo()
	else:
		por_estado("lentidao", 0, null, segundos, lento * 100.0)


## O tempo dos estados. A queima tira vida sem tropeço nem pausa: só o número e a queda.
func _passar_os_estados(delta: float) -> void:
	provocado = maxf(provocado - delta, 0.0)
	_marca_s = maxf(_marca_s - delta, 0.0)
	descarga_s = maxf(descarga_s - delta, 0.0)
	_cede_s = maxf(_cede_s - delta, 0.0)
	_exposto_s = maxf(_exposto_s - delta, 0.0)
	_gelo_partiu = maxf(_gelo_partiu - delta, 0.0)
	_certo_s = maxf(_certo_s - delta, 0.0)
	if agua_s > 0.0:
		agua_s = maxf(agua_s - delta, 0.0)
		_ajustar_o_passo()
	if not _cravada.is_empty():
		_cravada["resta"] = float(_cravada["resta"]) - delta
		if float(_cravada["resta"]) <= 0.0:
			_cravada = {}
	if estados.vazio():
		estados.passo(delta)
		return
	var sangra := estados.esta("sangramento")
	var tira := estados.passo(delta, a_mexer())
	_ajustar_o_passo()
	if tira <= 0:
		return
	var antes := vida
	vida = maxi(vida - tira, 0)
	var de := _quem_queimou if is_instance_valid(_quem_queimou) else null
	partida.dano_na_vila(antes - vida, de)
	if sangra:
		Eventos.sangrou.emit(self, antes - vida)
	else:
		Eventos.queimou.emit(self, antes - vida)
	if vida == 0:
		ultimo_golpe_de = de
		ultimo_elemento = "" if sangra else "fogo"
		ultimo_com = "sangue" if sangra else "queima"
		morrer()


## Corre ou golpeia: a ferida abre mais.
func a_mexer() -> bool:
	return golpeando() or estado == Estado.INVESTE or not preso() and direcao.length() > float(Dados.tabela("elementos")["correr_a_partir_de"])


func _medir(quanto: int, de: Lutador) -> int:
	var v := _repartir(_medir_solto(quanto), de)
	return mini(v, cabe) if cabe >= 0 else v


func _medir_solto(quanto: int) -> int:
	if ultimo_com in ["lamina_fria", "estilhaco"] and coberto():  # a lâmina já se quebrou na linha: o desconto é dela
		return quanto
	if exposto():  # não soma com a janela do golpe dele: vale o maior
		return roundi(quanto * maxf(_exposto_vezes, float(ficha["dano_descoberto_vezes"]) if descoberto() else 1.0))
	if descoberto():
		return roundi(quanto * float(ficha["dano_descoberto_vezes"]))
	if de_costas():
		return roundi(quanto * _de_costas_vezes)
	return maxi(roundi(quanto * cobertura), 1) if coberto() else quanto


func _deve_tropecar() -> bool:
	if estado in [Estado.INVESTE, Estado.CHAMADO]:  # tiro não para quem já vem, nem cala quem chama
		return false
	if estados.parado() or ultimo_com in ["golpe_em_volta", "oficio_de_trevas", "fardo"]:  # golpe não o acorda; o estouro da bola só interrompe quem ela atingiu; o chão a arder, duas vezes por segundo, prendia-o
		return false
	if ator.acao == "attack" and not ficha["tropeca_no_ataque"]:
		return false
	# golpe do Venâncio sempre interrompe gente comum; sete lacaios batendo não podem travar ninguém para sempre
	if partida.e_heroi(ultimo_golpe_de) and ficha["tropeca_no_ataque"]:
		return true
	return _imune_tropeco <= 0.0 and (partida.e_heroi(ultimo_golpe_de) or ficha["tropeca_com_lacaio"])


func tropecar() -> void:
	if estado == Estado.FOGE:
		return
	_imune_tropeco = float(ficha["imunidade_tropeco_s"])
	partida.vez.soltar(self)
	estado = Estado.TROPECA
	agir("hit")


func _pensar(delta: float) -> void:
	_passar_os_estados(delta)
	if not vivo():
		return
	_decidir(delta)
	direcao *= _vagar


func _decidir(delta: float) -> void:
	recua_de_frente = false
	direcao = Vector3.ZERO
	if parado:
		return
	_t -= delta
	_pausa -= delta * _vagar
	_sem_susto -= delta
	_sem_recuo -= delta
	_mandado -= delta
	_de_costas -= delta
	if investida and investida.pensar(self, delta):
		if estado == Estado.INVESTE:
			velocidade = float(Dados.tabela("regras")["investida"]["velocidade"])
		return
	match estado:
		Estado.GUARDA:
			_guardar(delta)
		Estado.CORRE:
			andar_ate(_destino)
		Estado.CHAMADO:
			if not chegou_ao_destino():
				andar_ate(_destino)
			elif _gesto_no_fim:
				olhar_para(partida.heroi_perto(position).global_position)
				if not ator.ocupado():
					agir(ficha.get("chama_anim", "alert"))
		Estado.DE_COSTAS:
			olhar_para(_de_costas_olha)
			if not de_costas():
				_cercar()
		Estado.DORME:
			if passeio != Vector3.INF and passeio_m_s > 0.0:
				var falta := position.distance_to(passeio)
				if falta > 0.12:
					andar_ate(passeio)
					direcao *= clampf(minf(falta / 0.5, 1.6) * passeio_m_s / velocidade, 0.0, 1.0)
			elif passeio != Vector3.INF and position.distance_to(passeio) > 0.4:
				andar_ate(passeio)
				direcao *= float(Dados.tabela("mundo")["conquista"]["bando"]["passeio_vezes"])
		Estado.FOGE:
			andar_ate(position + para_longe(partida.heroi_perto(position).global_position) * 4.0)
			if _t <= 0.0:
				partida.camponeses.erase(self)
				queue_free()
		Estado.ENTRA:
			_entrar(delta)
		Estado.OUVE:
			olhar_para(voz.global_position if voz != null and is_instance_valid(voz) and voz != self else partida.heroi_perto(position).global_position)
		Estado.CERCA:
			_esperar_a_vez(delta)
		Estado.CHEGA, Estado.HESITA, Estado.AVANCA:
			_investir()
		Estado.GOLPE:
			if _alvo_golpe and is_instance_valid(_alvo_golpe) and ator.tempo < float(ficha["trava_mira_anim_s"]):
				olhar_para(_alvo_golpe.global_position)
		Estado.RECUA:
			andar_ate(_destino)
			if _t <= 0.0 or global_position.distance_to(_destino) < 0.3:
				estado = Estado.OLHA
				_t = float(_medo["olhar_vizinho_s"])
				_olhar_vizinho()
		Estado.OLHA, Estado.ESPANTO:
			if _t <= 0.0:
				_cercar()


func _entrar(delta: float) -> void:
	# fora do bairro o terreno não vale: anda por conta própria até o posto
	var falta := _destino - position
	falta.y = 0.0
	position += falta.limit_length(velocidade * delta)
	ator.locomover(velocidade)
	if falta.length() < 0.1:
		estado = Estado.OUVE
		chegou_ao_posto.emit()


func _cercar() -> void:
	if guardado:
		estado = Estado.DORME
	elif de_costas():
		estado = Estado.DE_COSTAS
	else:
		estado = Estado.GUARDA if vaga != Vector3.INF else Estado.CERCA


## Chefe ferido: bate as ferramentas uma na outra e chama gente. Não golpeia enquanto chama.
func _chamar() -> void:
	_vai_chamar = false
	estado = Estado.CHAMA
	partida.vez.soltar(self)
	olhar_para(partida.heroi_perto(position).global_position)
	agir(ficha.get("chama_anim", "alert"))
	Eventos.pediu_ajuda.emit(self)
	partida.chamar_reforco(self)


func _esperar_a_vez(delta: float) -> void:
	if _vai_chamar:
		_chamar()
		return
	if jeito and jeito.pensar(self, delta):
		return
	var alvo := _quem_procura(delta)
	if alvo == null:
		return
	if _pausa <= 0.0 and partida.vez.pedir(self, alvo):
		estado = Estado.CHEGA
		_comecar_volta(alvo)
		_t = float(_medo["desistir_s"])
		_marco = Vector3.INF
		return
	var d := distancia(alvo)
	var folga := float(Dados.tabela("horda")["cerco"]["folga_m"])
	var perto := anel - folga if anel > 0.0 else float(_cerco[0])
	var longe := anel + folga if anel > 0.0 else float(_cerco[1])
	if _fugindo:
		_fugindo = d < (anel if anel > 0.0 else _distancia_cerco)
	elif d < perto - 0.3:
		_fugindo = true
	if _fugindo:
		andar_ate(position + para_longe(alvo.global_position))
		return
	if d > longe + 0.2:
		andar_ate(alvo.global_position)
		if d < 6.0 and anel == 0.0:  # numa horda ninguém vem devagar
			direcao *= 0.6
		return
	_olhar -= delta
	if _olhar <= -float(_medo["olhar_vizinho_s"]):
		_olhar = _sortear("olhar_vizinho_cada_s")
	if _olhar <= 0.0:
		_olhar_vizinho()
	else:
		olhar_para(alvo.global_position)


## A Corredeira não vem de frente: rodeia o exército e chega por trás do Venâncio.
func _comecar_volta(alvo: Lutador) -> void:
	_volta = 0.0
	if ficha.has("da_a_volta") and partida.e_heroi(alvo):
		var lado := 2.2 if partida.sorte.randf() < 0.5 else -2.2
		_volta = 2.5
		_volta_ponto = alvo.position + para_longe(alvo.position).rotated(Vector3.UP, lado) * float(ficha["da_a_volta"])
		_volta_ponto = terreno.limitar(alvo.position, _volta_ponto, raio) if terreno else _volta_ponto


## A correr sem sair do lugar, com gente no caminho?
func _emperrou() -> bool:
	if estado == Estado.HESITA or position.distance_to(_marco) > 0.5:
		_marco = position
		_no_marco = 0.0
	_no_marco += get_physics_process_delta_time() * _vagar
	return _no_marco > float(_medo["emperrado"]["s"])


func _investir() -> void:
	var alvo := partida.vez.alvo_de(self)
	if _emperrou():
		partida.vez.soltar(self)
		_pausa = float(_medo["emperrado"]["espera_s"])
		_marco = Vector3.INF
		_cercar()
		return
	if not alvejavel(alvo) or _t <= 0.0 and estado != Estado.HESITA or nao_ve(alvo):
		partida.vez.soltar(self)
		_cercar()
		return
	alvo = _trocar_pela_isca(alvo)
	var d := distancia(alvo)
	var parada := minf(float(_medo["hesitar_distancia"]), float(_cerco[0]))
	match estado:
		Estado.CHEGA:
			_volta -= get_physics_process_delta_time()
			if _volta > 0.0 and position.distance_to(_volta_ponto) > 1.0:
				andar_ate(_volta_ponto)
			elif d <= parada:
				estado = Estado.HESITA
				_t = _hesitacao()
			else:
				andar_ate(alvo.global_position)
		Estado.HESITA:
			olhar_para(alvo.global_position)
			if _t <= 0.0:
				estado = Estado.AVANCA
				_t = float(_medo["desistir_s"])
		Estado.AVANCA:
			if d <= float(ficha["distancia_para_golpear"]):
				golpear(alvo)
			else:
				andar_ate(alvo.global_position)


func _hesitacao() -> float:
	if _mandado > 0.0:
		return 0.0
	if partida.sem_exercito():
		return float(Dados.tabela("rpg")["exercito"]["sem_lacaio"]["inimigo_hesita_vezes"])
	return _sortear_de(ficha["hesitar_s"]) * float(ficha.get("hesita_vezes", 1.0)) \
		* (float(_medo["sozinho_hesita_vezes"]) if sozinho and not ficha.get("chefe", false) else 1.0)


## O Cepo quer o frade, mas bate no lacaio que estiver no caminho dele.
func _trocar_pela_isca(alvo: Lutador) -> Lutador:
	if ficha["alvo_preferido"] != "venancio" or not partida.e_heroi(alvo):
		return alvo
	for l in partida.mortos():
		if alvejavel(l) and distancia(l) <= float(ficha.get("desvia_para_lacaio_a", 0.0)) and partida.vez.livre(l, self):
			partida.vez.pedir(self, l)
			return l
	return alvo


func golpear(alvo: Lutador) -> void:
	estado = Estado.GOLPE
	_alvo_golpe = alvo
	_quem_pega = Callable()
	olhar_para(alvo.global_position)
	if jeito and jeito.golpear(self, alvo):
		return
	agir("attack", ritmo_ataque)
	segurar_pose()
	if ficha.get("aviso", false) and (partida.e_heroi(alvo) or ficha.get("chefe", false)):
		Eventos.golpe_anunciado.emit(self, alcance, cone, ate_acertar())


func _ao_marco(nome_do_marco: String) -> void:
	if nome_do_marco == "ordem":
		partida.ordenar(self, ficha["ordem"])
	elif jeito:
		jeito.marco(self, nome_do_marco)


# --- o que os jeitos usam ---

## Para na pose de `segura_anim_s` por `segura_s`: o aviso que cabe num golpe ligeiro.
func segurar_pose() -> void:
	if ficha.has("segura_s"):
		ator.segurar(float(ficha["segura_anim_s"]), float(ficha["segura_s"]))


## Segundos do começo do golpe até o acerto.
func ate_acertar() -> float:
	return _ate(float(ator.ficha["impactos"]["attack"]))


## Segundos até a mira parar de seguir o alvo.
func ate_travar() -> float:
	return _ate(float(ficha["trava_mira_anim_s"]))


func _ate(na_animacao: float) -> float:
	var pausa_da_pose := float(ficha["segura_s"]) if ficha.has("segura_s") and na_animacao > float(ficha["segura_anim_s"]) else 0.0
	return na_animacao / ritmo_ataque + pausa_da_pose


## Descanso que falta até poder golpear de novo.
func pausa() -> float:
	return _pausa


func ferir(l: Lutador) -> bool:
	return l.apanhar(roundi(float(ficha["dano_em_lacaio"])) if not partida.e_heroi(l) else dano, self)


func alvejavel(l: Variant) -> bool:
	return is_instance_valid(l) and (l as Lutador).vivo() and l.is_in_group(GRUPO)


func para_longe(de_onde: Vector3) -> Vector3:
	var d := position - de_onde
	d.y = 0.0
	return d.normalized() if d.length() > 0.05 else -global_basis.z


func andar_ate(ponto: Vector3) -> void:
	var d := terreno.rumo(position, ponto) - position
	d.y = 0.0
	direcao = d.normalized()


func _alcanca(l: Variant) -> bool:
	return alvejavel(l) and distancia(l) <= alcance and no_cone(l, cone)


## Quem leva um golpe de um alvo só: o escolhido, se ainda está ao alcance; senão, quem estiver na frente.
func quem_leva() -> Lutador:
	if _alcanca(_alvo_golpe):
		return _alvo_golpe
	var outro := alvo_a_frente(alcance, cone)
	# quem veio no lacaio não acerta o frade por tabela: contra ele são sempre dois, no máximo
	return null if partida.e_heroi(outro) and not partida.e_heroi(_alvo_golpe) else outro


func _golpe_no_ponto() -> void:
	if _quem_pega.is_valid():
		for l: Lutador in _quem_pega.call(self):
			ferir(l)
		_quem_pega = Callable()
		return  # quem fala da lâmina presa é a linha, uma vez por todos
	if jeito and jeito.acertar(self):
		return
	if ficha.get("varre", false):  # a volta inteira do que o chão mostrou, ele e os mortos dele
		for l: Lutador in get_tree().get_nodes_in_group(GRUPO):
			if rival(l) and _alcanca(l) and ferir(l) and jeito:
				jeito.pegou(self, l)
	else:
		var alvo := quem_leva()
		if alvo:
			ferir(alvo)
	if ficha.get("prende", true) and not (ficha["descoberto_anim_s"] as Array).is_empty():
		Eventos.lamina_presa.emit(global_position + global_basis.z * 1.16)


func _ao_terminar(acao: String) -> void:
	if jeito and vivo() and jeito.terminou(self, acao):
		return
	if acao == "attack":
		partida.vez.soltar(self)
		_pausa = _sortear_de(ficha["pausa_entre_golpes_s"]) * pausa_vezes * (_mandado_pausa if _mandado > 0.0 else 1.0)
	elif acao == "death":
		partida.virar_corpo(self)
		return
	elif estado == Estado.BATE or estado in [Estado.AVISA, Estado.CHAMA, Estado.ORDENA, Estado.NOMEIA] and acao != "hit":
		if estado == Estado.AVISA:
			terminou_o_aviso.emit()
		if estado == Estado.BATE:
			bateu_no_ferro.emit()
		_cercar()
		return
	if guardado and parado and estado == Estado.TROPECA:  # quem espera pela fila também leva golpes: o tropeço dele acaba como os outros
		estado = Estado.DORME
	if parado or estado == Estado.CHAMADO or acao not in ["attack", "hit"]:
		return
	if _recuar_depois:
		_recuar_depois = false
		_recuar()
	else:
		_cercar()


func _recuar() -> void:
	partida.vez.soltar(self)
	ator.soltar()
	var d := float(_medo["recuar_distancia"])
	_destino = position + para_longe(partida.heroi_perto(position).global_position) * d
	estado = Estado.RECUA
	_t = d / velocidade + 0.15


func _quem_procura(delta: float) -> Lutador:
	_procura -= delta
	if _procura <= 0.0 or not alvejavel(_alvo_visto) or provocado > 0.0:
		_procura = float(Dados.tabela("horda")["vez"]["procura_a_cada_s"])
		_alvo_visto = _escolher_alvo()
	return _alvo_visto


func _escolher_alvo() -> Lutador:
	var frade := partida.heroi_perto(position)
	var isca: Lutador = null
	if quem_o_chama():
		return provocador
	if provocado > 0.0:
		for l in partida.mortos():
			if alvejavel(l) and (isca == null or distancia(l) < distancia(isca)):
				isca = l
		if isca:
			return isca
	for l: Variant in prefere:
		if alvejavel(l) and partida.vez.livre(l, self) and (isca == null or distancia(l) < distancia(isca)):
			isca = l
	if isca:
		return isca
	var ate := float(ficha.get("procura_lacaio_a", 0.0) if ficha["alvo_preferido"] == "lacaio" else ficha.get("desvia_para_lacaio_a", 0.0))
	for l in partida.mortos():
		if alvejavel(l) and distancia(l) <= ate and partida.vez.livre(l, self) \
				and (isca == null or distancia(l) < distancia(isca)):
			isca = l
	return isca if isca else (_morto_a_vista() if nao_ve(frade) else frade)


func _morto_a_vista() -> Lutador:
	var melhor: Lutador = null
	for l in partida.mortos():
		if alvejavel(l) and (melhor == null or distancia(l) < distancia(melhor)):
			melhor = l
	return melhor


func _olhar_vizinho() -> void:
	var perto: Lutador = null
	for c in partida.camponeses:
		if c != self and c.vivo() and (perto == null or distancia(c) < distancia(perto)):
			perto = c
	if perto:
		olhar_para(perto.global_position)


func _sortear(campo: String) -> float:
	return _sortear_de(_medo[campo])


func _sortear_de(faixa: Array) -> float:
	return partida.sorte.randf_range(faixa[0], faixa[1])
