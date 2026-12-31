@tool
extends RefCounted
## Poses mais leves na página: a mesma animação com menos algarismos, e sem as trilhas que nunca dizem nada.
## Um giro com 13 bits depois da vírgula erra 0,1 mm na ponta de um braço de um metro, e o pacote comprime um terço melhor.

const PASSO := 1.0 / 8192.0
const IGUAL := 0.0001


static func aligeirar(cena: Node) -> void:
	for tocador: AnimationPlayer in cena.find_children("*", "AnimationPlayer", true, false):
		var esqueletos := cena.find_children("*", "Skeleton3D", true, false)
		if esqueletos.is_empty():
			continue
		var mudas := _mudas(tocador, esqueletos[0])
		for nome in tocador.get_animation_list():
			var a := tocador.get_animation(nome)
			for t in range(a.get_track_count() - 1, -1, -1):
				if mudas.has(_chave(a, t)):
					a.remove_track(t)
				else:
					_arredondar(a, t)


static func _chave(a: Animation, t: int) -> String:
	return "%d %s" % [a.track_get_type(t), a.track_get_path(t)]


## As trilhas que em todas as ações têm uma chave só, igual ao descanso do osso: com elas ou sem elas, o corpo é o mesmo.
static func _mudas(tocador: AnimationPlayer, esqueleto: Skeleton3D) -> Dictionary:
	var quietas := {}
	var mexem := {}
	for nome in tocador.get_animation_list():
		var a := tocador.get_animation(nome)
		for t in a.get_track_count():
			var chave := _chave(a, t)
			if not mexem.has(chave) and _em_descanso(a, t, esqueleto):
				quietas[chave] = true
			else:
				mexem[chave] = true
				quietas.erase(chave)
	return quietas


static func _em_descanso(a: Animation, t: int, esqueleto: Skeleton3D) -> bool:
	var osso := esqueleto.find_bone(a.track_get_path(t).get_concatenated_subnames())
	if osso < 0 or a.track_get_key_count(t) != 1:
		return false
	var r := esqueleto.get_bone_rest(osso)
	var v: Variant = a.track_get_key_value(t, 0)
	match a.track_get_type(t):
		Animation.TYPE_POSITION_3D:
			return (v as Vector3).distance_to(r.origin) < IGUAL
		Animation.TYPE_ROTATION_3D:
			return (v as Quaternion).angle_to(r.basis.get_rotation_quaternion()) < IGUAL
		Animation.TYPE_SCALE_3D:
			return (v as Vector3).distance_to(r.basis.get_scale()) < IGUAL
	return false


static func _arredondar(a: Animation, t: int) -> void:
	if a.track_get_type(t) not in [Animation.TYPE_POSITION_3D, Animation.TYPE_ROTATION_3D]:
		return
	for i in a.track_get_key_count(t):
		var v: Variant = a.track_get_key_value(t, i)
		if v is Quaternion:
			a.track_set_key_value(t, i, Quaternion(snappedf(v.x, PASSO), snappedf(v.y, PASSO), snappedf(v.z, PASSO), snappedf(v.w, PASSO)))
		else:
			a.track_set_key_value(t, i, (v as Vector3).snapped(Vector3.ONE * PASSO))
