class_name TextosDoSantuario
extends RefCounted
## O que o botão de usar diz num Santuário, e os cartões quando há mais de uma coisa a fazer.

const VARIOS := "Santuário"
const CURTO := {"mare": "Soltar", "lendaria": "Prêmio"}
## [título, o que acontece]
const CARTAO := {
	"mare": ["Soltar a Maré dos mortos", "A terra transborda à volta de uma cidade"],
	"lendaria": ["Escolher uma Lendária", "Uma cidade que já é sua ainda lhe deve o prêmio"],
}


static func frases() -> Array[String]:
	var saida: Array[String] = [VARIOS, " ".join(CURTO.values())]
	for c: Array in CARTAO.values():
		saida.append_array([c[0], c[1]])
	return saida
