extends "res://testes/caso_de_teste.gd"
## A página leva as poses com menos algarismos: o corpo tem de ficar no mesmo sítio, em qualquer instante de qualquer ação.

const Poses := preload("res://addons/pagina_leve/poses.gd")


func _corpo(slug: String) -> Node3D:
	var no := (load(Dados.ficha(slug)["cena"]) as PackedScene).instantiate() as Node3D
	var tocador: AnimationPlayer = no.find_children("*", "AnimationPlayer", true, false)[0]
	for livro in tocador.get_animation_library_list():  # cópia: o recurso é o do jogo
		var copia := AnimationLibrary.new()
		for a in tocador.get_animation_library(livro).get_animation_list():
			copia.add_animation(a, tocador.get_animation_library(livro).get_animation(a).duplicate(true))
		tocador.remove_animation_library(livro)
		tocador.add_animation_library(livro, copia)
	add_child(no)
	return no


func teste_o_corpo_nao_se_mexe() -> void:
	for slug: String in ["venancio-cardo", "gigante-do-ossario", "egas-lamoso"]:
		var antes := _corpo(slug)
		var depois := _corpo(slug)
		Poses.aligeirar(depois)
		var tocam: Array[AnimationPlayer] = []
		var ossos: Array[Skeleton3D] = []
		for c in [antes, depois]:
			tocam.append(c.find_children("*", "AnimationPlayer", true, false)[0])
			ossos.append(c.find_children("*", "Skeleton3D", true, false)[0])
		var pior := 0.0
		for nome in tocam[0].get_animation_list():
			for parte: float in [0.0, 0.37, 0.8]:
				for t in tocam:
					t.play(nome, 0.0)
					t.seek(t.get_animation(nome).length * parte, true)
				for i in ossos[0].get_bone_count():
					pior = maxf(pior, ossos[0].get_bone_global_pose(i).origin.distance_to(ossos[1].get_bone_global_pose(i).origin))
		confere(pior < 0.002, "%s: o pior osso anda %.2f mm" % [slug, pior * 1000.0])
		confere(tocam[1].get_animation("idle").get_track_count() < tocam[0].get_animation("idle").get_track_count(), "%s: saem trilhas mudas" % slug)
		antes.queue_free()
		depois.queue_free()
