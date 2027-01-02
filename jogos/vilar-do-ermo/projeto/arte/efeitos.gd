class_name Efeitos
extends Node3D
## O que o mundo mostra quando algo acontece: terra, faísca, clarão, tremor, a poção e a mana que volta.
## Só escuta `Eventos`. Trocar a aparência aqui não mexe em regra nenhuma.

const CURA := Color(0.78, 1.0, 0.35)
const OSSO := Color(1.0, 0.94, 0.78)
const BRASA := Color(1.0, 0.62, 0.25)
const VIDA := Color(1.0, 0.25, 0.22)
const MANA := Color(0.3, 0.6, 1.0)
const TERRA := Color(0.33, 0.26, 0.2)
const DA_ORDEM := Color(0.35, 0.68, 1.0)
## O bronze da vila: sino, ferro e grito deles. O laranja é só do golpe que vai cair.
const BRONZE := Color(0.95, 0.74, 0.36)

## Cada nome de `_soltar`, em `PancadasAVista`: o que é, e com quê. Os que faltam são ainda nuvens (`_nuvem`).
const QUE_SALTA := {
	"marca": ["marca", {}], "dor": ["dor", {"cor": 1.0}], "ossos": ["ossos", {}], "lascas": ["estilhaco", {}], "clarao": ["clarao", {}], "terra": ["poeira", {}],
	"cova": ["cova", {"raio": 0.9}], "alma": ["alma", {}], "pira": ["rebenta", {"cor": 0.0, "raio": 2.0}], "saida": ["saida", {}]}

var camera: CameraJogo
var frade: Lutador:
	set(q):
		frade = q
		_elementos.frade = q
var _elementos := ElementosAVista.new()
var _por_soltar: Dictionary = {}
var _r: Dictionary = Dados.tabela("regras")["camera"]
var _nuvens: Dictionary = {}
var _onda := Claridade.roda(Claridade.ONDA, Estilo.luz(), 0.0)
var _tween_onda: Tween
var _rugido := Claridade.roda(Claridade.ONDA, OSSO, 0.6)
var _tween_rugido: Tween
var _clarao := StandardMaterial3D.new()
var _mota := QuadMesh.new()
var _tex: GradientTexture2D
## Uma tinta por cor de bola que voa até ele.
var _voando: Dictionary = {}
var _avisos: Array[AvisoNoChao] = []
var _alvo_da_ordem := Claridade.roda(Claridade.RISCO, DA_ORDEM, 0.8)
var _praca := Claridade.roda(Claridade.RISCO, Estilo.luz(), 0.5)
var _gritos: Array[MeshInstance3D] = []
var _faixa := FaixaNoChao.new()
var _das_elites := ElitesAVista.new()
## As filas de fardos do Celeiro.
var fardos := FardosAVista.new()
## Os tanques, as rodas e os braseiros da Cisterna.
var agua := AguaAVista.new()
var _frasco := Frasco.new(Classe.atual())
## Um para o Venâncio e os outros em rodízio para os lacaios: cada um à mostra é um desenho a mais.
var _rastros: Array[Rastro] = []
## Os golpes que varrem (`a_vista` em armas.json). Dois: a marca de um ainda está no chão quando o outro começa.
var _arcos: Array[ArcoDoGolpe] = []
## Seta por cima de quem corre para chamar os outros: aparece até atrás de casa.
var _marca := MeshInstance3D.new()
var _marcada: WeakRef
## O que o golpe de agora já fez sentir: {golpe, pausa, em, tremor}. Um golpe pausa e treme uma vez, pelo maior acerto dele.
var _sentido := {"golpe": -1, "pausa": 0.0, "em": 0.0, "tremor": 0.0}
var _relogio := 0.0
var _tweens: Array[Tween] = []


func _ready() -> void:
	_mota.size = Vector2.ONE
	# o resto do que salta é de `PancadasAVista`, num desenho só para todos
	_nuvem("vida", 20, 0.8, 0.15, 1.6, VIDA, true, 1)
	_nuvem("cura", 14, 0.8, 0.15, 1.7, CURA, true, 3)
	_clarao.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_clarao.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_clarao.albedo_color = Color(1.0, 0.9, 0.75, 0.45)
	_montar_onda()
	for i in 6:  # três em volta dele, a vara, a flecha e um de folga
		var a := AvisoNoChao.new()
		_avisos.append(a)
		add_child(a)
	add_child(_faixa)
	add_child(_das_elites)
	add_child(fardos)
	add_child(agua)
	Eventos.area_rebentou.connect(func(onde: Vector3, raio: float) -> void:
		_soltar("pira", onde + Vector3(0, 0.6, 0), Color.TRANSPARENT, {"raio": raio})
		_abrir_onda(onde, raio, 0.3, Color(1.0, 0.5, 0.2))
		camera.tremer(float(_r["tremor_estalo"])))
	Eventos.muro_subiu.connect(func(onde: Vector3) -> void: _soltar("terra", onde + Vector3(0, 0.2, 0)))
	for i in 5:
		var r := Rastro.new()
		_rastros.append(r)
		add_child(r)
	for i in 2:
		var a := ArcoDoGolpe.new()
		_arcos.append(a)
		add_child(a)
		a.bateu.connect(_varrer_o_chao)
		a.comecou.connect(func(quem: Lutador) -> void: Eventos.golpe_varreu.emit(quem))
	add_child(_elementos)
	add_child(_frasco)
	Eventos.golpe_no_ar.connect(func(quem: Node3D) -> void:
		var h := (quem as Frade).comando.heroi
		if ArcoDoGolpe.varre(quem):
			_rastros[0].parar()
			var arco: ArcoDoGolpe = _arcos.pop_front()
			_arcos.append(arco)
			arco.seguir(quem as Lutador, (quem as Frade).golpe_de_agora, h.elemento_da_arma())
			return
		if not (quem as Frade).golpe_de_agora.has("rastro"):  # atira: a luz é a da bola
			_rastros[0].parar()
			return
		var luz: Dictionary = (quem as Frade).golpe_de_agora["rastro"]
		if h.elemento_da_arma() != "":  # a luz do golpe é do elemento dele
			luz = luz.duplicate()
			luz["cor"] = Dados.tabela("elementos")["elementos"][h.elemento_da_arma()]["borda"]
		_rastros[0].seguir(quem as Lutador, luz))
	Eventos.cova_abriu.connect(func(onde: Vector3) -> void:
		_soltar("cova", onde + Vector3(0, 0.1, 0), Color.TRANSPARENT, {"raio": 1.5}))
	Eventos.cova_puxou.connect(func(onde: Vector3, raio: float) -> void:
		_elementos.pancadas.soltar("puxa", onde, {"raio": raio}))
	Eventos.pira_acendeu.connect(func(onde: Vector3, raio: float) -> void:
		_soltar("pira", onde + Vector3(0, 0.6, 0), Color.TRANSPARENT, {"raio": raio})
		_abrir_onda(onde, raio, 0.4, Color(1.0, 0.5, 0.14)))
	Eventos.vela_apagou.connect(func(onde: Vector3, _n: int, raio: float) -> void:
		_abrir_onda(onde, raio, 0.32, BRASA)
		camera.tremer(float(_r["tremor_golpe"])))
	Eventos.trevas_estrondo.connect(func(_o: Vector3, _raio: float) -> void:
		if _tween_onda:  # o anel da vela de antes: a coroa é do `TrevasAVista`
			_tween_onda.kill()
			_onda.hide()
		frade.ator.congelar(float(_r["congelar_queda_s"]))
		camera.tremer(float(_r["tremor_do_estrondo"])))
	Eventos.besta_ergueu.connect(func(_q: Node3D, b: Node3D) -> void:
		_soltar("cova", b.global_position + Vector3(0, 0.1, 0), Color.TRANSPARENT, {"raio": 2.0})
		_elementos.pancadas.soltar("cortejo", b.global_position, {"raio": 2.6}))
	Eventos.besta_tremeu.connect(func(_o: Vector3, forca: float) -> void: camera.tremer(float(_r["tremor_golpe"]) * 1.6 * forca))
	Eventos.besta_pisou.connect(func(centro: Vector3, raio: float, punho: Vector3, _n: int) -> void:
		_elementos.pancadas.soltar("rebenta", centro + Vector3(0, 0.5, 0), {"cor": PancadasAVista.OSSO, "raio": raio})
		_soltar("terra", punho + Vector3(0, 0.25, 0))
		camera.tremer(float(_r["tremor_da_besta"])))
	Eventos.besta_rugiu.connect(_mostrar_o_rugido)
	Eventos.besta_caiu.connect(func(onde: Vector3) -> void:
		_soltar("alma", onde + Vector3(0, 1.4, 0))
		_soltar("ossos", onde + Vector3(0, 1.8, 0), Color.TRANSPARENT, {"raio": 1.6}))
	Eventos.besta_desabou.connect(func(de: Vector3, ate: Vector3, meia: float) -> void:
		for i in 3:
			_elementos.pancadas.soltar("rebenta", de.lerp(ate, (i + 0.5) / 3.0) + Vector3(0, 0.5, 0), {"cor": PancadasAVista.OSSO, "raio": meia * 1.4})
		camera.tremer(float(_r["tremor_do_estrondo"])))
	Eventos.girou.connect(func(quem: Node3D, raio: float) -> void:
		_soltar("terra", quem.global_position + Vector3(0, 0.15, 0))
		_abrir_onda(quem.global_position, raio, 0.25, BRASA))
	Eventos.critico.connect(func(alvo: Node3D) -> void: _soltar_depois("ossos", alvo.global_position + Vector3(0, 1.2, 0)))
	Eventos.lacaio_golpeou.connect(func(quem: Node3D) -> void:
		var livre: Rastro = _rastros.pop_at(1)
		_rastros.append(livre)
		livre.seguir(quem as Lutador, Dados.tabela("regras")["lacaio"]["rastro"]))
	Eventos.habilidade_saiu.connect(func(n: String, onde: Vector3) -> void:
		if n != "sopro":  # o sopro traz a sua névoa
			_soltar("alma", onde))
	_montar_marca()
	_montar_ordem()
	_montar_praca()
	Eventos.ordem_anunciada.connect(func(quem: Node3D, raio: float, s: float) -> void: _gritar(quem, raio, s, BRONZE, Campones.Estado.ORDENA))
	Eventos.nome_anunciado.connect(func(quem: Node3D, raio: float, s: float) -> void: _gritar(quem, raio, s, Color(0.95, 0.82, 0.6), Campones.Estado.NOMEIA))
	Eventos.cura_anunciada.connect(func(quem: Node3D, raio: float, s: float) -> void: _gritar(quem, raio, s, CURA, Campones.Estado.NOMEIA))
	Eventos.curou.connect(func(quem: Array[Node3D]) -> void:
		for q in quem:
			_soltar("cura", q.global_position + Vector3(0, 0.9, 0)))
	Eventos.mato_mexeu.connect(func(onde: Vector3) -> void:
		for i in 2:
			_soltar("terra", onde + Vector3(randf_range(-1.5, 1.5), 0.5, randf_range(-1.5, 1.5))))
	Eventos.bando_sem_mando.connect(func(onde: Vector3) -> void: _abrir_onda(onde, 6.0, 0.7, BRONZE))
	Eventos.nome_soltou.connect(func(onde: Vector3) -> void: _soltar("alma", onde + Vector3(0, 1.0, 0)))
	Eventos.osso_do_marco.connect(func(onde: Vector3) -> void: _soltar("cova", onde + Vector3(0, 0.1, 0)))
	Eventos.quarteirao_caiu.connect(func(_l: String, _q: int) -> void: _abrir_onda(frade.position, 11.0, 1.2))
	Eventos.lugar_caiu.connect(func(_l: String) -> void:
		_abrir_onda(frade.position, 13.0, 1.5)
		camera.tremer(float(_r["tremor_estalo"])))
	Eventos.nivel_subiu.connect(func(_n: int) -> void:
		_soltar("alma", frade.position + Vector3(0, 0.6, 0))
		_abrir_onda(frade.position, 3.0, 0.6))
	Eventos.tranqueira_ferida.connect(func(_i: String, onde: Vector3, _p: float) -> void: _soltar("terra", onde + Vector3(randf_range(-1.2, 1.2), 0.8, randf_range(-0.4, 0.4))))
	_escutar_ondas()
	_escutar_defesas()
	Eventos.golpe_anunciado.connect(_avisar_golpe)
	Eventos.risco_anunciado.connect(func(quem: Node3D, de: float, ate: float, meia: float, trava: float, s: float) -> void:
		_aviso_livre().riscar(quem as Lutador, de, ate, meia, trava, s))
	Eventos.pa_varreu.connect(func(onde: Vector3) -> void:
		_soltar("terra", onde + Vector3(0, 0.15, 0))
		camera.tremer(float(_r["tremor_golpe"])))
	Eventos.exercito_avancou.connect(_mostrar_ordem)
	Eventos.lacaio_estourou.connect(func(onde: Vector3, raio: float) -> void:
		_elementos.pancadas.soltar("rebenta", onde + Vector3(0, 0.75, 0), {"raio": raio, "cor": PancadasAVista.OSSO})
		_abrir_onda(onde, raio, 0.3)
		camera.tremer(float(_r["tremor_estalo"])))
	Eventos.cortejo_erguido.connect(func(onde: Vector3, raio: float) -> void:
		_elementos.pancadas.soltar("cortejo", onde, {"raio": raio})
		_abrir_onda(onde, raio, 0.7))
	Eventos.agarrou.connect(func(alvo: Node3D) -> void: _soltar("marca", alvo.global_position + Vector3(0, 1.0, 0)))
	Eventos.roubou_vida.connect(func(de: Vector3, _q: int) -> void: _voar(de, 1, VIDA))
	Eventos.abate_deu_mana.connect(func(de: Vector3, _q: int) -> void: _voar(de, 1, MANA))
	Eventos.bebeu.connect(func(quem: Node3D, _c: int) -> void:
		_soltar("vida", quem.global_position + Vector3(0, 0.9, 0))
		_abrir_onda(quem.global_position, 1.7, 0.45, VIDA))
	Eventos.esquivou.connect(func(quem: Node3D) -> void:
		_soltar("terra", quem.global_position + Vector3(0, 0.1, 0)))
	Eventos.tiro_saiu.connect(func(onde: Vector3, forte: bool, cor: Color) -> void: _soltar("saida", onde, cor, {"rumo": frade.global_basis.z, "vezes": 1.0 if forte else 0.6}))
	Eventos.tiro_pegou.connect(func(onde: Vector3, rumo: Vector3, forte: bool, cor: Color) -> void:
		if forte:  # a marca em quem apanhou já saiu com o golpe; o forte acrescenta o que leva consigo
			_soltar("lascas", onde, cor, {"rumo": rumo}))
	Eventos.bola_saiu.connect(func(onde: Vector3, cor: Color) -> void: _soltar("saida", onde, cor, {"rumo": frade.global_basis.z, "vezes": 1.5}))
	Eventos.bola_rebentou.connect(func(onde: Vector3, raio: float, cor: Color) -> void:
		if raio > 0.0:
			_elementos.pancadas.soltar("estoura", onde, {"raio": raio, "cor": _de_que(cor)})
			_abrir_onda(onde, raio, 0.22, Color(cor, 0.6))
		else:
			_soltar("saida", onde, cor))
	Eventos.estilhaco_pegou.connect(func(onde: Vector3, rumo: Vector3) -> void: _soltar("lascas", onde, Color.TRANSPARENT, {"rumo": rumo}))
	Eventos.golpe_acertou.connect(_golpe)
	Eventos.lamina_presa.connect(func(onde: Vector3) -> void:
		_soltar("terra", onde + Vector3(0, 0.1, 0))
		camera.tremer(float(_r["tremor_golpe"])))
	Eventos.golpe_na_guarda.connect(func(onde: Vector3) -> void: _soltar("terra", onde + Vector3(0, 1.0, 0)))
	Eventos.golpe_na_lamina_presa.connect(func(onde: Vector3) -> void: _soltar("clarao", onde + Vector3(0, 1.2, 0)))
	Eventos.lacaio_erguido.connect(func(onde: Vector3) -> void:
		_soltar("cova", onde + Vector3(0, 0.1, 0))
		_abrir_onda(onde, float(Dados.tabela("regras")["erguer"]["espanto_raio"]), 0.55))
	Eventos.chamado_falhou.connect(func(onde: Vector3) -> void: _soltar("terra", Vector3(onde.x, 0.1, onde.z)))
	Eventos.corpo_recolhido.connect(_recolhido)


## Mostra de uma vez tudo o que este arquivo sabe desenhar, em volta de `quem` (tela de carregamento).
## Efeito novo entra aqui, pela mesma função que o jogo usa. `quem` tem corpo inteiro: é nele que o clarão pede um material.
func ensaiar(quem: Campones) -> void:
	var onde := quem.position
	for nome: String in _nuvens:
		for i in (_nuvens[nome] as Array).size():
			_soltar(nome, onde + Vector3(0, 0.6, 0))
	for a in _avisos:
		a.anunciar(quem, 1.4, 0.6, 1.0)
	_faixa.acender({"centro": onde, "de": 0.5, "ate": 1.5, "pedacos": [Vector2(0, 1)]}, 1.0)
	marcar(quem)
	for r in _rastros:
		r.ensaiar(onde + Vector3(0, 0.8, 0))
	for a in _arcos:
		a.ensaiar(onde)
	for g in _gritos.size():
		_gritar(quem, 1.5, 1.0, Color.WHITE, quem.estado)
	_abrir_onda(onde, 1.5, 1.0)
	_rugido.position = onde + Vector3(0, 0.07, 0)
	_rugido.scale = Vector3.ONE * 1.5
	_rugido.show()
	_mostrar_ordem(onde, 1.5, 1.0)
	mostrar_praca(onde, 1.5)
	_voar(onde, 1, VIDA)
	_voar(onde, 1, MANA)
	quem.ator.malhas[0].material_overlay = _clarao
	_elementos.ensaiar(onde)
	_das_elites.ensaiar(onde)
	fardos.ensaiar(onde)
	agua.ensaiar(onde)
	_frasco.position = onde + Vector3(0, 1.0, 0)
	_frasco.show()
	for heroi: bool in [true, false]:
		var aro := AroDeQuem.criar(heroi)
		aro.set_meta("passageiro", true)
		add_child(aro)
		aro.position = onde + Vector3(0, 0.05, 0)
	# o mundo: porta que se abre, cova do Transbordo
	for no: Node3D in [SinaisDaDefesa.luzes([{"c": Vector2(onde.x, onde.z), "giro": 0.6}], true, Claridade.tinta_nova()), SinaisDaDefesa.luzes([{"c": Vector2(onde.x, onde.z), "giro": 0.6}], false)]:
		no.set_meta("passageiro", true)
		add_child(no)


## Fim do ensaio: nada em cena e nada pela metade.
func descansar() -> void:
	marcar(null)
	for t in _tweens:
		t.kill()
	_tweens.clear()
	for r in _rastros:
		r.parar()
	for a in _arcos:
		a.parar()
	_elementos.descansar()
	_das_elites.descansar()
	fardos.descansar()
	agua.descansar()
	for no: Node3D in get_children():
		no.hide()
		if no.has_meta("passageiro"):
			no.queue_free()


func _novo_tween() -> Tween:
	_tweens = _tweens.filter(func(q: Tween) -> bool: return q.is_valid())
	var t := create_tween()
	_tweens.append(t)
	return t


func vestir_quem_chega(no: Node) -> void:
	if no is Lutador:
		SombraSimples.vestir.call_deferred(no)
		if no is Campones and (no as Campones).de_elite():
			AroDeQuem.por(no as Lutador)


## Pausa e tremor são do jogador: o que ele dá e o que ele leva. Sete lacaios batendo tremeriam a tela sem parar.
func _golpe(quem: Node3D, alvo: Node3D, _dano: int) -> void:
	var no_jogador := alvo == frade
	var dele := quem == frade
	var rumo := alvo.global_position - quem.global_position if is_instance_valid(quem) else Vector3.ZERO
	rumo.y = 0.0
	rumo = rumo.normalized()
	var com := {"rumo": rumo}
	var base: Dictionary = Dados.tabela(ArcoDoGolpe.TABELA)["em_quem_apanha"]
	if dele and frade is Frade:
		var f := frade as Frade
		var golpe := f.golpe_de_agora
		base = ArcoDoGolpe.no_alvo(golpe)
		com["cor"] = float(ArcoDoGolpe.tinta_de(golpe, f.elemento_do_tiro() if f.atira() or f.lanca() else f.comando.heroi.elemento_da_arma())["de_que"])
		if ArcoDoGolpe.varre(quem):
			com["corre"] = rumo.rotated(Vector3.UP, PI / 2.0) * _arcos[-1].sentido
	com["jeito"] = base["jeito"]
	com["vezes"] = base.get("vezes", 1.0)
	_soltar_depois("dor" if no_jogador else "marca", alvo.global_position + Vector3(0, 1.05, 0), com)
	if not no_jogador and not dele:
		return
	var ferido := alvo as Lutador
	var caiu := not ferido.vivo()
	var gelo := float(_r["congelar_queda_s" if caiu else "congelar_golpe_s"])
	if no_jogador:
		camera.tremer(float(_r["tremor_golpe_no_jogador"]))
		if quem is Lutador and (quem as Lutador).distancia(ferido) < 3.0:
			(quem as Lutador).ator.congelar(gelo)
	else:
		_sentir_o_golpe(gelo, float(_r["tremor_queda" if caiu else "tremor_golpe"]), frade.distancia(ferido) < 3.0)
	ferido.ator.congelar(gelo)
	# clarão no corpo: só em quem tem um material só, senão custaria dezenas de desenhos
	var quanto: Array = base["clarao"]
	if ferido.ator is AtorDeLote:
		(ferido.ator as AtorDeLote).clarear(float(quanto[0]), float(quanto[1]))
	elif ferido.ator.malhas.size() == 1:
		_clarear(ferido, quanto)


## O dano entrou: no mesmo quadro o chão salta ao longo do arco.
func _varrer_o_chao(arco: ArcoDoGolpe) -> void:
	var lugares: Array[Array] = []
	for i in 9:
		var parte := (i + 0.5) / 9.0
		var em := arco.no_chao(parte, 0.84)
		lugares.append([em, arco.corrida(parte), (em - arco.global_position).normalized()])
	_elementos.pancadas.soltar("varre", arco.global_position, {"lugares": lugares, "luz": Color(String(arco.tinta["luz"])),
		"clarao": arco.forma["clarao"], "lascas": arco.forma["lascas"], "po": arco.forma["po"]})
	if arco.forma.has("no_chao"):
		var bate: Dictionary = arco.forma["no_chao"]
		var em := arco.no_chao(0.5, bate["longe"])
		_elementos.pancadas.soltar("pancada", em, {"raio": bate["raio"], "cor": float(arco.tinta["de_que"]), "luz": Color(String(arco.tinta["luz"])), "clarao": arco.forma["clarao"]})
		camera.tremer(float(bate["tremor"]))
		Eventos.golpe_no_chao.emit(em)
	var quantas := int(arco.forma.get("chamas", 0))
	if quantas > 0:
		var velas: Array[Array] = []
		for i in quantas:
			var parte := (i + 0.5) / quantas
			velas.append([arco.no_chao(parte, 0.93) + Vector3(0, float(arco.forma["altura_m"][0]), 0), arco.corrida(parte)])
		_elementos.pancadas.soltar("velas", arco.global_position, {"lugares": velas, "cor": float(arco.tinta["de_que"])})


## Cinco num golpe só pesam como um: o tremor é o do maior, e a pausa conta do primeiro acerto, por mais que os outros demorem a chegar.
## `perto` = de longe o golpe dele já acabou, e só a câmera sente.
func _sentir_o_golpe(pausa: float, tremor: float, perto: bool) -> void:
	var golpe := (frade as Frade).comando.golpe if frade is Frade else 0
	if golpe != _sentido["golpe"]:
		_sentido = {"golpe": golpe, "pausa": 0.0, "em": _relogio, "tremor": 0.0}
	if tremor > _sentido["tremor"]:
		_sentido["tremor"] = tremor
		camera.tremer(tremor)
	if perto and pausa > _sentido["pausa"]:
		if _sentido["pausa"] == 0.0:
			_sentido["em"] = _relogio
		_sentido["pausa"] = pausa
		var falta: float = _sentido["em"] + pausa - _relogio
		if falta > 0.0:
			frade.ator.congelar(falta)


func _clarear(ferido: Lutador, quanto: Array) -> void:
	_clarao.albedo_color.a = float(quanto[0])
	var malha := ferido.ator.malhas[0]
	malha.material_overlay = _clarao
	var quem: WeakRef = weakref(malha)  # pode sair de cena antes: a função não segura quem já foi solto
	get_tree().create_timer(float(quanto[1])).timeout.connect(func() -> void:
		if quem.get_ref():
			(quem.get_ref() as MeshInstance3D).material_overlay = null)


func _recolhido(de: Vector3, _quanto: int) -> void:
	_soltar("alma", de + Vector3(0, 0.3, 0))
	_voar(de, 3, MANA)


## Bolas de luz voam do corpo para a mão dele: vermelhas de vida, azuis de mana.
func _voar(de: Vector3, quantas: int, cor: Color) -> void:
	if not is_instance_valid(frade):
		return
	if not _voando.has(cor):
		var tinta := _brilho(cor, true)
		tinta.albedo_color = cor
		_voando[cor] = tinta
	for i in quantas:
		var bola := MeshInstance3D.new()
		bola.mesh = _mota
		bola.material_override = _voando[cor]
		bola.scale = Vector3.ONE * 0.34
		bola.position = de  # senão aparece um quadro na origem do mundo
		bola.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		bola.set_meta("passageiro", true)
		add_child(bola)
		var a := de + Vector3(0, 0.35, 0)
		var meio := a.lerp(frade.global_position, 0.4) + Vector3(randf_range(-0.7, 0.7), 1.5 + 0.3 * i, randf_range(-0.7, 0.7))
		var t := _novo_tween()
		t.tween_method(func(f: float) -> void:
			var fim := _mao() if is_instance_valid(frade) else a
			bola.position = a.lerp(meio, f).lerp(meio.lerp(fim, f), f)
			bola.scale = Vector3.ONE * lerpf(0.34, 0.12, f), 0.0, 1.0, 0.36 + i * 0.09).set_ease(Tween.EASE_IN_OUT).set_trans(Tween.TRANS_SINE)
		t.tween_callback(bola.queue_free)


## Onde a luz acaba: na palma, que se mexe durante o gesto.
func _mao() -> Vector3:
	return (frade as Frade).ponto("mao") if frade is Frade else frade.global_position + Vector3(0, 1.1, 0)


func _montar_onda() -> void:
	_rugido.hide()
	add_child(_rugido)
	_onda.visible = false
	add_child(_onda)


func _avisar_golpe(quem: Node3D, alcance: float, cone: float, segundos: float) -> void:
	_aviso_livre().anunciar(quem as Lutador, alcance, cone, segundos)


func _aviso_livre() -> AvisoNoChao:
	var livre: AvisoNoChao = _avisos.pop_front()
	_avisos.append(livre)
	return livre


func _montar_ordem() -> void:
	_alvo_da_ordem.visible = false
	add_child(_alvo_da_ordem)


## O círculo da praça durante o dobre. A `Conquista` diz o raio; quem chama diz onde.
func _montar_praca() -> void:
	_praca.hide()
	add_child(_praca)
	for i in 2:
		var g := Claridade.roda(Claridade.ONDA, BRONZE, 0.7)
		g.hide()
		_gritos.append(g)
		add_child(g)


func faixa_visivel() -> bool:
	return _faixa.visible


func mostrar_praca(onde: Vector3, raio: float) -> void:
	_praca.visible = onde != Vector3.INF
	if _praca.visible:
		_praca.position = Vector3(onde.x, 0.08, onde.z)
		_praca.scale = Vector3.ONE * raio


## Lugares do campo: o que cada acontecimento levanta. Sempre com as nuvens que já existem.
func _no_lugar(que: String, onde: Vector3) -> void:
	match que:
		"cova_certa", "laje", "veio_racha", "compasso_certo":
			_soltar("alma" if que != "veio_racha" else "terra", onde + Vector3(0, 0.4, 0))
		"atola":
			_soltar("terra", onde + Vector3(0, 0.2, 0))
			camera.tremer(float(_r["tremor_queda"]))
		"vela_apaga":
			_soltar("alma", onde)
		"cova_errada", "compasso_errado":
			_soltar("marca", onde + Vector3(0, 0.8, 0))
			camera.tremer(float(_r["tremor_golpe"]))
		"porta_abre", "porta_fecha", "comporta":
			_soltar("terra", onde + Vector3(0, 0.2, 0))
			_soltar("cova", onde + Vector3(0, 0.1, 0))
			camera.tremer(float(_r["tremor_queda"]))
		"pedra_cai":
			_soltar("terra", onde + Vector3(0, 0.3, 0))
			_soltar("ossos", onde + Vector3(0, 0.3, 0))
			camera.tremer(float(_r["tremor_estalo"]))
		"monte_apanha":
			_soltar("lascas", onde)
		"monte_quebra":
			_soltar("terra", onde)
			_soltar("cova", onde - Vector3(0, 0.5, 0))
			camera.tremer(float(_r["tremor_queda"]))
		"tonel_seco", "chave_cai":
			_soltar("alma", onde + Vector3(0, 0.8, 0))
		"pipa_rola":
			_soltar("terra", onde + Vector3(0, 0.15, 0))
		"pipa_rebenta":
			_soltar("lascas", onde + Vector3(0, 0.6, 0))
			_soltar("terra", onde + Vector3(0, 0.3, 0))
			camera.tremer(float(_r["tremor_golpe"]))
		"veio_quebra":
			_soltar("clarao", onde + Vector3(0, 0.6, 0))
			_soltar("ossos", onde + Vector3(0, 0.6, 0))


## As Ondas: o fim de cada uma sente-se nos pés, e quem deu Almas solta um lume.
func _escutar_ondas() -> void:
	Eventos.almas_mudaram.connect(func(_t: int, mais: int, onde: Vector3) -> void:
		if mais > 0:
			_soltar("alma", onde + Vector3(0, 0.4, 0)))
	Eventos.ondas_onda.connect(func(_n: int, _de: int) -> void: _abrir_onda(frade.position, 13.0, 0.9, BRASA, true))
	Eventos.ondas_onda_acabou.connect(func(_n: int, _a: int, onde: Vector3) -> void: _fechar_a_luta(onde, 0.22))
	Eventos.ondas_venceu.connect(func(onde: Vector3, _d: int, _a: int) -> void: _fechar_a_luta(onde, 0.4))


func _fechar_a_luta(onde: Vector3, pausa: float) -> void:
	_abrir_onda(onde, 18.0, 1.5)
	_soltar("cova", onde + Vector3(0, 0.1, 0))
	camera.tremer(float(_r["tremor_queda"]) * 2.2)
	frade.ator.congelar(pausa)


func _escutar_defesas() -> void:
	Eventos.no_lugar.connect(_no_lugar)
	Eventos.nomes_soltos.connect(func(onde: Vector3, _n: int) -> void: _soltar("alma", onde + Vector3(0, 0.3, 0)))
	Eventos.evento_andou.connect(func(_i: String, que: String) -> void:
		if que in ["cova", "achou", "apagou"]:
			_soltar("alma", frade.position + frade.global_basis.z * 0.8 + Vector3(0, 0.5, 0))
			_abrir_onda(frade.position, 3.5, 0.7)
		elif que == "cacada_caiu":
			_abrir_onda(frade.position, 9.0, 1.0))
	Eventos.evento_comecou.connect(func(id: String) -> void:
		if id == "transbordo":
			camera.tremer(float(_r["tremor_estalo"])))
	Eventos.lugar_usado.connect(func(_n: String, _p: String) -> void:
		_soltar("alma", frade.position + Vector3(0, 0.6, 0))
		_abrir_onda(frade.position, 7.0, 0.9))
	Eventos.mensageira_correu.connect(marcar)
	Eventos.mensageira_parou.connect(func(_c: bool) -> void: marcar(null))
	Eventos.ferro_batendo.connect(func(quem: Node3D, s: float) -> void: _gritar(quem, 7.0, s, BRONZE, Campones.Estado.BATE))
	Eventos.ferro_tocou.connect(func(onde: Vector3) -> void:
		_soltar("clarao", onde + Vector3(0, 1.3, 0))
		_abrir_onda(onde, 14.0, 1.1, BRONZE))
	Eventos.faixa_acesa.connect(_faixa.acender)
	Eventos.faixa_apagou.connect(_faixa.apagar)
	Eventos.laminas_presas.connect(func(_n: int, onde: Vector3) -> void:
		for i in 2:
			_soltar("terra", onde + Vector3(-1.1 + 2.2 * i, 0.1, -1.2))
		camera.tremer(float(_r["tremor_golpe"])))
	Eventos.linha_abriu.connect(func(_por: String, onde: Vector3) -> void: _abrir_onda(onde, 4.5, 0.6))
	Eventos.carro_caiu.connect(func(onde: Vector3) -> void:
		_soltar("terra", onde + Vector3(0, 0.3, 0))
		camera.tremer(float(_r["tremor_estalo"])))


func _montar_marca() -> void:
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	for borda: Array in [[1.0, Color(0.05, 0.03, 0.02)], [0.72, Color(1.0, 0.66, 0.16)]]:
		var k: float = borda[0]
		for v: Vector2 in [Vector2(-0.42, 0.3), Vector2(0.42, 0.3), Vector2(0, -0.42), Vector2(-0.16, 0.75), Vector2(0.16, 0.75), Vector2(-0.16, 0.25), Vector2(0.16, 0.75), Vector2(0.16, 0.25), Vector2(-0.16, 0.25)]:
			s.set_color(borda[1])
			s.add_vertex(Vector3(v.x * k, (v.y - 0.1) * k + 0.1, 0.0 if k == 1.0 else 0.01))
	_marca.mesh = s.commit()
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.vertex_color_use_as_albedo = true
	m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	m.no_depth_test = true
	m.render_priority = 10
	_marca.material_override = m
	_marca.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_marca.hide()
	add_child(_marca)


func marcar(quem: Node3D) -> void:
	_marcada = weakref(quem) if quem else null
	_marca.visible = quem != null
	if quem:
		_marca.position = quem.global_position + Vector3(0, 2.5, 0)


func _process(delta: float) -> void:
	_relogio += delta
	for nome: String in _por_soltar:
		var onde: Array = _por_soltar[nome]
		for o: Array in onde.slice(-6):
			_soltar(nome, o[0], Color.TRANSPARENT, o[1])
	_por_soltar.clear()
	if _marcada == null:
		return
	var quem: Node3D = _marcada.get_ref()
	if quem == null or not quem.is_inside_tree():
		marcar(null)
		return
	_marca.position = quem.global_position + Vector3(0, 2.5 + 0.16 * sin(Time.get_ticks_msec() * 0.011), 0)


## Ordem ou chamado: o anel cresce até o alcance; fecha antes se alguém o fizer calar.
func _gritar(quem: Node3D, raio: float, segundos: float, cor: Color, enquanto: int) -> void:
	var g: MeshInstance3D = _gritos.pop_front()
	_gritos.append(g)
	g.show()
	var ref: WeakRef = weakref(quem)  # quem grita pode sair de cena no meio
	var t := _novo_tween()
	t.tween_method(func(f: float) -> void:
		var dono: Campones = ref.get_ref()
		var vale := dono != null and dono.estado == enquanto
		g.visible = vale
		if vale:
			g.position = dono.global_position + Vector3(0, 0.06, 0)
			g.scale = Vector3.ONE * lerpf(0.3, raio, f)
			Claridade.tingir(g, Color(cor, 0.55 + 0.45 * f)), 0.0, 1.0, segundos)
	t.tween_callback(g.hide)


## O rugido da Besta: a roda abre depressa até onde ele chega e fica à volta dela, a apagar-se, enquanto os prende. Cor de osso: vermelho é perigo.
func _mostrar_o_rugido(quem: Node3D, raio: float, segundos: float) -> void:
	camera.tremer(float(_r["tremor_da_besta"]))
	var ref: WeakRef = weakref(quem)
	if _tween_rugido:
		_tween_rugido.kill()
	_rugido.show()
	_tween_rugido = _novo_tween()
	_tween_rugido.tween_method(func(s: float) -> void:
		var dona: Besta = ref.get_ref()
		_rugido.visible = dona != null and dona.vivo()
		if _rugido.visible:
			_rugido.position = dona.global_position + Vector3(0, 0.07, 0)
			_rugido.scale = Vector3.ONE * raio * lerpf(0.15, 1.0, ease(minf(s / 0.35, 1.0), 0.4))
			Claridade.tingir(_rugido, Color(OSSO, 0.95 if s < 0.6 else lerpf(0.7, 0.25, s / segundos))), 0.0, segundos, segundos)
	_tween_rugido.tween_callback(_rugido.hide)


## Para onde o exército foi mandado: o anel fecha sobre o ponto e fica fraco enquanto a ordem vale.
func _mostrar_ordem(onde: Vector3, raio: float, segundos: float) -> void:
	_alvo_da_ordem.position = Vector3(onde.x, 0.07, onde.z)
	_alvo_da_ordem.visible = true
	var t := _novo_tween()
	t.tween_method(func(f: float) -> void:
		_alvo_da_ordem.scale = Vector3.ONE * lerpf(raio * 1.5, raio * 0.7, f)
		Claridade.tingir(_alvo_da_ordem, Color(DA_ORDEM, lerpf(0.2, 1.0, f))), 0.0, 1.0, 0.25)
	t.tween_method(func(f: float) -> void: Claridade.tingir(_alvo_da_ordem, Color(DA_ORDEM, f)), 1.0, 0.0, segundos).set_ease(Tween.EASE_IN)
	t.tween_callback(_alvo_da_ordem.hide)


## Um anel corre do centro até onde o efeito alcança: espanto, estouro, cortejo.
## `fecha`: o anel vem de fora para dentro, com quem ele arrasta.
func _abrir_onda(onde: Vector3, raio: float, dura: float, cor := Estilo.luz(), fecha := false) -> void:
	if _tween_onda:
		_tween_onda.kill()
	_onda.position = Vector3(onde.x, 0.06, onde.z)
	_onda.visible = true
	var t := _novo_tween()
	_tween_onda = t
	t.tween_method(func(f: float) -> void:
		_onda.scale = Vector3(1, 1, 1) * lerpf(raio if fecha else 0.4, 0.4 if fecha else raio, f)
		Claridade.tingir(_onda, Color(cor, 1.0 - f * f)), 0.0, 1.0, dura).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
	t.tween_callback(_onda.hide)


## `cor` muda a tinta da nuvem inteira: só para as que têm uma cor de cada vez.
## No quadro em que se vão ver, e só as que cabem: num golpe em vinte, dezasseis das nuvens recomeçavam para nada.
func _soltar_depois(nome: String, onde: Vector3, com := {}) -> void:
	(_por_soltar.get_or_add(nome, []) as Array).append([onde, com])


func _soltar(nome: String, onde: Vector3, cor := Color.TRANSPARENT, com := {}) -> void:
	if QUE_SALTA.has(nome):
		var de_que: Dictionary = {"cor": _de_que(cor)} if cor.a > 0.0 else {}
		_elementos.pancadas.soltar(QUE_SALTA[nome][0], onde, (QUE_SALTA[nome][1] as Dictionary).merged(de_que, true).merged(com, true))
		return
	var par: Array = _nuvens[nome]
	var n: CPUParticles3D = par.pop_front()
	par.append(n)
	n.global_position = onde
	if cor.a > 0.0:
		(n.material_override as StandardMaterial3D).albedo_color = cor
	n.visible = true
	n.restart()


## Algumas nuvens de cada tipo, reaproveitadas em rodízio.
func _nuvem(nome: String, quantas: int, vida: float, tamanho: float, forca: float, cor: Color, brilha: bool, quantas_nuvens := 2) -> void:
	var par: Array = []
	for i in quantas_nuvens:
		var n := CPUParticles3D.new()
		n.emitting = false
		n.visible = false
		n.one_shot = true
		n.explosiveness = 0.95
		n.amount = quantas
		n.lifetime = vida
		n.mesh = _mota
		n.material_override = _brilho(cor, true) if brilha else _poeira()
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		n.direction = Vector3.UP
		n.spread = 65.0
		n.initial_velocity_min = forca * 0.45
		n.initial_velocity_max = forca
		n.gravity = Vector3(0, 0.8 if nome == "alma" else -7.0, 0)
		n.scale_amount_min = tamanho * 0.5
		n.scale_amount_max = tamanho
		n.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
		n.emission_sphere_radius = 0.45 if nome in ["cova", "alma"] else 0.12
		n.color = cor
		var some := Gradient.new()
		some.set_color(0, Color.WHITE)
		some.set_color(1, Color(1, 1, 1, 0))
		some.add_point(0.6, Color(1, 1, 1, 0.9))
		n.color_ramp = some
		n.finished.connect(n.hide)
		add_child(n)
		par.append(n)
	_nuvens[nome] = par


func _brilho(cor: Color, redondo: bool) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	m.vertex_color_use_as_albedo = true
	if redondo:
		m.albedo_texture = _bolinha()
		m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
		m.billboard_keep_scale = true
	else:
		m.albedo_color = cor
	return m


## De que é feita uma cor: a luz da bola e do golpe diz-se em `PancadasAVista` por elemento.
func _de_que(cor: Color) -> float:
	if cor.r > cor.b * 1.5:
		return PancadasAVista.FOGO if cor.g < 0.62 else PancadasAVista.OSSO
	return PancadasAVista.FRIO if cor.b > cor.g else PancadasAVista.ALMA


func _poeira() -> StandardMaterial3D:
	var m := _brilho(Color.WHITE, true)
	m.blend_mode = BaseMaterial3D.BLEND_MODE_MIX
	return m


func _bolinha() -> GradientTexture2D:
	if _tex == null:
		var g := Gradient.new()
		g.set_color(0, Color.WHITE)
		g.set_color(1, Color(1, 1, 1, 0))
		g.add_point(0.45, Color(1, 1, 1, 0.85))
		_tex = GradientTexture2D.new()
		_tex.gradient = g
		_tex.fill = GradientTexture2D.FILL_RADIAL
		_tex.fill_from = Vector2(0.5, 0.5)
		_tex.fill_to = Vector2(1.0, 0.5)
		_tex.width = 32
		_tex.height = 32
	return _tex


## Quantas coisas destas das habilidades estão à vista (robô e testes).
func quantas(o_que: String) -> int:
	return _elementos.habilidades.quantas(o_que)
