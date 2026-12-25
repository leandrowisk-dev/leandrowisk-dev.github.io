class_name VezDoRecado
extends RefCounted
## O recado grande é um a cada 90 s. Quem quer começar algo que o pede (trama, evento grande, leva) pergunta antes se `pode`;
## o que acontece no meio do que já começou diz-se de qualquer jeito: com o cartaz, se já é hora, ou numa linha.

## Segundos desde o último cartaz.
var ha := INF
## Quem falou por último teve direito ao cartaz? Vale logo depois de `falou`, para quem escreve na tela.
var grande := true
var _r: Dictionary = Dados.tabela("eventos")["regente"]


func passo(delta: float) -> void:
	ha += delta


func pode() -> bool:
	return ha >= float(_r["recado_a_cada_s"])


## Chame logo antes de avisar.
func falou() -> void:
	grande = pode()
	if grande:
		ha = 0.0
