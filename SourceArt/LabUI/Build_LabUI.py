"""Interface de ContreCoup. Atlas verticaux pour le HUD, dessinés en double résolution.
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
def mission(i):
    a=tints[i]
    box(3,3,436,108,glass,13,steel)
    box(4,22,4,69,a,0)
    box(20,19,58,74,(28,55,72,255),7)
    icon(49,43,a,i)
    text(49,73,'1 / 1' if i==2 else '0 / 1',16,a,True,'mm')
    text(96,23,'LABO  01',13,a,True,spacing=2)
    path([(188,17),(184,30)],(138,173,192,185),1)
    text(199,23,'CONTRECOUP',13,mute,True,spacing=2)
    for j in range(3):box(354+j*22,22,17,4,a if j<=[0,0,1,2][i] else '#41566b')
    text(95,53,['Intercepte un tir','Champ actif','Énergie capturée','Sas déverrouillé'][i],25)
    text(96,85,['Face à la tourelle, maintiens le clic droit.','Garde le tir au centre du viseur.','Vise le récepteur et fais un clic gauche.','Traverse le sas pour sortir.'][i],17,'#d7eaf6',False)
paint('Mission',444,116,4,mission)
def reticle(i):
    a=tints[i] if i else white
    for j in [0,90,180,270]:
        if i in (1,2):
            ring(32,32,25,dark,5,j+13,j+77)
            ring(32,32,24,a,2,j+15,j+75)
        dx,dy=math.cos(math.radians(j)),math.sin(math.radians(j))
        line=[(32+u*dx,32+u*dy) for u in [8,15]]
        path(line,dark,4)
        path(line,a,2)
    ring(32,32,4,dark,0)
    ring(32,32,2.5,a,0)
paint('Viseur',64,64,4,reticle)
def marker(i):
    a=tints[i]
    p=[(14,3),(171,3),(171,32),(160,43),(98,43),(87,55),(76,43),(3,43),(3,14)]
    poly(p,(5,18,31,240),a,1.4)
    poly([(80,44),(87,52),(94,44)],a)
    icon(27,23,a,i)
    text(102,22,['Tourelle','Capture','Récepteur','Sortie'][i],19,white,True,'mm')
paint('Balise',174,58,4,marker)
def archives(i):
    a=green if i==2 else ice
    box(3,3,269,48,glass,8,steel)
    icon(28,27,a,5)
    text(49,26,'Archives',17)
    text(132,26,str(i)+' / 2',17,a)
    path([(177,15),(177,39)],steel,1)
    box(188,14,33,26,'#d6ebf7',4)
    text(204,26,'Tab',14,dark,True,'mm')
    text(244,26,'Aide',15,mute,False,'mm')
paint('Archives',276,54,4,archives)

def console(i):
    a=ice if i in (0,2) else hot
    id='A' if i in (0,2) else 'B'
    if i<2:
        box(91,100,470,55,glass,11,a)
        box(110,112,32,31,a,4)
        text(126,127,'E',20,dark,True,'mm')
        text(157,127,'Maintenir pour lire l’archive '+id,20)
        icon(531,128,a,5)
    else:
        p=[(18,4),(648,4),(648,129),(633,144),(85,144),(66,159),(66,144),(4,144),(4,18)]
        poly(p,glass,a,1.3)
        ring(50,45,24,a)
        icon(50,45,a,5)
        text(95,29,'ARCHIVE   /   '+id+'     •     '+['PÔLE CRYO','PÔLE FLUX'][i-2],15,a,True,spacing=1.6)
        text(618,29,'ANNA   /   0'+str(i-1),14,mute,True,'rm')
        if i==2:
            text(95,62,'« La tourelle me suit des yeux. Deux secondes',20)
            text(95,90,'entre chaque tir. Juste assez pour respirer. »',20)
            text(95,122,'Essaie de garder le clic droit enfoncé avant le tir.',16,mute,False)
        else:
            text(95,62,'« Le cœur orange alimente le sas. J’ai renvoyé',20)
            text(95,90,'un tir dedans. Cette fois, la porte a bougé. »',20)
            text(95,122,'Une charge donne un seul tir. En cas d’échec, recommence.',16,mute,False)
paint('Borne',652,164,4,console)
def helpcard(i):
    a=ice if i==0 else green
    box(4,4,700,322,(6,19,32,247),18,a)
    box(24,22,6,49,a)
    if i==0:
        text(48,30,'CONTRECOUP     /     01',14,a,True,spacing=2)
        text(47,60,'Guide du laboratoire',27)
        text(671,49,'Relâche Tab pour fermer',16,mute,False,'rm')
        for j,(key,label) in enumerate([('CLIC DROIT','Maintiens face à la tourelle pour capter un tir.'),('CLIC GAUCHE','Vise le cœur orange et renvoie la charge.'),('E','Maintiens près d’une borne latérale pour la lire.')]):
            y=116+j*55
            box(42,y-17,140,36,'#173448',6)
            text(112,y,key,16,a,True,'mm')
            text(202,y,label,19)
        path([(43,263),(665,263)],steel,1)
        text(43,289,'Les archives sont facultatives. La porte s’ouvre quand le cœur passe au vert.',17,mute,False)
    else:
        icon(59,50,a,4)
        text(93,49,'LABORATOIRE    01     /     CONTRECOUP',16,a,True,spacing=2)
        for j in range(3):box(560+j*36,45,29,6,a)
        text(45,115,'Transfert réussi',43)
        text(47,170,'Tu as alimenté le sas avec le tir de la tourelle.',22)
        path([(45,214),(659,214)],steel,1)
        icon(61,251,a,5)
        text(94,249,['Aucune archive lue','Une archive sur deux','Les deux archives sont réunies'][i-1],20,a)
        text(46,292,'Tu peux retourner aux bornes latérales.' if i<3 else 'Message d’Anna déchiffré  •  « Il y a quelqu’un de l’autre côté. »',18,mute,False)
paint('Guide',708,330,4,helpcard)
def terminal(i):
    a=[ice,hot,green,green][i]
    box(4,4,151,35,glass,7,a)
    poly([(71,39),(79,48),(87,39)],a)
    icon(26,22,a,5 if i<2 else 4)
    text(93,21,'Archive '+('B' if i%2 else 'A'),17,white,True,'mm')
paint('ArchivePin',160,52,4,terminal)
