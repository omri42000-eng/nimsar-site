import os
from PIL import Image,ImageEnhance as E
G={'law':(1.32,1.0,1.02),'law_w':(1.32,1.0,1.02),'biz':(1.38,.84,1.10),'priv':(1.12,1.0,1.02),'moto':(1.08,1.06,1.05),'van':(1.08,1.06,1.05),'road_w':(1.10,1.0,1.05),'road_p':(1.10,1.0,1.05)}
def path(n): return next((f for f in(f'r3d/hi/{n}.png',f'r3d/{n}.png') if os.path.exists(f)),None)
def load(n):
    im=Image.open(path(n)).convert('RGB'); s,b,c=G.get(n,(1,1,1))
    return E.Contrast(E.Brightness(E.Color(im).enhance(s)).enhance(b)).enhance(c)
