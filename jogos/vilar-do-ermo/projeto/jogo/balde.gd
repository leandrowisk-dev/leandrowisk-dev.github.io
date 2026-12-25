class_name Balde
extends RefCounted
## Crítico sem azar: cada golpe põe a chance no balde, e o crítico sai quando ele transborda. A borda muda um pouco a cada vez,
## para não se contar nos dedos: sai entre metade e uma vez e meia do esperado.

var _tem := 0.0
var _borda := 1.0
var _sorte := RandomNumberGenerator.new()
var _faixa: Array = Dados.tabela("combate")["critico"]["balde"]


func _init(semente := 1) -> void:
	_sorte.seed = semente
	_nova_borda()


## Mais um golpe com esta chance. Saiu crítico?
func sai(chance_pct: float) -> bool:
	_tem += chance_pct / 100.0
	if _tem < _borda:
		return false
	_tem = 0.0
	_nova_borda()
	return true


func _nova_borda() -> void:
	_borda = _sorte.randf_range(float(_faixa[0]), float(_faixa[1]))
