class_name TerrenoMundo
extends Terreno
## Onde se pisa no mundo aberto. Mesma interface de `Terreno` (limitar, rumo, abrir, fechadas), para
## lacaio e camponês andarem sem saber em qual dos dois estão.
##
## Parar em parede: obstáculos exatos (caixas giradas e círculos), guardados em baldes de 4 m.
## Achar caminho: grade de 0,8 m com a folga de cada ponto e o A* da Godot por cima.

const CELULA := 0.8
const BALDE := 4.0
## Folga que a grade guarda: além disso, tanto faz.
const FOLGA_MAXIMA := 3.0
## Célula em que um corpo de raio 0,3 cabe com sobra.
const FOLGA_ANDAR := 0.42
const FOLGA_CONFORTO := 0.95
## Quanto custa a mais passar rente à parede, e atravessar uma tranqueira fechada (vai até ela e para).
const PESO_APERTADO := 2.0
const PESO_FECHADA := 26.0
## Até onde se pode chegar da borda do mundo (muda por mundo).
const LEMBRANCAS := 3000
## Mais perto do que isto de uma estaca, a célula fecha: a grossura dela conta-se à parte.
const JUNTO_DA_ESTACA := 0.38

var margem := 2.0
## Canto de onde a grade parte, em (x, z): um terreno à parte fica longe do vale. Múltiplo de 4 m, para baldes e células baterem.
var origem := Vector2.ZERO
var tamanho := Vector2.ZERO
var largura := 0
var altura := 0
## Distância do centro de cada célula ao obstáculo mais perto (as tranqueiras não contam).
var folgas := PackedFloat32Array()
var _centros := PackedVector2Array()
var _meias := PackedVector2Array()
var _eixos := PackedVector2Array()  # cosseno e seno do giro
var _raios := PackedFloat32Array()
var _baldes: Array[PackedInt32Array] = []
var _baldes_x := 0
var _tranqueiras: Dictionary = {}
## O contrário: número do obstáculo -> id da passagem.
var _da_passagem: Dictionary = {}
## As tranqueiras baixas: fecham o chão, e um tiro passa por cima.
var baixas: Dictionary = {}
var _por_cima := false
var _grade := AStarGrid2D.new()
var _grossa: AStarGrid2D
var _lembrados: Dictionary = {}
## Paliçadas de agora, por número: {pontos, raio}. Param o passo e fecham as células por baixo delas
## para quem procura caminho (`_tapadas`: célula -> quantas a tapam). Não tapam a vista: `em_reta` e `folga` não as contam.
var estacas: Dictionary = {}
var _tapadas: Dictionary = {}


## `tam` = largura (x) e profundidade (avanço) em metros; o mundo vai de `de` a (de.x + tam.x, de.y - tam.y).
func _init(tam := Vector2(40, 40), de := Vector2.ZERO) -> void:
	super()
	origem = de
	tamanho = tam
	largura = ceili(tam.x / CELULA)
	altura = ceili(tam.y / CELULA)
	_baldes_x = ceili(tam.x / BALDE)
	_baldes.resize(_baldes_x * ceili(tam.y / BALDE))
	for i in _baldes.size():
		_baldes[i] = PackedInt32Array()


# --- montar ---

## Caixa girada: `meia` = metade da largura (x) e da profundidade (z), como em Basis(UP, giro).
func por_caixa(centro: Vector2, meia: Vector2, giro: float) -> int:
	return _por(centro, meia, giro, 0.0)


func por_redondo(centro: Vector2, raio: float) -> int:
	return _por(centro, Vector2.ZERO, 0.0, raio)


func _por(centro: Vector2, meia: Vector2, giro: float, raio: float) -> int:
	var i := _centros.size()
	_centros.append(centro)
	_meias.append(meia)
	_eixos.append(Vector2(cos(giro), sin(giro)))
	_raios.append(raio)
	var fora := _na_grade(_caixa_em_volta(i).grow(1.0))
	for by in range(maxi(floori(-fora.end.y / BALDE), 0), mini(floori(-fora.position.y / BALDE), _baldes.size() / _baldes_x - 1) + 1):
		for bx in range(maxi(floori(fora.position.x / BALDE), 0), mini(floori(fora.end.x / BALDE), _baldes_x - 1) + 1):
			_baldes[by * _baldes_x + bx].append(i)
	return i


## Fecha uma passagem com uma tranqueira, até `abrir(id)`.
func por_tranqueira(id: String, centro: Vector2, meia: Vector2, giro: float) -> void:
	por_passagem(id, centro, meia, giro)
	fechadas[id] = -centro.y


## Uma passagem que nasce aberta e pode ser fechada no meio do jogo com `fechar(id)` (carro de mão). Vale depois de `pronto()`.
func por_passagem(id: String, centro: Vector2, meia: Vector2, giro: float) -> void:
	_tranqueiras[id] = por_caixa(centro, meia, giro)
	_da_passagem[_tranqueiras[id]] = id


## Depois de pôr tudo: calcula as folgas e a grade de caminho.
func pronto() -> void:
	folgas.resize(largura * altura)
	folgas.fill(FOLGA_MAXIMA)
	var portas := _tranqueiras.values()
	for i in _centros.size():
		if i not in portas:
			_marcar(i)
	_grade.region = Rect2i(0, 0, largura, altura)
	_grade.cell_size = Vector2(CELULA, CELULA)
	_grade.offset = Vector2(CELULA, CELULA) / 2.0 + Vector2(origem.x, -origem.y)
	_grade.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	_grade.default_compute_heuristic = AStarGrid2D.HEURISTIC_OCTILE
	_grade.default_estimate_heuristic = AStarGrid2D.HEURISTIC_OCTILE
	_grade.update()
	var borda := ceili(margem / CELULA)
	for r: Rect2i in [Rect2i(0, 0, largura, borda), Rect2i(0, altura - borda, largura, borda),
			Rect2i(0, 0, borda, altura), Rect2i(largura - borda, 0, borda, altura)]:
		_grade.fill_solid_region(r)
	for y in altura:
		for x in largura:
			var f := folgas[y * largura + x]
			if f < FOLGA_ANDAR:
				_grade.set_point_solid(Vector2i(x, y))
			elif f < FOLGA_CONFORTO:
				_grade.set_point_weight_scale(Vector2i(x, y), PESO_APERTADO)
	for id: String in _tranqueiras:
		_pesar_tranqueira(id, PESO_FECHADA)


## Vãos entre casas em que se cabe mas aos quais não se chega: saem do mapa de caminho. Quem for empurrado para
## dentro de um acha a saída, e quem o persegue vai até a boca do vão e entra em reta.
func fechar_bolsoes(de: Vector3) -> int:
	var marcas := alcance(de)
	var fechou := 0
	for i in marcas.size():
		if marcas[i] == 0 and folgas[i] >= FOLGA_ANDAR:
			folgas[i] = FOLGA_ANDAR * 0.5
			_grade.set_point_solid(Vector2i(i % largura, i / largura))
			fechou += 1
	_lembrados.clear()
	_grossa = null
	return fechou


func _marcar(i: int) -> void:
	var fora := _na_grade(_caixa_em_volta(i).grow(FOLGA_MAXIMA))
	for y in range(maxi(floori(-fora.end.y / CELULA), 0), mini(floori(-fora.position.y / CELULA), altura - 1) + 1):
		var linha := y * largura
		var z := origem.y - (y + 0.5) * CELULA
		for x in range(maxi(floori(fora.position.x / CELULA), 0), mini(floori(fora.end.x / CELULA), largura - 1) + 1):
			var d := _distancia(i, Vector2(origem.x + (x + 0.5) * CELULA, z))
			if d < folgas[linha + x]:
				folgas[linha + x] = d


func _pesar_tranqueira(id: String, peso: float) -> void:
	var i: int = _tranqueiras[id]
	var fora := _na_grade(_caixa_em_volta(i).grow(FOLGA_ANDAR))
	for y in range(floori(-fora.end.y / CELULA), floori(-fora.position.y / CELULA) + 1):
		for x in range(floori(fora.position.x / CELULA), floori(fora.end.x / CELULA) + 1):
			var c := Vector2i(x, y)
			if _grade.is_in_boundsv(c) and _distancia(i, _meio(x, y)) < FOLGA_ANDAR:
				_grade.set_point_weight_scale(c, peso)


func _caixa_em_volta(i: int) -> Rect2:
	var m := _meias[i]
	var e := _eixos[i].abs()
	var h := Vector2(m.x * e.x + m.y * e.y, m.x * e.y + m.y * e.x) + Vector2.ONE * _raios[i]
	return Rect2(_centros[i] - h, h * 2.0)


# --- perguntar ---

func abrir(id: String) -> void:
	super(id)
	if _tranqueiras.has(id):
		_pesar_tranqueira(id, 1.0)
		_lembrados.clear()


func fechar(id: String) -> void:
	if _tranqueiras.has(id):
		fechadas[id] = -_centros[_tranqueiras[id]].y
		_pesar_tranqueira(id, PESO_FECHADA)
		_lembrados.clear()


## Sobe uma paliçada: o caminho passa a contorná-la. Sem isto, quem vinha de frente empurrava até ela cair.
func fincar(n: int, pontos: Array[Vector3], raio: float) -> void:
	var celulas := PackedInt32Array()
	for ponto in pontos:
		var q := ponto - _em_volta()
		var perto := raio + JUNTO_DA_ESTACA
		for y in range(maxi(floori((-q.z - perto) / CELULA), 0), mini(floori((-q.z + perto) / CELULA), altura - 1) + 1):
			for x in range(maxi(floori((q.x - perto) / CELULA), 0), mini(floori((q.x + perto) / CELULA), largura - 1) + 1):
				var i := y * largura + x
				if i not in celulas and Vector2((x + 0.5) * CELULA, -(y + 0.5) * CELULA).distance_to(Vector2(q.x, q.z)) < perto:
					celulas.append(i)
	for i in celulas:
		_tapadas[i] = int(_tapadas.get(i, 0)) + 1
		_grade.set_point_solid(Vector2i(i % largura, i / largura))
	estacas[n] = {"pontos": pontos, "raio": raio, "celulas": celulas}
	_lembrados.clear()


func arrancar(n: int) -> void:
	if not estacas.has(n):
		return
	for i: int in estacas[n]["celulas"]:
		_tapadas[i] -= 1
		if _tapadas[i] == 0:
			_tapadas.erase(i)
			_grade.set_point_solid(Vector2i(i % largura, i / largura), folgas[i] < FOLGA_ANDAR)
	estacas.erase(n)
	_lembrados.clear()


## Metros livres em volta deste ponto (até 3), sem contar tranqueira.
func folga(onde: Vector3) -> float:
	var x := floori((onde.x - origem.x) / CELULA)
	var y := floori((origem.y - onde.z) / CELULA)
	return folgas[y * largura + x] if x >= 0 and y >= 0 and x < largura and y < altura else 0.0


## Cabe alguém de raio `raio` aqui? Conta exata, com as tranqueiras fechadas.
func livre(onde: Vector3, raio := 0.35) -> bool:
	var p := Vector2(onde.x, onde.z)
	return _dentro_da_borda(p).is_equal_approx(p) and _mais_fundo(p, raio) < 0


## Leva o passo de `de` para `ate` a um lugar permitido; quem encosta na parede escorrega por ela.
func limitar(de: Vector3, ate: Vector3, raio: float) -> Vector3:
	var quer := Vector2(ate.x, ate.z)
	if not estacas.is_empty():
		quer = _fora_das_estacas(quer, raio)
	var p := _dentro_da_borda(quer)
	for volta in 5:
		var i := _mais_fundo(p, raio)
		if i < 0:
			return Vector3(p.x, ate.y, p.y)
		p = _dentro_da_borda(_empurrar(i, p, raio + 0.001))
	return Vector3(de.x, ate.y, de.z) if _mais_fundo(p, raio - 0.02) >= 0 else Vector3(p.x, ate.y, p.y)


func onde_para_o_tiro(de: Vector3, ate: Vector3) -> Vector3:
	_por_cima = not baixas.is_empty()
	var onde := super(de, ate)
	_por_cima = false
	return onde


## Para onde andar agora para chegar em `ate`: o próprio ponto ou a próxima esquina.
func rumo(de: Vector3, ate: Vector3) -> Vector3:
	var a := _celula(de)
	var b := _celula(ate)
	if a == b:
		return ate
	var chave := (a.y * largura + a.x) * largura * altura + b.y * largura + b.x
	if folgas[a.y * largura + a.x] < FOLGA_ANDAR or _tapadas.has(a.y * largura + a.x):  # encostado à parede, a resposta muda em centímetros: lembra por quarto de célula
		chave = -(chave * 16 + (floori(de.x / CELULA * 4.0) & 3) * 4 + (floori(-de.z / CELULA * 4.0) & 3)) - 1
	var guardado: Variant = _lembrados.get(chave)
	if guardado == null:
		if _lembrados.size() > LEMBRANCAS:
			_lembrados.clear()
		guardado = ate if em_reta(de, ate, true) else _esquina(de, a, b, ate)
		_lembrados[chave] = guardado
	var p: Vector3 = guardado
	return ate if p.distance_squared_to(ate) < CELULA * CELULA else p


## Dá para ir de um ponto ao outro em linha reta, sem encostar em nada?
func em_reta(de: Vector3, ate: Vector3, conta_estacas := false) -> bool:
	var d := Vector2(ate.x - de.x, ate.z - de.z)
	var longe := d.length()
	if longe < 0.01:
		return true
	d /= longe
	var x0 := de.x - origem.x
	var z0 := de.z - origem.y
	var t := minf(0.6, longe)
	while t < longe:
		var x := floori((x0 + d.x * t) / CELULA)
		var y := floori(-(z0 + d.y * t) / CELULA)
		if x < 0 or y < 0 or x >= largura or y >= altura or folgas[y * largura + x] < FOLGA_ANDAR or conta_estacas and _tapadas.has(y * largura + x):
			return false
		t += 0.4
	return true


## Caminho inteiro, em pontos espaçados. Para longe (seta do mapa) usa uma grade de 1,6 m.
func caminho(de: Vector3, ate: Vector3) -> PackedVector3Array:
	var saida := PackedVector3Array()
	var g := _grade
	var passo := 1
	if de.distance_to(ate) > 40.0:
		if _grossa == null:
			_montar_grossa()
		g = _grossa
		passo = 2
	var a := _celula(de) / passo
	var b := _celula(ate) / passo
	for p in g.get_point_path(_solta(g, a), _solta(g, b), false):
		saida.append(Vector3(p.x, 0.0, -p.y))
	if not saida.is_empty():
		saida.append(Vector3(ate.x, 0.0, ate.z))
	return saida


## Tudo o que se alcança a pé a partir daqui, uma marca por célula (para os testes e o gerador).
## Com `portas_fechadas`, as tranqueiras seguram.
func alcance(de: Vector3, portas_fechadas := false) -> PackedByteArray:
	var visto := PackedByteArray()
	visto.resize(largura * altura)
	var parede := PackedByteArray()
	parede.resize(largura * altura)
	var borda := ceili(margem / CELULA)
	for y in altura:
		for x in largura:
			if folgas[y * largura + x] < FOLGA_ANDAR or x < borda or y < borda or x >= largura - borda or y >= altura - borda:
				parede[y * largura + x] = 1
	if portas_fechadas:
		for id: String in fechadas:
			var i: int = _tranqueiras[id]
			for y in altura:
				for x in largura:
					if _distancia(i, _meio(x, y)) < FOLGA_ANDAR:
						parede[y * largura + x] = 1
	var c := _solta(_grade, _celula(de))
	var fila := PackedInt32Array([c.y * largura + c.x])
	visto[fila[0]] = 1
	var i := 0
	while i < fila.size():
		var q := fila[i]
		i += 1
		for v: int in [q - 1, q + 1, q - largura, q + largura]:
			if v >= 0 and v < visto.size() and visto[v] == 0 and parede[v] == 0:
				visto[v] = 1
				fila.append(v)
	return visto


## O ponto está numa célula marcada por `alcance` (ou encostado numa)?
func alcancado(marcas: PackedByteArray, onde: Vector3) -> bool:
	var c := _celula(onde)
	for dy in range(-1, 2):
		for dx in range(-1, 2):
			var x := c.x + dx
			var y := c.y + dy
			if x >= 0 and y >= 0 and x < largura and y < altura and marcas[y * largura + x] == 1:
				return true
	return false


## Dá para ir de um ponto ao outro a pé sem sair de `caixa`, se estas passagens estiverem fechadas?
func chega(de: Vector3, ate: Vector3, com_fechadas: Array, caixa: Rect2) -> bool:
	var a := _solta(_grade, _celula(de))
	var b := _solta(_grade, _celula(ate))
	var visto := {a: true}
	var fila: Array[Vector2i] = [a]
	var i := 0
	while i < fila.size():
		var c := fila[i]
		i += 1
		if c == b:
			return true
		for v: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
			var n: Vector2i = c + v
			if visto.has(n) or not _grade.is_in_boundsv(n) or _grade.is_point_solid(n):
				continue
			var p := _meio(n.x, n.y)
			if caixa.has_point(p) and com_fechadas.all(func(id: String) -> bool: return _distancia(_tranqueiras[id], p) >= FOLGA_ANDAR):
				visto[n] = true
				fila.append(n)
	return false


# --- por dentro ---

func _celula(p: Vector3) -> Vector2i:
	return Vector2i(clampi(floori((p.x - origem.x) / CELULA), 0, largura - 1), clampi(floori((origem.y - p.z) / CELULA), 0, altura - 1))


## O meio desta célula, em (x, z).
func _meio(x: int, y: int) -> Vector2:
	return origem + Vector2((x + 0.5) * CELULA, -(y + 0.5) * CELULA)


func _em_volta() -> Vector3:
	return Vector3(origem.x, 0.0, origem.y)


## Uma caixa do mundo nas contas da grade, que começa em zero.
func _na_grade(r: Rect2) -> Rect2:
	return Rect2(r.position - origem, r.size)


func _dentro_da_borda(p: Vector2) -> Vector2:
	return Vector2(clampf(p.x, origem.x + margem, origem.x + tamanho.x - margem), clampf(p.y, origem.y + margem - tamanho.y, origem.y - margem))


func _distancia(i: int, p: Vector2) -> float:
	var d := p - _centros[i]
	if _raios[i] > 0.0:
		return d.length() - _raios[i]
	var e := _eixos[i]
	var m := _meias[i]
	var q := Vector2(absf(d.x * e.x - d.y * e.y) - m.x, absf(d.x * e.y + d.y * e.x) - m.y)
	if q.x <= 0.0 or q.y <= 0.0:
		return maxf(q.x, q.y)
	return q.length()


## O obstáculo em que o círculo entrou mais fundo, ou -1.
func _mais_fundo(p: Vector2, raio: float) -> int:
	var b := clampi(floori((origem.y - p.y) / BALDE), 0, _baldes.size() / _baldes_x - 1) * _baldes_x + clampi(floori((p.x - origem.x) / BALDE), 0, _baldes_x - 1)
	var pior := -1
	var menor := raio
	for i in _baldes[b]:
		var d := _distancia(i, p)
		if d < menor and not _aberta(i) and not (_por_cima and baixas.has(_da_passagem.get(i, ""))):
			menor = d
			pior = i
	return pior


## Empurra para fora da estaca em que entrou. Entre duas, fica do lado de onde vinha: o vão é mais estreito do que uma pessoa.
func _fora_das_estacas(p: Vector2, raio: float) -> Vector2:
	for m: Dictionary in estacas.values():
		for q: Vector3 in m["pontos"]:
			var d := p - Vector2(q.x, q.z)
			var falta := float(m["raio"]) + raio - d.length()
			if falta > 0.0:
				p += (d.normalized() if d.length() > 0.01 else Vector2.RIGHT) * falta
	return p


func _aberta(i: int) -> bool:
	return _da_passagem.has(i) and not fechadas.has(_da_passagem[i])


func _empurrar(i: int, p: Vector2, raio: float) -> Vector2:
	var d := p - _centros[i]
	if _raios[i] > 0.0:
		return _centros[i] + (d.normalized() if d.length() > 0.001 else Vector2.RIGHT) * (_raios[i] + raio)
	var e := _eixos[i]
	var m := _meias[i]
	var l := Vector2(d.x * e.x - d.y * e.y, d.x * e.y + d.y * e.x)
	var q := l.abs() - m
	if q.x > 0.0 and q.y > 0.0:
		l = Vector2(signf(l.x) * m.x, signf(l.y) * m.y) + Vector2(q.x * signf(l.x), q.y * signf(l.y)).normalized() * raio
	elif q.x > q.y:
		l.x = (m.x + raio) * (1.0 if l.x >= 0.0 else -1.0)
	else:
		l.y = (m.y + raio) * (1.0 if l.y >= 0.0 else -1.0)
	return _centros[i] + Vector2(l.x * e.x + l.y * e.y, -l.x * e.y + l.y * e.x)


func _esquina(de: Vector3, a: Vector2i, b: Vector2i, ate: Vector3) -> Vector3:
	var pontos := _de_dentro_da_parede(de, a, _solta(_grade, b)) if _grade.is_point_solid(a) else _grade.get_point_path(a, _solta(_grade, b), false)
	if pontos.size() < 2:
		# já na célula livre mais perto do fim: o resto é em linha reta
		return ate if pontos.size() == 1 and _em3(pontos[0]).distance_to(de) < CELULA else (_em3(pontos[0]) if pontos.size() == 1 else ate)
	var melhor := 1 if _em3(pontos[0]).distance_to(de) < CELULA else 0
	for i in range(melhor + 1, mini(pontos.size(), 30)):
		if not em_reta(de, _em3(pontos[i]), true):
			break
		melhor = i
	return _em3(pontos[melhor])


## Numa célula sem folga, sai pela vizinha livre que dá o caminho mais curto: a "mais perto" muda a cada passo, e ele iria e viria.
func _de_dentro_da_parede(de: Vector3, a: Vector2i, b: Vector2i) -> PackedVector2Array:
	var melhor := PackedVector2Array()
	var menor := INF
	for y in range(-1, 2):
		for x in range(-1, 2):
			var c := a + Vector2i(x, y)
			if not _grade.is_in_boundsv(c) or _grade.is_point_solid(c) or _do_outro_lado(de, c):
				continue
			var pontos := _grade.get_point_path(c, b, false)
			var longe := 0.0 if pontos.is_empty() else pontos[0].distance_to(Vector2(de.x, -de.z))
			for i in range(1, pontos.size()):
				longe += pontos[i - 1].distance_to(pontos[i])
			if not pontos.is_empty() and longe < menor:
				menor = longe
				melhor = pontos
	return melhor if menor < INF else _grade.get_point_path(_solta(_grade, a), b, false)


## Há uma estaca entre ele e a célula?
func _do_outro_lado(de: Vector3, c: Vector2i) -> bool:
	var a := Vector2(de.x, de.z)
	var b := _meio(c.x, c.y)
	for m: Dictionary in estacas.values():
		for q: Vector3 in m["pontos"]:
			var onde := Vector2(q.x, q.z)
			var d := Geometry2D.get_closest_point_to_segment(onde, a, b).distance_to(onde)
			if d < float(m["raio"]) + 0.3 and d < a.distance_to(onde) - 0.05:
				return true
	return false


func _em3(p: Vector2) -> Vector3:
	return Vector3(p.x, 0.0, -p.y)


## A célula livre mais perto desta.
func _solta(g: AStarGrid2D, c: Vector2i) -> Vector2i:
	c = c.clamp(g.region.position, g.region.end - Vector2i.ONE)
	if not g.is_point_solid(c):
		return c
	for r in range(1, 9):
		var melhor := Vector2i(-1, -1)
		for y in range(-r, r + 1):
			for x in range(-r, r + 1):
				var n := c + Vector2i(x, y)
				if maxi(absi(x), absi(y)) == r and g.is_in_boundsv(n) and not g.is_point_solid(n) \
						and (melhor.x < 0 or (n - c).length_squared() < (melhor - c).length_squared()):
					melhor = n
		if melhor.x >= 0:
			return melhor
	return c


func _montar_grossa() -> void:
	_grossa = AStarGrid2D.new()
	_grossa.region = Rect2i(0, 0, ceili(largura / 2.0), ceili(altura / 2.0))
	_grossa.cell_size = Vector2(CELULA, CELULA) * 2.0
	_grossa.offset = Vector2(CELULA, CELULA) + Vector2(origem.x, -origem.y)
	_grossa.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	_grossa.update()
	for y in _grossa.region.size.y:
		for x in _grossa.region.size.x:
			var pior := FOLGA_MAXIMA
			for k in 4:
				var fx := x * 2 + k % 2
				var fy := y * 2 + (k >> 1)
				pior = minf(pior, folgas[fy * largura + fx] if fx < largura and fy < altura else 0.0)
			if pior < 0.3:
				_grossa.set_point_solid(Vector2i(x, y))
			elif pior < 1.2:
				_grossa.set_point_weight_scale(Vector2i(x, y), PESO_APERTADO)
