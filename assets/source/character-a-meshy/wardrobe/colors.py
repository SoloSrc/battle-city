from pathlib import Path
import sys,os
sys.path.append(os.environ['ASTRA_MESH_TOOLS'])
from PIL import Image,ImageDraw,ImageChops
import numpy as np
root=Path(__file__).resolve().parent
dest=root.parents[2]/'characters/benchmark/colors'
# Use the approved face drawing order at its original supersampled resolution.
# The last shape covering each pixel owns its channel. All fixed details erase it.
skin='F3CDA9'
def channel(c):
 return {'73402B':(255,0,0,0),'35231F':(0,255,0,0),'462624':(0,0,255,0),'CA813A':(0,0,0,255)}.get(c,(0,0,0,0))

def face():
    S=3072
    image=Image.new('RGB',(S,S),'#'+skin)
    regions=Image.new('RGBA',(S,S),(0,0,0,0))
    s=1
    def point(x,y):
        if portrait:x,y=x*1.065+6.6,y*.92+14.4
        return ((.5+s*x*.005)*S,(.51-y*.0038)*S)
    def path(c,start,*parts,width=0,skin_tint=False):
        pts=[start]
        for seg in parts:
            if len(seg)==2:pts.append(seg);continue
            a,b=pts[-1]
            cx,cy,dx,dy,ex,ey=seg
            for t in np.linspace(0,1,28)[1:]:
                u=1-t
                pts.append((u**3*a+3*u*u*t*cx+3*u*t*t*dx+t**3*ex,u**3*b+3*u*u*t*cy+3*u*t*t*dy+t**3*ey))
        for target,color in [(image,'#'+c),(regions,channel(c))]:
            d=ImageDraw.Draw(target)
            if width:d.line([point(*p) for p in pts],fill=color,width=round(width*S*.005),joint='curve')
            else:d.polygon([point(*p) for p in pts],fill=color)
    def oval(c,x,y,rx,ry):
        a,b=point(x-rx,y+ry);d,e=point(x+rx,y-ry)
        for target,color in [(image,'#'+c),(regions,channel(c))]:
            ImageDraw.Draw(target).ellipse((min(a,d),b,max(a,d),e),fill=color)
    portrait=True
    for s in (-1,1):
        # Tapered brows, upper lid crease and warm lower lash.
        path('35231F',(8,9),(17,10,35,20,50,17),(44,25,21,19,8,14))
        path('B57B64',(12,1),(20,7,37,13,47,10),(35,11,23,6,12,0),skin_tint=True)
        path('593932',(12,-10),(20,4,34,5,48,5),(46,-10,40,-17,31,-17),(21,-17,17,-14,12,-10))
        path('FFF7EE',(12,-10),(19,2,33,5,46,4),(45,-8,40,-15.7,31,-16),(22,-16,17,-13,12,-10))
        oval('24191C',28.6,-5.3,9.7,11.6)
        oval('73402B',28.6,-5.6,8.1,10.0)
        path('CA813A',(21,-7),(23,-16,33,-19,36.5,-7),(33,-12,25,-12,21,-7))
        path('462624',(20.4,-4),(25,-1,32,-1,36.8,-4),(37,9,19,9,20.4,-4))
        oval('1E151A',28.6,-4.4,4.4,8.1)
        oval('FFFDF7',28.6-4.7*s,-1.4,2.25,2.7)
        oval('FEE6A7',28.6+4.8*s,-11.6,1.15,1.2)
        path('281D20',(10,-9),(17,5,34,8,46,6),(49,6,51,7,52,8),(50,4,47,3,44,2),(26,5,18,-3,10,-9))
        path('402720',(44,3),(46,-2,44,-7,41,-10),(45,-8,48,-2,49,5))
        path('B77F69',(20,-18),(24,-20,32,-21,36,-19),width=.46,skin_tint=True)
    portrait=False
    s=1
    path('C98965',(-.1,-5),(-.5,-10,-1.1,-20,-1.0,-25),(.8,-26),(1,-18,.7,-10,-.1,-5),skin_tint=True)
    path('A6644B',(-2,-30),(-2,-32,-1,-35,.4,-35),(1,-34,-.1,-31,-2,-30),skin_tint=True)
    oval('B97856',5,-34,.8,.56)
    path('714534',(-22,-60.7),(-9,-60.1,8,-60.1,22,-60.7),(21,-62.4,9,-62.1,0,-62.1),(-9,-62.1,-21,-62.4,-22,-60.7))
    path('CD8F70',(-6,-67),(0,-68,3,-68,6,-67),width=.72,skin_tint=True)
    actual=Image.open(root/'finish-textures/face.png').convert('RGB')
    assert ImageChops.difference(image.resize(actual.size,Image.Resampling.LANCZOS),actual).getbbox() is None
    mask=Image.merge('RGBA',[c.resize(actual.size,Image.Resampling.BOX) for c in regions.split()])
    assert all(c.getbbox() for c in mask.split())
    mask.save(dest/'anime_face_a_colors.png')
face()
# Neutral hair, with the main brown as the anchor and lighter highlights retained.
hair=Image.open(root/'finish-textures/hair.png')
gray=hair.convert('L')
gray=gray.point(lambda i:round(180*i/65))
Image.merge('RGB',(gray,gray,gray)).save(dest/'anime_hair_a_neutral.png')
