"""Deux nappes de bulles sur une tuile de liquide de refroidissement.
Les canaux bleu et vert encodent la luminosité additive des bulles.
"""
from pathlib import Path
import math
import random

import numpy as np
from PIL import Image

def coolant():
    rand=random.Random(9217)
    size=512
    a=np.zeros((size,size,3),dtype=float)
    # Tiny sweeping highlights break up the refraction at the rim.
    rgb=np.array([.21,.85,1.0])
    for i in range(164):
        x,y=rand.randrange(size),rand.randrange(size)
        radius=rand.uniform(2.4,8.35) if i<75 else rand.uniform(1,2.4)
        weight=rand.uniform(.54,1.0)
        b=int(radius*2.6+1)
        yy,xx=np.mgrid[-b:b+1,-b:b+1]
        qx,qy=xx/radius,yy/(radius*rand.uniform(.8,1.18))
        r2=qx*qx+qy*qy
        r=np.sqrt(r2)
        shell=np.exp(-((r-.84)*5)**2)
        gleam=np.exp(-((qx+.36)**2+(qy+.46)**2)*9.)
        shade=.43+.34*qx+.25*qy
        light=np.clip(gleam*.9+shell*shade+np.exp(-2.*r2)*.22,0,1.2)
        a[(yy+y)%size,(xx+x)%size]+=light[...,None]*rgb*weight
    Image.fromarray((np.clip(a,0,1)*255).astype('uint8')).save(Path(__file__).with_name('T_Lab_Cryo.png'))

if __name__=='__main__':
    coolant()
