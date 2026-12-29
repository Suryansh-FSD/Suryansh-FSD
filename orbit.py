from pathlib import Path
import xml.etree.ElementTree as ET
from math import sin,cos,pi
import random
rng=random.Random(121)
root=ET.parse('activity/dark.svg')
days=[(int(e.get('x')),int(e.get('y')),len(e.get('class','').split())>1) for e in root.iter() if e.get('class','').split()[:1]==['c']]
xs=sorted(set(x for x,y,a in days))
ys=sorted(set(y for x,y,a in days))
if len(ys)!=7 or not 51<=len(xs)<=54 or len(days)<350: raise ValueError('Unexpected calendar layout')
count=sum(a for x,y,a in days)
s=['''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 274" font-family="Arial,Helvetica,sans-serif">
<defs>
<radialGradient id="a"><stop stop-color="#254773"/><stop offset="1" stop-color="#080c14"/></radialGradient>
<radialGradient id="b"><stop stop-color="#deffff"/><stop offset=".25" stop-color="#80ccff" stop-opacity=".75"/><stop offset="1" stop-color="#559fff" stop-opacity="0"/></radialGradient>
<clipPath id="edge"><rect width="1100" height="274" rx="22"/></clipPath></defs>
<g clip-path="url(#edge)"><rect width="1100" height="274" fill="#080c14"/><ellipse cx="870" cy="157" rx="450" ry="240" fill="url(#a)"/>''']
for i in range(130):
 s.append(f'<circle cx="{rng.randrange(1100)}" cy="{rng.randrange(274)}" r=".9" fill="#baddff" opacity=".35"/>')
s.append(f'<text x="41" y="51" fill="white" font-size="29" font-weight="bold">{count} active days</text><text x="1058" y="50" text-anchor="end" font-size="20" fill="#b1c6de">Past year</text>')
for x,y,active in days:
 X=round(47+1006*xs.index(x)/(len(xs)-1),1)
 Y=89+20*ys.index(y)
 if active:s.append(f'<circle cx="{X}" cy="{Y}" r="15" fill="url(#b)"/>')
 s.append(f'<circle cx="{X}" cy="{Y}" r="{4 if active else 1.8}" fill="{"#efffff" if active else "#425570"}"/>')
s.append('''<path d="M45 245 Q540 227 1055 245" stroke="#6584a2" fill="none" opacity=".55"/>
<style>@media(prefers-reduced-motion:no-preference){.probe{animation:pass 18s ease-in-out infinite alternate}@keyframes pass{0%{transform:translate(45px,245px)}50%{transform:translate(545px,236px)}100%{transform:translate(1055px,245px)}}}</style>
<g class="probe" transform="translate(545 236)"><circle r="26" fill="url(#b)"/><path d="M-18 -5H-7V5H-18ZM7 -5H18V5H7Z" fill="#93caff"/><rect x="-5" y="-7" width="10" height="14" rx="2" fill="white"/></g></g></svg>''')
Path('activity/orbit.svg').write_text(''.join(s))
