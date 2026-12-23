class_name Ator
extends Node3D
## Corpo animado de um personagem do Estúdio de Personagens.
## Cuida só do que se vê: carregar o .glb, misturar animações, avisar a hora do golpe
## e trocar o equipamento. Quem anda, apanha e decide é o nó de cima.

## O golpe encostou (tempo tirado do animacao.md do personagem). É aqui que o dano acontece.
signal impacto(acao: String)
signal terminou(acao: String)

const MISTURA := 0.15
## A Godot liga a repetição e corta o "-loop" do nome ao importar: idle-loop vira idle.
const CICLOS: Array[String] = ["idle", "walk", "run"]

var slug := ""
var ficha: Dictionary = {}
var tocador: AnimationPlayer
var esqueleto: Skeleton3D
var acao := ""
var _pecas: Dictionary = {}
var _tempo_impacto := -1.0


func carregar(novo_slug: String) -> bool:
	slug = novo_slug
	ficha = Dados.ficha(slug)
	if ficha.is_empty():
		push_error("Personagem fora do elenco: %s (rode importar_personagem.py)" % slug)
		return false
	for filho in get_children():
		filho.queue_free()
	_pecas.clear()
	var cena: PackedScene = load(ficha["cena"])
	var corpo := cena.instantiate()
	add_child(corpo)
	tocador = corpo.find_children("*", "AnimationPlayer", true, false)[0]
	esqueleto = corpo.find_children("*", "Skeleton3D", true, false)[0]
	tocador.playback_default_blend_time = MISTURA
	tocador.animation_finished.connect(_ao_terminar)
	for encaixe: String in ficha.get("kits", {}):
		equipar(encaixe, 0)
	acao = ""
	locomover(0.0)
	return true


func tem(nome: String) -> bool:
	return tocador != null and tocador.has_animation(nome)


## Parado, andando ou correndo, na cadência certa para o pé não patinar.
func locomover(velocidade: float) -> void:
	if ocupado():
		return
	var andar: float = ficha.get("andar_ms", 0.9)
	var correr: float = ficha.get("correr_ms", 2.4)
	if velocidade < 0.1:
		_trocar("idle", 1.0)
	elif velocidade < (andar + correr) / 2.0:
		_trocar("walk", velocidade / andar)
	else:
		_trocar("run", velocidade / correr)


## Ação única (attack, hit, cast, death...). Volta ao parado sozinha, menos a morte.
func agir(nome: String, ritmo := 1.0) -> bool:
	if not tem(nome) or acao == "death":
		return false
	acao = nome
	_tempo_impacto = ficha.get("impactos", {}).get(nome, -1.0)
	tocador.speed_scale = 1.0  # a corrida mexe nisto; o golpe tem o próprio tempo
	tocador.stop(true)
	tocador.play(nome, MISTURA, ritmo)
	return true


func ocupado() -> bool:
	return acao != "" and acao not in CICLOS


## Troca a peça de um encaixe (cabeca, peito, bracos, pernas, pes, arma).
## Todas as peças usam o mesmo esqueleto do corpo, então seguem a animação sozinhas.
func equipar(encaixe: String, nivel: int) -> void:
	if _pecas.has(encaixe):
		_pecas[encaixe].queue_free()
		_pecas.erase(encaixe)
	var niveis: Dictionary = ficha.get("kits", {}).get(encaixe, {})
	var caminho: String = niveis.get(str(nivel), niveis.get("0", ""))
	if caminho == "":
		return
	var origem := (load(caminho) as PackedScene).instantiate()
	var malha: MeshInstance3D = origem.find_children("*", "MeshInstance3D", true, false)[0]
	malha.owner = null
	malha.get_parent().remove_child(malha)
	esqueleto.add_child(malha)
	malha.skeleton = NodePath("..")
	origem.free()
	_pecas[encaixe] = malha


func _process(_delta: float) -> void:
	if _tempo_impacto >= 0.0 and tocador.current_animation == acao \
			and tocador.current_animation_position >= _tempo_impacto:
		_tempo_impacto = -1.0
		impacto.emit(acao)


func _trocar(nome: String, ritmo: float) -> void:
	tocador.speed_scale = 1.0
	if acao != nome:
		acao = nome
		tocador.play(nome)
	tocador.speed_scale = clampf(ritmo, 0.5, 2.0)


func _ao_terminar(nome: StringName) -> void:
	if String(nome) != acao:
		return
	if acao != "death":
		acao = ""
		locomover(0.0)
	terminou.emit(String(nome))
