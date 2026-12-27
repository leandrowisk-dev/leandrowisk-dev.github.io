class_name Multidao
extends RefCounted
## A cabeça da multidão: tudo em listas de números, sem um nó por inimigo. Só regra; quem desenha lê daqui.
## Um passo a cada 1/30 s. O que pode esperar (vizinhos, anéis, caminho, vez de atacar) é repartido por passos.

signal golpeou(quem: int, alvo: int, dano: int)
signal feriu(quem: int, dano: int)
signal caiu(quem: int)
signal acordou(bando: int)
signal disparou(quem: int, tiro: Dictionary)

enum E { FORA, DORME, ANDA, GOLPE, TROPECA, CAI, CORPO, AFUNDA }

const CABEM := 160
const CELULA := 1.0
const LADO := 32
const CAMPO := 40
const LONGE := 1 << 20
## Ninguém: sem alvo, sem vez.
const NADA := -1

var r: Dictionary
var terreno: TerrenoMundo
var tipos: Array[Dictionary] = []
var sorte := RandomNumberGenerator.new()
## Alvos: 0 = o herói; os outros, os lacaios. Quem usa a multidão mantém a lista.
var alvos := PackedVector2Array([Vector2.ZERO])
var alvo_vivo := PackedByteArray([1])

## Os bandos: {c, acordado, acorda_em, lado (de que lado do herói luta), vivos}. Cada um chega e cerca pelo seu lado.
var bandos: Array[Dictionary] = []

# por inimigo
var bando := PackedInt32Array()
var atraso := PackedFloat32Array()
var estado := PackedByteArray()
var tipo := PackedByteArray()
var lugar := PackedVector2Array()
var veloz := PackedVector2Array()
var empurrao := PackedVector2Array()
var giro := PackedFloat32Array()
var vida := PackedFloat32Array()
var alvo := PackedInt32Array()
var tem_vez := PackedByteArray()
var pausa := PackedFloat32Array()
var relogio := PackedFloat32Array()
var altura := PackedFloat32Array()
var cadencia := PackedFloat32Array()
var clarao := PackedFloat32Array()
var tom := PackedColorArray()
var fundo := PackedFloat32Array()
# animação: ação, segundo, ritmo e a pose de onde se veio
var clipe := PackedByteArray()
var seg := PackedFloat32Array()
var ritmo := PackedFloat32Array()
var linha_antes := PackedInt32Array()
var resta := PackedFloat32Array()
var bateu := PackedByteArray()
# estados: segundos que restam, e o que ferem por segundo
var lento := PackedFloat32Array()
var preso := PackedFloat32Array()
var descansa := PackedFloat32Array()
var brasa := PackedFloat32Array()
var brasa_ps := PackedFloat32Array()
var sangra := PackedFloat32Array()
var sangra_ps := PackedFloat32Array()

## O que vai pelo ar: {p, v, o_que, dano, quem, andou, total}.
var tiros: Array[Dictionary] = []

var maximo := 0
var vivos := 0
var _anel := PackedFloat32Array()
var _afasta := PackedVector2Array()
var _reta := PackedByteArray()
var _cabeca := PackedInt32Array()
var _prox := PackedInt32Array()
var _q := 0
var _campo := PackedInt32Array()
var _campo_novo := PackedInt32Array()
var _campo_canto := Vector2i.ZERO
var _campo_novo_canto := Vector2i.ZERO
var _fila := PackedInt32Array()
var _fila_i := 0
var _na_vez := PackedInt32Array()
var _longe_na_vez := 0
## Alguém está sem linha reta até o alvo? Só então vale fazer o campo.
var _precisa_campo := false
## Nomes das ações na ordem em que `clipe` as numera.
const CLIPES := ["idle", "walk", "run", "attack", "hit", "death", "alert"]
enum C { PARADO, ANDA, CORRE, GOLPE, DOR, MORTE, GRITA }


func _init(regras: Dictionary, o_terreno: TerrenoMundo, semente: int) -> void:
	r = regras
	terreno = o_terreno
	sorte.seed = semente
	for lista: Variant in [bando, atraso, estado, tipo, giro, vida, alvo, tem_vez, pausa, relogio, altura, cadencia, clarao, tom, fundo, clipe, seg, ritmo, linha_antes, resta, bateu, _anel, _reta, _prox, lugar, veloz, empurrao, _afasta, _angulo, lento, preso, descansa, brasa, brasa_ps, sangra, sangra_ps]:
		lista.resize(CABEM)
	_cabeca.resize(LADO * LADO)
	_campo.resize(CAMPO * CAMPO)
	_campo.fill(LONGE)


## `ficha` = linha de horda.json; `clipes` = do assado: {ação: {linha, quadros, dura, ciclo}}.
func novo_tipo(ficha: Dictionary, clipes: Dictionary) -> int:
	var t := ficha.duplicate()
	var c: Array[Dictionary] = []
	for n: String in CLIPES:
		c.append(clipes[n] if clipes.has(n) else clipes["idle"])
	t["clipes"] = c
	t["escala"] = float(ficha.get("escala", 1.0))
	t["longe"] = bool(ficha.get("longe", false))
	t["elite"] = bool(ficha.get("elite", false))
	t["grande"] = bool(ficha.get("elite", false)) or float(ficha["peso"]) <= 0.5
	t["corre_a"] = float(ficha.get("corre_a", ficha["correr"]))
	t["cores"] = PackedColorArray((ficha["tons"] as Array).map(func(h: String) -> Color: return Color(h)))
	for k: String in ["vida", "dano", "correr", "andar", "alcance", "impacto", "peso"]:
		t[k] = float(ficha[k])
	tipos.append(t)
	return tipos.size() - 1


## Um bando inteiro, na formação do papel de cada um. `gente` = [[tipo, papel]...]; papel: "pesado" à frente, "fraco" em volta dele,
## "atira" atrás, "elite" no meio. Dormindo, ficam em roda; a chegar, vêm de frente para o herói.
func por_bando(gente: Array, c: Vector2, dorme: bool) -> int:
	var b := bandos.size()
	var frente := (alvos[0] - c).normalized() if not dorme else Vector2.from_angle(sorte.randf() * TAU)
	bandos.append({"c": c, "acordado": not dorme, "acorda_em": -1.0, "lado": (c - alvos[0]).angle(), "vivos": 0})
	var lados := Vector2(-frente.y, frente.x)
	var conta := {"pesado": 0, "fraco": 0, "atira": 0, "elite": 0}
	var total := gente.size()
	for k in total:
		var papel: String = gente[k][1]
		var n: int = conta[papel]
		conta[papel] = n + 1
		var onde := c
		if dorme:
			var raio := {"elite": 0.0, "pesado": 1.1, "fraco": 1.9, "atira": 2.9}[papel] as float
			onde += Vector2.from_angle(k * TAU / total + sorte.randf_range(-0.25, 0.25)) * raio
		else:
			match papel:
				"pesado": onde += frente * 1.3 + lados * (n - 0.5) * 1.2
				"fraco": onde += frente * (0.6 - 0.9 * (n / 4)) + lados * (n % 4 - 1.5) * 0.95
				"atira": onde -= frente * 2.6 - lados * (n - 0.5) * 1.6
			onde += Vector2(sorte.randf_range(-0.25, 0.25), sorte.randf_range(-0.25, 0.25))
		if _folga(onde) < 0.4:
			onde = c + (onde - c) * 0.35
		var i := nascer(gente[k][0], onde)
		if i == NADA:
			break
		bando[i] = b
		bandos[b]["vivos"] += 1
		if dorme:
			estado[i] = E.DORME
			var para := c - onde if papel != "elite" else frente
			giro[i] = atan2(para.x, para.y) + sorte.randf_range(-0.4, 0.4)
		else:
			giro[i] = atan2(frente.x, frente.y)
	return b


func acordar(b: int) -> void:
	var g := bandos[b]
	if g["acordado"]:
		return
	g["acordado"] = true
	g["lado"] = ((g["c"] as Vector2) - alvos[0]).angle()
	var primeiro := true
	for i in maximo:
		if estado[i] == E.DORME and bando[i] == b:
			estado[i] = E.ANDA
			var t := tipos[tipo[i]]
			# os fracos correm logo; o pesado e quem atira saem depois; um ou dois gritam
			atraso[i] = sorte.randf_range(0.0, 0.35) if float(t["peso"]) > 0.55 and not t["longe"] else sorte.randf_range(0.4, 0.8)
			if primeiro or sorte.randf() < 0.2:
				primeiro = false
				atraso[i] = 0.75
				_tocar(i, C.GRITA, 1.5)
	acordou.emit(b)


## Quem vê o herói acorda o bando; o bando acordado acorda os vizinhos, com um instante entre um e outro.
func _ver(d: float) -> void:
	var a: Dictionary = r["acordar"]
	for b in bandos.size():
		var g := bandos[b]
		if g["acordado"]:
			continue
		if float(g["acorda_em"]) >= 0.0:
			g["acorda_em"] -= d
			if float(g["acorda_em"]) < 0.0:
				acordar(b)
			continue
		if (g["c"] as Vector2).distance_to(alvos[0]) < float(a["ve_a"]):
			acordar(b)
		if g["acordado"]:
			for o in bandos:
				var longe := (o["c"] as Vector2).distance_to(g["c"])
				if not o["acordado"] and float(o["acorda_em"]) < 0.0 and longe < float(a["chama_a"]):
					o["acorda_em"] = float(a["demora_s"]) + longe * 0.06


func nascer(t: int, onde: Vector2) -> int:
	var i := 0
	while i < CABEM and estado[i] != E.FORA:
		i += 1
	if i == CABEM:
		return NADA
	var ficha := tipos[t]
	var v: Dictionary = r["varia"]
	maximo = maxi(maximo, i + 1)
	vivos += 1
	estado[i] = E.ANDA
	tipo[i] = t
	lugar[i] = onde
	veloz[i] = Vector2.ZERO
	empurrao[i] = Vector2.ZERO
	_afasta[i] = Vector2.ZERO
	giro[i] = sorte.randf_range(-PI, PI)
	vida[i] = ficha["vida"]
	alvo[i] = 0
	tem_vez[i] = 0
	pausa[i] = sorte.randf_range(0.2, 1.8)
	altura[i] = float(ficha["escala"]) * (1.0 if ficha["elite"] else sorte.randf_range(v["altura"][0], v["altura"][1]))
	cadencia[i] = sorte.randf_range(v["ritmo"][0], v["ritmo"][1])
	clarao[i] = 0.0
	fundo[i] = 0.0
	var cores: PackedColorArray = ficha["cores"]
	var x := float(v["tom"])
	tom[i] = cores[sorte.randi() % cores.size()] * sorte.randf_range(1.0 - x, 1.0 + x)
	_anel[i] = 3.0
	_angulo[i] = NAN
	_reta[i] = 1
	resta[i] = 0.0
	clipe[i] = C.PARADO
	seg[i] = sorte.randf() * float(ficha["clipes"][C.PARADO]["dura"])  # cada um numa hora do gesto
	ritmo[i] = cadencia[i]
	bateu[i] = 0
	bando[i] = NADA
	atraso[i] = 0.0
	for lista: PackedFloat32Array in [lento, preso, descansa, brasa, brasa_ps, sangra, sangra_ps]:
		lista[i] = 0.0
	return i


func em_pe(i: int) -> bool:
	return estado[i] == E.DORME or estado[i] == E.ANDA or estado[i] == E.GOLPE or estado[i] == E.TROPECA


# --- animação ---

func linha_de(i: int) -> int:
	var c: Dictionary = tipos[tipo[i]]["clipes"][clipe[i]]
	return int(c["linha"]) + int(maxf(seg[i], 0.0) / float(c["dura"]) * int(c["quadros"]))


func _tocar(i: int, qual: int, o_ritmo: float, de := 0.0) -> void:
	linha_antes[i] = linha_de(i)
	resta[i] = 1.0
	clipe[i] = qual
	seg[i] = de
	ritmo[i] = o_ritmo


func _andar_a(i: int, v: float) -> void:
	var t := tipos[tipo[i]]
	var qual := C.PARADO
	var passo := cadencia[i]
	if v > 0.25:
		var meio := (float(t["andar"]) + float(t["correr"])) * 0.5
		qual = C.ANDA if v < meio else C.CORRE
		passo = v / float(t["andar"] if qual == C.ANDA else t["correr"])
	if clipe[i] == qual:
		ritmo[i] = passo
	elif (clipe[i] == C.GRITA or clipe[i] == C.DOR) and qual == C.PARADO and seg[i] < float(t["clipes"][clipe[i]]["dura"]):
		pass
	else:
		_tocar(i, qual, passo, sorte.randf() * float(t["clipes"][qual]["dura"]))


# --- o passo ---

func passo(d: float) -> void:
	_q += 1
	_baldes()
	_campo_aos_poucos()
	if _q % 6 == 0:
		_ver(d * 6.0)
	if _q % 12 == 0:
		_escolher_alvos()
		_aneis()
	if _q % 3 == 0:
		_dar_vez()
	var corpo: Dictionary = r["corpo"]
	var entre := float(corpo["entre"])
	var empurra := float(corpo["empurra_ms"])
	var trava := float(r["queda"]["trava"])
	var mistura := d / float(r["mistura_s"])
	_voar(d)
	var do_heroi := float(corpo["do_heroi"])
	var do_lacaio := float(corpo["do_lacaio"])
	for i in maximo:
		var e := estado[i]
		if e == E.FORA:
			continue
		if resta[i] > 0.0:
			resta[i] = maxf(resta[i] - mistura, 0.0)
		if clarao[i] > 0.0:
			clarao[i] = maxf(clarao[i] - d * 7.0, 0.0)
		if e >= E.CORPO:
			relogio[i] -= d
			if e == E.CORPO and relogio[i] <= 0.0:
				afundar(i)
			elif e == E.AFUNDA:
				fundo[i] += d / float(r["queda"]["afunda_s"])
				if fundo[i] >= 1.0:
					estado[i] = E.FORA
					while maximo > 0 and estado[maximo - 1] == E.FORA:
						maximo -= 1
			continue
		var t := tipos[tipo[i]]
		var c: Dictionary = t["clipes"][clipe[i]]
		var dura: float = c["dura"]
		var vezes := 1.0  # do tempo dele: 0,75 lento, 0 no gelo
		if e != E.CAI and (lento[i] > 0.0 or preso[i] > 0.0 or brasa[i] > 0.0 or sangra[i] > 0.0 or descansa[i] > 0.0):
			vezes = _estados(i, d)
			if estado[i] != e:  # a brasa ou a ferida acabou com ele
				continue
		seg[i] += d * ritmo[i] * vezes
		var acabou := false
		if seg[i] >= dura:
			acabou = true
			seg[i] = fmod(seg[i], dura) if c["ciclo"] else dura
		var p := lugar[i]
		var v := Vector2.ZERO
		if empurrao[i] != Vector2.ZERO:
			v = empurrao[i]
			empurrao[i] = v.move_toward(Vector2.ZERO, trava * d)
		match e:
			E.CAI:
				if acabou:
					estado[i] = E.CORPO
					relogio[i] = float(r["queda"]["corpo_s"])
			E.TROPECA:
				if acabou:
					estado[i] = E.ANDA
			E.GOLPE:
				if bateu[i] == 0 and seg[i] >= float(t["impacto"]):
					bateu[i] = 1
					var a := alvo[i]
					if t.has("tiro"):
						if a < alvos.size():
							_disparar(i, t, a)
					elif a < alvos.size() and alvo_vivo[a] and p.distance_to(alvos[a]) <= float(t["alcance"]) + 0.45:
						golpeou.emit(i, a, int(t["dano"]))
				if acabou:
					estado[i] = E.ANDA
					_largar_vez(i)
					pausa[i] = sorte.randf_range(r["vez"]["pausa_s"][0], r["vez"]["pausa_s"][1])
			E.ANDA:
				if vezes > 0.0:
					v += _querer(i, t, p, d) * vezes
		# afastar-se: metade da gente por passo, a resposta fica guardada
		if e != E.CAI and e != E.DORME:
			if (i + _q) & 1:
				_afasta[i] = _dos_vizinhos(i, p, entre)
			v += _afasta[i] * empurra
			for a in alvos.size():
				if alvo_vivo[a]:
					var o := p - alvos[a]
					var m := do_heroi if a == 0 else do_lacaio
					var l := o.length_squared()
					if l < m * m and l > 0.0001:
						l = sqrt(l)
						v += o / l * (m - l) * 9.0
		if v != Vector2.ZERO:
			lugar[i] = _pisar(p, p + v * d)
		if e == E.ANDA:
			veloz[i] = v
			var olha := alvos[alvo[i]] - p
			if tem_vez[i] == 0 and _anel[i] > 5.5 or olha.length_squared() > 49.0:
				olha = v if v.length_squared() > 0.2 else olha
			if olha != Vector2.ZERO:
				giro[i] = lerp_angle(giro[i], atan2(olha.x, olha.y), minf(9.0 * d, 1.0))
			if vezes > 0.0:
				_andar_a(i, v.length())


# --- setas e pedras ---

func _disparar(i: int, t: Dictionary, a: int) -> void:
	var ate := alvos[a] - lugar[i]
	var f: Dictionary = r["tiros"][t["tiro"]]
	var tiro := {"p": lugar[i] + ate.normalized() * 0.4, "v": ate.normalized() * float(f["ms"]), "o_que": t["tiro"], "dano": int(t["dano"]), "quem": i, "andou": 0.0, "total": ate.length() + 1.5}
	tiros.append(tiro)
	disparou.emit(i, tiro)


func _voar(d: float) -> void:
	var perto := float(r["tiros"]["acerta_a"])
	for k in range(tiros.size() - 1, -1, -1):
		var x := tiros[k]
		var p: Vector2 = x["p"]
		var ate := p + (x["v"] as Vector2) * d
		x["andou"] = float(x["andou"]) + p.distance_to(ate)
		x["p"] = ate
		var fim: bool = float(x["andou"]) > float(x["total"]) or _folga(ate) < 0.12
		for a in alvos.size():
			if alvo_vivo[a] and Geometry2D.get_closest_point_to_segment(alvos[a], p, ate).distance_to(alvos[a]) < perto:
				golpeou.emit(x["quem"], a, x["dano"])
				fim = true
				break
		if fim:
			tiros.remove_at(k)


## Altura a que vai, pelo caminho andado. A pedra faz arco; a seta quase não.
func altura_do_tiro(x: Dictionary) -> float:
	var f := clampf(float(x["andou"]) / maxf(float(x["total"]) - 1.5, 0.1), 0.0, 1.2)
	return lerpf(1.35, 0.95, f) + 4.0 * f * maxf(1.0 - f, 0.0) * float(r["tiros"][x["o_que"]]["sobe"])


# --- gelo, brasa, sangramento ---

## `golpe` = o dano que o trouxe. Gelo em quem já está lento prende-o; brasa derrete o gelo.
func por_estado(i: int, qual: String, golpe: float) -> void:
	if not em_pe(i):
		return
	var f: Dictionary = r["estados"][qual]
	match qual:
		"gelo":
			if lento[i] > 0.0 and descansa[i] <= 0.0 and not tipos[tipo[i]]["elite"]:
				preso[i] = float(f["para_s"])
				descansa[i] = float(f["descansa_s"])
				_largar_vez(i)
			lento[i] = float(f["lento_s"])
		"brasa":
			lento[i] = 0.0
			preso[i] = 0.0
			brasa[i] = float(f["dura_s"])
			brasa_ps[i] = golpe * float(f["parte"]) / float(f["dura_s"])
		"sangramento":
			var uma := golpe * float(f["parte"]) / float(f["dura_s"])
			sangra_ps[i] = minf(sangra_ps[i] + uma, uma * float(f["pilha"])) if sangra[i] > 0.0 else uma
			sangra[i] = float(f["dura_s"])


## Um estado em todos os que estão a `raio`. Devolve em quantos pegou.
func estado_em_area(centro: Vector2, raio: float, qual: String, golpe: float) -> int:
	var n := 0
	for i in maximo:
		if em_pe(i) and lugar[i].distance_squared_to(centro) <= (raio + 0.3) * (raio + 0.3):
			por_estado(i, qual, golpe)
			n += 1
	return n


func _estados(i: int, d: float) -> float:
	descansa[i] = maxf(descansa[i] - d, 0.0)
	if brasa[i] > 0.0 or sangra[i] > 0.0:
		if (_q + i) % 15 == 0:
			var a_mexer := estado[i] == E.GOLPE or veloz[i].length_squared() > 0.5
			var tira := brasa_ps[i] * 0.5 if brasa[i] > 0.0 else 0.0
			tira += sangra_ps[i] * 0.5 * (float(r["estados"]["sangramento"]["movendo_vezes"]) if a_mexer else 1.0) if sangra[i] > 0.0 else 0.0
			ferir(i, tira, Vector2.ZERO, true)
		brasa[i] = maxf(brasa[i] - d, 0.0)
		sangra[i] = maxf(sangra[i] - d, 0.0)
	lento[i] = maxf(lento[i] - d, 0.0)
	if preso[i] > 0.0:
		preso[i] = maxf(preso[i] - d, 0.0)
		return 0.0
	return 1.0 - float(r["estados"]["gelo"]["lento"]) if lento[i] > 0.0 else 1.0


## Para o desenho: 1 lento, 2 preso no gelo, 4 em brasa, 8 a sangrar.
func marcas(i: int) -> int:
	return int(lento[i] > 0.0) + 2 * int(preso[i] > 0.0) + 4 * int(brasa[i] > 0.0) + 8 * int(sangra[i] > 0.0)


## Para onde este quer ir agora, em m/s.
func _querer(i: int, t: Dictionary, p: Vector2, d: float) -> Vector2:
	var a := alvo[i]
	var ate := alvos[a] - p
	var longe := ate.length()
	pausa[i] -= d
	if atraso[i] > 0.0:
		atraso[i] -= d
		return Vector2.ZERO
	if clipe[i] == C.GRITA and seg[i] >= float(t["clipes"][C.GRITA]["dura"]):
		_tocar(i, C.PARADO, cadencia[i])
	var quer := _anel[i]
	if tem_vez[i]:
		quer = float(t["alcance"]) * 0.85
		relogio[i] -= d
		if longe <= float(t["alcance"]):
			estado[i] = E.GOLPE
			bateu[i] = 0
			giro[i] = atan2(ate.x, ate.y)
			_tocar(i, C.GOLPE, cadencia[i])
			return Vector2.ZERO
		if relogio[i] <= 0.0:
			_largar_vez(i)
			pausa[i] = 0.6
	elif t["longe"]:
		quer = float(t["alcance"]) * 0.9
	var falta := longe - quer
	var rapido := float(t["corre_a"]) * cadencia[i]
	var rumo := ate / maxf(longe, 0.01)
	var em_volta := Vector2(rumo.y, -rumo.x)  # crescendo o ângulo
	var volta := _volta_que_falta(i) if not tem_vez[i] else 0.0
	if absf(volta) > 0.7:
		rapido *= float(r["cerco"]["pressa"])
	if absf(falta) < 0.35:
		if absf(volta) * longe > 0.7:  # à distância certa, no lado errado: contorna, a correr se é longe
			return (em_volta * signf(volta) + rumo * clampf(falta, -0.4, 0.4)) * (rapido if absf(volta) > 0.9 else lerpf(float(t["andar"]), rapido, 0.4))
		# no lugar: às vezes provoca, às vezes anda de lado
		if sorte.randi() & 255 == 0 and not t["longe"]:
			atraso[i] = 0.9
			_tocar(i, C.GRITA, cadencia[i])
		var lado := 0.0
		if (_q / 45 + i * 7) % 5 < 3:
			lado = 0.65 if i & 2 else -0.65
		return em_volta * lado * float(t["andar"])
	if falta < 0.0:
		return (em_volta * clampf(volta * 2.0, -1.0, 1.0) - rumo) * float(t["andar"])
	if (i + _q) % 8 == 0:
		_reta[i] = 1 if longe < 1.2 or terreno == null or terreno.em_reta(Vector3(p.x, 0, p.y), Vector3(alvos[a].x, 0, alvos[a].y)) else 0
	if _reta[i] == 0:
		_precisa_campo = true
		rumo = _pelo_campo(p, rumo)
	elif volta != 0.0:
		# vai direito ao seu lugar na roda; se fica do outro lado, passa por fora em vez de atravessar o herói
		var ali := alvos[0] + Vector2.from_angle(_angulo[i] if absf(volta) < 1.1 else (p - alvos[0]).angle() + signf(volta) * 1.1) * (quer if absf(volta) < 1.1 else maxf(quer, minf(longe, float(r["cerco"]["contorna_a"]))))
		if ali.distance_squared_to(p) > 0.05:
			rumo = (ali - p).normalized()
	return rumo * rapido * clampf(maxf(falta, absf(volta) * longe * 0.5) / 0.8, 0.3, 1.0)


# --- afastar-se ---

func _baldes() -> void:
	_cabeca.fill(NADA)
	for i in maximo:
		var e := estado[i]
		if e == E.FORA or e >= E.CAI:
			continue
		var p := lugar[i]
		var k := (int(floor(p.y / CELULA)) & (LADO - 1)) * LADO + (int(floor(p.x / CELULA)) & (LADO - 1))
		_prox[i] = _cabeca[k]
		_cabeca[k] = i


func _dos_vizinhos(i: int, p: Vector2, entre: float) -> Vector2:
	var soma := Vector2.ZERO
	var x := int(floor(p.x / CELULA))
	var y := int(floor(p.y / CELULA))
	# só as quatro células do lado em que ele está: chega para menos de meia célula de raio a mais
	var x1 := x + (1 if p.x - x * CELULA > CELULA * 0.5 else -1)
	var y1 := y + (1 if p.y - y * CELULA > CELULA * 0.5 else -1)
	for yy: int in [y, y1]:
		for xx: int in [x, x1]:
			var j := _cabeca[(yy & (LADO - 1)) * LADO + (xx & (LADO - 1))]
			while j >= 0:
				if j != i:
					var o := p - lugar[j]
					var l := o.length_squared()
					if l < entre * entre:
						if l < 0.0001:
							o = Vector2.from_angle(i * 2.4)
							l = 1.0
						l = sqrt(l)
						soma += o / l * (entre - l) / entre
				j = _prox[j]
	return soma


## Não entra em parede: escorrega por ela. Usa a grade de folgas do terreno, que é só uma leitura.
func _pisar(de: Vector2, ate: Vector2) -> Vector2:
	if terreno == null or _folga(ate) >= 0.35 or _folga(de) < 0.35:
		return ate
	if _folga(Vector2(ate.x, de.y)) >= 0.35:
		return Vector2(ate.x, de.y)
	if _folga(Vector2(de.x, ate.y)) >= 0.35:
		return Vector2(de.x, ate.y)
	return de


func _folga(p: Vector2) -> float:
	if terreno == null:
		return TerrenoMundo.FOLGA_MAXIMA
	var x := int(p.x / TerrenoMundo.CELULA)
	var y := int(-p.y / TerrenoMundo.CELULA)
	return terreno.folgas[y * terreno.largura + x] if x >= 0 and y >= 0 and x < terreno.largura and y < terreno.altura else 0.0


# --- cercar ---

func _escolher_alvos() -> void:
	var n := alvos.size()
	var cheios := PackedInt32Array()
	cheios.resize(n)
	var presos := 0
	var presos_max := maxi(1, int(vivos * float(r["cerco"]["presos_parte"])))
	for i in maximo:
		if not em_pe(i):
			continue
		if alvo[i] >= n or not alvo_vivo[alvo[i]]:
			_largar_vez(i)
			alvo[i] = 0
		if tem_vez[i]:
			cheios[alvo[i]] += 1
			presos += int(alvo[i] != 0)
			continue
		if tipos[tipo[i]]["longe"] or n == 1:
			continue
		# todos querem o herói; um lacaio só prende quem lhe passa ao lado, e poucos: os outros contornam-no
		var melhor := 0
		var custo := minf(lugar[i].distance_to(alvos[0]) * 0.62, float(r["cerco"]["prende_a"]))
		for a in range(1, n):
			if alvo_vivo[a] and cheios[a] < int(r["cerco"]["por_lacaio"]):
				var c := lugar[i].distance_to(alvos[a])
				if c < custo:
					custo = c
					melhor = a
		if melhor != 0:
			presos += 1
			if presos > presos_max:
				melhor = 0
		alvo[i] = melhor
		cheios[melhor] += 1


## O cerco. Os bandos acordados repartem a roda em fatias iguais, cada um a mais perto de onde já está; dentro da fatia, cada um tem
## o seu ângulo, pela ordem em que vêm: ninguém se cruza, e um bando sozinho fecha a roda inteira. Os mais perto ficam no anel de dentro.
func _aneis() -> void:
	var filas: Dictionary = {}
	for i in maximo:
		if estado[i] != E.ANDA or tem_vez[i]:
			continue
		if alvo[i] != 0:
			_anel[i] = 1.9
			_angulo[i] = NAN
			continue
		if not filas.has(bando[i]):
			filas[bando[i]] = [] as Array[Vector2]
		(filas[bando[i]] as Array[Vector2]).append(Vector2((lugar[i] - alvos[0]).length(), i))
	if filas.is_empty():
		return
	_repartir_a_roda(filas)
	var aneis: Array = r["cerco"]["aneis"]
	var fatia := TAU / filas.size()
	for b: int in filas:
		var fila: Array[Vector2] = filas[b]
		fila.sort()
		var lado := float(_lados[b])
		var a := 0
		var cabe := maxi(1, int(aneis[0][1]) / filas.size())
		var de := 0
		while de < fila.size():
			# os deste anel, pela ordem do ângulo, espalhados por igual na fatia
			var deste: Array[Vector2] = []
			for f in fila.slice(de, de + cabe):
				var i := int(f.y)
				_anel[i] = float(aneis[a][0]) + (i * 37 % 10) * 0.04
				deste.append(Vector2(wrapf((lugar[i] - alvos[0]).angle() - lado, -PI, PI), i))
			deste.sort()
			for k in deste.size():
				_angulo[int(deste[k].y)] = _angulo_livre(lado + ((k + 0.5 + 0.25 * (a & 1)) / deste.size() - 0.5) * fatia, _anel[int(deste[k].y)])
			de += cabe
			a = mini(a + 1, aneis.size() - 1)
			cabe = maxi(1, int(aneis[a][1]) / filas.size())


var _lados: Dictionary = {}
var _angulo := PackedFloat32Array()


## Onde fica o meio da fatia de cada bando: por igual na roda, na ordem em que já estão, girada para andarem o menos possível.
func _repartir_a_roda(filas: Dictionary) -> void:
	var ordem: Array[Vector2] = []
	for b: int in filas:
		var meio := Vector2.ZERO
		for f: Vector2 in filas[b]:
			meio += lugar[int(f.y)] - alvos[0]
		ordem.append(Vector2(meio.angle(), b))
		if b >= 0:
			bandos[b]["lado"] = meio.angle()
	ordem.sort()
	var giro_da_roda := Vector2.ZERO
	for k in ordem.size():
		giro_da_roda += Vector2.from_angle(ordem[k].x - k * TAU / ordem.size())
	_lados.clear()
	for k in ordem.size():
		_lados[int(ordem[k].y)] = giro_da_roda.angle() + k * TAU / ordem.size()


## Se ali há parede, o ângulo livre mais perto.
func _angulo_livre(a: float, raio: float) -> float:
	for k in 9:
		var b := a + (k + 1) / 2 * 0.3 * (1.0 if k & 1 else -1.0)
		if _folga(alvos[0] + Vector2.from_angle(b) * raio) >= 0.42:
			return b
	return a


## Quanto falta andar em volta do herói até ao seu ângulo, em radianos (com sinal).
func _volta_que_falta(i: int) -> float:
	return wrapf(_angulo[i] - (lugar[i] - alvos[0]).angle(), -PI, PI) if alvo[i] == 0 and is_finite(_angulo[i]) else 0.0


# --- a vez de atacar ---

func _dar_vez() -> void:
	var v: Dictionary = r["vez"]
	var n := alvos.size()
	_na_vez.resize(n)
	_na_vez.fill(0)
	_longe_na_vez = 0
	var grandes := 0
	var no_heroi := 0
	for degrau: Array in v["no_heroi"]:
		if vivos <= int(degrau[0]):
			no_heroi = int(degrau[1])
			break
	for i in maximo:
		if tem_vez[i] and em_pe(i):
			if tipos[tipo[i]]["grande"]:
				grandes += 1
			if tipos[tipo[i]]["longe"]:
				_longe_na_vez += 1
			elif alvo[i] < n:
				_na_vez[alvo[i]] += 1
	# o mais perto que já descansou; um por alvo de cada vez, para não entrarem juntos
	var melhor := PackedInt32Array()
	var perto := PackedFloat32Array()
	melhor.resize(n + 1)
	melhor.fill(NADA)
	perto.resize(n + 1)
	perto.fill(9.0)
	for i in maximo:
		if estado[i] != E.ANDA or tem_vez[i] or pausa[i] > 0.0:
			continue
		var a := alvo[i]
		if a >= n or grandes >= int(v["grandes"]) and tipos[tipo[i]]["grande"]:
			continue
		# primeiro fecha-se a roda, depois bate-se: quem ainda vai a caminho do seu lado só ataca se mais ninguém estiver a atacar
		var falta := absf(_volta_que_falta(i))
		if falta > 0.7 and _na_vez[a] > 0 and not tipos[tipo[i]]["longe"]:
			continue
		var d := lugar[i].distance_to(alvos[a]) + falta * 1.6
		var f := n if tipos[tipo[i]]["longe"] else a
		if d < perto[f]:
			perto[f] = d
			melhor[f] = i
	for f in n + 1:
		var i := melhor[f]
		if i == NADA:
			continue
		var cabe := _longe_na_vez < int(v["de_longe"]) if f == n else _na_vez[f] < (no_heroi if f == 0 else int(v["por_lacaio"]))
		if cabe:
			tem_vez[i] = 1
			relogio[i] = float(v["desiste_s"])


func _largar_vez(i: int) -> void:
	tem_vez[i] = 0


func atacando() -> int:
	var n := 0
	for i in maximo:
		n += tem_vez[i] if em_pe(i) else 0
	return n


# --- caminho: um campo só para todos ---

## Distância de cada célula ao herói, em volta dele, um pedaço por passo. Serve a todos ao mesmo tempo: 10 ou 100 custam igual.
func _campo_aos_poucos() -> void:
	if terreno == null:
		return
	if _fila_i >= _fila.size():
		if not _fila.is_empty():
			_campo = _campo_novo.duplicate()
			_campo_canto = _campo_novo_canto
			_fila.clear()
			_fila_i = 0
		if not _precisa_campo or _q % 10 != 0:
			return
		_precisa_campo = false
		var c := Vector2i(int(alvos[0].x / TerrenoMundo.CELULA), int(-alvos[0].y / TerrenoMundo.CELULA))
		_campo_novo_canto = c - Vector2i(CAMPO, CAMPO) / 2
		_campo_novo.resize(CAMPO * CAMPO)
		_campo_novo.fill(LONGE)
		_campo_novo[CAMPO * CAMPO / 2 + CAMPO / 2] = 0
		_fila = PackedInt32Array([CAMPO * CAMPO / 2 + CAMPO / 2])
		_fila_i = 0
	var ate := _fila_i + 200
	var larg := terreno.largura
	while _fila_i < _fila.size() and _fila_i < ate:
		var k := _fila[_fila_i]
		_fila_i += 1
		var x := k % CAMPO
		var y := k / CAMPO
		var d := _campo_novo[k] + 1
		for q in 4:
			var xx := x + (1 if q == 0 else -1 if q == 1 else 0)
			var yy := y + (1 if q == 2 else -1 if q == 3 else 0)
			if xx < 0 or yy < 0 or xx >= CAMPO or yy >= CAMPO or _campo_novo[yy * CAMPO + xx] <= d:
				continue
			var mx := xx + _campo_novo_canto.x
			var my := yy + _campo_novo_canto.y
			if mx < 0 or my < 0 or mx >= larg or my >= terreno.altura or terreno.folgas[my * larg + mx] < TerrenoMundo.FOLGA_ANDAR:
				continue
			_campo_novo[yy * CAMPO + xx] = d
			_fila.append(yy * CAMPO + xx)


func _pelo_campo(p: Vector2, senao: Vector2) -> Vector2:
	var x := int(p.x / TerrenoMundo.CELULA) - _campo_canto.x
	var y := int(-p.y / TerrenoMundo.CELULA) - _campo_canto.y
	if x < 1 or y < 1 or x >= CAMPO - 1 or y >= CAMPO - 1:
		return senao
	var melhor := _campo[y * CAMPO + x]
	var para := Vector2.ZERO
	for yy in range(-1, 2):
		for xx in range(-1, 2):
			var d := _campo[(y + yy) * CAMPO + x + xx]
			if d < melhor:
				melhor = d
				para = Vector2(xx, -yy)
	return para.normalized() if para != Vector2.ZERO else senao


# --- levar pancada ---

## Quantos caíram no último `atingir`.
var caidos := 0


## Golpe em área: todos os que estão a `raio` de `centro`. `cone` = cosseno do meio ângulo em volta de `frente` (-1 = em volta toda).
func atingir(centro: Vector2, raio: float, dano: float, empurra: float, frente := Vector2.ZERO, cone := -1.0) -> int:
	var n := 0
	caidos = 0
	for i in maximo:
		if not em_pe(i):
			continue
		var o := lugar[i] - centro
		var l := o.length_squared()
		if l > (raio + 0.3) * (raio + 0.3):
			continue
		l = sqrt(l)
		var fora := o / l if l > 0.01 else Vector2.from_angle(i)
		if cone > -1.0 and fora.dot(frente) < cone:
			continue
		n += 1
		ferir(i, dano, fora * empurra)
		if estado[i] == E.CAI:  # caem em onda, a partir do centro, e não num corte
			caidos += 1
			seg[i] = -l * 0.05 * ritmo[i]
	return n


## `calado` = brasa e ferida: tira vida sem clarão, sem tropeço e sem aviso, senão a horda inteira piscava de meio em meio segundo.
func ferir(i: int, dano: float, empurra := Vector2.ZERO, calado := false) -> void:
	if not em_pe(i):
		return
	if estado[i] == E.DORME:
		acordar(bando[i])
	var t := tipos[tipo[i]]
	vida[i] -= dano
	if not calado:
		clarao[i] = float(r["clarao"])
		empurrao[i] = empurra * float(t["peso"])
		feriu.emit(i, int(dano))
	if vida[i] <= 0.0:
		vivos -= 1
		if bando[i] >= 0:
			bandos[bando[i]]["vivos"] -= 1
		_largar_vez(i)
		estado[i] = E.CAI
		empurrao[i] = empurra * lerpf(0.5, 1.1, float(t["peso"])) * sorte.randf_range(0.7, 1.2)
		_tocar(i, C.MORTE, sorte.randf_range(1.25, 1.6))
		caiu.emit(i)
	elif calado or preso[i] > 0.0:
		pass
	elif float(t["peso"]) > 0.4 and not t["elite"]:
		_largar_vez(i)
		estado[i] = E.TROPECA
		pausa[i] = sorte.randf_range(0.3, 0.9)
		_tocar(i, C.DOR, sorte.randf_range(0.95, 1.2))


# --- corpos ---

## O corpo mais perto que ainda serve.
func corpo_perto(onde: Vector2, raio: float) -> int:
	var melhor := NADA
	var d := raio * raio
	for i in maximo:
		if estado[i] == E.CORPO and lugar[i].distance_squared_to(onde) < d:
			d = lugar[i].distance_squared_to(onde)
			melhor = i
	return melhor


func corpos() -> int:
	var n := 0
	for i in maximo:
		n += int(estado[i] == E.CORPO)
	return n


## Com corpos demais, os mais antigos descem primeiro.
func arrumar_corpos() -> void:
	var sobram := corpos() - int(r["queda"]["corpos_maximo"])
	while sobram > 0:
		var velho := NADA
		for i in maximo:
			if estado[i] == E.CORPO and (velho == NADA or relogio[i] < relogio[velho]):
				velho = i
		afundar(velho)
		sobram -= 1


## A terra o leva, ou o necromante o ergueu.
func afundar(i: int) -> void:
	estado[i] = E.AFUNDA
	fundo[i] = 0.0


# --- para o desenho ---

## Põe os que se veem nos lotes. `lotes[tipo]` nulo = quem desenha é um corpo inteiro. Devolve quantos entraram.
func escrever(lotes: Array[Lote], sombras: Lote2, foco: Vector2, longe: float) -> int:
	for l in lotes:
		if l:
			l.quantos = 0
	sombras.quantos = 0
	var n := 0
	var alcance := longe * longe
	for i in maximo:
		var e := estado[i]
		if e == E.FORA:
			continue
		var p := lugar[i]
		if p.distance_squared_to(foco) > alcance:
			continue
		var y := -0.5 * fundo[i]
		var h := altura[i]
		sombras.por(p, y, h, e >= E.CAI)
		var l := lotes[tipo[i]]
		if l == null:
			continue
		n += 1
		var c: Dictionary = tipos[tipo[i]]["clipes"][clipe[i]]
		var f := maxf(seg[i], 0.0) / float(c["dura"]) * int(c["quadros"])
		var q := int(f)
		if q >= int(c["quadros"]):
			q = int(c["quadros"]) - 1
			f = q + 1.0
		var k := l.quantos * Lote.POR_FIGURA
		l.quantos += 1
		var s := sin(giro[i]) * h
		var co := cos(giro[i]) * h
		var b := l.tabuleiro
		var cor := tom[i]
		b[k] = co
		b[k + 2] = s
		b[k + 3] = p.x
		b[k + 5] = h
		b[k + 7] = y
		b[k + 8] = -s
		b[k + 10] = co
		b[k + 11] = p.y
		b[k + 12] = cor.r
		b[k + 13] = cor.g
		b[k + 14] = cor.b
		b[k + 15] = minf(clarao[i], 0.9) + marcas(i)
		b[k + 16] = int(c["linha"]) + q
		b[k + 17] = f - q
		b[k + 18] = linha_antes[i]
		b[k + 19] = resta[i]
	return n
