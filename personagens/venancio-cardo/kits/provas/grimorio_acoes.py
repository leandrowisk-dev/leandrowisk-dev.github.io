"""Ações de PROVA (rascunho para o Animador): os três ciclos *_light com a esquerda por baixo do livro e a direita aberta.  acao_prova.py cena.blend saida.glb ação..."""
import sys, json, pathlib; KV=str(pathlib.Path(__file__).resolve().parents[2]); sys.path[:0]=[KV]
AQ=pathlib.Path(__file__).resolve().parent
import acoes_novas as AN
import bpy
from mathutils import Vector
P=AN.P; DEDOS=json.load(open(AQ/"grimorio_pose.json"))
LIV=dict(mE=(.400,-.352,1.055),mEy=(-.10,-.97,.20),mEx=(0,.20,.98),pE=(.45,.50,-1),manga=.55)
def poe(fn,desl):
    def f(ator):
        velho=AN._curto_do_ciclo; g0=AN.guarda_curta; q=[0]
        def ciclo(at,c,f_,tronco,dP=(0,0,0),dA=(0,0,0),dE=(0,0,0),dEy=(0,0,0)):
            velho(at,c,f_,tronco,dP,dA,dE,dEy); anim=AN.anim
            d=Vector(desl(at,c,f_)); c.mao_e=anim.mao_esq(Vector(LIV["mE"])+d,LIV["mEy"],LIV["mEx"]); c.polo_e=Vector(LIV["pE"])
            for k,v in DEDOS.items(): c.fk[P+"LeftHand"+k]=tuple(v)
            for k in ("Thumb1","Thumb2","Thumb3"): c.fk[P+"LeftHand"+k]=(0,0,0)
            for k in list(c.fk):
                if k.startswith(P+"RightHand") and k!=P+"RightHand": c.fk[k]=tuple(.30*x for x in c.fk[k])
            c.terco=(0.0,0.0); return c
        AN._curto_do_ciclo=ciclo
        try: out=fn(ator)
        finally: AN._curto_do_ciclo=velho
        for c in out: c.manga_k=LIV["manga"]; AN.braco_do_livro(ator,c,LIV["manga"])
        return out
    return f
def o(f,*a): return AN.anim._onda(f,*a)
def parado(at,c,f): r=o(f,(1.0,1,.26)); return (.6*(c.quadril[0].x-AN.anim.QUADRIL_G.x),-.002*r,.004*r)
def anda(at,c,f): x,_,z=c.quadril[0]; return (x*.7,-.030-.012*o(f,(1.0,1,.07)),(z-.957)*.8+.004*o(f,(1.0,2,.20)))
def corre(at,c,f): x,_,z=c.quadril[0]; return (x*.7,-.075-.018*o(f,(1.0,1,.05)),(z-.957)*.7+.030+.006*o(f,(1.0,2,.20)))
for n,fn,d in (("idle",AN.parado_curto,parado),("walk",AN.andar_curto,anda),("run",AN.correr_curto,corre)):
    AN.NOVAS[f"{n}_book-loop"]=dict(AN.NOVAS[f"{n}_light-loop"],fn=poe(fn,d))
if __name__=="__main__":
    ator=AN.abrir(sys.argv[1]); nomes=sys.argv[3:] or ["idle_book-loop","walk_book-loop","run_book-loop"]
    for ac in AN.gerar(ator,nomes): print("[juntas]",ac.name,json.dumps(AN.medir_juntas(ator,ac)[0],ensure_ascii=False)[:900],flush=True)
    print(AN.exportar(nomes,sys.argv[2]))
