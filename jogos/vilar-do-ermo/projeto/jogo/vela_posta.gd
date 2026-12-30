class_name VelaPosta
extends RefCounted
## Uma vela de finados cravada no chão, ou às costas de um lacaio. Conta o tempo dela e diz quando atira; quem fere é a `Luta`.

var regra: Dictionary = {}
var resta := 0.0
## Quem a leva. Nulo = está no chão.
var nas_costas: Lutador
var caiu_quem_a_levava := false
## O número do golpe que a cravou: tudo o que ela atira é o mesmo golpe.
var golpe := 0
var _onde := Vector3.ZERO
var _falta := 0.0
## Só para o desenho: a chama abana quando atira.
var atirou_ha := INF


static func nova(onde: Vector3, com: Dictionary, quem_leva: Lutador = null) -> VelaPosta:
	var v := VelaPosta.new()
	v.regra = com
	v.resta = float(com["dura_s"])
	v.nas_costas = quem_leva
	v._onde = onde
	v._falta = float(com["a_cada_s"])
	return v


## Se quem a leva cai, ela fica onde ele caiu.
func onde() -> Vector3:
	if nas_costas != null:
		if is_instance_valid(nas_costas) and nas_costas.vivo() and nas_costas.is_inside_tree():
			_onde = Vector3(nas_costas.global_position.x, 0, nas_costas.global_position.z)
		else:
			nas_costas = null
			caiu_quem_a_levava = true
	return _onde


## O tempo passa. Devolve se atira agora. `ritmo` = quantas vezes mais depressa.
func passo(delta: float, ritmo := 1.0) -> bool:
	resta -= delta
	atirou_ha += delta
	_falta -= delta * ritmo
	if _falta > 0.0 or resta < 0.0:
		return false
	_falta += float(regra["a_cada_s"])
	return true


## Não havia ninguém: tenta outra vez já a seguir, sem perder a vez.
func esperar() -> void:
	_falta = 0.1
