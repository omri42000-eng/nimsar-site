import sys;sys.path.insert(0,'/home/claude/site/r3d')
from lib import *
sc=float(sys.argv[1]);sm=int(sys.argv[2]);only=sys.argv[3:]
def scene():
    reset();mats();W=(.70,.71,.68);YP=(.9,.42,.003)
    P=[(-3.4,40,.14,240,W,0),(4.1,40,.14,240,YP,0)]+[(.35,y,.13,3.2,W,0) for y in range(0,64,9)]
    P=[(x-.35,y-150,w,h,c,q) for x,y,w,h,c,q in P];a=asphalt(1,P,wet=.18,tint=1.3);a.scale=(1,1,1)
    # road strip as its own mesh, shoulders of gravel and dry grass
    bpy.data.objects.remove(a); m=bpy.data.materials['asph']; plane(9.4,400,m,(.35,150,0)); 
    gr=mat('gravel',(.30,.23,.15),.95,bump=(14,1.0)); plane(600,600,gr,(0,200,-.03))
    # hills
    def hills(y,h,s,col,seed,wd=900):
        n=160;v=[];f=[]
        for i in range(n+1):
            x=(i/n-.5)*wd; z=h*(.35+.65*noise.noise(Vector((x*s+seed,seed,0)))*1.0+.25*noise.noise(Vector((x*s*4,seed*2,0)))); v+=[(x,y,-3),(x,y+60,max(0,z))]
        for i in range(n): f.append((2*i,2*i+2,2*i+3,2*i+1))
        mesh('hill',v,f,mat('h%d'%seed,col,1),smooth=True)
    hills(320,26,.010,(.035,.040,.045),3);hills(520,52,.007,(.075,.075,.090),8,1500)
    # tufts of dry grass on the shoulder
    random.seed(2);g=mat('grass',(.55,.40,.18),.9);v=[];f=[]
    for k in range(5200):
        sd=random.choice((-1,1));x=.35+sd*(4.9+abs(random.gauss(0,3.2)));y=random.uniform(-2,60)**1.0;h=random.uniform(.12,.5)*(1.3 if random.random()<.1 else 1);a=random.random()*6.28;w=.012;dx,dy=random.gauss(0,.13),random.gauss(0,.13);b=len(v)
        v+=[(x-w*math.cos(a),y-w*math.sin(a),-.03),(x+w*math.cos(a),y+w*math.sin(a),-.03),(x+dx,y+dy,h)];f.append((b,b+1,b+2))
    mesh('gr',v,f,g)
    # the sign
    e=empty((X0,Y0,0),(0,0,ROT)); post=mat('post',(.34,.35,.36),.45,.9,bump=(60,.08))
    for x in(-.95,.95): lathe([(.045,-.1),(.045,3.50),(0,3.505)],post,parent=e,location=(x,.07,0))
    BW=3.0;k=BW/236;bd=[(34,0),(236,0),(236,80),(34,80),(0,40)];PP=Polygon([((x-118)*k,(40-y)*k) for x,y in bd]).buffer(-.05).buffer(.05)
    back=mat('back',(.30,.31,.32),.5,.8)
    poly(PP,.03,.004,back,(0,0,3.05),(math.pi/2,0,0),parent=e); plane(BW,BW*80/236,mat('sy',img='sign_y.png',rough=.38,alpha=True,emit=.42),(0,-.0165,3.05),(math.pi/2,0,0),parent=e)
    for i,(im,z) in enumerate((('plate1.png',2.18),('plate2.png',1.62))):
        poly(sbox(-1.13,-.25,1.13,.25).buffer(.03),.03,.004,back,(0,0,z),(math.pi/2,0,0),parent=e); plane(2.32,.5303,mat('pl%d'%i,img=im,rough=.38,alpha=True,emit=.75),(0,-.0165,z),(math.pi/2,0,0),parent=e)
    # tail lights far off, one parcel bike long gone
    r=mat('tl',(1,.05,.02));next(x for x in r.node_tree.nodes if x.type=='BSDF_PRINCIPLED').inputs['Emission Color'].default_value=(1,.04,.01,1);next(x for x in r.node_tree.nodes if x.type=='BSDF_PRINCIPLED').inputs['Emission Strength'].default_value=60
    for x in(1.6,2.7): o=rbox(.22,.02,.07,r,.01,2,loc=(x,58,.75))
    s=sky(2.4,20,.20,.5); area((X0-3,Y0-9,1.0),(X0,Y0,2.6),1.2,60,(1,.9,.74)); area((.3,-3,3.2),(.35,14,0),2.0,1500,(1,.90,.74)); area((-1,30,30),(0,30,0),40,2600,(.55,.68,1))
X0,Y0,ROT=-3.9,9,-.0
if not only or 'p' in only:
    X0,Y0,ROT=-3.7,9.3,.06; scene(); cam((-1.5,-1.6,1.5),(-1.95,9.6,2.75),34); render('road_p.png',1080,1620,sm,sc)
if not only or 'w' in only:
    X0,Y0,ROT=-5.6,8.8,.22; scene(); cam((.7,-1.6,1.55),(-1.0,9,2.05),30); render('road_w.png',2200,1100,sm,sc)
