class_name Frade
extends Lutador
## Venâncio: anda, golpeia, ergue e colhe. A vida dele é o calor, que também paga os chamados.
## Quem comanda (toque, teclado ou piloto) preenche `direcao` e chama `pedir()`.

var partida: Palco
## Quem deu o último golpe: aparece no painel de derrota.
var ultimo_agressor := ""
var corpo_mirado: Corpo
var protegido := false
var _r: Dictionary = Dados.tabela("regras")["venancio"]
var _erguer: Dictionary = Dados.tabela("regras")["erguer"]
var _colher: Dictionary = Dados.tabela("regras")["colher"]
var _controle: Dictionary = Dados.tabela("regras")["controle"]
var _imune := 0.0
var _guardado := ""
var _guardado_s := 0.0
var _corpo: Corpo
var _nascendo: Lacaio
## O chamado ou a colheita já valeu: daí em diante não desiste nem falha.
var _valeu := false
var _opcoes := [false, false]


static func novo(da_partida: Palco, onde: Vector3, kit: int) -> Frade:
	var f := Frade.new()
	f.name = "Venancio"
	f.partida = da_partida
	f.terreno = da_partida.terreno
	f.position = onde
	f.equipe = "frade"
	f.max_atacantes = int(da_partida.regras["medo"]["atacantes_no_venancio"])
	f.ator.slug = f._r["slug"]
	f.vida_maxima = maximo_com(kit)
	f.dano = int(f._r["ataque"]["dano"])
	f.alcance = float(f._r["ataque"]["alcance"])
	f.cone = float(f._r["ataque"]["cone"])
	f.ritmo_ataque = float(f._r["ataque"]["ritmo"])
	return f


static func maximo_com(kit: int) -> int:
	var r := Dados.tabela("regras")
	return int(r["venancio"]["calor_maximo"]) + int(r["kits"][str(kit)]["calor_maximo_extra"])


func vestir(kit: int) -> void:
	for encaixe: String in ator.ficha["kits"]:
		ator.equipar(encaixe, kit)


## O jogador apertou um botão. Se não der agora, fica guardado por um instante.
func pedir(acao: String) -> void:
	if not vivo() or partida.acabou():
		return
	if not _tentar(acao):
		_guardado = acao
		_guardado_s = float(_controle["botao_guardado_s"])


func pode_erguer() -> bool:
	return corpo_mirado != null and partida.contas() < int(partida.regras["limites"]["lacaios_vivos"]) \
		and vida - int(_erguer["custo_calor"]) >= int(_erguer["calor_restante_minimo"])


func pode_colher() -> bool:
	return corpo_mirado != null and vida < vida_maxima


func chamando() -> bool:
	return ator.acao == "summon" and preso()


## Sem calor guardado: na vitória ele toca a campainha uma vez, e o bairro inteiro se ergue.
func celebrar() -> void:
	direcao = Vector3.ZERO
	agir("summon", float(_erguer["ritmo"]), INF, {"campainha": _erguer["campainha_anim_s"], "cortejo": _erguer["efeito_anim_s"]})


func morrer() -> void:
	_largar_corpo()
	super()


func _tentar(acao: String) -> bool:
	if acao == "atacar":
		if preso() and not _pode_desistir():
			return false
		_largar_corpo()
		_golpear()
		return true
	if preso():
		return false
	if acao == "erguer" and pode_erguer():
		_comecar_a_erguer()
	elif acao == "colher" and pode_colher():
		_comecar_a_colher()
	else:
		Eventos.recusou.emit(acao)
	return true


func _golpear() -> void:
	var regra: Dictionary = _r["ataque"]
	var alvo := alvo_a_frente(float(regra["alcance_mira"]), float(regra["cone_mira"]))
	if alvo:
		olhar_para(alvo.global_position)
	agir("attack", ritmo_ataque, float(regra["livre_anim_s"]))
	Eventos.golpe_no_ar.emit(self)


func _comecar_a_erguer() -> void:
	_pegar_corpo()
	agir("summon", float(_erguer["ritmo"]), float(_erguer["livre_anim_s"]),
		{"campainha": _erguer["campainha_anim_s"], "efeito": _erguer["efeito_anim_s"]})
	_nascendo = partida.nascer_lacaio(_corpo.position, global_position) as Lacaio


func _comecar_a_colher() -> void:
	_pegar_corpo()
	agir("cast", float(_colher["ritmo"]), float(_colher["livre_anim_s"]))


func _pegar_corpo() -> void:
	_largar_corpo()
	_valeu = false
	_corpo = corpo_mirado
	_corpo.usar()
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


func _pode_desistir() -> bool:
	return ator.acao in ["summon", "cast"] and not _valeu


func _ao_marco(nome: String) -> void:
	if nome == "campainha":
		Eventos.tocou_campainha.emit(global_position)
	elif nome == "cortejo":
		partida.erguer_todos()
	elif nome == "efeito":
		if vida - int(_erguer["custo_calor"]) < int(_erguer["calor_restante_minimo"]):
			_largar_corpo()
			ator.soltar()
			Eventos.recusou.emit("erguer")
			return
		_valeu = true
		_mudar_calor(-int(_erguer["custo_calor"]))
		partida.confirmar_lacaio(_nascendo, _corpo)


func _ao_impacto(acao: String) -> void:
	if acao == "attack":
		_golpe_no_ponto()
	elif acao == "cast" and _corpo:
		_valeu = true
		var ganho := mini(_corpo.calor, vida_maxima - vida)
		_mudar_calor(ganho)
		_corpo.afundar(float(_colher["corpo_afunda_s"]))
		Eventos.calor_colhido.emit(_corpo.global_position, ganho)


func _mudar_calor(quanto: int) -> void:
	vida = clampi(vida + quanto, 0, vida_maxima)
	vida_mudou.emit(vida, vida_maxima)
	Eventos.calor_mudou.emit(vida, vida_maxima)


func _medir(quanto: int, de: Lutador) -> int:
	if _imune > 0.0 or protegido:
		return 0
	_imune = float(_r["invulneravel_apos_dano_s"])
	if de:
		ultimo_agressor = de.nome
	return quanto


func apanhar(quanto: int, de: Lutador) -> bool:
	var valeu := super(quanto, de)
	if valeu:
		Eventos.venancio_ferido.emit(quanto)
		Eventos.calor_mudou.emit(vida, vida_maxima)
	return valeu


func _deve_tropecar() -> bool:
	return _imune_tropeco <= 0.0 and not (ator.acao in ["summon", "cast"] and _valeu and preso())


func tropecar() -> void:
	_imune_tropeco = float(_r["imunidade_tropeco_s"])
	_largar_corpo()
	agir("hit")


func _pensar(delta: float) -> void:
	_imune = maxf(_imune - delta, 0.0)
	velocidade = float(_r["velocidade_correr"]) if direcao.length() > float(_controle["limiar_correr"]) \
		else float(_r["velocidade_andar"])
	if direcao.length() < float(_controle["zona_morta"]) or partida.acabou():
		direcao = Vector3.ZERO
	direcao = direcao.normalized()
	_mirar_corpo()
	if _guardado_s > 0.0:
		_guardado_s -= delta
		if _tentar(_guardado):
			_guardado_s = 0.0


func _mirar_corpo() -> void:
	corpo_mirado = partida.corpo_perto(global_position, float(_erguer["alcance_corpo"]))
	for c: Corpo in partida.corpos:
		c.mirado = c == corpo_mirado or c == _corpo
	var agora := [pode_erguer(), pode_colher()]
	if agora != _opcoes:
		_opcoes = agora
		Eventos.opcoes_mudaram.emit(agora[0], agora[1])
