from PIL import Image
import subprocess,os
I='/home/user/leandrowisk-dev.github.io/jogos/vilar-do-ermo/interface'
N='luta bolsa habilidades mapa mapa-viagem missoes ferreiro mercador premio queda inicio inicio-codigo horda-24 horda-40 luta-592 estados'.split()
E={**os.environ,'NODE_PATH':subprocess.run(['npm','root','-g'],capture_output=True,text=True).stdout.strip()}
subprocess.run(['python3','telas2.py'],check=True)
for n in N:
    subprocess.run(['node','shot.js',os.path.abspath(f'n_{n}.html'),os.path.abspath(f'n_{n}.png'),'1280','592' if n=='luta-592' else '720','2'],check=True,env=E)
    Image.open(f'n_{n}.png').convert('RGB').save(f'{I}/telas/c-{n}.jpg',quality=90)
Image.open('n_luta.png').save('c1.png');Image.open('n_bolsa.png').save('c2.png')
subprocess.run(['node','shot.js',os.path.abspath('c3.html'),os.path.abspath('c3.png'),'1280','1802','2'],check=True,env=E)
Image.open('c3.png').convert('RGB').resize((1920,2703),Image.LANCZOS).save(I+'/proposta-c.jpg',quality=90)
