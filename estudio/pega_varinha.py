"""A pega da varinha: põe o cabo na raiz dos dedos e fecha a mão à volta dele, por contacto com a malha. Corre uma vez por personagem.

    python3 estudio/pega_varinha.py <corpo.glb> <saida.json>

Falange do meio à frente do cabo, ponta por baixo, polegar deitado ao comprido, fim do cabo na base da palma. A saída é a de `varinha.Pega`."""
import json
import math
import sys

import numpy as np
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Ro

from varinha import A, YUP, Corpo, Glb, giro, unit

GL2B = YUP


def malha(c,filtro):
    """vértices (Blender), pesos densos nos ossos, faces e normais da parte com peso no filtro"""
    g=c.g; V,W,F,Nn=[],[],[],[]; n0=0
    for x in g.j['nodes']:
        if 'mesh' not in x: continue
        for p in g.j['meshes'][x['mesh']]['primitives']:
            a=p['attributes']; v=g.ler(a['POSITION']).astype(float)@GL2B.T; j=g.ler(a['JOINTS_0']).astype(int); w=g.ler(a['WEIGHTS_0']).astype(float); D=np.zeros((len(v),len(c.nomes))); np.add.at(D,(np.arange(len(v))[:,None],j),w)
            V.append(v);W.append(D);F.append(g.ler(p['indices']).astype(int).reshape(-1,3)+n0);n0+=len(v); Nn.append(g.ler(a['NORMAL']).astype(float)@GL2B.T)
    V,W,F,Nn=np.vstack(V),np.vstack(W),np.vstack(F),np.vstack(Nn)
    ix=[i for i,n in enumerate(c.nomes) if filtro(n)]
    m=W[:,ix].sum(1)>.5; k=np.where(m)[0]; inv=-np.ones(len(V),int); inv[k]=np.arange(len(k)); f=F[m[F].all(1)]
    return V[k],W[k]/W[k].sum(1,keepdims=True),inv[f],Nn[k]


n_=A(0,0,-1)
FG=('Index','Middle','Ring','Pinky')
PERFIL=np.array([(-.073,.0100),(-.066,.0112),(-.055,.0106),(-.045,.0098),(-.03,.0108),(-.01,.0117),(.005,.0116),(.02,.0106),(.035,.0094),(.05,.0088),(.09,.008),(.15,.007),(.29,.004)])
OB=dict(Index=8,Middle=12,Ring=16,Pinky=20); SG=-1   # eixo da dobra oblíquo: os dedos fecham para a base do polegar
class Mao:
    def __init__(s,q):
        c=s.c=Corpo.do_glb(q); c.g=Glb(q); V,W,F,N=malha(c,lambda n:n.startswith('RightHand')); s.o=c.h['RightHand']; s.F=F
        s.V=V-s.o; s.N=N; ix={n:i for i,n in enumerate(c.nomes)}; s.J={(f,k):c.h[f'RightHand{f}{k}']-s.o for f in FG+('Thumb',) for k in (1,2,3)}
        s.W={(f,k):W[:,ix[f'RightHand{f}{k}']] for f in FG+('Thumb',) for k in (1,2,3)}; s.w0=1-sum(s.W.values())
        s.seg=np.array([max([((('Mao',0)),s.w0[i])]+[(k,s.W[k][i]) for k in s.W],key=lambda a:a[1])[0] for i in range(len(V))],dtype=object)
        s.g=np.array([x[0] for x in s.seg]); s.k=np.array([x[1] for x in s.seg])
        s.tip={f:s.V[(s.g==f)&(s.k==3)] for f in FG+('Thumb',)}
        s.d={}
        for f in FG+('Thumb',):
            for k in (1,2): s.d[f,k]=unit(s.J[f,k+1]-s.J[f,k])
            t=s.tip[f]; e=t[np.argmax((t-s.J[f,3])@s.d[f,2])]; s.d[f,3]=unit(.5*unit(e-s.J[f,3])+.5*s.d[f,2])
        s.palma=s.g=='Mao'
        # arestas p/ achar vértices repetidos não interessa; vizinhança em repouso para não contar pele contínua como choque
    def giros(s,x):
        """x em graus -> {(dedo,k): giro no mundo a contar do repouso}"""
        R={}
        for i,f in enumerate(FG):
            a,b,c_,sp=x[4*i:4*i+4]; ax=giro(n_,-OB[f]*SG)@unit(np.cross(s.d[f,1],n_)); M=giro(n_,sp)@giro(ax,a); R[f,1]=M; ax2=giro(n_,-OB[f]*SG*.5)@unit(np.cross(s.d[f,2],n_)); M2=M@giro(ax2,b); R[f,2]=M2; R[f,3]=M2@giro(unit(np.cross(s.d[f,3],n_)),c_)
        r=x[16:19]; M=Ro.from_rotvec(np.radians(r)).as_matrix(); R['Thumb',1]=M
        for k in (2,3):
            ax=unit(np.cross(s.d['Thumb',k],A(.25,1,-.35))); M=M@giro(ax,x[17+k]); R['Thumb',k]=M
        return R
    def pele(s,x):
        R=s.giros(x); P=s.w0[:,None]*s.V; Nn=s.w0[:,None]*s.N; s.Jp={}
        for f in FG+('Thumb',):
            o=s.J[f,1]
            for k in (1,2,3):
                if k>1: o=o+R[f,k-1]@(s.J[f,k]-s.J[f,k-1])
                s.Jp[f,k]=o; w=s.W[f,k][:,None]; P=P+w*((s.V-s.J[f,k])@R[f,k].T+o); Nn=Nn+w*(s.N@R[f,k].T)
        s.R=R; return P,Nn/np.linalg.norm(Nn,axis=1,keepdims=True)
    def vara(s,x):
        """origem (meio do punho) e rumo"""
        th,ti,e1,e2,e3=x[21:26]; th,ti=np.radians((th,ti)); w=A(-np.cos(th)*np.cos(ti),-np.sin(th)*np.cos(ti),-np.sin(ti)); return A(-e1,-e2,-e3)/1000,w
    def sd(s,P,x):
        o,w=s.vara(x); d=P-o; z=d@w; r=np.linalg.norm(d-z[:,None]*w,axis=1); R=np.interp(z,*PERFIL.T); a=r-R; b=-.0725-z
        return np.where(b>0,np.hypot(np.maximum(a,0),b),np.maximum(a,b)),z
    def choques(s,P,Nn):
        """entre dedos vizinhos, dedo contra palma e polegar: penetração (m), por par"""
        out={}
        G_={f:s.g==f for f in FG+('Thumb',)}; G_['Mao']=s.palma
        for a,b in [('Index','Middle'),('Middle','Ring'),('Ring','Pinky'),('Thumb','Index'),('Thumb','Middle'),('Index','Mao'),('Middle','Mao'),('Ring','Mao'),('Pinky','Mao')]:
            ma,mb=G_[a],G_[b]
            if b=='Mao': ma=ma&(s.k==3)
            if a=='Thumb': ma=ma&(s.k>=2); 
            else: ma=ma&(s.k>=2); mb=mb&((s.k>=2)|(b=='Mao'))
            t=cKDTree(P[mb]); d,j=t.query(P[ma],k=3); v=(np.einsum('nki,nki->nk',P[ma][:,None]-P[mb][j],Nn[mb][j])).mean(1)
            v=np.where(d[:,0]<.012,v,.01); out[a,b]=np.minimum(v,0)
        return out
def relat(m,x):
    P,Nn=m.pele(x); d,z=m.sd(P,x); o,w=m.vara(x)
    print('dedos',x[:16].round().reshape(4,4).tolist(),'polegar',x[16:21].round().tolist(),'vara',x[21:].round(1).tolist())
    print('menor folga ao cabo (mm)',{(g,k):round(d[(m.g==g)&(m.k==k)].min()*1000,1) for g in FG+('Thumb',) for k in (1,2,3)},'palma',round(d[m.palma].min()*1000,1))
    print('choques',{k:round(v.min()*1000,1) for k,v in m.choques(P,Nn).items()},'polegar·vara',round(float(m.R['Thumb',3]@m.d['Thumb',3]@w),2),'z da ponta do polegar',z[(m.g=='Thumb')&(m.k==3)].max().round(3),'indicador z',z[(m.g=='Index')&(m.k==2)].mean().round(3))
    c=o-.0725*w; print('fim do cabo',(c*1000).round(),'vértice da palma mais longe para trás na linha:',((m.V[m.palma]-o)@w).min().round(3))


def RV(ax,ang):  # lote: ax (3,) ang (n,) graus
    a=np.radians(ang)[:,None,None]; K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*(K@K)
def quadro(m,x):
    o,w=m.vara(x); n=unit(n_-w*(n_@w)); e=A(1,0,0); e=unit(e-w*(e@w)); e=unit(e-n*(e@n)); return o,w,n,e
AL={(f,k):v for f,a,b in (('Index',(-.75,.66),(.25,.97)),('Middle',(-.75,.66),(.25,.97)),('Ring',(-.65,.76),(.4,.92)),('Pinky',(-.45,.89),(.68,.73))) for k,v in ((2,a),(3,b))}      # (para o punho, para fora da palma): meio à frente, ponta por baixo
def dist(P,o,w):
    d=P-o; z=d@w; r=np.linalg.norm(d-z[...,None]*w,axis=-1); return r-np.interp(z,*PERFIL.T),z
def dedo(m,f,x,N=9000,rng=np.random.default_rng(1)):
    o,w,n,e=quadro(m,x); lo=np.array([10,45,15,-10.]); hi=np.array([88,108,62,10.]); Y=lo+(hi-lo)*rng.random((N,4)); Y[:N//2,3]*=.4
    a=giro(n_,-OB[f]*SG)@unit(np.cross(m.d[f,1],n_)); a2=giro(n_,-OB[f]*SG*.5)@unit(np.cross(m.d[f,2],n_)); a3=unit(np.cross(m.d[f,3],n_))
    M1=RV(n_,Y[:,3])@RV(a,Y[:,0]); M2=M1@RV(a2,Y[:,1]); M3=M2@RV(a3,Y[:,2]); J=[m.J[f,k] for k in (1,2,3)]; o1=np.broadcast_to(J[0],(N,3)); o2=o1+M1@(J[1]-J[0]); o3=o2+M2@(J[2]-J[1]); c=np.zeros(N)
    alvo=dict(Index=35,Middle=50,Ring=58,Pinky=74)[f]; c+=.004*(Y[:,0]-alvo)**2*.3+.003*(Y[:,2]-45)**2*.3+.05*Y[:,3]**2*.3
    for k,M,oo in ((1,M1,o1),(2,M2,o2),(3,M3,o3)):
        v=m.V[(m.g==f)&(m.k==k)]; v=v[::max(1,len(v)//50)]; P=np.einsum('nij,vj->nvi',M,v-J[k-1])+oo[:,None]; d,z=dist(P,o,w); mi=np.sort(d,1)[:,:3].mean(1)*1000
        c+=6*np.minimum(mi+.5,0)**2+(.6 if k>1 else .15)*np.maximum(mi,0)**1.3
        if k>1:
            q=P.mean(1)-o; q=q-(q@w)[:,None]*w; q/=np.linalg.norm(q,axis=1,keepdims=True); c+=60*np.maximum(0,.9-(AL[f,k][0]*q@e+AL[f,k][1]*q@n))
    i=np.argmin(c); return Y[i],c[i]
def global_(q):
    m=Mao(q); best=[]
    for th in (54,60,66):
        for e1 in (80,88,96,104,112):
            for e3 in (22,25,28,31):
                x=np.array([0.]*21+[th,0,e1,-16,e3]); d,_=m.sd(m.V[m.palma],x); 
                if not -2.5<d.min()*1000<5: continue
                r=[dedo(m,f,x,1500) for f in FG]; best.append((sum(c for _,c in r)+4*max(0,-d.min()*1000)**2+.6*max(0,d.min()*1000),th,e1,e3,[round(c) for _,c in r]))
    best.sort(key=lambda b:b[0]); print(q,best[:4]); return m,[b[1:4] for b in best[:3]]
def refina(q):
    m,ini=global_(q); res=None
    lo=np.array(([5,35,10,-14]*4)+[-60]*3+[-25,-20]+[48,-14,70,-40,14.]); hi=np.array(([90,110,65,14]*4)+[60]*3+[60,60]+[74,14,122,20,45.])
    def f(x):
        P,Nn=m.pele(x); d,z=m.sd(P,x); o,w,n,e=quadro(m,x); r=[]; pen=np.minimum(d+.0004,0)*1000
        for g in FG+('Thumb','Mao'):
            for k in ((1,2,3) if g!='Mao' else (0,)): r.append(4*np.sqrt((pen[(m.g==g)&(m.k==k)]**2).sum()))
        for g in FG:
            for k,pw in ((1,.25),(2,.5),(3,1.)): r.append(pw*(2.2 if g=='Pinky' else 1)*max(0,np.sort(d[(m.g==g)&(m.k==k)])[:6].mean()*1000-.3))
            for k in (2,3):
                c=P[(m.g==g)&(m.k==k)].mean(0)-o; c=unit(c-w*(c@w)); r.append(9*max(0,.9-(AL[g,k][0]*c@e+AL[g,k][1]*c@n)))
        T=(m.g=='Thumb')&(m.k==3); r.append(1.5*max(0,np.sort(d[T])[:8].mean()*1000-.2)); r.append(1.2*max(0,np.sort(d[m.palma])[:15].mean()*1000))
        c=P[T].mean(0)-o; c=unit(c-w*(c@w)); r.append(8*max(0,.9-(.9*c@e-.43*c@n)))       # polegar deitado no lado de cima, oposto aos dedos
        t=m.R['Thumb',3]@m.d['Thumb',3]; r.append(16*(1-t@w)); zt=z[T].max()*1000; r+= [.12*max(0,55-zt),.12*max(0,zt-85)]
        for v in m.choques(P,Nn).values(): r.append(2.5*np.sqrt((np.minimum(v+.0008,0)**2).sum())*1000)
        cb=(o-.0725*w)*1000; r+=[.8*max(0,cb[1]-50)]; r+=list(.03*(x[:16]-x0[:16]))+list(.4*np.array(x[3:16:4]))*1; r+=list(.03*x[16:19])+list(.04*(x[19:21]-10)); r+=[.25*max(0,x[21]-62),.08*x[22]]
        return np.array(r)
    for th,e1,e3 in ini:
        x0=np.array([0.]*19+[10,10,th,0,e1,-16,e3]); 
        for i,g in enumerate(FG): x0[4*i:4*i+4]=dedo(m,g,x0)[0]
        # polegar: amostra
        rng=np.random.default_rng(2); bt=None; o,w,n,e=quadro(m,x0); T=np.c_[rng.uniform(-50,50,(5000,3)),rng.uniform(-15,45,(5000,2))]
        vs={k:m.V[(m.g=='Thumb')&(m.k==k)][::3] for k in (2,3)}
        for t in T:
            y=x0.copy(); y[16:21]=t; R=m.giros(y); o2=m.J['Thumb',1]+R['Thumb',1]@(m.J['Thumb',2]-m.J['Thumb',1]); o3=o2+R['Thumb',2]@(m.J['Thumb',3]-m.J['Thumb',2]); c=0
            for k,oo in ((2,o2),(3,o3)):
                P=(vs[k]-m.J['Thumb',k])@R['Thumb',k].T+oo; d,z=dist(P,o,w); mi=np.sort(d)[:3].mean()*1000; c+=6*min(mi+.5,0)**2+(.8*max(mi,0) if k==3 else 0)
            cc=P.mean(0)-o; cc=unit(cc-w*(cc@w)); c+=60*max(0,.9-(.9*cc@e-.43*cc@n))+40*(1-(R['Thumb',3]@m.d['Thumb',3])@w)+.0008*(t[:3]@t[:3])+.2*max(0,55-z.max()*1000)
            if bt is None or c<bt[0]: bt=(c,t)
        x0[16:21]=bt[1]; x1=np.clip(x0,lo+.1,hi-.1); s=least_squares(f,x1,bounds=(lo,hi),diff_step=2e-3,max_nfev=70,x_scale=np.array([10.]*16+[15.]*3+[10,10]+[5,5,6,6,4]))
        print(q,(th,e1,e3),'polegar',round(bt[0],1),'custo',round(s.cost,1),flush=True)
        if res is None or s.cost<res.cost: res=s
    relat(m,res.x); return m,res.x


def main():
    m, x = refina(sys.argv[1])
    o, w = m.vara(x)
    R = m.giros(x)
    json.dump(dict(eixo=[round(float(v), 6) for v in w], meio=[round(float(v), 5) for v in o],
                   dedos={f"RightHand{f}{k}": [round(float(v), 6) for v in Ro.from_matrix(M).as_quat()] for (f, k), M in sorted(R.items())}), open(sys.argv[2], "w"), indent=1)


if __name__ == "__main__":
    main()
