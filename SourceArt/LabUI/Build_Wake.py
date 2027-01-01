"""Prologue du laboratoire. Graphismes pour la caméra et le message d’Anna.
Lancer avec Python et Pillow dans le dossier des sources du laboratoire.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
import math
root=Path(__file__).parent
K=2
white='#f6fbff'
mute='#b4cfe0'
ice='#69ebff'
hot='#ffb15e'
green='#77ffc5'
dark='#0a1a2a'
glass=(7,20,35,233)
steel=(145,205,225,164)
tints=[ice,ice,hot,green]
@lru_cache(None)
def font(px,bold):
    return ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib.ttf' if bold else 'segoeui.ttf'),round(px*K))
def pts(p):return [(round(x*K),round((y+dy)*K)) for x,y in p]
def text(x,y,s,px,c=white,bold=True,anchor='lm',spacing=0):
    f=font(px,bold)
    if spacing:
        for char in s:
            d.text(pts([(x,y)])[0],char,c,f,anchor=anchor)
            x+=f.getlength(char)/K+spacing
    else:d.text(pts([(x,y)])[0],s,c,f,anchor=anchor)
def path(p,c=white,w=2):
    d.line(pts(p),c,round(w*K),joint='curve')
def poly(p,c,edge=None,w=1):
    d.polygon(pts(p),c)
    if edge:path(p+[p[0]],edge,w)
def box(x,y,w,h,c,cut=0,edge=None):
    poly([(x+cut,y),(x+w,y),(x+w,y+h-cut),(x+w-cut,y+h),(x,y+h),(x,y+cut)],c,edge)
def ring(x,y,r,c,width=2,a=0,b=360):
    v=pts([(x-r,y-r),(x+r,y+r)])
    if not width:d.ellipse(v,c)
    else:d.arc(v,a,b,c,round(width*K))
def icon(x,y,a,t=0):
    if t<2:
        for j in [0,180]:ring(x,y,13,a,2,27+j,153+j)
        path([(x-15,y),(x-10,y)],a,2)
        path([(x+10,y),(x+15,y)],a,2)
        ring(x,y,6,a,0 if t else 2)
    elif t==2:
        poly([(x+3,y-14),(x-10,y+2),(x-2,y+2),(x-4,y+14),(x+10,y-3),(x+2,y-3)],a)
    elif t==3:
        for delta in [-4,4]:path([(x-10,y+delta+4),(x,y+delta-3),(x+10,y+delta+4)],a,3)
    elif t==4:
        path([(x-10,y),(x-3,y+7),(x+11,y-7)],a,3)
    elif t==5:
        for j,v in enumerate([4,8,13,6,9,3]):
            path([(x-10+j*4,y-v),(x-10+j*4,y+v)],a,2)
def paint(name,w,h,count,fn):
    global im,d,dy
    im=Image.new('RGBA',(w*K,h*count*K))
    d=ImageDraw.Draw(im)
    for i in range(count):
        dy=h*i
        fn(i)
    im.save(root/('T_Lab_'+name+'.png'))
import numpy as np
def status(x,y,a):
    # A pulse travels through three interrupted rings.
    for r,w,c in [(30,1,steel),(25,2,a),(20,1,'#296479')]:
        for j in [0,120,240]:
            ring(x,y,r,c,w,j+10,j+104)
    icon(x,y,a,5)
def wake(i):
    a=ice
    box(3,3,804,432,(6,19,32,250),24,steel)
    path([(4,82),(4,27),(28,3),(248,3)],a,3)
    path([(684,435),(783,435),(807,411),(807,358)],a,2)
    box(22,25,766,71,(12,37,55,254),10)
    status(65,61,a)
    text(112,46,'ANNA',20,white,True,spacing=2)
    text(112,73,'CANAL DE SECOURS',13,a,True,spacing=2)
    for k in range(52):
        h=2+10*abs(math.sin(.34*k)*math.sin(.69*k)*math.cos(.23*k))+3*math.sin(k*.26)**6
        path([(352+k*4,61-h),(352+k*4,61+h)],a if k<30 else '#427287',2.2)
    text(761,61,'LABO   /   01',17,mute,True,'rm',0)
    text(46,133,'Tu m’entends ?',34)
    for n,line in enumerate(['Une panne a interrompu ta cryostase. Le sas est verrouillé.','J’ai coupé la tourelle, mais elle va redémarrer.']):
        text(47,181+n*31,line,22,'#d4e5ef',False)
    box(44,245,722,98,(15,41,57,253),10)
    # Pictogram of the receiving coil
    for v in range(8):
        ring(97,294,32,hot,3,45*v+4,45*v+39)
    ring(97,294,24,'#cb8d50',1)
    ring(97,294,17,hot,3)
    ring(97,294,10,'#ffe0a6',0)
    text(154,269,'RÉTABLIR LE COURANT',14,hot,True,spacing=1.6)
    text(154,304,'Capte un tir et renvoie-le dans le cœur orange.',22)
    text(46,388,'Je t’attends de l’autre côté.',19,mute,False)
    box(473,363,293,51,a,9)
    box(492,373,32,31,dark,5)
    text(508,388,'E',19,a,True,'mm')
    text(543,387,'Prendre le contrôle',20,dark)
paint('Reveil',810,440,1,wake)

def bios(i):
    box(4,4,386,64,(5,19,29,220),10,steel)
    pts0=[(21,37),(34,37),(38,33),(42,39),(49,16),(55,54),(61,37),(67,37),(70,32),(74,37),(84,37)]
    path(pts0,ice,2)
    text(103,23,'CYCLE   /   01',12,ice,True,spacing=2)
    text(103,47,'Sortie de cryostase',19)
    for j in range(3):box(316+j*19,31,11,11,ice if j<=i else '#395567',2)
paint('Pouls',394,72,3,bios)
def skip(i):
    box(3,3,219,40,glass,8,steel)
    box(14,11,83,24,mute,4)
    text(55,23,'ESPACE',14,dark,True,'mm')
    text(115,22,'Passer',17)
    path([(186,17),(192,23),(186,29)],ice)
    path([(194,17),(200,23),(194,29)],ice)
paint('Passer',226,46,1,skip)

def lid(inverted,name):
    x,y=np.meshgrid(np.linspace(-1,1,1024),np.linspace(0,1,512))
    border=.68+.245*x*x+.016*x
    v=np.clip((border-y)/.155+.5,0,1)
    a=v*v*(3.-2*v)
    z=np.zeros((512,1024,4),dtype=np.uint8)
    z[:,:,:3]=[1,5,12]
    z[:,:,3]=np.uint8(255*a)
    Image.fromarray(z[::-1] if inverted else z).save(root/('T_Lab_'+name+'.png'))
lid(False,'PaupiereH')
lid(True,'PaupiereB')
