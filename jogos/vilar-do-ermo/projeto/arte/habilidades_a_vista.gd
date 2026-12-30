class_name HabilidadesAVista
extends Node
## O que se vê do Sopro frio, do gelo que parte, das velas cravadas, do Apagar, do chão em brasa e do Tenebrário. Não desenha: diz ao
## `ElementosAVista` o que pôr no desenho dele, e nenhuma habilidade nova custa mais um à placa. Cada uma tem a sua forma:
## leque de gelo no chão, bloco e cacos, vela de pé, chamas que se fecham e viram fumo claro, chão que arde, chamas na ponta da arma.

const GELO := 8.0
const LASCAS := 9.0
const RISCO := 10.0
const LEQUE := 11.0
const CACO := 12.0
const FUMO := 13.0
const RAIO := 14.0

const SOPRO_S := 0.62
const RAIO_S := 0.26
const CACOS_S := 0.5
const RISCO_S := 0.2
const APAGA_S := 0.95
const SNUFF_S := 0.6
const VOO_S := 0.22
const TOMBA_S := 0.55
const FAGULHAS_S := 0.3
## Chamas do Tenebrário: maiores do que a vela e mais afastadas, para se contarem de longe.
const CHAMA := Vector2(0.17, 0.3)
const AFASTA := 1.75

## Cada coisa à vista: {forma do que é, t, ...}. Sai quando acaba.
var _vivas: Array[Dictionary] = []
var _velas: Array[VelaPosta] = []


func _ready() -> void:
	Eventos.sopro_saiu.connect(func(quem: Node3D, alcance: float, cone: float, elemento: String) -> void:
		_por("sopro", SOPRO_S, {"brasa": elemento == "fogo", "onde": quem.global_position, "virado": quem.global_rotation.y, "alcance": alcance, "cone": cone}))
	Eventos.gelo_partiu.connect(func(onde: Vector3, raio: float) -> void: _por("cacos", CACOS_S, {"onde": onde, "raio": raio, "osso": 0.0}))
	Eventos.estado_pegou.connect(func(quem: Node3D, e: String) -> void:
		if e == "sangramento":
			_por("risco", RISCO_S, {"onde": quem.global_position}))
	Eventos.vela_cravada.connect(func(v: RefCounted) -> void:
		_velas.append(v as VelaPosta)
		if (v as VelaPosta).nas_costas == null:
			_por("crava", 0.35, {"onde": (v as VelaPosta).onde()}))
	Eventos.corrente_saltou.connect(func(de: Vector3, em: Vector3) -> void: _por("raio", RAIO_S, {"onde": de, "em": em, "fase": float(_vivas.size() * 7 + 1)}))
	Eventos.vela_acendeu.connect(func(onde: Vector3, raio: float, _e: String) -> void: _por("tomba", TOMBA_S, {"onde": onde, "raio": raio}))
	Eventos.vela_atirou.connect(func(de: Vector3, em: Vector3, elemento: String) -> void: _por("voo", VOO_S, {"frio": elemento == "frio", "onde": de + Vector3(0, 1.1, 0), "em": em + Vector3(0, 0.9, 0)}))
	Eventos.vela_tombou.connect(func(v: RefCounted, raio: float) -> void:
		_velas.erase(v)
		_por("tomba" if raio > 0.0 else "fumo", TOMBA_S, {"onde": (v as VelaPosta).onde(), "raio": raio}))
	Eventos.chamas_apagadas.connect(func(onde: Array[Vector3], para: Vector3) -> void: _por("apaga", APAGA_S, {"onde": para, "todos": onde}))
	Eventos.chao_ardeu.connect(func(onde: Vector3, raio: float, s: float) -> void: _por("brasa", s, {"onde": onde, "raio": raio}))
	Eventos.fagulhou.connect(func(quem: Node3D, elemento: String) -> void:
		_por("fagulhas", FAGULHAS_S, {"onde": (quem as Frade).ponto("cajado"), "virado": quem.global_rotation.y, "frio": elemento == "frio", "alcance": (quem as Lutador).alcance}))
	Eventos.tenebrario_soprou.connect(func(quem: Node3D, raio: float, em_frente: bool) -> void:
		if em_frente:
			_por("sopro", SOPRO_S, {"brasa": false, "onde": quem.global_position, "virado": quem.global_rotation.y, "alcance": raio, "cone": 0.7})
		else:
			_por("snuff", SNUFF_S, {"onde": quem.global_position, "raio": raio}))
	Eventos.partida_comecou.connect(func(_c: int, _m: int) -> void: calar())


func calar() -> void:
	_vivas.clear()
	_velas.clear()


func _por(o_que: String, dura: float, com: Dictionary) -> void:
	_vivas.append({"que": o_que, "t": 0.0, "dura": dura}.merged(com))


## Quantas coisas destas estão à vista (testes).
func quantas(o_que: String) -> int:
	return _vivas.filter(func(v: Dictionary) -> bool: return v["que"] == o_que).size()


func passo(delta: float) -> void:
	for v in _vivas:
		v["t"] = float(v["t"]) + delta
	_vivas = _vivas.filter(func(v: Dictionary) -> bool: return float(v["t"]) < float(v["dura"]))


## [onde, tamanho, forma, fase, força, mais, virado] de cada peça, as do chão primeiro.
func pecas() -> Array[Array]:
	var chao: Array[Array] = []
	var altas: Array[Array] = []
	for v in _vivas:
		var f := float(v["t"]) / float(v["dura"])
		match v["que"]:
			"sopro": _sopro(v, f, chao, altas)
			"cacos": _cacos(v, f, chao, altas)
			"risco": altas.append([v["onde"] + Vector3(0, 0.25, 0), Vector2(1.7, 1.7), RISCO, -0.9, 1.0 - f * f])
			"crava": chao.append([v["onde"] + Vector3(0, 0.07, 0), Vector2.ONE * 2.6 * f, TrevasAVista.ONDA, 1.0, 1.0 - f])
			"voo":
				var em: Vector3 = (v["onde"] as Vector3).lerp(v["em"], f) + Vector3(0, 0.5 * sin(f * PI), 0)
				altas.append([em - Vector3(0, 0.3, 0), Vector2(0.55, 0.8), ElementosAVista.FRIO if v["frio"] else ElementosAVista.FOGO, 3.0, 1.0])
				for i in 0 if v["frio"] else 3:
					var atras := maxf(f - 0.12 * (i + 1), 0.0)
					altas.append([(v["onde"] as Vector3).lerp(v["em"], atras) + Vector3(0, 0.5 * sin(atras * PI), 0), Vector2.ONE * (0.24 - 0.05 * i), TrevasAVista.FAGULHA, 0.0, 0.9 - 0.2 * i, 0.0])
			"tomba":
				chao.append([v["onde"] + Vector3(0, 0.08, 0), Vector2.ONE * 2.1 * float(v["raio"]) * sqrt(minf(f * 1.8, 1.0)), TrevasAVista.ONDA, 2.0, 1.0 - f])
				for i in 9:
					var a := TAU * i / 9.0
					altas.append([v["onde"] + Vector3(sin(a), 0, cos(a)) * float(v["raio"]) * 0.9 * minf(f * 1.8, 1.0), Vector2(0.9, 1.3), TrevasAVista.COLUNA, i * 2.7, 1.0 - f])
			"fumo": altas.append([v["onde"] + Vector3(0, 0.4 + 0.6 * f, 0), Vector2(0.8, 1.5), FUMO, 1.0, 1.0 - f])
			"apaga": _apaga(v, f, chao, altas)
			"brasa":
				var resta := float(v["dura"]) - float(v["t"])
				var calor := minf(resta / 0.8, 1.0)
				chao.append([v["onde"] + Vector3(0, 0.05, 0), Vector2.ONE * 2.05 * float(v["raio"]), TrevasAVista.QUEIMADO, 0.0, calor, minf(resta / 0.5, 1.0)])
				for i in 7:
					var a := i * 2.4
					var r := float(v["raio"]) * (0.25 + 0.62 * absf(sin(i * 1.7)))
					altas.append([v["onde"] + Vector3(sin(a) * r, 0, cos(a) * r), Vector2(0.55, 0.65 + 0.2 * sin(float(v["t"]) * 5.0 + i)), TrevasAVista.COLUNA, i * 4.1, calor * 0.9])
			"raio":
				var d: Vector3 = v["em"] - v["onde"]
				var longe := maxf(Vector2(d.x, d.z).length(), 0.4)
				# treme duas vezes enquanto dura: muda de desenho, e não de sítio
				altas.append([((v["onde"] as Vector3) + (v["em"] as Vector3)) / 2.0, Vector2(1.3, longe), RAIO, float(v["fase"]) + floorf(f * 3.0) * 1.7, 1.0 - f * f, longe, atan2(d.x, d.z)])
			"fagulhas": _fagulhas(v, f, altas)
			"snuff": _snuff(v, f, chao, altas)
	for vela in _velas:
		var nas_costas := vela.nas_costas != null
		var onde := vela.onde()
		var pulo := maxf(1.0 - vela.atirou_ha * 4.0, 0.0)
		var fim := clampf(vela.resta / 0.6, 0.0, 1.0)
		if nas_costas:
			altas.append([onde + Vector3(0, 1.25, 0) - vela.nas_costas.global_basis.z * 0.2, Vector2(0.65, 1.15) * (1.0 + 0.25 * pulo), TrevasAVista.VELA, onde.x, fim])
		else:
			chao.append([onde + Vector3(0, 0.07, 0), Vector2.ONE * 2.2, TrevasAVista.CHAO, 0.0, (0.55 + 0.5 * pulo) * fim])
			altas.append([onde, Vector2(1.05, 1.9) * (1.0 + 0.12 * pulo), TrevasAVista.VELA, onde.x, fim])
		if vela.regra.get("elemento", "") == "frio":  # Vela de gelo: cristais ao pé dela
			altas.append([onde + Vector3(0, 0.05 if not nas_costas else 1.2, 0), Vector2(1.0, 0.75) * (0.6 if nas_costas else 1.0), ElementosAVista.FRIO, 0.0, fim])
	_do_heroi(altas)
	chao.append_array(altas)
	return chao


## A frente do frio corre e levanta cristais por onde passa: lê-se como leque, e não como círculo.
func _sopro(v: Dictionary, f: float, chao: Array[Array], altas: Array[Array]) -> void:
	var correu := 1.0 - pow(1.0 - minf(f / 0.45, 1.0), 2.0)
	var some := 1.0 - smoothstep(0.55, 1.0, f)
	var alcance: float = v["alcance"]
	var meia := acos(float(v["cone"]))
	chao.append([v["onde"] + Vector3(0, 0.08, 0), Vector2.ONE * 2.0 * alcance, LEQUE, correu, -some if v["brasa"] else some, v["cone"], v["virado"]])
	for i in 11:
		var a := float(v["virado"]) + lerpf(-meia, meia, i / 10.0) * 0.96
		var longe := alcance * (0.93 if i % 2 == 0 else 0.62)
		if correu * alcance < longe - 0.4:
			continue
		var sobe := clampf((correu * alcance - longe + 0.4) / 0.6, 0.0, 1.0)
		altas.append([v["onde"] + Vector3(sin(a), 0, cos(a)) * longe, Vector2(0.95, 0.95 if i % 2 == 0 else 0.6) * Vector2(1.0, sobe * some), ElementosAVista.FOGO if v["brasa"] else ElementosAVista.FRIO, i * 1.7, 1.0])


func _cacos(v: Dictionary, f: float, chao: Array[Array], altas: Array[Array]) -> void:
	var correu := 1.0 - pow(1.0 - f, 2.0)
	var raio: float = v["raio"]
	chao.append([v["onde"] + Vector3(0, 0.08, 0), Vector2.ONE * 2.1 * raio, LEQUE, minf(correu * 1.6, 1.0), 1.0 - f, -1.2])
	for i in 16:
		var a := TAU * i / 16.0 + 0.3 * sin(i * 2.1)
		var alto := 1.0 + 1.6 * f - 2.8 * f * f + 0.35 * sin(i * 1.7)
		altas.append([v["onde"] + Vector3(sin(a) * raio * correu, maxf(alto, 0.0), cos(a) * raio * correu), Vector2(0.42, 0.62) * (0.8 + 0.4 * absf(sin(i * 3.1))), CACO, a * 3.0 + f * 7.0, 1.0 - f * f, v["osso"]])


## Cada chama fecha-se sobre si até ao pavio e vira fumo claro, que se inclina para ele; no chão, só cinza a recolher-se. Nada se abre e
## nada fica amarelo depois do começo: quem abre uma coroa de fogo é o Tenebrário.
func _apaga(v: Dictionary, f: float, chao: Array[Array], altas: Array[Array]) -> void:
	var c: Vector3 = v["onde"]
	var longe := 2.0
	for onde: Vector3 in v["todos"]:
		longe = maxf(longe, onde.distance_to(c) + 0.6)
	chao.append([c + Vector3(0, 0.09, 0), Vector2.ONE * 2.2 * longe * (1.0 - 0.85 * sqrt(f)), TrevasAVista.ONDA, 0.0, 1.0 - f * f, 0.0])
	var fecha := clampf(f / 0.3, 0.0, 1.0)
	var sobe := clampf((f - 0.12) / 0.88, 0.0, 1.0)
	for onde: Vector3 in v["todos"]:
		var para := (c - onde).limit_length(1.0)
		if fecha < 1.0:
			altas.append([onde + Vector3(0, 0.12 + 0.75 * fecha, 0), Vector2(1.1 * (1.0 - fecha) + 0.12, 1.5 * (1.0 - 0.8 * fecha)), ElementosAVista.FOGO, onde.x, 1.0])
		if sobe > 0.0:
			var some := minf((1.0 - sobe) * 2.0, 1.0)
			altas.append([onde + para * 0.5 * sobe + Vector3(0, 0.55 + 0.7 * sobe, 0), Vector2(1.5 + 0.9 * sobe, 1.9 + 1.0 * sobe), FUMO, onde.x, some, 0.0])
			for i in 3:  # fiapos que ele recolhe
				var g := clampf(sobe * 1.5 - i * 0.18, 0.0, 1.0)
				if g > 0.0 and g < 1.0:
					altas.append([onde.lerp(c, g * g) + Vector3(0, 0.7 + 0.35 * sin(g * PI), 0), Vector2(0.9, 1.1) * (1.0 - 0.4 * g), FUMO, onde.z + i * 3.1, 0.9 * sin(g * PI), 0.0])


func _fagulhas(v: Dictionary, f: float, altas: Array[Array]) -> void:
	for i in 12:
		var a := float(v["virado"]) + (i - 5.5) / 5.5 * 0.55
		var r := float(v["alcance"]) * (0.35 + 0.65 * absf(sin(i * 2.3))) * (1.0 - pow(1.0 - f, 2.0))
		var em: Vector3 = v["onde"] + Vector3(sin(a), 0, cos(a)) * r
		em.y = lerpf(float((v["onde"] as Vector3).y), 0.5, f) + 0.25 * sin(i * 1.3)
		if v["frio"]:
			altas.append([em, Vector2(0.22, 0.36), CACO, i * 1.1 + f * 6.0, 1.0 - f, 0.0])
		else:
			altas.append([em, Vector2.ONE * (0.2 - 0.1 * f), TrevasAVista.FAGULHA, 0.0, 1.0 - f, 0.0])


## As sete de uma vez: a coroa abre a 3 m e deixa sete rolos de fumo.
func _snuff(v: Dictionary, f: float, chao: Array[Array], altas: Array[Array]) -> void:
	var raio: float = v["raio"]
	var correu := 1.0 - pow(1.0 - minf(f * 1.8, 1.0), 2.0)
	chao.append([v["onde"] + Vector3(0, 0.09, 0), Vector2.ONE * 2.1 * raio * correu, TrevasAVista.ONDA, 1.0, 1.0 - f])
	for i in 7:
		var a := TAU * i / 7.0
		var em: Vector3 = v["onde"] + Vector3(sin(a), 0, cos(a)) * raio * 0.86 * correu
		altas.append([em, Vector2(1.1, 1.9 * (1.0 - 0.4 * f)), TrevasAVista.COLUNA, i * 3.3, 1.0 - f * 1.3])
		if f > 0.3:
			altas.append([em + Vector3(0, 0.3 + f, 0), Vector2(1.0, 1.8), FUMO, i * 2.0, 1.0 - f])


## O que anda com ele: as chamas na ponta da arma e o lume que guardou.
func _do_heroi(altas: Array[Array]) -> void:
	var f := (get_parent() as ElementosAVista).frade as Frade
	if f == null or not is_instance_valid(f) or not f.is_inside_tree() or not f.vivo():
		return
	if f.velas_acesas > 0:
		var frio := f.comando.heroi.elemento_da_arma() == "frio"
		var bicos := f.pontas_das_velas()
		var meio := Vector3.ZERO
		for b in bicos:
			meio += b / bicos.size()
		for i in mini(f.velas_acesas, bicos.size()):
			altas.append([meio + (bicos[i] - meio) * AFASTA - Vector3(0, 0.02, 0), CHAMA * (1.25 if f.velas_acesas == bicos.size() else 1.0), ElementosAVista.FRIO if frio else ElementosAVista.FOGO, i * 1.3, 1.0])
	if f.comando.lume_s > 0.0:
		for i in f.comando.lumes:
			var a := TAU * i / f.comando.lumes + Time.get_ticks_msec() * 0.002
			altas.append([f.global_position + Vector3(sin(a) * 0.75, 0.9, cos(a) * 0.75), Vector2(0.3, 0.5), ElementosAVista.FOGO, i * 1.9, 1.0])
	for c in f.partida.camponeses:
		if (c as Campones).tem_lasca():  # a lasca cravada: uma ponta de osso que lhe sai do peito
			altas.append([c.global_position + Vector3(0, 0.75, 0), Vector2(0.55, 1.15), CACO, 2.2, 1.0, 1.0])
		if (c as Campones).marcado():  # leva mais: uma ponta de osso virada para ele, por cima da cabeça
			altas.append([c.global_position + Vector3(0, 1.75 + 0.08 * sin(Time.get_ticks_msec() * 0.008), 0), Vector2(0.6, 0.62), CACO, PI, 1.0, 1.0])
	_dos_mortos(f, altas)


## Exército de gelo ou de brasa: o elemento na mão de cada um.
func _dos_mortos(f: Frade, altas: Array[Array]) -> void:
	var h := f.comando.heroi
	if not h.tem("mortos_de_gelo") and not h.tem("mortos_de_brasa"):
		return
	var forma := ElementosAVista.FRIO if h.tem("mortos_de_gelo") else ElementosAVista.FOGO
	for l: Lacaio in f.partida.lacaios_de(f):
		if l.pronto and l.vivo():
			altas.append([l.global_position + l.global_basis.z * 0.45 + l.global_basis.x * -0.25 + Vector3(0, 0.75, 0), Vector2(0.4, 0.5), forma, float(l.get_instance_id() % 97), 1.0])
