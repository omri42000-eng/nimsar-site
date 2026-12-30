import sys;sys.path.insert(0,'/home/claude/site/r3d')
from lib import *
sc=float(sys.argv[1]);sm=int(sys.argv[2]);only=sys.argv[3:] 
def st(col,el=34,rot=-50,k=.058,rough=.8): reset();mats();plane(40,40,mat('bg',col,rough,bump=(900,.05)));sky(el,rot,k)
def sheet(loc,rot,m='contract',curl=.012):
    w,h=.21,.297;v=[];uv=[];f=[];n=24
    for j in range(n+1):
        for i in range(n+1): x=i/n;y=j/n; v.append(((x-.5)*w,(y-.5)*h,.0004+curl*max(0,(x+1-y)-1.45)**2*4+.0012*math.sin(y*3+x)));uv.append((x,y))
    for j in range(n):
        for i in range(n): a=j*(n+1)+i;f.append((a,a+1,a+n+2,a+n+1))
    o=mesh('sh',v,f,M[m],uv,True);o.location=loc;o.rotation_euler=(0,0,rot);return o
def law():
    st((.93,.60,.0),36,-58)
    for i in range(5): sheet((.055+.002*i,.045-.001*i,.0008*i),-.20+.012*i,'paper',.004)
    sheet((.062,.045,.0046),-.13); envelope(.33,.24,(-.075,-.075,.002),.30,.012); pen((.155,-.115,.0126),(0,math.pi/2,2.25))
def biz():
    st((.0,.085,.045),36,-52,.075); carton(.46,.36,.30,(-.06,.12,0),.24,lab=.45,front=False); carton(.30,.24,.18,(-.02,.13,.3012),-.12,lab=.5); carton(.26,.20,.14,(.33,-.05,0),-.35,lab=.52)
    disc((-.27,-.21,.0),(0,0,.3),.135); disc((.06,-.27,.0),(0,0,1.1),.135)
def priv():
    st((.70,.79,.745),36,-55,.055); keys((.02,-.035,0),2.62,1.6)
    e=carton(.19,.14,.075,(.0,.095,0),-.16,label=False,tape=False); rb=M['grn']
    for (w,d) in((.0265,.1412),(.1912,.0265)):
        o=rbox(w,d,.0762,rb,.0006,2,parent=e)
    rbox(.034,.03,.0835,rb,.003,3,parent=e)
    for s in(-1,1):
        rib=[(0,.080),(s*.018,.098),(s*.045,.108),(s*.066,.100),(s*.066,.088),(s*.045,.080),(s*.018,.079),(0,.080)]
        from scipy.interpolate import splprep,splev
        import numpy as np
        tck,_=splprep(np.array(rib).T,s=0,per=False);xs,zs=splev(np.linspace(0,1,40),tck);v=[];f=[]
        for i,(x,z) in enumerate(zip(xs,zs)):
            wd=.0125*(.55+.6*math.sin(math.pi*i/39)); v+=[(x,-wd+s*.002,z),(x,wd+s*.002,z)]
            if i: f.append((2*i-2,2*i-1,2*i+1,2*i))
        b=mesh('bow',v,f,rb,smooth=True);b.parent=e;q=b.modifiers.new('s','SOLIDIFY');q.thickness=.0008
        if 0: tube([(0,0,.077),(s*.02,.004,.10),(s*.055,.008,.108),(s*.062,.002,.09),(s*.03,-.003,.079),(0,0,.077)],.0001,rb,parent=e)
S={'law':(law,(.02,-.62,.86),(-.005,.085,0),52),'biz':(biz,(.05,-1.55,1.75),(.05,.24,.1),54),'priv':(priv,(.0,-.40,.52),(.0,.075,0),50)}
OUTS=[('law',1.0,.205,1080,1620),('biz',1.02,.19,1080,1620),('priv',1.02,.20,1080,1620),('law_w',1.2,.21,1500,1620)]
def shoot(k,z,sh,w,h):
    f,c,t,l=S[k.split('_')[0]]; f(); o=cam(c,t,l); o.data.sensor_fit='HORIZONTAL'; o.data.sensor_width=28.8*z; o.data.shift_y=sh/z*(1 if k!='law_w' else .72); render(k+'.png',w,h,sm,sc)
for q in OUTS:
    if not only or q[0] in only: shoot(*q)
