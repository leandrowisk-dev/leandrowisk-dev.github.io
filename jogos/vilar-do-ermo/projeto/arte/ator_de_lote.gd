class_name AtorDeLote
extends Ator
## Corpo de gente comum: age e conta o tempo como os outros, mas não tem esqueleto nem malha. Quem o desenha é o `Lote` do tipo dele,
## e `Campones` junta os dois: se um citasse o outro, os scripts nunca sairiam da memória.

var assado: Assado
## Tinta por cima da cor (`tom` da ficha).
var tom := Color.WHITE
## O que se vê nele, em `multidao.gdshaderinc`: 0 nada, 1 arde, 2 gelado, 3 com frio.
var estado := 0
var _clarao := 0.0
var _clarao_s := 0.0
## A pose de onde vinha ao trocar de ação, quanto falta para a largar e quanto dura a troca.
var _antes := 0
var _resta := 0.0
var _troca := 0.0


func carregar(novo_slug: String) -> bool:
	slug = novo_slug
	ficha = Dados.ficha(slug)
	assado = Assado.de(slug)
	tocador = AnimationPlayer.new()
	tocador.add_animation_library("", assado.acoes)
	add_child(tocador)
	tocador.playback_default_blend_time = MISTURA
	tocador.active = not so_regras
	acao = "idle"
	_tocar("idle", 0.0)
	tocador.advance(0.0)
	return true


## Sem passar a linear: no modo Compatibility a cor de uma figura entra na conta tal como a de um material. Convertida, sai quase preta.
func tingir(cor: Color) -> void:
	tom = cor


## Um clarão no corpo todo: levou um golpe.
func clarear(forca: float, segundos: float) -> void:
	_clarao = forca
	_clarao_s = segundos


func osso_em(nome: String) -> Transform3D:
	var q := quadro()
	var todos: Array = assado.pontos[nome]
	var a := _lugar(todos[floori(q)])
	return global_transform * (a if q == floorf(q) else a.interpolate_with(_lugar(todos[floori(q) + 1]), q - floorf(q)))


static func _lugar(p: Array) -> Transform3D:
	return Transform3D(Basis(Quaternion(p[0], p[1], p[2], p[3]).normalized()), Vector3(p[4], p[5], p[6]))


func tem_osso(nome: String) -> bool:
	return assado.pontos.has(nome)


func _tocar(nome: String, mistura := MISTURA, velocidade := 1.0) -> void:
	if tocador.assigned_animation != "" and mistura > 0.0:
		_antes = roundi(quadro())
		_resta = 1.0
		_troca = mistura
	else:
		_resta = 0.0
	super(nome, mistura, velocidade)


## Em que linha da imagem dos ossos está a pose de agora. Entre duas, a fração.
func quadro() -> float:
	var c: Dictionary = assado.clipes[tocador.assigned_animation]
	var em: PackedFloat32Array = c["em"]
	# acabada a ação, o tocador para e já não diz onde está: é o fim dela
	var agora := tocador.current_animation_position if tocador.is_playing() else float(c["dura"])
	var i := clampi(em.bsearch(agora, false) - 1, 0, em.size() - 2)
	return float(c["linha"]) + i + clampf((agora - em[i]) / (em[i + 1] - em[i]), 0.0, 1.0)


## Escreve-se no tabuleiro do lote, a partir de `i`.
func escrever(em: PackedFloat32Array, i: int, delta: float) -> void:
	_clarao_s -= delta
	_resta = maxf(_resta - delta / _troca, 0.0) if _resta > 0.0 else 0.0
	var q := quadro()
	var c: Dictionary = assado.clipes[tocador.assigned_animation]
	var linha := minf(floorf(q), float(c["linha"]) + (c["em"] as PackedFloat32Array).size() - 2.0)
	var t := get_global_transform_interpolated()
	em[i] = t.basis.x.x
	em[i + 1] = t.basis.y.x
	em[i + 2] = t.basis.z.x
	em[i + 3] = t.origin.x
	em[i + 4] = t.basis.x.y
	em[i + 5] = t.basis.y.y
	em[i + 6] = t.basis.z.y
	em[i + 7] = t.origin.y
	em[i + 8] = t.basis.x.z
	em[i + 9] = t.basis.y.z
	em[i + 10] = t.basis.z.z
	em[i + 11] = t.origin.z
	em[i + 12] = tom.r
	em[i + 13] = tom.g
	em[i + 14] = tom.b
	em[i + 15] = 2.0 * estado + (minf(_clarao, 0.95) if _clarao_s > 0.0 else 0.0)
	em[i + 16] = linha
	em[i + 17] = q - linha
	em[i + 18] = _antes
	em[i + 19] = _resta
