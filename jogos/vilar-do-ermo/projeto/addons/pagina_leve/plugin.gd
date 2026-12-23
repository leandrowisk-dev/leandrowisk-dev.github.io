@tool
extends EditorPlugin

var _leve: EditorExportPlugin


func _enter_tree() -> void:
	_leve = preload("res://addons/pagina_leve/encolher.gd").new()
	add_export_plugin(_leve)


func _exit_tree() -> void:
	remove_export_plugin(_leve)
	_leve = null
