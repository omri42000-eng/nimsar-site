import sys;sys.path.insert(0,'/home/claude/site/r3d')
from lib import *
sc=float(sys.argv[1]);sm=int(sys.argv[2])
WHT=(.74,.75,.72);YP=(.90,.42,.003)
def stage(paint): reset();mats();asphalt(12,paint,tint=.8);sky(25,-55,.062)
def moto():
    B=.95;L=.055;stage([(0,-B/2,B+L,L,YP,0),(0,B/2,B+L,L,YP,0),(-B/2,0,L,B,YP,0),(B/2,0,L,B,YP,0)])
    envelope(.33,.24,(.17,.20,0),.16); laptop((-.20,.17,0),-.12,m='slate'); carton(.25,.19,.12,(-.20,-.20,0),.22,lab=.5,lpos=(.12,-.17)); keys((.07,-.30,0),2.4,1.5); phone((.30,-.14,0),-.35)
    cam((.05,-1.250,2.35),(.0,.12,0),56)
def van():
    B=2.0;L=.09;stage([(0,-B/2,B+L,L,WHT,0),(0,B/2,B+L,L,WHT,0),(-B/2,0,L,B,WHT,0),(B/2,0,L,B,WHT,0)])
    carton(.60,.45,.42,(-.42,.42,0),.06,label=False); carton(.50,.38,.32,(-.45,.43,.421),-.14,lab=.4); carton(.56,.42,.36,(.32,.46,0),-.08,lab=.4); carton(.42,.32,.24,(.22,-.12,0),.3,lab=.42);carton(.36,.26,.20,(-.38,-.20,0),-.2,lab=.45); disc((.62,-.52,.002),(0,0,.2),.17); disc((.30,-.62,.002),(0,0,.9),.17)
    e=empty((-.42,-.62,0),(0,0,.5)) ; envelope(.40,.30,(-.42,-.62,0),.35)
    cam((.1,-2.70,4.75),(.0,.2,0),56)
moto();render('moto.png',1080,1350,sm,sc);van();render('van.png',1080,1350,sm,sc)
