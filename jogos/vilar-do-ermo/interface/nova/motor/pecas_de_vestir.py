import json,os
J=[]
for n in sorted(set(x[:-4] for x in os.listdir('../../pecas/item') if x.endswith('.png'))):
    e=n.split('_')[0]; p=n if os.path.exists(f'glb/{n}.glb') else '../glb2/'+n
    if not os.path.exists('glb/'+p+'.glb') and not os.path.exists(f'glb2/{n}.glb'): continue
    j=dict(n=n,peca=n if p==n else p,w=420,h=420,az=28,el=14,amb=1.25)
    if e=='arma': j.update(az=-90,el=0,centro=[-.76,1.34,.86],meia=.235 if n!='arma_t1b' else .25,roll=-126)
    if e=='bracos': j.update(ladox=1,az=30,el=25,roll=18)
    if e=='peito': j.update(az=26,el=20); 
    if e=='peito' and n!='peito_manto_t1': j.update(corte=[1.27,3])
    if e=='pes': j.update(ladox=1,az=55,el=28)
    if e=='pernas': j.update(ladox=1,az=62,el=14)
    if n=='pernas_t1b': j.pop('ladox'); j.update(az=30,el=26)
    if n in('pernas_cova_t1','pernas_manto_t1'): j.update(az=22,el=8)
    if e=='cabeca': j.update(az=32,el=16)
    J.append(j)
json.dump(J,open('j2.json','w'))
