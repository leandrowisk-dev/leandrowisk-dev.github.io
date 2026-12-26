class_name TextosDoMosteiro
extends RefCounted
## O que a Aldara e o Rui dizem: do roteiro deles (personagens/mosteiro/roteiro.md e livro/ouro-e-mosteiro.md), sem mudar uma palavra.

const NOME := {"aldara": "Aldara, a Troca", "rui": "Rui, o Bigorna", "bau": "Baú"}
## O que o botão diz perto de cada um.
const BOTAO := {"aldara": "Loja", "rui": "Ferreiro", "bau": "Baú"}
const FALAS := {
	"aldara": {
		"primeira": "Aldara, a Troca. Morri na peste. A banca continua aberta.",
		"chegar": "Chegue mais. Olhar é de graça; tocar, conversamos.",
		"tomou": "Voltou com a bolsa cheia. Assim é que eu gosto de freguesia.",
		"caiu": "Perdeu muito? Respire. Um de nós dois ainda consegue.",
		"sem_nada": "Sem ouro? Eu também não tenho pulso, e cá estamos.",
		"fechar": "Vá. Se não voltar, eu guardo o seu troco.",
	},
	"rui": {
		"primeira": "Rui, o Bigorna. Fiz todas as fechaduras daqui. Uma foi forçada.",
		"chegar": "Ponha na bancada. Devagar, que ela é mais velha que nós.",
		"tomou": "A arma voltou torta. Bom sinal: acertou em alguma coisa.",
		"caiu": "O ferro aguentou. O resto não é do meu ofício.",
		"sem_nada": "Sem ferro não há milagre. Com ferro também não, mas há conserto.",
		"fechar": "Vá com cuidado. Com a peça, digo. Deu trabalho.",
	},
}
