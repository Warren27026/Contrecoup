# ContreCoup | Laboratory 01 | Blender 5.x
# Rebuild with blender -b --factory-startup --python Build_Lab01.py -- <output_directory>
# UE space in cm, local panels use right/up/outward coordinates.
import bpy,sys,math,pathlib,json
from math import sin,cos,pi,tau,atan2,hypot
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.unit_settings.system='METRIC'
out=pathlib.Path(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv else pathlib.Path(__file__).parent
out.mkdir(exist_ok=True,parents=True)
colors={'Floor':(.093,.131,.176),'Alloy':(.241,.334,.39),'Ivory':(.53,.621,.665),'Slate':(.041,.078,.115),'Carbon':(.012,.024,.039),'Snow':(2.7,3.8,4.6),'Flux':(.022,1.21,2.4),'Guide':(2.3,.33,.024),'Screen':(.008,.137,.24),'HullBlue':(.071,.145,.228),'Copper':(.93,.168,.021),'Gunmetal':(.019,.032,.049),'Porcelain':(.72,.79,.8)}
for name,c in colors.items():
    ma=bpy.data.materials.new(name)
    ma.use_nodes=True
    ma.diffuse_color=tuple(min(1,j) for j in c)+(1,)
    p=ma.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=ma.diffuse_color
    if name in ['Snow','Flux','Guide','Screen']:
        p.inputs['Emission Color'].default_value=(*c,1)
        p.inputs['Emission Strength'].default_value=1.5
    else:
        p.inputs['Metallic'].default_value=.32
        p.inputs['Roughness'].default_value=.42
S='Slate';C='Carbon';I='Ivory';G='Gunmetal';H='HullBlue';A='Alloy';W='Snow';B='Flux';T='Screen';O='Copper';E='Guide';F='Floor'
allparts={}
class Section:
    def __init__(self,name):
        self.name='SM_Lab01_'+name
        self.v=[];self.f=[];self.mat=[];self.smooth=[]
        allparts[name]=self
    def vertex(self,co):
        x,y,z=co
        self.v.append((x*.01,-y*.01,z*.01))
        return len(self.v)-1
    def face(self,ids,m,s=False):
        self.f.append(tuple(ids));self.mat.append(m);self.smooth.append(s)
    def finish(self):
        mesh=bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.v,[],self.f)
        names=[m for m in colors if m in self.mat]
        for n in names: mesh.materials.append(bpy.data.materials[n])
        for f,n,s in zip(mesh.polygons,self.mat,self.smooth):
            f.material_index=names.index(n);f.use_smooth=s
        mesh.validate();mesh.update()
        # Metric, per-face projections for brushed metal and painted parts.
        # These tile by design. Lighting is dynamic in ContreCoup.
        uv=mesh.uv_layers.new(name='Surface')
        for f in mesh.polygons:
            a=max(range(3),key=lambda j:abs(f.normal[j]))
            sign=1 if f.normal[a]>0 else -1
            u,v=(a+1)%3,(a+2)%3
            for i in f.loop_indices:
                p=mesh.vertices[mesh.loops[i].vertex_index].co
                uv.data[i].uv=(sign*p[u]*.5,p[v]*.5)
        mesh.calc_loop_triangles()
        ob=bpy.data.objects.new(self.name,mesh);sc.collection.objects.link(ob)
        print(self.name,len(mesh.loop_triangles),names,flush=True)
        return ob
class Panel:
    def __init__(self,section,origin,right,up,outward):
        self.s=section
        self.o=Vector(origin);self.u=Vector(right);self.v=Vector(up);self.n=Vector(outward)
        assert self.u.cross(self.v).dot(self.n)<-.999
    def vtx(self,x,y,z):return self.s.vertex(self.o+self.u*x+self.v*y+self.n*z)
    def face(self,idx,m,sm=False):self.s.face(idx,m,sm)
    def poly(self,pts,z,d,m):
        pts=list(pts)
        if sum(x*v-y*u for (x,y),(u,v) in zip(pts,pts[1:]+pts[:1]))<0:pts.reverse()
        l=[self.vtx(x,y,z) for x,y in pts]
        self.face(l,m)
        if d:
            lo=[self.vtx(x,y,z-d) for x,y in pts]
            self.face(lo[::-1],m)
            for i in range(len(l)): self.face([lo[i-1],lo[i],l[i],l[i-1]],m)
    def rect(self,x,y,w,h,z,d,m,c=0,a=0):
        i=w/2;j=h/2;c=min(i*.97,j*.97,c)
        p=[(-i+c,-j),(i-c,-j),(i,-j+c),(i,j-c),(i-c,j),(-i+c,j),(-i,j-c),(-i,-j+c)] if c else [(-i,-j),(i,-j),(i,j),(-i,j)]
        self.poly([(x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a)) for u,v in p],z,d,m)
    def bar(self,p,q,w,z,d,m,cut=0):
        x,y=p;u,v=q
        self.rect((x+u)/2,(y+v)/2,hypot(x-u,y-v),w,z,d,m,cut,atan2(v-y,u-x))
    def ring(self,x,y,ri,ro,z,d,m,n=64,start=0,end=tau):
        full=abs(end-start-tau)<.00001
        count=n if full else n+1
        bands=[]
        for r,l in ([(ro,z),(ri,z),(ri,z-d),(ro,z-d)] if d else [(ro,z),(ri,z)]):
            band=[]
            for i in range(count):
                t=start+(end-start)*i/n
                band.append(self.vtx(x+r*cos(t),y+r*sin(t),l) if r or not i else band[0])
            bands.append(band)
        for k in range(4 if d else 1):
            t=bands[k];b=bands[(k+1)%len(bands)]
            for i in range(n):
                j=(i+1)%count
                face=list(dict.fromkeys([t[i],t[j],b[j],b[i]]))
                if len(face)>2:self.face(face,m,k in [1,3] and n>=12)
        if d and not full:
            self.face([b[0] for b in bands],m)
            self.face([b[-1] for b in reversed(bands)],m)
    def arc(self,x,y,r,w,z,d,m,count,part=.8,offset=0):
        for i in range(count):
            a=offset+i*tau/count; b=pi*part/count
            self.ring(x,y,r-w/2,r+w/2,z,d,m,max(3,int(88/count)),a-b,a+b)
    def radial(self,x,y,rad,t,w,h,z,d,m,c=0):
        self.rect(x+rad*cos(t),y+rad*sin(t),w,h,z,d,m,c,t)
    def text(self,s,x,y,h,z,m,width=None,space=1.08):
        q,fs,ww,hh=glyphs(s,space)
        idx=[self.vtx(x+u*(width/ww if width else h/hh),y+v*h/hh,z) for u,v in q]
        for f in fs:self.face([idx[i] for i in f],m)
    def slots(self,x,y,w,h,z,m,n=6,step=5,ang=0):
        for i in range(n): self.rect(x+(i-(n-1)/2)*step,y,w,h,z,0,m,min(w,h)*.15,ang)
cache={}
def glyphs(s,space):
    if (s,space) not in cache:
        t=bpy.data.curves.new('glyph','FONT')
        t.body=s;t.align_x='CENTER';t.align_y='CENTER';t.resolution_u=4;t.space_character=space
        ob=bpy.data.objects.new('letters',t);sc.collection.objects.link(ob)
        bpy.context.view_layer.update()
        mesh=ob.to_mesh();mesh.calc_loop_triangles()
        vs=[(v.co.x,v.co.y) for v in mesh.vertices];fs=[tuple(f.vertices) for f in mesh.loop_triangles]
        xs,ys=zip(*vs);ox=(min(xs)+max(xs))/2;oy=(min(ys)+max(ys))/2
        cache[(s,space)]=([(x-ox,y-oy) for x,y in vs],fs,max(xs)-min(xs),max(ys)-min(ys))
        ob.to_mesh_clear();bpy.data.objects.remove(ob,do_unlink=True);bpy.data.curves.remove(t)
    return cache[(s,space)]
def deck(s,z=0):return Panel(s,(0,0,z),(0,1,0),(1,0,0),(0,0,1))
def ceil(s,z=610):return Panel(s,(0,0,z),(0,-1,0),(1,0,0),(0,0,-1))
def front(s,x):return Panel(s,(x,0,0),(0,1,0),(0,0,1),(-1,0,0))
def rear(s,x):return Panel(s,(x,0,0),(0,-1,0),(0,0,1),(1,0,0))
def side(s,k,y):return Panel(s,(300,k*y,0),(-k,0,0),(0,0,1),(0,-k,0))
def stripe(p,x,y,w,h,z,m,sign=1):
    p.poly([(x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2+h*.55*sign,y+h/2),(x-w/2+h*.55*sign,y+h/2)],z,0,m)
def target(p,x,y,r,z,m):
    p.ring(x,y,r*.54,r*.91,z,0,m,32)
    p.arc(x,y,r*1.14,r*.15,z,0,m,4,.65,pi/4)
    p.ring(x,y,0,r*.24,z,0,m,20)
def chevron(p,x,y,w,h,z,m):
    for k in (-1,1):
        p.poly([(x,y+h*.5),(x+k*w*.5,y-h*.09),(x+k*w*.5,y-h*.5),(x,y+h*.09)],z,0,m)

# Raised seams and interrupted pinstripes on the test deck. Nothing here carries player collision.
s=Section('Deck')
p=deck(s)
for row in range(-4,8):
    for col in range(-5,5):
        x=col*200+100;y=row*200+100
        mat=F if abs(x)<=500 else S
        if abs(x)==700:mat=H
        if abs(x)==100 and y>=300:mat=A
        p.rect(x,y,198.6,198.6,.39,1.3,mat,6)
        for k in (-1,1):
            p.rect(x+83*k,y+90*k,18,2,.52,0,C)
            if (row+col)%2==0:p.rect(x+83*k,y+90*k,8,.95,.6,0,A)
for k in [-1,1]:
    p.rect(1004*k,354,11,2310,.4,1.3,S)
    p.rect(574*k,350,28,2298,.66,0,C)
    p.rect(574*k,350,18,2298,.74,0,G)
    for i in range(-18,37):
        p.rect(574*k,42*i,14,24,.82,0,S)
        for u in (-6,0,6):p.rect(574*k,42*i+u,11,2,.92,0,C)
    p.rect(539*k,350,4.6,2298,.69,0,I)
    p.rect(525*k,350,9,2298,.7,0,O)
    for x in [-670,-175,310,795,1280]:
        p.rect(552*k,x,8,105,.83,0,B)
    for j in [-1,1]:
        p.rect(138*k,715+j*189,4.5,364,.78,0,S)
    p.rect(125*k,742,7,811,.75,0,I)
    p.rect(113*k,742,2,811,.76,0,H)
    for y in [380,756,1090]:
        p.rect(125*k,y,8,45,.85,0,W)
    for y in range(364,1150,30):p.rect(143*k,y,11 if y%150==64 else 6,1.65,.85,0,S)
    for x in [309*k,782*k]:
        for y in (-601,600):
            p.rect(x,y,76,45,.82,0,G,5)
            p.slots(x,y,4.3,32,.96,S,9,7)
# Landing circle, with openings on the main path
p.ring(0,0,0,294,.75,0,S,96)
p.ring(0,0,0,249,.93,0,H,96)
p.ring(0,0,225,230,1.15,0,A,96)
p.ring(0,0,248,255,1.14,0,C,96)
p.arc(0,0,272,18,1.1,0,F,16,.91,pi/16)
p.arc(0,0,292,4,1.1,0,O,8,.945,pi/8)
p.arc(0,0,253,2.4,1.23,0,B,12,.63,pi/12)
for i in range(96):
    p.radial(0,0,209,tau*i/96,14 if i%4==0 else 6,2.7 if i%4==0 else 1.3,1.23,0,I if i%4==0 else A)
for k in [-1,1]:
    p.rect(k*162,0,5,50,1.11,0,O)
    p.rect(k*150,0,1.6,50,1.11,0,A)
target(p,0,0,62,1.2,I)
p.text('CONTRECOUP',0,-110,16,1.22,I,182,1.3)
for i in range(3):chevron(p,0,126+i*28,70,21,1.23,E if i==2 else I)
for i in range(2):chevron(p,0,375+i*34,74,26,1.12,S)
for i in range(2):chevron(p,0,1045+i*30,74,22,1.12,S)
p.text('S O R T I E',0,983,20,1.08,S,145)
for i in range(20):stripe(p,-116+i*12,1133,6.6,17,1.2,C if i%2 else O)
# Ground circuit between the receiver and the door
for r,y,rad in [(-361,958,80),(-645,1300,103)]:
    p.ring(r,y,0,rad,.87,0,C)
    p.ring(r,y,0,rad-18,1.04,0,H)
    p.arc(r,y,rad-9,6,1.2,0,O,10,.88,pi/10)
    p.arc(r,y,rad-21,2.5,1.21,0,I,4,.83,pi/4)
    for j in range(8):p.radial(r,y,rad-32,j*pi/4,11,4,1.21,0,A)
for x,y in [((-289,958),(-227,958)),((-227,958),(-165,1020)),((-165,1019),(-165,1168))]:
    for w,z,m in [(17,1.26,C),(9,1.36,O),(2.6,1.47,E)]:p.bar(x,y,w,z,0,m)
for k in [-1,1]:
    for i in range(7):stripe(p,684*k,-461+i*36,30,18,.89,A)

# Airlock collar. Keep the centre 280 x 260 free for the original animated gate.
s=Section('Airlock')
p=front(s,1167)
for k in [-1,1]:
    p.rect(229*k,301,88,606,6,9,S,5)
    p.rect(229*k,249,75,428,13,9,I,10)
    p.rect(227*k,296,49,312,15,4,H,5)
    p.rect(223*k,291,31,264,16,2,C,4)
    for i in range(3):p.rect(223*k,207+i*87,8.5,75,17,1,W,2)
    p.rect(229*k,46,87,92,20,20,G,8)
    p.rect(229*k,86,86,11,21,5,O)
    p.rect(228*k,487,75,37,8,2,O,4)
    p.rect(228*k,538,71,55,9,5,H,6)
    p.slots(228*k,538,4,36,9.5,C,7,8,.23)
    p.rect(270*k,278,12,549,18,27,G,3)
    p.rect(177*k,423,25,200,9,15,I,4)
    p.rect(218*k,119,38,27,15,3,G,2)
    p.text('01',218*k,119,15,15.4,W)
    # Reveal onto the side of the door case
    u=Panel(s,(1360,k*270,0),(k,0,0),(0,0,1),(0,k,0))
    for j in range(3):
        g=-128+128*j
        u.rect(g,294,125,578,7,12,H,9)
        u.rect(g,312,117,344,10,5,A,10)
        u.rect(g,120,117,17,10,4,O)
        u.slots(g,67,6,52,9,C,10,10)
        u.rect(g,490,80,3,11,1,B)
    # Path lighting inside the decompression bay
    for j in range(4):
        r=1284+j*86
        ceil(s,308).rect(99*k,r,9,72,3,4,W,1)
p.rect(0,421,344,188,12,23,H,17)
p.rect(0,422,328,169,13,4,C,12)
p.rect(0,453,309,87,15,4,S,8)
p.text('SORTIE',0,456,43,15.6,W,206,1.3)
p.text('S A S    /    0 1',0,365,14,14.2,I)
for k in [-1,1]:
    p.rect(106*k,365,74,3.8,14.3,1,O)
    p.rect(136*k,455,6,54,16,1.4,O)
p.rect(0,566,544,76,24,80,G,12)
p.rect(0,568,521,56,28,12,I,8)
p.rect(0,568,439,25,30,4,H,8)
p.rect(0,568,404,6,31,1,B,1)
# Left bay with large, legible identifier
q=front(s,1426)
for i in range(4):
    x=-895+i*175
    q.rect(x,268,171,534,6,10,H,8)
    q.rect(x,248,168,323,10,6,I,10)
    q.rect(x,456,167,76,10,5,A,8)
    q.rect(x,58,162,28,9,4,C,3)
    q.slots(x,58,4,18,9.45,S,14,10,.4)
    q.rect(x,422,166,13,12,4,O)
q.rect(-644,298,575,190,14,9,H,17)
q.rect(-498,298,274,150,15.5,3,S,8)
q.text('01',-778,302,145,15.1,I,198,1.0)
q.rect(-664,302,5,158,16,1,O)
q.text('LABO',-500,319,56,16.3,W,208,1.2)
q.text('C O N T R E C O U P',-500,255,14,16.4,I,206)
q.rect(-637,512,570,13,14,7,C,4)
q.rect(-637,512,540,6,15,2,W,2)
for k in [-1,1]:
    q.rect(-633+k*313,255,19,475,14,12,G,2)
    q.rect(-633+k*313,256,5,280,15,1,B)
    for i in range(5):stripe(q,-694+k*216+i*24,125,13,25,11,H)
# Field generator and shielding, concentric with the receiver optic
s=Section('Reactor')
q=front(s,1370)
x=620;y=270
q.rect(633,273,696,546,5,13,H,34)
q.rect(x,y,496,490,10,12,I,64)
q.rect(x,y,461,461,13,5,S,91)
for k in [-1,1]:
    q.rect(633+k*296,y,78,486,12,11,G,9)
    q.rect(633+k*296,y,59,437,13,4,H,8)
    for i in range(10):q.rect(633+k*296,y+35*i-157,40,9,14,1,C,2)
    for i in [-1,1]:q.rect(633+k*296,y+206*i,51,7,14,1,B)
for inner,outer,d,col in [(0,218,18,C),(201,214,21,G),(184,200,23,A),(176,182,24,T),(142,168,28,H),(126,140,21,G),(115,124,23,A),(0,108,20,S),(72,99,23,T),(61,85,25,C),(38,60,30,A),(0,39,32,H)]:
    q.ring(x,y,inner,outer,d,d-9,col,80)
q.arc(x,y,178,6,26,2,B,12,.87,pi/12)
q.arc(x,y,149,10,29,1,A,24,.87,pi/24)
q.arc(x,y,102,7,25,3,B,8,.8,pi/8)
q.arc(x,y,64,5,29,4,B,4,.86,pi/4)
for i in range(8):
    a=tau*i/8
    q.radial(x,y,186,a,84,38,35,23,G,6)
    q.radial(x,y,194,a,62,34,37,4,I,5)
    q.radial(x,y,172,a,8,30,38,2,O,1)
    q.radial(x,y,117,a,49,15,32,12,H,3)
for i in range(48):
    q.radial(x,y,91,tau*i/48,12,2,24,0,A if i%4 else B)
q.ring(x,y,14,23,34,3,B,40)
q.ring(x,y,0,10,35,4,T,24)
q.text('F L U X    /    0 1',x,524,12,7,W)

# Ceiling cassette grid, utilities, ring light and long suspended light banks.
s=Section('Ceiling')
p=ceil(s)
for x in range(-900,1000,200):
    for y in range(-700,1600,200):
        p.rect(x,y,196,196,7,9,H if abs(x)<=500 else S,7)
        p.rect(x,y,173,172,8,2,S,14)
for k in [-1,1]:
    # Cable trays and cool white battens
    for i in range(3):
        p.rect(k*(723+22*i),340,14,2290,30-4*i,28,A if i!=1 else O)
    for x in [474,859]:
        p.rect(k*x,332,136,2240,34,32,C,22)
        p.rect(k*x,332,115,2230,39,15,A,20)
        p.rect(k*x,332,96,2216,40,9,H,12)
        for t in range(6):
            y=-582+t*360
            p.rect(k*x,y,83,304,42,6,C,6)
            p.rect(k*x,y,69,288,44,5,W,5)
            p.rect(k*x,y,5,293,46,3,F)
            p.slots(k*x,y+163,5,17,42,C,8,10)
    p.rect(652*k,335,15,2225,37,29,B)
    for i in range(4 if k==-1 else 0):
        y=-627+575*i
        p.rect(0,y,2000,72,54,49,G,3)
        p.rect(0,y,1980,51,60,8,I,4)
        p.rect(0,y,1414,27,62,3,H,5)
        for x in range(-3,4):
            p.rect(x*212,y,175,5,63,2,B,1)
    for x in [315*k]:
        p.rect(x,920,48,1110,39,39,C,12)
        for i in range(16):p.rect(x,462+i*60,40,18,42,3,A,3)
# Halo with interrupted white diffusers, bolt covers and an inner calibration scale
p.ring(0,0,0,373,63,60,C,96)
p.ring(0,0,0,208,69,8,S,80)
p.ring(0,0,342,368,74,16,I,96)
p.ring(0,0,299,334,69,9,H,96)
p.arc(0,0,317,12,70,2,B,16,.91,pi/16)
p.ring(0,0,205,296,73,11,A,96)
p.arc(0,0,255,60,76,6,W,16,.94,pi/16)
p.ring(0,0,178,201,79,18,G,96)
p.arc(0,0,174,6,74,3,O,8,.95,pi/8)
p.arc(0,0,135,56,70,5,F,12,.87,pi/12)
p.ring(0,0,73,90,74,9,B,64)
p.ring(0,0,0,69,80,11,H,48)
for j in range(8):
    a=j*pi/4
    p.radial(0,0,325,a,113,26,82,16,G,5)
    p.radial(0,0,335,a,66,21,84,5,O,4)
    p.radial(0,0,180,a,56,26,84,12,A,5)
    p.radial(0,0,53,a,9,13,81,1,I,1)
# Gallery ribs, ducts and continuous baseboards
s=Section('Shell')
for k in [-1,1]:
    p=side(s,k,1010)
    for j in range(12):
        x=-k*(-1000+j*195)
        p.rect(x,300,192,598,4,8,F,8)
        p.rect(x,263,183,287,8,6,I,12)
        p.rect(x,55,180,90,8,6,S,9)
        p.rect(x,447,183,63,9,6,H,4)
        p.slots(x,447,6,36,9.5,C,13,12,.25)
        p.rect(x,508,190,32,12,8,I)
        p.rect(x,556,178,54,9,6,S,4)
    for z,w,d,m in [(17,34,20,G),(47,7,18,B),(104,10,12,O),(418,11,14,O),(479,11,15,C),(486,4,15.5,B),(580,38,19,H)]:
        p.rect(-k*50,z,2320,w,d,d+2,m)
    for xg in [-708,-557,460,675,1193,1384]:
        x=-k*(xg-300)
        p.rect(x,298,54,596,45,46,G,6)
        p.rect(x,307,45,522,52,10,I,5)
        p.rect(x,258,24,336,55,4,H,5)
        p.rect(x,286,6,220,57,4,W,2)
        p.rect(x,48,53,95,60,16,S,5)
        p.rect(x,414,47,24,57,6,O,2)
        p.rect(x,526,51,110,59,15,H,6)
        # Chamfer between wall and ceiling
        f=front(s,xg+29)
        f.poly([(k*1003,405),(k*1003,606),(k*810,606),(k*810,548),(k*962,405)],58,58,H)
        f.bar((k*976,452),(k*838,584),12,59,2,A)
        f.poly([(k*982,495),(k*982,578),(k*894,578)],60,1,C)
        f=rear(s,xg+29)
        f.poly([(-k*1003,405),(-k*1003,606),(-k*810,606),(-k*810,548),(-k*962,405)],.35,0,H)
        f.bar((-k*976,452),(-k*838,584),12,1,1,A)
    p=front(s,1530)
    p.rect(k*634,574,714,43,20,30,S)
    p.rect(k*634,569,642,6,21,2,B)
    p=rear(s,-800)
    p.rect(k*632,514,728,148,19,32,H,6)
    p.rect(k*632,496,670,8,24,9,W,3)
    p.rect(k*635,570,686,52,29,17,I,6)

# Oscilloscope and circular spectral plots, instrument rails and modular consoles.
def screen(p,x,y,w,z,mode):
    h=w*.52
    def r(u,v,a,b,d,m,c=0):p.rect(x+w*u,y+w*v,w*a,w*b,z+d,.5 if d<=0 else 0,m,w*c)
    p.rect(x,y,w*1.07,h*1.14,z-1,8,G,7)
    r(0,0,1.022,.542,0,H,.025)
    r(0,0,1,.52,.3,C,.021)
    r(0,.202,.948,.064,.47,T)
    r(-.445,.202,.043,.039,.55,B)
    r(.34,.202,.155,.014,.54,B)
    r(.441,.202,.041,.014,.54,E)
    p.text(['IMPULSION','SPECTRE','ANALYSE','FLUX'][mode],x-.21*w,y+.202*w,.030*w,z+.73,W,w*.293,1.15)
    for i in range(10):r(.21+.025*i,-.202,.018,.017,.5,B if i<6 else T)
    for i in range(4):r(.302,.1-i*.069,.312,.031,.45,T)
    for i,a in enumerate((.27,.14,.208,.12)):r(.146+a*.5,.1-i*.069,a,.013,.68,B if i!=2 else E)
    if mode%2==0:
        for i in range(10):r(-.44+.06*i,-.042,.0022,.305,.44,T)
        for i in range(6):r(-.17,-.193+.061*i,.545,.0022,.44,T)
        last=None
        for i in range(55):
            t=i/54
            f=(.034+.092*sin(t*pi)**6)*sin(t*pi*8+.4+mode)*cos(3.*t)
            v=(x+w*(-.44+t*.54),y+w*(-.044+f))
            if last:p.bar(last,v,w*.007,z+.71,0,B)
            last=v
        r(-.184,-.04,.0025,.334,.75,E)
    else:
        u=x-.21*w;v=y-.035*w
        p.ring(u,v,.17*w,.176*w,z+.5,0,T,48)
        p.arc(u,v,.123*w,.013*w,z+.6,0,B,5,.82)
        p.arc(u,v,.091*w,.008*w,z+.6,0,E,3,.78)
        p.ring(u,v,.025*w,.044*w,z+.6,0,W,16)
        for j in range(6):r(.007,.062-j*.039,.043,.012,.51,T if j%2 else B)
s=Section('Instruments')
for k in [-1,1]:
    p=side(s,k,1010)
    # Housings below the worktop and inset station monitors
    base=350*k
    p.rect(base,260,991,262,24,24,H,27)
    p.rect(base,274,959,204,27,9,C,19)
    p.rect(base,402,932,17,47,45,G,3)
    p.rect(base,403,822,7,48,1,W,2)
    for j in range(4):
        x=base-366+j*244
        p.rect(x,51,239,96,142,8,S,6)
        for m0 in [-1,1]:
            q=x+m0*59
            p.rect(q,57,114,72,144,6,I,5)
            p.rect(q,82,69,6,146,3,H,2)
            p.rect(q,42,87,1.7,145,0,S)
            p.rect(q-42,71,7,4,146,2,B if j!=2 else E)
        p.rect(x,261,231,173,35,13,F,11)
        screen(p,x,264,193,44,(j+(k>0))%4)
        p.rect(x,138,196,11,36,13,C,3)
        p.slots(x,138,5,6,37,A,23,8,.2)
        p.rect(x,163,38,38,69,46,G,5)
        p.rect(x,163,23,130,73,9,A,4)
        p.rect(x,154,7,55,74,1,S)
        screen(p,x,164,103,84,(j+2)%4)
        g=deck(s)
        a=300-k*x
        g.rect(k*905,a,41,134,105,4,S,3)
        for l in range(4):
            for m in range(12):
                g.rect(k*(892+8*l),a+9*m-49,6,7,106,1,A if l or m>5 else (B if m==0 else H),.8)
        g.rect(k*924,a-91,74,33,111,8,H,6)
        for l in range(5):g.rect(k*(900+12*l),a-91,6,17,112,2,B if l<2 else G)
    p.rect(base,98,1014,12,155,158,A,3)
    p.rect(base,93,1000,3,155.4,1,W)
    p.rect(base,15,1000,10,148,5,G)
    p.rect(base,15,973,2,149,1,B)
    # Tall coolant stacks, hand wheels, retaining collars
    x=-640*k
    p.rect(x,217,432,435,154,10,G,13)
    p.rect(x,381,420,75,159,9,I,8)
    p.text('CRYO    /    '+('B' if k>0 else 'A'),x,382,32,160,S,254)
    p.rect(x,341,408,8,183,34,W)
    for j in range(3):
        q=x+(j-1)*133
        p.rect(q,188,119,283,162,20,H,16)
        p.rect(q,191,97,253,165,11,C,15)
        u=300-k*q
        g=deck(s)
        for z,r,h,m in [(328,39,267,T),(331,48,32,A),(302,43,9,B),(285,43,12,G),(233,43,6,A),(157,43,6,A),(105,43,14,G),(88,43,9,B),(77,48,32,A),(52,41,13,S)]:
            g.ring(k*844,u,0,r,z,h,m,24)
        p.rect(q,198,21,222,210,9,H,3)
        p.rect(q,188,4,151,211,1,B)
        for sign in (-1,1):
            p.rect(q+sign*48,194,9,277,204,20,F,2)
            p.rect(q+sign*28,192,3,149,196,1,B)
        p.rect(q,187,51,34,214,11,G,4)
        p.text('0'+str(j+1),q,187,17,215,W)
        p.rect(q,26,118,32,209,59,S,5)
        p.slots(q,26,5,14,210,C,11,9)
    for sign in (-1,1):
        p.rect(x+sign*212,214,14,393,198,75,I,5)
        p.rect(x+sign*212,96,15,29,199,3,O)
    p.rect(x,442,446,31,195,205,H,5)
    p.rect(x,441,392,9,196,3,O)

# Rear receiving dock with double shutter, clean-room lockers and diagnostics
s=Section('Dock')
p=rear(s,-800)
p.rect(0,296,687,591,10,14,S,24)
p.rect(0,241,582,488,23,18,I,50)
p.rect(0,212,498,435,31,16,G,43)
p.rect(0,196,454,396,36,11,C,40)
for k in [-1,1]:
    p.rect(k*114,192,223,382,42,10,H,23)
    p.rect(k*104,199,179,311,48,8,F,9)
    p.rect(k*114,318,179,44,51,9,S,8)
    p.rect(k*112,318,164,9,52,2,C,2)
    p.rect(k*194,177,7,177,49,1,O)
    p.rect(k*270,207,16,297,26,6,G,4)
    p.rect(k*270,207,6,275,28,5,B,2)
    p.rect(k*247,42,72,78,37,22,G,8)
    p.rect(k*315,300,38,558,28,24,G,6)
    p.rect(k*315,377,33,213,34,11,A)
    p.rect(k*315,255,36,27,34,8,O)
p.rect(0,544,557,81,18,14,G,4)
p.text('C O N T R E C O U P',0,544,41,20,W,483)
p.text('A C C È S    /    0 1',0,453,19,25,H,274)
p.rect(0,203,139,139,58,18,C,28)
target(p,0,203,47,59,I)
p.rect(0,102,77,5,50,5,E)
for k in [-1,1]:
    p=rear(s,-620)
    x=653*k
    p.rect(x,223,612,445,9,18,S,12)
    p.rect(x,390,578,69,18,20,A,9)
    p.text('S T O C K    /    '+('A' if k<0 else 'B'),x,390,26,19,C,333)
    p.rect(x,350,551,6,20,7,W)
    for j in range(5):
        a=x+114*(j-2)
        p.rect(a,182,109,312,17,14,I,8)
        p.rect(a,262,95,141,19,5,H,5)
        p.rect(a,313,79,18,20,3,C)
        p.slots(a,313,3.8,11,21,S,9,8,.35)
        p.rect(a,228,58,42,20,5,S,5)
        p.text(('%02d'%(j+(1 if k<0 else 6))),a,228,20,21,I)
        p.rect(a,73,83,27,18,3,H,3)
        p.rect(a,151,68,31,18,4,S,3)
        p.rect(a+12,151,27,5,19,3,B if j!=3 else E)
        p.rect(a-21,151,12,20,20,7,G,2)
    p.rect(x,18,593,15,20,23,G)
    side(s,-k,344).rect(-k*1010,217,177,419,3,7,S,10)

objs=[a.finish() for a in allparts.values()]
bpy.ops.object.select_all(action='DESELECT')
for ob in objs:
    ob.select_set(True)
    bpy.context.view_layer.objects.active=ob
    assert 'FINISHED' in bpy.ops.export_scene.fbx(filepath=str(out/(ob.name+'.fbx')),use_selection=True,object_types={'MESH'},apply_unit_scale=True,axis_forward='-Y',axis_up='Z',use_triangles=True,mesh_smooth_type='FACE',bake_anim=False,add_leaf_bones=False)
    ob.select_set(False)
sc.render.engine='BLENDER_EEVEE_NEXT' if bpy.app.version[0]==4 else 'BLENDER_EEVEE'
sc.unit_settings.length_unit='METERS'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'ContreCoup_Lab01.blend'),compress=True)
