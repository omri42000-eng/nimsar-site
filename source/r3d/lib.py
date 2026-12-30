import bpy,math,random,sys,time
from mathutils import Vector,noise
from shapely.geometry import Polygon,Point,box as sbox
from shapely.ops import unary_union
from shapely import affinity
T='/home/claude/site/r3d/tex/'
G=(0.0,0.100,0.050);Y=(1.0,.565,.010);INK=(.007,.015,.012)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'
    s.view_settings.view_transform='Khronos PBR Neutral'
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; return s
def link(o): bpy.context.scene.collection.objects.link(o); return o
def mat(name,col=(.5,.5,.5),rough=.5,metal=0,coat=0,img=None,spec=.5,alpha=False,emit=0,bump=None,uvscale=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=next(x for x in n if x.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Coat Weight'].default_value=coat; b.inputs['Specular IOR Level'].default_value=spec
    if img:
        t=n.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(T+img,check_existing=True); l.new(t.outputs['Color'],b.inputs['Base Color'])
        if uvscale:
            c=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(uvscale,)*3; l.new(c.outputs['UV'],mp.inputs['Vector']); l.new(mp.outputs['Vector'],t.inputs['Vector'])
        if alpha: l.new(t.outputs['Alpha'],b.inputs['Alpha'])
        if emit: l.new(t.outputs['Color'],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=emit
    if bump:
        sc,st=bump; c=n.new('ShaderNodeTexCoord'); no=n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=sc; no.inputs['Detail'].default_value=6; bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=st; bp.inputs['Distance'].default_value=.002
        l.new(c.outputs['Object'],no.inputs['Vector']); l.new(no.outputs[0],bp.inputs['Height']); l.new(bp.outputs['Normal'],b.inputs['Normal'])
    return m
def mesh(name,v,f,m=None,uv=None,smooth=False):
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.update()
    if uv:
        u=me.uv_layers.new()
        for p in me.polygons:
            for li,vi in zip(p.loop_indices,p.vertices): u.data[li].uv=uv[vi]
    if smooth:
        for p in me.polygons: p.use_smooth=True
    o=link(bpy.data.objects.new(name,me)); m and me.materials.append(m); return o
def plane(w,h,m,loc=(0,0,0),rot=(0,0,0),parent=None):
    o=mesh('pl',[(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[(0,1,2,3)],m,[(0,0),(1,0),(1,1),(0,1)]); o.location=loc;o.rotation_euler=rot;o.parent=parent; return o
def rbox(w,d,h,m,r=.004,seg=4,loc=(0,0,0),rot=0,parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.scale=(w,d,h); bpy.ops.object.transform_apply(scale=True); o.data.transform(__import__('mathutils').Matrix.Translation((0,0,h/2)))
    b=o.modifiers.new('b','BEVEL'); b.width=r;b.segments=seg; b.limit_method='NONE'
    for p in o.data.polygons:p.use_smooth=True
    o.data.materials.append(m); o.location=loc;o.rotation_euler=(0,0,rot);o.parent=parent; return o
def poly(P,h,bev,m,loc=(0,0,0),rot=(0,0,0),parent=None,seg=3):
    c=bpy.data.curves.new('p','CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=h/2-bev; c.bevel_depth=bev; c.bevel_resolution=seg; c.offset=-bev
    for q in getattr(P,'geoms',[P]):
        for r in [q.exterior,*q.interiors]:
            pts=list(r.coords)[:-1]; s=c.splines.new('POLY'); s.points.add(len(pts)-1); s.use_cyclic_u=True
            for i,p in enumerate(pts): s.points[i].co=(p[0],p[1],0,1)
    o=link(bpy.data.objects.new('p',c)); c.materials.append(m); o.location=loc;o.rotation_euler=rot;o.parent=parent; return o
def tube(pts,r,m,parent=None,cyc=False,loc=(0,0,0)):
    c=bpy.data.curves.new('t','CURVE'); c.dimensions='3D'; c.bevel_depth=r;c.bevel_resolution=4;c.resolution_u=8; s=c.splines.new('NURBS'); s.points.add(len(pts)-1); s.order_u=4;s.use_endpoint_u=not cyc;s.use_cyclic_u=cyc
    for i,p in enumerate(pts): s.points[i].co=(*p,1)
    o=link(bpy.data.objects.new('t',c)); c.materials.append(m); o.parent=parent;o.location=loc; return o
def lathe(prof,m,n=64,**k):
    v=[];f=[]
    for i in range(n):
        a=2*math.pi*i/n
        for r,z in prof: v.append((r*math.cos(a),r*math.sin(a),z))
    L=len(prof)
    for i in range(n):
        for j in range(L-1): a=i*L+j;b=((i+1)%n)*L+j; f.append((a,b,b+1,a+1))
    o=mesh('la',v,f,m,smooth=True)
    for kk,vv in k.items(): setattr(o,kk,vv)
    return o
def empty(loc=(0,0,0),rot=(0,0,0),s=1): o=link(bpy.data.objects.new('e',None)); o.location=loc;o.rotation_euler=rot;o.scale=(s,)*3; return o
M={}
def mats():
    M.clear(); M.update(
     card=mat('card',img='card.png',rough=.82,bump=(260,.12)), kraft=mat('kraft',img='kraft.png',rough=.78,bump=(180,.25)), label=mat('label',img='label.png',rough=.42), tape=mat('tape',(.46,.27,.11),.22,coat=.5),
     ink=mat('ink',(.012,.013,.014),.35), black=mat('black',(.006,.006,.007),.12,coat=.6), alu=mat('alu',(.42,.44,.46),.33,1), dark=mat('dark',(.05,.052,.056),.38,.85), slate=mat('slate',(.20,.21,.225),.42,.55), steel=mat('steel',(.55,.56,.58),.24,1,bump=(500,.05)), brass=mat('brass',(.78,.55,.22),.26,1), gold=mat('gold',(.90,.62,.22),.18,1),
     yel=mat('yel',Y,.4,coat=.3), grn=mat('grn',G,.42,coat=.3), red=mat('red',(.32,.03,.02),.5), str=mat('str',(.42,.05,.03),.8), paper=mat('paper',(.86,.86,.84),.75), contract=mat('contract',img='contract.png',rough=.7), white=mat('white',(.85,.86,.85),.5))
def carton(w,d,h,loc=(0,0,0),rot=0,label=True,tape=True,lab=.42,lpos=(.18,-.12),front=False):
    e=empty(loc,(0,0,rot)); rbox(w,d,h,M['card'],.004,3,parent=e)
    plane(w*.998,.0016,M['ink'],(0,0,h+.0003),parent=e)
    if tape:
        plane(w*.996,.05,M['tape'],(0,0,h+.0006),parent=e)
        for s in(-1,1): plane(.0,.0,M['tape'],parent=e) if 0 else plane(.07,.05,M['tape'],(s*(w/2+.0005),0,h-.035),(math.pi/2,0,s*math.pi/2) if 0 else (0,s*math.pi/2,0),parent=e)
    if label: L=min(w,d)*lab*1.5; plane(L,L*2/3,M['label'],(w*lpos[0],d*lpos[1]-0.0,h+.0011),(0,0,0),parent=e)
    if front: L=min(w,h*1.4)*.6; plane(L,L*2/3,M['label'],(w*.12,-d/2-.0009,h*.5),(math.pi/2,0,0),parent=e)
    return e
def envelope(w=.33,h=.24,loc=(0,0,0),rot=0,th=.011,label=True,tie=True,seed=1):
    e=empty(loc,(0,0,rot)); nx,ny=70,50; v=[];uv=[];f=[]
    def z(x,y): u,t=x/(w/2),y/(h/2); b=max(0,(1-abs(u)**3.2)*(1-abs(t)**3.2)); return .0008+th*b**.6+ .0016*noise.noise(Vector((x*14+seed,y*14,0)))*b+.0008*noise.noise(Vector((x*40,y*40,seed)))*b
    for j in range(ny+1):
        for i in range(nx+1): x=(i/nx-.5)*w;y=(j/ny-.5)*h; v.append((x,y,z(x,y)));uv.append((i/nx,j/ny*h/w))
    for j in range(ny):
        for i in range(nx): a=j*(nx+1)+i; f.append((a,a+1,a+nx+2,a+nx+1))
    n=len(v); v+= [(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)];uv+=[(0,0)]*4;f.append((n+3,n+2,n+1,n))
    mesh('env',v,f,M['kraft'],uv,True).parent=e
    # flap from the right-hand short side
    fv=[];fu=[];ff=[];N=26
    for i in range(N+1):
        t=i/N;x=w/2-t*w*.30;hw=h/2*(1-.42*t**1.500)-.001
        for j in range(N+1): y=(j/N*2-1)*hw;fv.append((x,y,z(min(x,w/2),y)+.0011+.0012*t));fu.append((.9-t*.3,j/N))
    for i in range(N):
        for j in range(N): a=i*(N+1)+j;ff.append((a,a+1,a+N+2,a+N+1))
    o=mesh('flap',fv,ff,M['kraft'],fu,True);o.parent=e;s=o.modifiers.new('s','SOLIDIFY');s.thickness=.0007;s.offset=1
    if tie:
        x1=w/2-w*.30+.022;x2=x1-.055;zz=[z(x1,0)+.0035,z(x2,0)+.0008]
        for x,q in((x1,zz[0]),(x2,zz[1])):
            lathe([(0,.0016),(.009,.0016),(.0098,.001),(.0098,0),(0,0)],M['red'],parent=e,location=(x,0,q)); lathe([(0,.003),(.0022,.0026),(.003,.0015)],M['brass'],parent=e,location=(x,0,q))
        r=.0068;P=[]
        for k in range(49):
            a=k/48*4*math.pi; s=math.sin(a/2); P.append(((x1+x2)/2+(x1-x2+2*r)/2*math.cos(a/2),r*math.sin(a),(zz[0]+zz[1])/2+(zz[0]-zz[1])/2*math.cos(a/2)+.0016))
        P+= [(x2-.012,-.012,zz[1]),(x2-.03,-.03,z(x2-.03,-.03)+.001),(x2-.045,-.026,z(x2-.045,-.026)+.001)]
        tube(P,.0007,M['str'],parent=e)
    if label: plane(.115,.0767,M['label'],(-w*.24,0,z(-w*.24,0)+.0022),parent=e)
    return e
def laptop(loc,rot,w=.32,d=.222,m='dark'):
    e=empty(loc,(0,0,rot)); P=affinity.scale(sbox(-w/2+.014,-d/2+.014,w/2-.014,d/2-.014).buffer(.014,quad_segs=12),1,1)
    poly(P,.0085,.0016,M[m],(0,0,.0048),parent=e); poly(P,.006,.0016,M[m],(0,0,.0128),parent=e); poly(P.buffer(-.0012),.004,.0004,M['ink'],(0,0,.0092),parent=e); return e
def phone(loc,rot):
    e=empty(loc,(0,0,rot)); P=sbox(-.036+.011,-.075+.011,.036-.011,.075-.011).buffer(.011,quad_segs=12)
    poly(P,.008,.002,M['alu'],(0,0,.004),parent=e); poly(P.buffer(-.0016),.0012,.0004,M['black'],(0,0,.0080),parent=e); return e
def keys(loc,rot,s=1.15):
    e=empty(loc,(0,0,rot),s)
    def key(a,m,sq=False):
        H=Point(0,0).buffer(.0125) if not sq else sbox(-.0095,-.0095,.0095,.0095).buffer(.003); sh=sbox(.008,-.0042,.049,.0042); tip=Polygon([(.049,-.0042),(.054,0),(.049,.0042)])
        K=unary_union([H,sh,tip])
        for i,dp in enumerate((.003,.0045,.002,.004,.003)): x=.021+i*.0062; K=K.difference(Polygon([(x-.003,-.0044),(x,-.0044+dp),(x+.003,-.0044)]))
        K=K.difference(Point(-.006,0).buffer(.0034)); K=affinity.translate(K,.006,0)
        g=empty((-.004,0,0),(0,0,a));g.parent=e; o=poly(K,.0021,.00035,M[m],(0,0,.0012+.0012*key.n),(0,.0+.02*key.n,0),parent=g); 
        poly(affinity.translate(sbox(.012,-.0009,.05,.0009),.006,0),.0023,.0001,M[m],(0,0,.0013+.0012*key.n),parent=g); key.n+=1
    key.n=0; key(-.35,'steel');key(.25,'brass',True);key(.95,'steel',True)
    R=.0135; tube([(-.004-R*.9+R*math.cos(t*math.pi/8),R*math.sin(t*math.pi/8),.004+.001*math.sin(t)) for t in range(16)],.0009,M['steel'],parent=e,cyc=True)
    tg=Polygon([(-.030,-.009),(-.030,.009),(-.078,.009),(-.088,0),(-.078,-.009)]).buffer(.003).difference(Point(-.036,0).buffer(.0028))
    poly(tg,.0035,.0008,M['yel'],(0,0,.0022),(0,0,-.5),parent=e); return e
def disc(loc,rot=(0,0,0),R=.13):
    e=empty(loc,rot); P=Point(0,0).buffer(R,quad_segs=48).difference(Point(0,0).buffer(R*.60,quad_segs=48)); H=[]
    for k in range(18):
        for q in range(3): a=k*math.pi/9+q*.13; r=R*(.70+q*.1); H.append(Point(r*math.cos(a),r*math.sin(a)).buffer(.0032))
    P=P.difference(unary_union(H)); 
    for zz in(.004,.018): poly(P,.006,.0004,M['steel'],(0,0,zz),parent=e)
    for k in range(36): a=k*math.pi/18; o=rbox(R*.36,.004,.008,M['dark'],.0005,1,parent=e,loc=(R*.8*math.cos(a),R*.8*math.sin(a),.007),rot=a)
    hub=Point(0,0).buffer(R*.62,quad_segs=48).difference(Point(0,0).buffer(R*.25,quad_segs=32))
    for k in range(5): a=k*2*math.pi/5; hub=hub.difference(Point(R*.41*math.cos(a),R*.41*math.sin(a)).buffer(.0065))
    poly(hub,.007,.0012,M['dark'],(0,0,.034),parent=e); lathe([(R*.60,.034),(R*.62,.030),(R*.62,.004)],M['dark'],parent=e,location=(0,0,0)); return e
def pen(loc,rot):
    e=empty(loc,rot); lathe([(0,0),(.0045,.001),(.0056,.008),(.006,.03),(.006,.062)],M['black'],parent=e); lathe([(.0066,.062),(.0066,.0655)],M['gold'],parent=e); lathe([(.0064,.0655),(.0066,.09),(.0062,.125),(.005,.133),(0,.135)],M['black'],parent=e); lathe([(0,.1352),(.0032,.1352),(.0034,.133)],M['gold'],parent=e); tube([(.0066,0,.13),(.0092,0,.128),(.0088,0,.1),(.0082,0,.09)],.0011,M['gold'],parent=e)
    poly(Polygon([(-.0032,0),(.0032,0),(.0022,-.012),(0,-.021),(-.0022,-.012)]),.0007,.0002,M['gold'],(0,.002,0),(math.pi/2,0,0),parent=e); return e
def asphalt(size=30,paint=None,wet=0,tint=1):
    m=bpy.data.materials.new('asph'); m.use_nodes=True; t=m.node_tree; n=t.nodes;l=t.links;b=next(x for x in n if x.type=='BSDF_PRINCIPLED'); c=n.new('ShaderNodeTexCoord')
    def N(k,**a):
        o=n.new(k)
        for q,w in a.items():
            if q.startswith('_'): setattr(o,q[1:],w)
            else: o.inputs[q.replace('__',' ')].default_value=w
        return o
    vo=N('ShaderNodeTexVoronoi',Scale=170.);l.new(c.outputs['Object'],vo.inputs['Vector']); v2=N('ShaderNodeTexVoronoi',Scale=95.);l.new(c.outputs['Object'],v2.inputs['Vector'])
    big=N('ShaderNodeTexNoise',Scale=2.2,Detail=5.);l.new(c.outputs['Object'],big.inputs['Vector'])
    r1=N('ShaderNodeValToRGB'); r1.color_ramp.elements[0].color=(.022*tint,.024*tint,.025*tint,1);r1.color_ramp.elements[1].color=(.15*tint,.152*tint,.15*tint,1);r1.color_ramp.elements[0].position=.15
    sep=N('ShaderNodeSeparateColor');l.new(vo.outputs['Color'],sep.inputs[0]);l.new(sep.outputs[0],r1.inputs[0])
    mx=N('ShaderNodeMix',_data_type='RGBA',_blend_type='MULTIPLY');mx.inputs[0].default_value=.7;l.new(r1.outputs[0],mx.inputs[6]);r2=N('ShaderNodeValToRGB');r2.color_ramp.elements[0].color=(.5,.5,.5,1);r2.color_ramp.elements[1].color=(1.250,1.250,1.250,1);r2.color_ramp.elements[0].position=.32;r2.color_ramp.elements[1].position=.68;l.new(big.outputs[0],r2.inputs[0]);l.new(r2.outputs[0],mx.inputs[7]); col=mx.outputs[2]
    mask=None
    if paint: # list of (cx,cy,w,h,color,rot)
        for (cx,cy,w,h,pc,ro) in paint:
            mp=N('ShaderNodeMapping');mp.vector_type='TEXTURE';mp.inputs['Location'].default_value=(cx,cy,0);mp.inputs['Rotation'].default_value=(0,0,ro);l.new(c.outputs['Object'],mp.inputs['Vector']);sx=N('ShaderNodeSeparateXYZ');l.new(mp.outputs[0],sx.inputs[0])
            def lt(o,half):
                a=N('ShaderNodeMath',_operation='ABSOLUTE');l.new(o,a.inputs[0]);d=N('ShaderNodeMath',_operation='LESS_THAN');l.new(a.outputs[0],d.inputs[0]);d.inputs[1].default_value=half;return d.outputs[0]
            q=N('ShaderNodeMath',_operation='MULTIPLY');l.new(lt(sx.outputs[0],w/2),q.inputs[0]);l.new(lt(sx.outputs[1],h/2),q.inputs[1])
            wn=N('ShaderNodeTexNoise',Scale=38.,Detail=9.,Roughness=.72);l.new(c.outputs['Object'],wn.inputs['Vector']);wr=N('ShaderNodeValToRGB');wr.color_ramp.elements[0].position=.36;wr.color_ramp.elements[1].position=.47;l.new(wn.outputs[0],wr.inputs[0])
            k=N('ShaderNodeMath',_operation='MULTIPLY');l.new(q.outputs[0],k.inputs[0]);l.new(wr.outputs[0],k.inputs[1])
            z=N('ShaderNodeMix',_data_type='RGBA');l.new(k.outputs[0],z.inputs[0]);l.new(col,z.inputs[6]);z.inputs[7].default_value=(*pc,1);col=z.outputs[2]
    l.new(col,b.inputs['Base Color']); b.inputs['Roughness'].default_value=.82-wet
    bp=N('ShaderNodeBump',Strength=.75,Distance=.003);l.new(vo.outputs['Distance'],bp.inputs['Height']);bp.invert=True;b2=N('ShaderNodeBump',Strength=.4,Distance=.004);b2.invert=True;l.new(v2.outputs['Distance'],b2.inputs['Height']);l.new(b2.outputs[0],bp.inputs['Normal']);l.new(bp.outputs[0],b.inputs['Normal'])
    return plane(size,size,m)
def sky(sun_el=30,sun_rot=120,strength=.12,sun=1.0,size=1.2):
    w=bpy.context.scene.world.node_tree; bg=next(x for x in w.nodes if x.type=='BACKGROUND'); s=w.nodes.new('ShaderNodeTexSky'); 
    try: s.sky_type='MULTIPLE_SCATTERING'
    except Exception as x: print(x)
    s.sun_elevation=math.radians(sun_el);s.sun_rotation=math.radians(sun_rot);s.sun_intensity=sun;s.sun_size=math.radians(size); w.links.new(s.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=strength; return s
def cam(loc,target,lens=50,fstop=None,focus=None,shift=(0,0)):
    c=bpy.data.cameras.new('c');o=link(bpy.data.objects.new('c',c));o.location=loc;d=Vector(target)-Vector(loc);o.rotation_euler=d.to_track_quat('-Z','Y').to_euler();c.lens=lens;c.shift_x,c.shift_y=shift
    if fstop: c.dof.use_dof=True;c.dof.aperture_fstop=fstop;c.dof.focus_distance=(Vector(focus or target)-Vector(loc)).length
    bpy.context.scene.camera=o;return o
def area(loc,target,size,power,col=(1,1,1)):
    d=bpy.data.lights.new('a','AREA');d.energy=power;d.size=size;d.color=col;o=link(bpy.data.objects.new('a',d));o.location=loc;o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return o
def render(out,w,h,samples=96,scale=1.0,exposure=0):
    s=bpy.context.scene;s.render.resolution_x=int(w*scale);s.render.resolution_y=int(h*scale);s.render.resolution_percentage=100;s.cycles.samples=samples;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.02;s.view_settings.exposure=exposure;s.render.image_settings.file_format='PNG';s.render.filepath=out;s.cycles.max_bounces=6
    t=time.time();bpy.ops.render.render(write_still=True);print('RENDERED',out,round(time.time()-t,1),'s')
