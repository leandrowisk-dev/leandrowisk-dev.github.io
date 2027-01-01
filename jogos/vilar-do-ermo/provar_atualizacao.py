"""
Prova a atualização do APK de ponta a ponta, sem celular: o mesmo pacote do Android corre na Godot oficial de Linux (o modelo de
exportação, com as mesmas recusas do de Android), contra um servidor nesta máquina.

    python3 jogos/vilar-do-ermo/provar_atualizacao.py <pasta de trabalho, com ~700 MB livres> <modelo linux_release.x86_64>

Trabalha numa cópia do projeto. O que fica por provar em Android está em `tecnica.md`.
"""

import functools
import hashlib
import http.server
import json
import os
import pathlib
import shutil
import subprocess
import sys
import threading
import time

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / "estudio-jogos"))
import apk  # noqa: E402
import atualizacao  # noqa: E402
import comum  # noqa: E402

JOGO = "vilar-do-ermo"
PASTA, MODELO = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
SERVIDOR, APARELHO = PASTA / "servidor", PASTA / "aparelho"
DADOS = APARELHO / "godot/app_userdata/Vilar do Ermo"
SONDA = '''
	print("PROVA inicio codigo=%s autoload=%s dado=%s versao=%d" % [_prova(), Dados.PROVA, Dados.tabela("rpg").get("prova"), Arranque.versao])
	atualizador.mudou.connect(func() -> void:
		print("PROVA novidade=%s botao=%s" % [atualizador.novidade, hud.inicio._versao.text])
		if OS.get_environment("PROVA_REABRIR") != "":
			OS.set_environment("PROVA_REABRIR", "")
			hud.inicio.quer_atualizar.emit()
			OS.set_restart_on_exit(true, PackedStringArray(["--headless"]))  # aqui não há tela: o que o botão pediu, mais isto
		else:
			get_tree().quit())
	get_tree().create_timer(float(OS.get_environment("PROVA_SAIR_S"))).timeout.connect(func() -> void: get_tree().quit())
'''
falhas = 0


def confere(nome: str, certo: bool, visto: object) -> None:
    global falhas
    falhas += not certo
    print(f"{'ok    ' if certo else 'FALHOU'} {nome}: {visto}", flush=True)


def copiar() -> pathlib.Path:
    comum.JOGOS = PASTA / "jogos"
    raiz = comum.JOGOS / JOGO / "projeto"
    shutil.rmtree(comum.JOGOS, ignore_errors=True)
    shutil.copytree(AQUI / "projeto", raiz, ignore=shutil.ignore_patterns("shader_cache"))
    atualizacao.importar = lambda _j: comum.erros_de(comum.rodar_godot(["--headless", "--path", raiz, "--import"], PASTA / "importar.log", 600)[1])
    return raiz


def variante(raiz: pathlib.Path, letra: str, rebenta: bool = False) -> None:
    """O jogo com outro código, outro autoload, outro dado e (na B) uma classe que a A não tem."""
    original = AQUI / "projeto"
    t = (original / "cenas/principal.gd").read_text()
    marca = "	Arranque.chegou()\n"
    assert t.count(marca) == 1
    t = t.replace(marca, marca + SONDA)
    (raiz / "jogo/prova_nova.gd").unlink(missing_ok=True)
    if letra == "A":
        t += '\n\nfunc _prova() -> String:\n\treturn "A"\n'
    else:
        t += "\n\nfunc _prova() -> String:\n\treturn ProvaNova.nome()\n"
        (raiz / "jogo/prova_nova.gd").write_text(f'class_name ProvaNova\nextends RefCounted\n\n\nstatic func nome() -> String:\n\treturn "{letra}"\n')
    (raiz / "cenas/principal.gd").write_text(t)
    d = (original / "nucleo/dados.gd").read_text().replace("const VERSAO := 1\n", f'const VERSAO := 1\nconst PROVA := "{letra}"\n')
    if rebenta:
        d = d.replace("func _ready() -> void:\n", 'func _ready() -> void:\n\tOS.crash("prova")\n')
    (raiz / "nucleo/dados.gd").write_text(d)
    r = json.loads((original / "dados/rpg.json").read_text())
    (raiz / "dados/rpg.json").write_text(json.dumps(r | {"prova": letra}))


class Servidor(http.server.SimpleHTTPRequestHandler):
    cortar = False
    pedidos: list[str] = []

    def log_message(self, *_a): pass

    def do_GET(self):
        Servidor.pedidos.append(self.path)
        if Servidor.cortar and self.path.endswith(".pck"):
            dados = (SERVIDOR / self.path.lstrip("/")).read_bytes()
            self.send_response(200)
            self.send_header("Content-Length", str(len(dados)))
            self.end_headers()
            self.wfile.write(dados[:len(dados) // 2])
            self.close_connection = True
            return
        super().do_GET()


def abrir(app: pathlib.Path, sair: int = 12, reabrir: bool = False, matar_em: float = 0) -> str:
    """Abre o jogo como quem toca no ícone. Devolve o que a sonda disse."""
    log = PASTA / "abrir.log"
    Servidor.pedidos.clear()
    with open(log, "w") as f:
        p = subprocess.Popen([app, "--headless"], stdout=f, stderr=subprocess.STDOUT,
                             env=os.environ | {"XDG_DATA_HOME": str(APARELHO), "PROVA_SAIR_S": str(sair), "PROVA_REABRIR": "1" if reabrir else ""})
        try:
            p.wait(matar_em or 120)
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait()
    if reabrir:  # o segundo processo é filho do primeiro: espera-se pela linha dele
        fim = time.time() + 90
        while log.read_text().count("PROVA inicio") < 2 and time.time() < fim:
            time.sleep(0.5)
        time.sleep(sair + 3)
    texto = log.read_text(errors="replace")
    return " | ".join(linha[6:] for linha in texto.splitlines() if linha.startswith("PROVA "))


def estado() -> dict:
    e = DADOS / "atualizacao/estado.json"
    return json.loads(e.read_text()) if e.exists() else {}


def guardados() -> list[str]:
    return sorted(f.name for f in (DADOS / "atualizacao").glob("*") if f.name != "estado.json")


def esquecer() -> None:
    shutil.rmtree(DADOS / "atualizacao", ignore_errors=True)


def instalar(raiz_do_app: str, pck: pathlib.Path) -> pathlib.Path:
    pasta = PASTA / raiz_do_app
    pasta.mkdir(exist_ok=True)
    app = pasta / "jogo.x86_64"
    if not app.exists():
        os.link(MODELO, app) if os.stat(MODELO).st_dev == os.stat(pasta).st_dev else shutil.copy2(MODELO, app)
    os.replace(pck, pasta / "jogo.pck")
    return app


def main() -> int:
    PASTA.mkdir(parents=True, exist_ok=True)
    for p in (SERVIDOR, APARELHO):
        shutil.rmtree(p, ignore_errors=True)
    SERVIDOR.mkdir()
    chave, outra = PASTA / "prova.pem", PASTA / "outra.pem"
    for c in (chave, outra):
        c.unlink(missing_ok=True)
        atualizacao.nova_chave(c)
    web = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Servidor, directory=SERVIDOR))
    threading.Thread(target=web.serve_forever, daemon=True).start()
    endereco = f"http://127.0.0.1:{web.server_port}"

    raiz = copiar()

    def o_apk(letra: str, versao: int) -> pathlib.Path:
        """O pacote que iria dentro do APK, com os ajustes que o `apk.py` lá põe."""
        variante(raiz, letra)
        atualizacao.preparar(JOGO)
        (raiz / atualizacao.AJUSTES).write_text(json.dumps(apk.ajustes(JOGO, versao, endereco, chave)))
        saida = PASTA / f"apk-{versao}.pck"
        _, texto = comum.rodar_godot(["--headless", "--path", raiz, "--export-pack", "Android", saida], PASTA / "exportar.log", 1500)
        (raiz / atualizacao.AJUSTES).unlink()
        assert not comum.erros_de(texto), comum.erros_de(texto)
        return saida

    def publicar(letra: str, versao: int, **mais) -> dict:
        variante(raiz, letra, **mais)
        return atualizacao.gerar(JOGO, chave, SERVIDOR, versao)

    app = instalar("app", o_apk("A", 100))
    app_novo = instalar("app-novo", o_apk("D", 400))
    ficha = SERVIDOR / "versao.json"
    DADOS.mkdir(parents=True)
    salvo = DADOS / "mundo.json"
    shutil.copy(AQUI / "projeto/testes/salvo_v8_casal.json", salvo)
    antes = hashlib.sha256(salvo.read_bytes()).hexdigest()
    so_a, so_b = "codigo=A autoload=A dado=A versao=100", "codigo=B autoload=B dado=B versao=200"

    d = publicar("B", 200)
    bom = {f.name: f.read_bytes() for f in SERVIDOR.glob("versao.json*")}
    pacote = SERVIDOR / d["pacote"]
    print(f"pacote B: {d['tamanho'] / 1e6:.1f} MB", flush=True)

    # a pergunta do porquê: o caminho óbvio, na Godot oficial
    p = subprocess.run([app, "--headless", "--main-pack", pacote], capture_output=True, text=True, timeout=60)
    confere("--main-pack de fora é recusado pela Godot oficial", "without support for path overrides" in p.stderr, p.stderr.strip().splitlines()[0][:150])

    web.shutdown(); web.server_close()
    v = abrir(app, 5)
    confere("servidor fora", so_a in v and "novidade" not in v and guardados() == [], v)
    web = http.server.ThreadingHTTPServer(("127.0.0.1", web.server_port), functools.partial(Servidor, directory=SERVIDOR))
    threading.Thread(target=web.serve_forever, daemon=True).start()

    ficha.write_text("<html>manutenção</html>")
    v = abrir(app, 5)
    confere("ficha estranha", so_a in v and "novidade" not in v, v)

    atualizacao.assinar(ficha, d, outra)
    v = abrir(app, 5)
    confere("assinatura de outra chave", "novidade" not in v and not any(".pck" in q for q in Servidor.pedidos), f"{v}; pediu {Servidor.pedidos}")

    atualizacao.assinar(ficha, d | {"sha256": "0" * 64}, chave)
    v = abrir(app)
    confere("sha errado", "novidade" not in v and guardados() == [] and any(".pck" in q for q in Servidor.pedidos), f"{v}; ficou {guardados()}")

    atualizacao.assinar(ficha, d | {"motor": "outra-godot"}, chave)
    v = abrir(app, 5)
    confere("motor novo pede o APK e não baixa", "novidade=instalar" in v and not any(".pck" in q for q in Servidor.pedidos), v)

    for nome, dados in bom.items():
        (SERVIDOR / nome).write_bytes(dados)
    Servidor.cortar = True
    v = abrir(app)
    confere("download cortado", "novidade" not in v and guardados() == [], f"{v}; ficou {guardados()}")
    Servidor.cortar = False

    v = abrir(app, 20)
    confere("baixa e avisa, ainda a jogar a A", so_a in v and "novidade=pronta botao=Atualizar agora" in v, v)
    v = abrir(app, 5)
    confere("reaberto, é a B: código, classe nova, autoload e dados", so_b in v and "codigo=A" not in v, f"{v}; {estado()}")
    v = abrir(app, 5)
    confere("continua a B", so_b in v, v)

    esquecer()
    v = abrir(app, 20, reabrir=True)
    confere("Atualizar agora: fecha e abre na B", v.find(so_a) >= 0 and v.find(so_b) > v.find(so_a), v)

    publicar("R", 300, rebenta=True)
    v = abrir(app, 20)
    confere("da B baixa a que rebenta, sem mexer na que corre", so_b in v and "novidade=pronta" in v, v)
    v = abrir(app, 5)
    confere("a que rebenta não chega ao início", "inicio" not in v, v or "nada")
    v = abrir(app, 8)
    confere("na abertura seguinte volta à do APK e ignora aquela", so_a in v and "novidade" not in v and estado().get("ruins") == [300] and guardados() == [], f"{v}; {estado()}")
    v = abrir(app, 8)
    confere("e continua a ignorá-la", so_a in v and "novidade" not in v, v)

    for nome in list(SERVIDOR.iterdir()):
        nome.unlink()
    esquecer()
    publicar("B", 200)
    abrir(app, 20)
    v = abrir(app_novo, 5)
    confere("APK mais novo que o pacote: usa o do APK e apaga o pacote", "codigo=D autoload=D dado=D versao=400" in v and guardados() == [], f"{v}; ficou {guardados()}")

    abrir(app, 20)
    with open(DADOS / "atualizacao/a.pck", "r+b") as f:
        f.truncate(1000)
    v = abrir(app, 5)
    confere("pacote guardado que se estragou", so_a in v, v)

    confere("o jogo salvo não mudou", hashlib.sha256(salvo.read_bytes()).hexdigest() == antes, salvo.name)
    print(f"FALHAS {falhas}")
    return int(falhas > 0)


if __name__ == "__main__":
    sys.exit(main())
