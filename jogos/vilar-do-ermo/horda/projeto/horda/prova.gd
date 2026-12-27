extends Node3D
## A prova da horda: o mundo, a câmera e o Venâncio do jogo; a multidão é nova. Joga-se sozinha.
##
## Depois de `--` (na página, no endereço: `?caminho=multidao&n=40`):
##   caminho = multidao | esqueletos | hoje     n = quantos de pé     elites = 0 a 2     alvo = 1000 | 1500 | 2000 triângulos
##   encontro = ondas (o bando seguinte chega quando faltam uns 6) | campo (3 bandos a dormir na estrada)
##   onde = pedralva | encontro_1 | ...     semente     dist = distância da câmera
##   fotos = pasta,passo,passo...       medir = caminho:n,caminho:n...  quadros = 300     vezes = 1

const D := 1.0 / 30.0

var arg := {"caminho": "multidao", "n": "40", "elites": "2", "alvo": "1500", "encontro": "ondas", "onde": "", "semente": "7", "dist": "", "fotos": "", "medir": "", "quadros": "300", "vezes": "1", "lacaios": "7", "luz": "", "parado": "", "guia": "1"}
var regras: Dictionary
var regiao: Regiao
var ceu := Ceu.new()
var blocos: Blocos
var camera := CameraJogo.new()
var heroi := Ator.new()
var tropa: Tropa
var multidao: Multidao
var lotes: Array[Lote] = []
var sombras: Lote2
var faiscas: Lote2
var bonecos: Dictionary = {}
var ritmo := RitmoDeAnimacao.new()
var centro := Vector2.ZERO
var p := Vector2.ZERO
var vida_do_heroi := 0
var _onda := MeshInstance3D.new()
var _onda_s := 9.0
var _onda_raio := 3.0
var _fagulhas: Array[Array] = []
var _q := 0
var _campo: Node3D
var _us := {"cabeca": 0, "tropa": 0, "desenho": 0, "ossos": 0}
var _pior_area := 0
var _areas := []
var _impactos := 0
var _alvos_tocados := 0
var _abates := 0
var _limpa := true
var _marca := MeshInstance3D.new()
var _brasa: StandardMaterial3D


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if "=" in a:
			arg[a.trim_prefix("--").get_slice("=", 0)] = a.get_slice("=", 1)
	if OS.has_feature("web"):
		for a: String in str(JavaScriptBridge.eval("location.search.slice(1)")).split("&"):
			if "=" in a:
				arg[a.get_slice("=", 0)] = a.get_slice("=", 1)
	regras = JSON.parse_string(FileAccess.get_file_as_string("res://horda/horda.json"))
	_montar_mundo()
	if arg["medir"] != "":
		set_process(false)
		_medir()
		return
	_montar_horda(arg["caminho"], int(arg["n"]))
	print("ABRIU")
	if arg["fotos"] != "":
		set_process(false)
		_fotografar()


func _montar_mundo() -> void:
	regiao = Regiao.criar("vale_do_ermo")
	var mancha := Corrupcao.new(regiao)
	add_child(ceu)
	add_child(EstadoDoMundo.new(regiao, mancha, ceu))
	blocos = Blocos.new(regiao, mancha)
	add_child(blocos)
	centro = _lugar_de(arg["onde"] if arg["onde"] != "" else "encontro_2" if arg["encontro"] == "campo" else "pedralva")
	p = centro
	add_child(ritmo)
	add_child(heroi)
	heroi.carregar("venancio-cardo")
	for encaixe: String in heroi.ficha["kits"]:
		heroi.equipar(encaixe, "1" if heroi.ficha["kits"][encaixe].has("1") else "0")
	SombraSimples.vestir_parado(heroi)
	heroi.position = Vector3(p.x, 0, p.y)
	ritmo.foco = heroi
	ritmo.sempre = [heroi] as Array[Ator]
	blocos.foco = heroi
	blocos.observados = [heroi] as Array[Node3D]
	camera.enquadrar_pelas_regras()
	if arg["dist"] != "":
		camera.distancia = float(arg["dist"])
	camera.alvo = heroi
	add_child(camera)
	camera.make_current()
	camera.saltar()
	blocos.preparar(heroi.position)
	faiscas = Lote2.faiscas(64)
	add_child(faiscas)
	for par: Array in [[_onda, Color(0.3, 1.0, 0.75)], [_marca, Color(0.3, 1.0, 0.75, 0.55)]]:
		var no: MeshInstance3D = par[0]
		no.mesh = AnelDoCorpo._malha(1.0, 0.03 if no == _onda else 0.12)
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
		m.albedo_color = par[1]
		no.material_override = m
		no.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(no)
	_marca.scale = Vector3.ONE * 0.62
	_brasa = _marca.material_override.duplicate()
	# o aro dele vê-se por cima de quem o tapa: é assim que o olho o acha no meio de vinte
	(_marca.material_override as StandardMaterial3D).no_depth_test = true
	(_marca.material_override as StandardMaterial3D).render_priority = 5
	_brasa.albedo_color = Color(1.0, 0.42, 0.1, 0.8)
	_marca.visible = arg["guia"] == "1"


func _montar_horda(caminho: String, n: int) -> void:
	if _campo:
		_campo.free()
	bonecos.clear()
	lotes.clear()
	_fagulhas.clear()
	_campo = Node3D.new()
	add_child(_campo)
	_q = 0
	_pior_area = 0
	_areas.clear()
	vida_do_heroi = 0
	_abates = 0
	_impactos = 0
	_alvos_tocados = 0
	multidao = Multidao.new(regras, regiao.terreno, int(arg["semente"]))
	multidao.golpeou.connect(_levou)
	multidao.caiu.connect(_caiu)
	multidao.feriu.connect(func(i: int, _d: int) -> void: _fagulha(multidao.lugar[i], 1.0, Color(1.0, 0.62, 0.25), 0.9))
	var alvo := int(arg["alvo"])
	for nome: String in regras["gente"]:
		var f: Dictionary = regras["gente"][nome]
		var a := Assado.de(f["modelo"], alvo)
		multidao.novo_tipo(f, a.clipes)
		if caminho == "multidao" and not f.get("elite", false):
			var l := Lote.new(a, 110)
			_campo.add_child(l)
			lotes.append(l)
		else:
			lotes.append(null)
	sombras = Lote2.sombras(Multidao.CABEM)
	_campo.add_child(sombras)
	_acertar_luz()
	if arg["encontro"] == "campo":  # vem de baixo da tela, os bandos estão à frente
		p = multidao_livre(centro + Vector2(8.5, 8.5))
		heroi.position = Vector3(p.x, 0, p.y)
		camera.saltar()
	tropa = Tropa.new()
	tropa.multidao = multidao
	_campo.add_child(tropa)
	tropa.montar(int(arg["lacaios"]), p)
	_por_alvos()
	arg["caminho"] = caminho
	arg["n"] = str(n)
	_ciclo = 0
	_espera_onda = 0.0
	if arg["encontro"] == "campo":
		for g: Array in [["ceifa", Vector2(1.5, 0.5)], ["do_ferrador", Vector2(-6.5, 0.5)], ["matilha", Vector2(2.0, -7.0)]]:
			_bando(g[0], multidao_livre(centro + g[1]), true, 99)
		return
	# começa com a gente já em luta: os primeiros bandos perto, de lados diferentes
	var volta := 0
	while multidao.vivos < n and volta < 40:
		volta += 1
		_onda_de_gente(n - multidao.vivos, 5.0 + 1.1 * multidao.bandos.size())


## Um lugar por nome: cidade, encontro da estrada, ou o começo.
func _lugar_de(nome: String) -> Vector2:
	if regiao.lugar(nome):
		return regiao.lugar(nome).praca["c"]
	for e in regiao.encontros:
		if e["id"] == nome:
			return e["c"]
	return regiao.inicio


func multidao_livre(c: Vector2) -> Vector2:
	for k in 30:
		var o := c + Vector2.from_angle(k * 2.4) * k * 0.2
		if multidao._folga(o) > 1.2:
			return o
	return c


func _acertar_luz() -> void:
	var sol := ceu.sol.light_color.srgb_to_linear() * ceu.sol.light_energy
	var ar := ceu.ar.ambient_light_color.srgb_to_linear() * ceu.ar.ambient_light_energy
	var tintas: Array = Boneco._tintas.values()
	for l in lotes:
		if l:
			tintas.append(l.tinta)
	for t: ShaderMaterial in tintas:
		t.set_shader_parameter("sol_para", ceu.sol.global_basis.z)
		t.set_shader_parameter("sol_cor", Vector3(sol.r, sol.g, sol.b))
		t.set_shader_parameter("ar_cor", Vector3(ar.r, ar.g, ar.b))


# --- quem chega ---

var _ciclo := 0
var _espera_onda := 0.0


## O bando seguinte da roda, vindo de um lado diferente do anterior. `cabem` corta o bando para não passar do teto.
func _onda_de_gente(cabem: int, longe: float) -> void:
	var o: Dictionary = regras["ondas"]
	var quem: String = regras["ciclo"][_ciclo % (regras["ciclo"] as Array).size()]
	_ciclo += 1
	var melhor := p
	var nota := -INF
	for k in 16:
		var a := k * TAU / 16.0 + multidao.sorte.randf() * 0.3
		var c := p + Vector2.from_angle(a) * longe
		var f := multidao._folga(c)
		var reto := float(regiao.terreno.em_reta(Vector3(c.x, 0, c.y), Vector3(p.x, 0, p.y)))
		var outro := deg_to_rad(float(o["outro_lado_graus"]))
		for b in multidao.bandos:  # longe do lado de todos os bandos que ainda lutam
			if int(b["vivos"]) > 2:
				outro = minf(outro, absf(wrapf(a - float(b["lado"]), -PI, PI)))
		var x := minf(f, 1.5) * 2.0 + outro * 2.6 + reto * 1.5 + multidao.sorte.randf() * 0.6 - (9.0 if f < 0.5 else 0.0)
		if x > nota:
			nota = x
			melhor = c
	_bando(quem, melhor, false, cabem)


func _bando(nome: String, c: Vector2, dorme: bool, cabem: int) -> void:
	var receita: Dictionary = regras["bandos"][nome]
	var ordem: Array = (regras["gente"] as Dictionary).keys()
	var gente := []
	for papel: String in receita:
		for quem: String in receita[papel]:
			for k in int(receita[papel][quem]):
				if papel == "elite" and (int(arg["elites"]) == 0 or _elites() >= int(arg["elites"])):
					continue
				gente.append([ordem.find(quem), papel])
	var antes := multidao.maximo
	var vagos := {}
	for i in antes:
		if multidao.estado[i] == Multidao.E.FORA:
			vagos[i] = true
	multidao.por_bando(gente.slice(0, cabem), c, dorme)
	for i in multidao.maximo:
		if (i >= antes or vagos.has(i)) and multidao.estado[i] != Multidao.E.FORA:
			_vestir(i)


func _elites() -> int:
	var n := 0
	for i in multidao.maximo:
		n += int(multidao.em_pe(i) and multidao.tipos[multidao.tipo[i]]["elite"])
	return n


## Quem não é da multidão ganha um corpo com esqueleto.
func _vestir(i: int) -> void:
	if bonecos.has(i):
		(bonecos[i] as Node).queue_free()
		bonecos.erase(i)
	var t := multidao.tipo[i]
	if lotes[t] == null:
		var f := multidao.tipos[t]
		var b := Boneco.new(Assado.de(f["modelo"], int(arg["alvo"])), arg["caminho"] == "hoje" or f["elite"])
		_campo.add_child(b)
		bonecos[i] = b
		if f["elite"]:  # a elite lê-se de longe: um aro de brasa no chão
			var aro := MeshInstance3D.new()
			aro.mesh = _marca.mesh
			aro.scale = Vector3.ONE * 0.62
			aro.position.y = 0.04
			aro.material_override = _brasa
			aro.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			b.add_child(aro)
		_acertar_luz()


# --- o que acontece ---

func _levou(_quem: int, quem: int, dano: int) -> void:
	if quem == 0:
		vida_do_heroi += dano
	else:
		tropa.levar(quem - 1, dano)


func _caiu(i: int) -> void:
	_abates += 1
	_fagulha(multidao.lugar[i], 0.7, Color(0.95, 0.85, 0.66), 1.5)


func _fagulha(onde: Vector2, y: float, cor: Color, tamanho: float) -> void:
	if _fagulhas.size() >= 60:
		_fagulhas.pop_front()
	_fagulhas.append([0.0, onde, y, cor, tamanho, multidao.sorte.randf() * TAU])


func _area(onde: Vector2, raio: float, dano: float, empurra: float) -> int:
	var t := Time.get_ticks_usec()
	var n := multidao.atingir(onde, raio, dano, empurra)
	t = Time.get_ticks_usec() - t
	_areas.append([n, t])
	_pior_area = maxi(_pior_area, n)
	_onda.position = Vector3(onde.x, 0.07, onde.y)
	_onda_raio = raio
	_onda_s = 0.0
	_impacto(n)
	return n


## Um golpe, um impacto: o herói pausa uma vez e a câmera treme uma vez, seja em 1 ou em 20.
func _impacto(n: int) -> void:
	if n == 0:
		return
	var m: Dictionary = regras["impacto"]
	_impactos += 1
	_alvos_tocados += n
	heroi.congelar(float(m["pausa_na_queda_s"] if multidao.caidos > 0 else m["pausa_s"]))
	camera.tremer(minf(float(m["tremor"]) + n * float(m["tremor_por_alvo"]), float(m["tremor_teto"])))


## O Venâncio da prova: anda em volta da praça, bate, estala a cada 2,5 s e ergue um corpo a cada 1,5 s.
func _heroi(d: float) -> void:
	var perto := -1
	var menor := 20.0
	for i in multidao.maximo:
		if multidao.em_pe(i) and multidao.lugar[i].distance_squared_to(p) < menor:
			menor = multidao.lugar[i].distance_squared_to(p)
			perto = i
	if perto >= 0:
		var o := multidao.lugar[perto] - p
		heroi.rotation.y = lerp_angle(heroi.rotation.y, atan2(o.x, o.y), minf(8.0 * d, 1.0))
	var campo: bool = arg["encontro"] == "campo"
	var ate := centro - p if campo else centro + Vector2.from_angle(_q * 0.006) * 2.6 - p
	if arg["parado"] == "" and not heroi.ocupado() and ate.length() > 0.3 and not (campo and perto >= 0):
		var v := 3.4 if campo else 1.1
		p = multidao._pisar(p, p + ate.normalized() * v * d)
		heroi.locomover(v)
		if campo:
			heroi.rotation.y = atan2(ate.x, ate.y)
	else:
		heroi.locomover(0.0)
	heroi.position = Vector3(p.x, 0, p.y)
	_marca.position = Vector3(p.x, 0.05, p.y)
	var f := Vector2(sin(heroi.rotation.y), cos(heroi.rotation.y))
	if _q % 24 == 8 and perto >= 0:
		if not heroi.ocupado():
			heroi.agir("attack", 1.3)
		_impacto(multidao.atingir(p, 2.4, 24.0, 2.6, f, 0.45))
	if _q % 75 == 60 and perto >= 0:
		heroi.agir("burst" if heroi.tem("burst") else "cast", 1.4)
		_area(p + f * 1.2, 3.9, 30.0, 5.0)
	if _q % 45 == 30:
		var c := multidao.corpo_perto(p, 7.0)
		if c >= 0 and tropa.erguer(multidao.lugar[c], multidao.giro[c]):
			_fagulha(multidao.lugar[c], 0.4, Color(0.3, 1.0, 0.75), 2.4)
			multidao.afundar(c)


func _por_alvos() -> void:
	var a := PackedVector2Array([p])
	var v := PackedByteArray([1])
	for g in tropa.gente:
		a.append(g["p"])
		v.append(int(g["vivo"] and float(g["nasce"]) <= 0.0))
	multidao.alvos = a
	multidao.alvo_vivo = v


func _passo() -> void:
	_q += 1
	var t0 := Time.get_ticks_usec()
	_heroi(D)
	_por_alvos()
	tropa.passo(D, p)
	var t1 := Time.get_ticks_usec()
	multidao.passo(D)
	if _q % 30 == 0:
		multidao.arrumar_corpos()
	_espera_onda -= D
	var falta := int(arg["n"]) - multidao.vivos
	if arg["encontro"] == "ondas" and _espera_onda <= 0.0 and falta >= mini(int(regras["ondas"]["folga"]), maxi(int(arg["n"]) / 3, 1)):
		_onda_de_gente(falta, float(regras["ondas"]["chega_a"]))
		_espera_onda = float(regras["ondas"]["entre_s"])
	var t2 := Time.get_ticks_usec()
	multidao.escrever(lotes, sombras, p, 13.0)
	for l in lotes:
		if l:
			l.mandar()
	sombras.mandar()
	_efeitos(D)
	var t3 := Time.get_ticks_usec()
	for i: int in bonecos.keys():
		var b: Boneco = bonecos[i]
		if multidao.estado[i] == Multidao.E.FORA:
			b.queue_free()
			bonecos.erase(i)
			continue
		var longe := multidao.lugar[i].distance_to(p)
		b.visible = longe < 13.0
		b.seguir(multidao, i, D, 1 if longe < 4.5 else 2 if longe < 9.0 else 4, _q)
	var t4 := Time.get_ticks_usec()
	_us["tropa"] += t1 - t0
	_us["cabeca"] += t2 - t1
	_us["desenho"] += t3 - t2
	_us["ossos"] += t4 - t3


func _efeitos(d: float) -> void:
	_onda_s += d
	var f := _onda_s / 0.45
	_onda.visible = f < 1.0
	if f < 1.0:
		_onda.scale = Vector3.ONE * lerpf(0.4, _onda_raio, sqrt(f))
		(_onda.material_override as StandardMaterial3D).albedo_color.a = 1.0 - f
	var b := faiscas.tabuleiro
	var n := 0
	for x in _fagulhas:
		x[0] += d / 0.36
		if x[0] >= 1.0:
			continue
		var k := n * 20
		n += 1
		var o: Vector2 = x[1]
		var c: Color = x[3]
		b[k] = 1.0
		b[k + 5] = 1.0
		b[k + 10] = 1.0
		b[k + 3] = o.x
		b[k + 7] = x[2]
		b[k + 11] = o.y
		b[k + 12] = c.r
		b[k + 13] = c.g
		b[k + 14] = c.b
		b[k + 15] = 1.0
		b[k + 16] = x[0]
		b[k + 17] = x[4]
		b[k + 18] = x[5]
	while not _fagulhas.is_empty() and _fagulhas[0][0] >= 1.0:
		_fagulhas.pop_front()
	faiscas.quantos = n
	faiscas.mandar()


var _resto := 0.0


func _process(delta: float) -> void:
	_resto = minf(_resto + delta, 3.0 * D)
	while _resto >= D:
		_resto -= D
		_passo()


# --- fotos e medidas ---

func _fotografar() -> void:
	var pedido := (arg["fotos"] as String).split(",")
	var quais := Array(pedido.slice(1)).map(func(s: String) -> int: return int(s))
	RenderingServer.render_loop_enabled = false  # só se desenha o quadro da foto
	while _q < quais.max():
		await get_tree().process_frame
		_passo()
		if _q in quais:
			await get_tree().process_frame
			RenderingServer.render_loop_enabled = true
			await RenderingServer.frame_post_draw
			await RenderingServer.frame_post_draw
			RenderingServer.render_loop_enabled = false
			get_viewport().get_texture().get_image().save_png("%s_%03d.png" % [pedido[0], _q])
			print("FOTO %d: %d de pé, %d corpos, %d a atacar, %d lacaios, área pegou até %d, %d desenhos, %d triângulos" % [_q, multidao.vivos, multidao.corpos(), multidao.atacando(), tropa.de_pe(), _pior_area,
				RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)])
	get_tree().quit()


func _medir() -> void:
	var web := OS.has_feature("web")
	var tela := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(tela, true)
	var casos := (arg["medir"] as String).split(",")
	var quadros := int(arg["quadros"])
	for vez in int(arg["vezes"]):
		for caso in casos:
			_montar_horda(caso.get_slice(":", 0), int(caso.get_slice(":", 1)))
			for i in 45:
				await get_tree().process_frame
				_passo()
			if web:
				JavaScriptBridge.eval("window.__zerar&&__zerar()")
			# por quadro, e no fim o quadro do meio e o do primeiro quarto: a máquina é partilhada, e a média apanha os outros
			var tempos := {"quadro": [], "render_cpu": []}
			for k: String in _us:
				tempos[k] = []
			var desenhos := 0
			var tris := 0
			var gente := 0
			var de := Time.get_ticks_usec()
			for i in quadros:
				await get_tree().process_frame
				var agora := Time.get_ticks_usec()
				(tempos["quadro"] as Array).append(agora - de)
				de = agora
				for k: String in _us:
					_us[k] = 0
				_passo()
				for k: String in _us:
					(tempos[k] as Array).append(_us[k])
				(tempos["render_cpu"] as Array).append(int(RenderingServer.viewport_get_measured_render_time_cpu(tela) * 1000.0))
				desenhos = maxi(desenhos, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
				tris = maxi(tris, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
				gente += multidao.vivos
			var m := {"caso": caso, "vez": vez, "desenhos": desenhos, "triangulos": tris, "de_pe": gente / float(quadros), "abates": _abates, "dano_no_heroi": vida_do_heroi, "passos": _q, "area": _pior_area, "areas_us": _areas.duplicate(true), "impactos": _impactos, "alvos_tocados": _alvos_tocados, "video_mb": RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / 1e6}
			for k: String in tempos:
				var o: Array = tempos[k]
				o.sort()
				m[k] = [o[o.size() / 4] / 1000.0, o[o.size() / 2] / 1000.0, o[o.size() * 95 / 100] / 1000.0]
			if web:
				m["js"] = JSON.parse_string(str(JavaScriptBridge.eval("window.__ler?JSON.stringify(__ler()):'{}'")))
			print("MEDIDA " + JSON.stringify(m))
	print("FIM")
	if not web:
		get_tree().quit()
