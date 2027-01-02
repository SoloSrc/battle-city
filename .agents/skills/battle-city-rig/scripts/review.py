import os,json,math
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
O=Path(os.environ['ASTRA_BUILD'])
D=Path(os.environ['RIG_OUTPUT'])
V=O
stem=(O/'stem.txt').read_text()
title=stem.replace('-',' ').title()
from PIL import ImageFont

bg='#e2eaf0';ink='#122a3e'
def label(d,x,y,t,size,col='white',anchor='mm'):
 d.text((x,y),t,font=ImageFont.truetype(os.environ.get('RIG_FONT','C:/Windows/Fonts/seguisb.ttf'),size),fill=col,anchor=anchor)
credit='Odami_3D + 3Dimentional    /    Adapted by SOLOSRC    /    CC BY 4.0'
names=dict(lift='Shoulder lift',reach='Forward reach',bend='Elbow · 110°',twist='Forearm twist · 80°',wrist='Wrist bend · 45°',curl='Finger curl',grip='Curl with twist',torso='Spine and neck',step='High step',knee='Knee · 112°',squat='Squat',toes='Heel raise',face='Blink and mouth')
def paste(b,im,x,y):
 b.paste(im,(x,y),im)
def plate(items,cols,w,j):
 h=round(.131*w);foot=round(w*.104)
 b=Image.new('RGB',((w+3)*cols-3,(w+h)*(len(items)//cols)+foot),bg)
 d=ImageDraw.Draw(b)
 for i,k in enumerate(items):
  im=Image.open(O/f'motion-{k}{j}.png').resize((w,w),Image.Resampling.LANCZOS)
  x=i%cols*(w+3);y=i//cols*(w+h)
  d.rectangle((x,y,x+w-1,y+h-1),fill=ink)
  label(d,x+w/2,y+h*.49,names[k],int(w*.066))
  paste(b,im,x,y+h)
  if x:d.rectangle((x-3,y,x-1,y+h+w-1),fill='#adc0d0')
 d.rectangle((0,b.height-foot,b.width,b.height),fill=ink)
 label(d,b.width/2,b.height-foot/2,credit,min(int(w*.046),int(w*cols*.026)),'#bdd3e2')
 return b
def make(name,items,cols,w):
 frames=[plate(items.split(),cols,w,j) for j in range(21)]
 frames[-1].save(V/(name+'-peak.png'))
 pal=frames[0].copy()
 sample=Image.new('RGB',(300,300*4))
 for i,j in enumerate([0,7,15,20]):sample.paste(frames[j].resize((300,300)),(0,300*i))
 pal=sample.quantize(colors=248)
 seq=[b.quantize(palette=pal,dither=0) for b in frames]
 loop=seq+seq[-2:0:-1]
 seq[0].save(D/(name+'.gif'),save_all=True,append_images=loop[1:],loop=0,duration=[430]+[50]*19+[580]+[50]*19,disposal=1,optimize=False)
make('deformation','lift bend torso step squat knee',3,340)
make('hands','twist wrist curl grip',2,360)
make('additional','reach toes face',3,345)
b=Image.new('RGB',(3450,2080),bg);d=ImageDraw.Draw(b)
d.rectangle((0,0,b.width,122),fill=ink)
label(d,55,60,title+'    /    Skin weights',54,'white','lm')
label(d,3398,60,'LINEAR BLEND     •     4 INFLUENCES MAX',36,'#bad7e4','rm')
x=0
for j,(w,t) in enumerate(zip([1000,540,910,1000],['Front','Side','Three-quarter','Back'])):
 im=Image.open(O/f'weights{j}.png')
 im=im.crop(((1000-w)//2,0,(1000+w)//2,1800))
 paste(b,im,x,194)
 label(d,x+w/2,168,t,39,ink)
 if x:d.line((x,150,x,1990),fill='#afc2d0',width=3)
 x+=w
d.rectangle((0,1994,b.width,b.height),fill=ink)
label(d,1725,2035,'Colors mix in proportion to bone influence.      /      '+credit,34,'#bdd3e2')
b.save(D/'weights.png');b.thumbnail((960,650));b.save(V/'wfinal.png')

bones=json.loads((D/'placement.json').read_text())
b=Image.open(D/'weights.png')
d=ImageDraw.Draw(b)
d.rectangle((0,0,3450,122),fill=ink)
label(d,55,60,title+'    /    Skeleton',54,'white','lm')
label(d,3398,60,'CENTER   /   LEFT   /   RIGHT   /   HELPERS',36,'#bad7e4','rm')
x=0
for width,angle in zip([1000,540,910,1000],[0,90,35,180]):
 def project(pt):
  a=math.radians(angle)
  return (x+width/2+pt[0]*math.cos(a)+pt[1]*math.sin(a),1944-pt[2])
 for bone in bones:
  if angle==90 and bone['name'].startswith('Right'):continue
  u,v=map(project,[bone['head'],bone['tail']])
  col=('#f2598b' if 'guide' in bone['group'] else '#57ffdd' if bone['name'].startswith('Left') else '#79c5ff' if bone['name'].startswith('Right') else '#ffd460')
  r=3 if 'Finger' in bone['group'] else 7
  for w,c in [(r+2,ink),(r,col)]:
   d.line([u,v],fill=c,width=w+1)
   d.ellipse((u[0]-w,u[1]-w,u[0]+w,u[1]+w),fill=c)
 x+=width
b.save(D/'skeleton.png');b.thumbnail((1160,700));b.save(O/'skeleton-small.png')
def gif(name,items,w,h):
 frames=[]
 for j in range(21):
  H=h*len(items)+80
  b=Image.new('RGB',(2*w,H),bg);d=ImageDraw.Draw(b)
  d.rectangle((0,0,b.width,43),fill=ink)
  for i,version in enumerate(['Off','On']):
   label(d,i*w+w/2,21,version,23)
   for row,(n,box) in enumerate(items):
    p=(O/(n+['last','new'][i]+f'All{j}.png')) if box==None else ((O if i else O/'preGeneral/renders')/f'motion-{n}{j}.png')
    im=Image.open(p)
    if box:im=im.crop(box)
    im=im.resize((w,h),Image.Resampling.LANCZOS)
    b.paste(im,(i*w,44+h*row),im)
    if row:d.line((0,44+h*row,b.width,44+h*row),ink,2)
  d.line((w,0,w,H),ink,2)
  d.rectangle((0,H-36,b.width,H),fill=ink)
  label(d,w,H-18,credit,16)
  if j==20:b.save(V/(name+'.png'))
  frames.append(b.quantize(192,dither=0))
 frames[0].save(D/(name+'.gif'),save_all=True,append_images=frames[1:]+frames[-2:0:-1],loop=0,duration=[240]+[55]*13+[550]+[55]*5+[730]+[55]*19)
gif('fingers',[('',None),('alt',None)],368,368)
b=Image.new('RGB',(1500,1300),bg);d=ImageDraw.Draw(b)
for i,n in enumerate(['Thumb','Index','Middle','Ring','Little','All']):
 x=i%3*500;y=i//3*630
 d.rectangle((x,y,x+500,y+49),fill=ink)
 label(d,x+250,y+24,n,28)
 for r,pre in enumerate(['','alt']):
  for col,v in enumerate(['last','new']):
   im=Image.open(O/f'{pre}{v}{n}20.png').resize((250,250),Image.Resampling.LANCZOS)
   b.paste(im,(x+col*250,y+90+r*260),im)
   label(d,x+125+250*col,y+70,['Off','On'][col],20,ink)
 d.line((x,y,x,y+630),ink,2)
label(d,750,1276,credit,21,ink)
b.save(D/'individual.png')
(D/'finger-audit.json').write_bytes((O/'fingertest.json').read_bytes())
import base64,io
from PIL import ImageOps

names=dict(lift='Shoulder lift',reach='Forward reach',bend='Elbow bend · 110°',twist='Forearm twist · 80°',wrist='Wrist bend · 45°',curl='Finger curl',grip='Curl with twist',torso='Spine and neck',step='High step',knee='Knee bend · 112°',squat='Squat',toes='Heel raise',face='Blink and mouth')
audit=json.loads((D/'audit.json').read_text())
gallery=[]
for k,t in names.items():
 page=Image.new('RGB',(5*500,5*500),'#e4ebf2')
 for i in range(21):
  im=Image.open(O/f'motion-{k}{i}.png').resize((500,500),Image.Resampling.LANCZOS)
  page.paste(im,((i%5)*500,(i//5)*500),im)
 f=io.BytesIO();page.save(f,format='JPEG',quality=91)
 src='data:image/jpeg;base64,'+base64.b64encode(f.getvalue()).decode()
 page=Image.new('RGB',(5*500,5*500),'#e4ebf2')
 for i in range(21):
  im=Image.open(O/f'off-{k}{i}.png').resize((500,500),Image.Resampling.LANCZOS)
  page.paste(im,((i%5)*500,(i//5)*500),im)
 f=io.BytesIO();page.save(f,format='JPEG',quality=91)
 old='data:image/jpeg;base64,'+base64.b64encode(f.getvalue()).decode()
 row=audit['tests'][k]
 note={'lift':'Inspect the shoulder ridge and armpit.','step':'Inspect the hip crease during the lift.','grip':'Partial grasp without a prop.'}.get(k,'')
 gallery.append(f'<figure><figcaption>{t} <small>{row["start"]}–{row["end"]}</small></figcaption><div class="tile" style="--old:url({old});--new:url({src})" role="img" aria-label="{t}"></div><p>{note}</p></figure>')
html="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Body A · Deformation review</title>
<style>
body{margin:auto;padding:24px 3%;max-width:1450px;color:#132b3d;background:#f7f9fa;font:16px/1.5 system-ui}
h1{margin:4px 0 6px;letter-spacing:-.04em}nav,header{display:flex;align-items:center;flex-wrap:wrap;gap:18px}
header{position:sticky;top:0;background:#f7f9fa;padding:16px 0;z-index:1}button{border:none;padding:9px 18px;border-radius:5px;background:#08716b;color:white;font:inherit;cursor:pointer}
input{flex:1;min-width:100px;accent-color:#08716b}output{font-variant-numeric:tabular-nums}
main{display:grid;gap:16px;grid-template-columns:repeat(auto-fit,minmax(min(320px,100%),1fr))}
figure{margin:0;background:#e4ebf2;border-radius:8px;overflow:hidden}
figcaption{background:#152e40;color:white;font-weight:600;padding:10px 15px}small{float:right;color:#bde3e4}
.prior .tile{background-image:var(--old)}.tile{background-image:var(--new);aspect-ratio:1;background-size:500% 500%;background-position:var(--x,0%) var(--y,0%)}
p{margin:0 15px 14px;font-size:14px}a{color:#046963;font-weight:600}footer{margin:20px 0}
</style><h1>Body A · Deformation review</h1>
<nav><a href="skeleton.png">Skeleton</a><a href="individual.png">Individual digits</a><a href="fingers.gif">Finger curls</a><a href="weights.png">Weight map</a><a href="body-a-skinned.blend">Neutral rig</a><a href="body-a-deformation.blend">Blender playback</a><a href="audit.json">Frame audit</a></nav>
<header><button id="switcher">Disable corrections</button><button id="play">Pause</button><label for="range">Pose</label><input id="range" type="range" min="0" max="20" value="0"><output id="pct">0%</output></header>
<main>"""+''.join(gallery)+"""</main><footer>Compare the same pose with corrective shapes off or on. Drag to compare all tests at the same point. The frame ranges refer to the Blender playback file. The browser loops 21 samples from rest to peak and back. The rig is under review in Blender.<br>Adapted by SOLOSRC from <a href="https://skfb.ly/oqGHQ">Female Base Mesh</a>, <a href="https://skfb.ly/oqGI7">Odami_3D</a> and <a href="https://skfb.ly/oP6Mt">3Dimentional</a> under <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>.</footer>
<script>
document.querySelector('#switcher').onclick=function(){this.textContent=document.body.classList.toggle('prior')?'Enable corrections':'Disable corrections'}
const slider=document.querySelector('#range'),button=document.querySelector('#play'),pct=document.querySelector('#pct')
let t=0,playing=!matchMedia('(prefers-reduced-motion: reduce)').matches
function draw(i){slider.value=i;pct.textContent=(i*5)+'%';document.body.style.setProperty('--x',(i%5)*25+'%');document.body.style.setProperty('--y',Math.floor(i/5)*25+'%')}
function toggle(v){playing=v;button.textContent=v?'Pause':'Play'}
button.onclick=()=>toggle(!playing)
slider.oninput=()=>{toggle(false);t=Number(slider.value);draw(t)}
toggle(playing);draw(0)
setInterval(()=>{if(playing&&!document.hidden){t=(t+1)%54;draw(Math.max(0,Math.min(t,20,46-t)))}},60)
</script></html>"""
html=html.replace('body-a',stem).replace('Body A',title)
(D/'review.html').write_text(html,encoding='utf8')
print(len(html))
