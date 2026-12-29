import base64, collections, json, subprocess, urllib.request
from pathlib import Path
from html import escape
from xml.etree import ElementTree as ET
query="""query($cursor:String){user(login:"Suryansh-FSD"){
 followers{totalCount} avatarUrl(size:256)
 contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount contributionLevel}}}}
 repositories(first:100,after:$cursor,privacy:PUBLIC,ownerAffiliations:[OWNER]){
 pageInfo{hasNextPage endCursor} nodes{name isFork stargazerCount forkCount primaryLanguage{name} languages(first:12,orderBy:{field:SIZE,direction:DESC}){totalSize edges{size node{name}}}}}
}}"""
repos=[]
args=[]
while True:
 u=json.loads(subprocess.check_output(['gh','api','graphql','-f','query='+query]+args))['data']['user']
 page=u['repositories']
 repos+=page['nodes']
 if not page['pageInfo']['hasNextPage']: break
 args=['-f','cursor='+page['pageInfo']['endCursor']]
cal=u['contributionsCollection']['contributionCalendar']
weeks=cal['weeks']
active=sum(d['contributionCount']>0 for w in weeks for d in w['contributionDays'])
stars=sum(r['stargazerCount'] for r in repos)
langs=collections.Counter()
for r in repos:
 l=r['languages']
 if not r['isFork'] and l['totalSize']:
  for edge in l['edges']:langs[edge['node']['name']]+=edge['size']/l['totalSize']
total=sum(not r['isFork'] and r['languages']['totalSize']>0 for r in repos)
assert total and 51<=len(weeks)<=54
out=Path('panels')
out.mkdir(exist_ok=True)
white='#f5f8ff';muted='#abbcd1';blue='#99ceff'
colors=[blue,'#98e2cc','#f2c693','#c4baff','#e8a5ae','#90a4bd']
def text(x,y,v,size=29,c=white,b=400,a='start'):
 return f'<text x="{x}" y="{y}" fill="{c}" font-size="{size}" font-weight="{b}" text-anchor="{a}">{escape(str(v))}</text>'
def box(x,y,w,h,c='#0c111b',r=18,edge='#263447'):
 return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}" stroke="{edge}"/>'
def panel(h):
 return f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 1200 {h}" font-family="Arial,Helvetica,sans-serif"><defs><linearGradient id="bg" x2="1" y2=".3"><stop stop-color="#101b2a"/><stop offset=".45" stop-color="#06090f"/><stop offset="1" stop-color="#0b1120"/></linearGradient></defs>'+box(1,1,1198,h-2,'url(#bg)',24,'#36485e')
def save(name,s):
 s+='</svg>'
 ET.fromstring(s)
 (out/(name+'.svg')).write_text(s)
photo='data:image/png;base64,'+Path('studio/orbit.b64').read_text().strip()
(out/'Orbit.png').write_bytes(base64.b64decode(photo.split(',')[1]))
def avatar(x,y,d):
 return f'''<style>@media(prefers-reduced-motion:no-preference){{.pilot{{animation:float 4s ease-in-out infinite}}.spark{{animation:blink 2s ease-in-out infinite alternate}}}}@keyframes float{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-7px)}}}}@keyframes blink{{to{{opacity:.15}}}}</style><g class="pilot"><clipPath id="portrait"><circle cx="{x+d/2}" cy="{y+d/2}" r="{d/2}"/></clipPath><image x="{x}" y="{y}" width="{d}" height="{d}" clip-path="url(#portrait)" xlink:href="{photo}"/><g class="spark" transform="translate({x+d*.255} {y+d*.225})"><path d="M0 -12V12M-12 0H12" stroke="#e5faff" stroke-width="3"/></g></g>'''
s=Path('studio/eclipse.svg').read_text().split('<text x="65"')[0].replace('<svg ','<svg xmlns:xlink="http://www.w3.org/1999/xlink" ')
s+=avatar(48,65,140)+text(214,88,'@Suryansh-FSD',26,blue,600)+text(210,156,'Suryansh Dixit',65,white,700)+text(215,201,'Full-stack development  /  Data science',27,muted)
s+=text(938,170,stars,58,white,700,'middle')+text(938,205,'Total stars',24,muted,400,'middle')
for i,v in enumerate(['TypeScript','JavaScript','Python','C++']):
 x=48+i*177
 s+=box(x,249,164,50,'#101927',25,'#334c68')+text(x+82,282,v,24,white,600,'middle')
save('identity',s+'</g>')
s=panel(302)+text(48,70,'Building in public',43,white,700)+text(48,130,'I build tools for comparing cloud costs, tracking',32)+text(48,171,'spending and finding planets in light curves.',32)+text(48,247,'TypeScript   /   React   /   Python   /   Supabase',28,blue)
s+='<defs><pattern id="dots" width="6" height="6" patternUnits="userSpaceOnUse"><circle cx="3" cy="3" r="2.45" fill="white"/></pattern><mask id="screen"><rect width="1200" height="302" fill="url(#dots)"/></mask></defs><g mask="url(#screen)">'+avatar(880,22,258)+'</g>'
save('building',s)
s=panel(214)
for i,(name,v) in enumerate([('Stars',stars),('Contributions',cal['totalContributions']),('Public repos',len(repos)),('Followers',u['followers']['totalCount'])]):
 x=24+291*i
 s+=box(x,24,278,166)+text(x+24,78,name,28,muted,600)+text(x+24,151,f'{v:,}',58,colors[i],700)
save('signal',s)
s=panel(430)+text(46,60,'Language stack',38,white,700)+text(1154,59,'Equal weight per original repository',25,muted,400,'end')
rows=langs.most_common(5)
rows.append(('Other',max(0,total-sum(n for _,n in rows))))
for i,(name,num) in enumerate(rows):
 y=113+54*i; frac=num/total
 s+=text(46,y,name,27,white,600)+text(452,y,f'{frac:.1%}',27,colors[i],600,'end')+box(490,y-19,663,16,'#1d2939',8,'none')+box(490,y-19,round(frac*663,2),16,colors[i],8,'none')
save('stack',s)
s=panel(297)+text(44,58,f"{cal['totalContributions']:,} contributions this past year",35,white,700)
levels=['NONE','FIRST_QUARTILE','SECOND_QUARTILE','THIRD_QUARTILE','FOURTH_QUARTILE']
palette=['#1c2736','#28476c','#3979ae','#75b8ec','#d5f1ff']
s+=text(860,57,'Less',23,muted)+text(1098,57,'More',23,muted)
for i,c in enumerate(palette):s+=box(928+i*30,38,21,21,c,5,'none')
for i,w in enumerate(weeks):
 for j,d in enumerate(w['contributionDays']):
  row=j+(7-len(w['contributionDays']) if i==0 else 0)
  s+=box(round(44+i*1114/len(weeks),2),89+row*22,17,17,palette[levels.index(d['contributionLevel'])],4,'none')
s+=text(44,272,f'{active} active days',24,blue)+text(1156,272,'Today',24,muted,400,'end')
save('activity',s)
s=panel(180)
for i,(title,sub) in enumerate([('CloudWise','Compare cloud costs'),('RupeeOS','Track daily expenses'),(str(active)+' active days','Across the past year')]):
 x=24+i*389
 s+=box(x,23,374,134)+box(x,60,5,60,colors[i],2,'none')+text(x+26,81,title,34,white,700)+text(x+26,123,sub,26,colors[i])
save('shipping',s)
for name in ['Cloud-Wise','AgriDOST','RupeeOS','StarSight']:
 r=next(r for r in repos if r['name']==name)
 n=name.replace('-','')
 s=Path('studio/'+n+'.svg').read_text().replace('560 202','560 260').split('</svg>')[0]
 primary=(r['primaryLanguage'] or {}).get('name','Code')
 if n=='CloudWise':
  s=s.replace('560 260','1000 260').replace('translate(447 101)','translate(853 123) scale(1.35)').replace('y="98"','y="83"').replace('y="141"','y="132"').replace('Cloud cost modelling','Compare cloud models and monthly costs.')
  s+=text(36,208,primary+'    /    '+str(r['stargazerCount'])+' stars    /    '+str(r['forkCount'])+' forks',24,muted)
  save(n,s)
  continue
 s+=text(36,227,primary,22,muted)+text(525,227,f"{r['stargazerCount']} stars   /   {r['forkCount']} forks",22,muted,400,'end')
 save(n,s)
