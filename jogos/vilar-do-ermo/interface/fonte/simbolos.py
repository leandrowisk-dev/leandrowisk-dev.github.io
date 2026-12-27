import math
P=lambda d,e='':f'<path d="{d}" {e}/>'
L=lambda d,w=4.5:f'<path d="{d}" fill="none" stroke="currentColor" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>'
C=lambda x,y,r:f'<circle cx="{x}" cy="{y}" r="{r}"/>'
A=lambda x,y,r,w=4:f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="currentColor" stroke-width="{w}"/>'
raios=''.join(P(f'M{24+math.cos(a-.2)*11:.1f},{24+math.sin(a-.2)*11:.1f}L{24+math.cos(a)*22:.1f},{24+math.sin(a)*22:.1f}L{24+math.cos(a+.2)*11:.1f},{24+math.sin(a+.2)*11:.1f}Z') for a in[i*math.pi/4 for i in range(8)])
osso='M10,6C14,2 19,6 18,11L31,30C36,28 42,31 41,36C41,39 38,40 37,40C37,44 33,46 30,44C26,42 27,38 28,36L15,17C10,19 5,16 6,11C6,8 8,6 10,6Z'
cranio='M24,4C12,4 6,12 6,22C6,28 9,31 13,33V41C13,43 15,44 17,44H31C33,44 35,43 35,41V33C39,31 42,28 42,22C42,12 36,4 24,4ZM16,18A5,5.5 0 1 1 16,29A5,5.5 0 1 1 16,18ZM32,18A5,5.5 0 1 1 32,29A5,5.5 0 1 1 32,18ZM24,29L27,35H21Z'
SI=dict(
osso=P(osso),cranio=P(cranio,'fill-rule="evenodd"'),
lasca=P('M44,4L30,30L6,44L20,20Z')+P('M22,3L16,12L6,18L12,9Z')+P('M45,26L39,36L28,43L34,33Z'),
cova=P('M8,44V18C8,8 15,3 24,3S40,8 40,18V44ZM22,12V18H16V22H22V34H26V22H32V18H26V12Z','fill-rule="evenodd"'),
meio=P('M23,3C24,14 36,18 36,30C36,39 30,45 23,45Z')+L('M18,6V44M18,14L8,8M18,24L6,24M18,34L8,40',4),
suprema=P('M24,2L29,17L45,17L32,27L37,43L24,33L11,43L16,27L3,17L19,17Z'),
fogo=P('M26,2C28,12 40,18 39,31C38,40 32,46 24,46C15,46 9,40 9,31C9,25 13,22 14,16C18,18 19,21 19,24C24,18 27,11 26,2Z'),
gelo=L('M24,4V44M7,14L41,34M41,14L7,34M18,7L24,13L30,7M18,41L24,35L30,41',4),
grupo=C(24,24,5)+raios,
alvo=A(24,24,16)+C(24,24,5)+L('M24,2V12M24,36V46M2,24H12M36,24H46',4),
junta=C(24,24,5)+''.join(P(f'M{24+math.cos(a)*9:.1f},{24+math.sin(a)*9:.1f}L{24+math.cos(a-.3)*21:.1f},{24+math.sin(a-.3)*21:.1f}L{24+math.cos(a+.3)*21:.1f},{24+math.sin(a+.3)*21:.1f}Z') for a in[math.pi/4+i*math.pi/2 for i in range(4)]),
defesa=P('M24,3L42,9V23C42,34 34,42 24,46C14,42 6,34 6,23V9Z'),
mana=P('M24,2C29,14 40,20 40,31A16,14.5 0 0 1 8,31C8,20 19,14 24,2Z'),
espada=P('M40,3L45,8L22,31L17,26Z')+P('M10,24L24,38L21,41L15,37L8,44L4,40L11,33L7,27Z'),
elo=L('M20,28L28,20M18,20L12,26A7,7 0 0 0 22,36L26,32M30,28L36,22A7,7 0 0 0 26,12L22,16',5),
cadeado=P('M10,21H38V44H10ZM24,28A3.6,3.6 0 0 1 26,35L27,40H21L22,35A3.6,3.6 0 0 1 24,28Z','fill-rule="evenodd"')+L('M15,21V14A9,9 0 0 1 33,14V21',5),
torre=P('M8,4H15V9H20V4H28V9H33V4H40V17L36,20V44H29V34A5,5 0 0 0 19,34V44H12V20L8,17Z'),
porta=P('M6,45V20C6,9 14,3 24,3S42,9 42,20V45H35V20C35,14 30,10 24,10S13,14 13,20V45Z')+P('M17,45H31V41H17ZM17,37H31V33H17ZM17,29H31V25H17Z'),
vela=P('M24,1C27,8 32,11 31,17A7,7 0 0 1 17,17C17,11 23,8 24,1Z')+P('M16,25H32V41H40V46H8V41H16Z'),
abadia=P('M22,1H26V5H30V9H26V14L38,24V46H29V36A5,5 0 0 0 19,36V46H10V24L22,14V9H18V5H22Z'),
circulo=A(24,24,19,4)+P('M25,10C26,17 34,20 33,28A9,9 0 0 1 15,28C15,23 19,22 19,18C22,19 23,20 23,22C25,18 26,15 25,10Z'),
mare=L('M3,18C9,8 15,8 21,18S33,28 45,14M3,33C9,23 15,23 21,33S33,43 45,29',5.5),
bau=P('M4,20C4,11 9,7 16,7H32C39,7 44,11 44,20V22H29V19H19V22H4Z')+P('M4,26H19V30H29V26H44V42H4Z'),
chave=P('M15,4A11,11 0 1 1 12,25.6V46H18V42H25V36H18V32H25V26H18V25.6A11,11 0 0 1 15,4ZM15,10A5,5 0 1 0 15,20A5,5 0 1 0 15,10Z','fill-rule="evenodd" transform="translate(7,0)"'),
rolo=P('M10,4H36C40,4 42,7 42,11V14H36V38C36,42 33,45 29,45H10C6,45 4,42 4,38V35H12V10C12,7 11,5 10,4ZM17,13V17H31V13ZM17,21V25H31V21ZM17,29V33H27V29Z','fill-rule="evenodd"'),
ferro=P('M13,12H35L45,37H3ZM15,17L13,23H35L33,17Z','fill-rule="evenodd"'),
moeda=P('M24,3A21,21 0 1 1 24,45A21,21 0 1 1 24,3ZM24,9A15,15 0 1 0 24,39A15,15 0 1 0 24,9ZM24,15L33,24L24,33L15,24Z','fill-rule="evenodd"'),
certo=L('M7,25L19,37L41,11',8),mais=P('M19,5H29V19H43V29H29V43H19V29H5V19H19Z'),fecha=P('M4,10L10,4L24,18L38,4L44,10L30,24L44,38L38,44L24,30L10,44L4,38L18,24Z'),
sobe=P('M24,3L44,26H32V45H16V26H4Z'),desce=P('M24,45L4,22H16V3H32V22H44Z'),segue=P('M14,4L36,24L14,44Z'),
engrenagem=P('M20,2H28L29,8L34,10L39,6L44,12L40,17L42,21L47,22V28L41,29L39,34L42,39L37,44L32,40L28,42L27,47H20L19,42L14,40L9,43L4,37L8,32L6,28L1,27V21L7,19L9,14L6,9L11,4L16,8L19,7ZM24,16A8,8 0 1 0 24,32A8,8 0 1 0 24,16Z','fill-rule="evenodd"'),
relogio=A(24,24,19,4.5)+L('M24,12V25L33,30',4.5),
martelo=P('M8,6H30L40,14V20H30V22H8Z')+P('M15,25H23V46H15Z'),
balanca=L('M24,5V42M12,43H36M7,12H41',4.5)+P('M2,27L10,12L18,27A8,7 0 0 1 2,27ZM30,27L38,12L46,27A8,7 0 0 1 30,27Z'),
troca=P('M30,3L46,14L30,25V18H4V10H30Z')+P('M18,23L2,34L18,45V38H44V30H18Z'),
buril=P('M36,3L45,12L22,35L13,26Z')+P('M11,29L19,37L5,43Z'),
desmancha=P('M4,6L22,4L18,20L24,28L6,30Z')+P('M28,18L44,14L42,34L26,44L30,30L24,22Z'),
copiar=P('M4,4H30V13H24V10H10V31H13V37H4Z')+P('M17,16H44V45H17ZM23,22V39H38V22Z','fill-rule="evenodd"'),
lixo=P('M17,3H31V8H42V14H6V8H17Z')+P('M9,18H39L36,46H12ZM17,23V40H21V23ZM27,23V40H31V23Z','fill-rule="evenodd"'),
marcador=P('M10,3H38V45L24,34L10,45Z'),voce=P('M24,3L40,44L24,34L8,44Z'),guarda=P('M9,3H39V45H9ZM16,10V20H32V10ZM16,27V38H32V27Z','fill-rule="evenodd"'),
barraca=P('M24,5L45,42H30L24,27L18,42H3Z'),
)
def si(n,x,y,L,cor='currentColor',st='',som=True):
    f='filter:drop-shadow(0 1px 1px #000);' if som else ''
    return f'<svg class=p style="left:{x}px;top:{y}px;color:{cor};fill:{cor};{f}{st}" width={L} height={L} viewBox="-1 -1 50 50">{SI[n]}</svg>'
def folha():
    s='<style>body{margin:0;background:#16161b;color:#f0ead8;font:20px sans-serif}</style><body>'
    for i,n in enumerate(SI): s+=f'<div style="position:absolute;left:{20+i%10*120}px;top:{12+i//10*118}px;width:100px;text-align:center">{si(n,10,0,72).replace("class=p","")}{si(n,0,0,24).replace("class=p","")}<br>{n}</div>'
    return s
if __name__=='__main__': open('simb.html','w').write(folha())
