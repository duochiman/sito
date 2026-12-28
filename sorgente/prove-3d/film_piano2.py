# «Dentro il pianoforte», seconda versione: rame avvolto davvero intorno all'acciaio, telaio in vernice metallizzata, nome lucidato con il profilo nero, feltro rosso.
import sys,time,os,json; sys.path.insert(0,'/home/claude/cinema'); from pianoforte import *
import numpy as np
w,h,c,dest,N=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4],int(sys.argv[5]); quali=[int(x) for x in sys.argv[6].split(',')] if len(sys.argv)>6 else range(N)
liscio=lambda a,b,x:(lambda t:t*t*(3-2*t))(max(0,min(1,(x-a)/(b-a)))); dolce=lambda a,b,x:(lambda t:t*t*t*(t*(t*6-15)+10))(max(0,min(1,(x-a)/(b-a)))); mis=lambda a,b,t:tuple(p+(q-p)*t for p,q in zip(a,b))
pulisci(); M,G=scena(); sc=bpy.context.scene
# --- telaio: vernice bronzo metallizzata, scagliette finissime sotto il trasparente
def nodo(t,tipo,**k):
    x=t.nodes.new(tipo)
    for a,v in k.items(): setattr(x,a,v)
    return x
def vernice(nome,col,rug,scaglie,coat=.55):
    m,t,b=mat(nome,col,.96,rug,coat=coat,coatr=.07); c_=nodo(t,'ShaderNodeTexCoord'); v=nodo(t,'ShaderNodeTexVoronoi',feature='F1'); v.inputs['Scale'].default_value=2600; t.links.new(c_.outputs['Object'],v.inputs['Vector'])
    s=nodo(t,'ShaderNodeVectorMath',operation='SUBTRACT'); s.inputs[1].default_value=(.5,.5,.5); t.links.new(v.outputs['Color'],s.inputs[0]); k=nodo(t,'ShaderNodeVectorMath',operation='SCALE'); k.inputs['Scale'].default_value=scaglie; t.links.new(s.outputs[0],k.inputs[0]); g=nodo(t,'ShaderNodeNewGeometry'); a=nodo(t,'ShaderNodeVectorMath',operation='ADD'); t.links.new(g.outputs['Normal'],a.inputs[0]); t.links.new(k.outputs[0],a.inputs[1]); n=nodo(t,'ShaderNodeVectorMath',operation='NORMALIZE'); t.links.new(a.outputs[0],n.inputs[0])
    r=nodo(t,'ShaderNodeTexNoise'); r.inputs['Scale'].default_value=55; r.inputs['Detail'].default_value=3; t.links.new(c_.outputs['Object'],r.inputs['Vector']); u=nodo(t,'ShaderNodeBump'); u.inputs['Strength'].default_value=.10; u.inputs['Distance'].default_value=.0010; t.links.new(r.outputs['Fac'],u.inputs['Height']); t.links.new(n.outputs[0],u.inputs['Normal']); t.links.new(u.outputs['Normal'],b.inputs['Normal'])
    u2=nodo(t,'ShaderNodeBump'); u2.inputs['Strength'].default_value=.06; u2.inputs['Distance'].default_value=.0010; t.links.new(r.outputs['Fac'],u2.inputs['Height']); t.links.new(u2.outputs['Normal'],b.inputs['Coat Normal']); return m
tel=vernice('bronzo',(.33,.175,.036),.37,.20,.22); nuovo={M['oro'].name:tel}
nome=None
for o in list(sc.objects):
    if o.type in ('CURVE','FONT') and o.data.materials and o.data.materials[0]==M['oro']:
        if o.type=='FONT': nome=o
        else: o.data.materials[0]=tel
# --- nome: oro lucidato in alto, profilo nero dipinto intorno, come sui telai veri
luc=mat('lucido',(1.0,.70,.30),1,.115,coat=.5,coatr=.03)[0]; rilievo(luc.node_tree,luc.node_tree.nodes['Principled BSDF'],240,.03,.0003,3,.6); nome.data.materials[0]=luc; nome.data.bevel_depth=.045*S; nome.data.extrude=.24*S
nero=mat('profilo',(.012,.009,.007),0,.30,coat=.6,coatr=.12)[0]; pf=nome.copy(); pf.data=nome.data.copy(); pf.data.materials[0]=nero; pf.data.offset=.115*S; pf.data.extrude=.045*S; pf.data.bevel_depth=.02*S; pf.location.z=(-.0)*S; sc.collection.objects.link(pf)
# --- striscia di feltro rosso sotto le corde, lungo il bordo del telaio
fe=[(x,-7.35+(x+20)*.0125-.0,.30) for x in range(-46,61,2)]; vs=[];fs=[]
for i,(x,y,z) in enumerate(fe):
    for dy,dz in ((-.85,-.12),(-.80,.12),(-.55,.20),(0,.23),(.55,.20),(.80,.12),(.85,-.12)): vs.append((x*S,(y+dy)*S,(z+dz+.5)*S))
for i in range(len(fe)-1):
    for j in range(6): a=i*7+j; fs.append((a,a+7,a+8,a+1))
fr,tf,bf=mat('panno',(.17,.0035,.009),0,.95,sheen=.35,sheenr=.5,spec=.05); bf.inputs['Sheen Tint'].default_value=(1,.10,.12,1); rilievo(tf,bf,900,.8,.0012,4,.75); me=bpy.data.meshes.new('feltro'); me.from_pydata(vs,[],fs); me.update(); [setattr(f,'use_smooth',True) for f in me.polygons]; aggiungi(bpy.data.objects.new('feltro',me),fr)
# --- corde basse: anima d'acciaio e filo di rame avvolto davvero
ram,t,b=mat('filo di rame',(.86,.40,.19),1,.17,coat=.12,coatr=.1); rilievo(t,b,420,.10,.0002,4,.6,varia=(.13,.27)); anima=mat('anima',(.70,.68,.64),1,.18)[0]
def elica(o,r,x0=-34,x1=33):
    L=o.data.splines[0].points[1].co[0]/S; a=o.matrix_world.copy() if False else None; dx=o.data.splines[0]; rf=.040+.055*r; pa=rf*2.02; ini,fin=26.,L-30.; n=int((fin-ini)/pa); k=11; ii=np.arange(n*k+1); ang=ii/k*2*math.pi; X=ini+ii/k*pa; rc=r-rf; P=np.c_[X,rc*np.cos(ang),rc*np.sin(ang)]
    cu=bpy.data.curves.new('elica','CURVE'); cu.dimensions='3D'; cu.bevel_depth=rf*S; cu.bevel_resolution=2; cu.resolution_u=1; s=cu.splines.new('POLY'); s.points.add(len(P)-1); co=np.c_[P*S,np.ones(len(P))]; s.points.foreach_set('co',co.ravel().astype(np.float32)); s.use_smooth=True; q=aggiungi(bpy.data.objects.new('elica',cu),ram); q.location=o.location; q.rotation_euler=o.rotation_euler; o.data.bevel_depth=(r-rf*1.9)*S; o.data.materials[0]=anima; return q,P
VIBRA=[]
dav=G['davanti']
for j,o in enumerate(dav[:20]):
    r=o.data.bevel_depth/S; q,P=elica(o,r)
    if j in (4,5,8,9):
        q.shape_key_add(name='b'); s=q.shape_key_add(name='v'); L=o.data.splines[0].points[1].co[0]/S; co=P.copy(); co[:,2]+=.30*np.sin(np.pi*P[:,0]/L); s.data.foreach_set('co',(co*S).ravel().astype(np.float32)); VIBRA.append((q,(j-4)//4))
        k=o.data.splines[0]; k.points.add(38)
        for i in range(40): k.points[i].co=(L*S*i/39,0,0,1); k.points[i].radius=1
        o.shape_key_add(name='b'); s=o.shape_key_add(name='v')
        for i in range(40): s.data[i].co=V((L*S*i/39,0,.30*S*math.sin(math.pi*i/39)))
        VIBRA.append((o,(j-4)//4))
# --- luci
ch=luce('chiave',(-60,74,40),(0,2,0),(56,7),2.3,(1,.79,.52)); luce('lama',(46,58,34),(6,0,0),(34,3),.8,(1,.86,.66)); luce('bordo',(80,20,20),(10,20,3),(26,8),1.2,(1,.66,.38)); lc=luce('corde',(120,-34,34),(-6,-14,1),(60,16),3.6,(1,.84,.62)); luce('sotto',(-30,-60,26),(-4,-18,-6),(40,14),.7,(1,.62,.34)); nm=luce('nome',(0,64,46),(0,2,0),(9,9),1.2,(1,.88,.68))
# un pannello morbido che si specchia solo nel nome, dalla parte opposta alla macchina: alla fine tutte le lettere sono accese
sn=bpy.data.collections.new('solo nome'); sc.collection.children.link(sn); sn.objects.link(nome); rn=luce('specchio del nome',(9,58,40),(0,2,0),(92,34),1.0,(1,.84,.56)); rn.light_linking.receiver_collection=sn
# pannelli con il bordo sfumato: nel metallo si vedono sfumature morbide, non rettangoli
def sfuma(o,k=2.2):
    l=o.data; l.use_nodes=True; t=l.node_tree; n=t.nodes; em=next(x for x in n if x.type=='EMISSION'); g=n.new('ShaderNodeNewGeometry'); s=n.new('ShaderNodeSeparateXYZ'); t.links.new(g.outputs['Parametric'],s.inputs[0]); f=[]
    for c in 'XY':
        a=n.new('ShaderNodeMath'); a.operation='MULTIPLY_ADD'; a.inputs[1].default_value=2; a.inputs[2].default_value=-1; t.links.new(s.outputs[c],a.inputs[0]); q=n.new('ShaderNodeMath'); q.operation='MULTIPLY'; t.links.new(a.outputs[0],q.inputs[0]); t.links.new(a.outputs[0],q.inputs[1]); u=n.new('ShaderNodeMath'); u.operation='SUBTRACT'; u.use_clamp=True; u.inputs[0].default_value=1; t.links.new(q.outputs[0],u.inputs[1]); f.append(u)
    m=n.new('ShaderNodeMath'); m.operation='MULTIPLY'; t.links.new(f[0].outputs[0],m.inputs[0]); t.links.new(f[1].outputs[0],m.inputs[1]); z=n.new('ShaderNodeMath'); z.operation='MULTIPLY'; z.inputs[1].default_value=k; t.links.new(m.outputs[0],z.inputs[0]); t.links.new(z.outputs[0],em.inputs['Strength'])
nm.data.size=26*S; nm.data.size_y=15*S; ch.data.size=70*S; ch.data.size_y=12*S
for o in (ch,nm,lc,rn): sfuma(o)
cam=camera((-30,-20,6),(0,0,0),50,(0,0,0),4)
sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=1.0; sc.render.motion_blur_position='CENTER'; sc.frame_start=0; sc.frame_end=N
mira=lambda o,m: setattr(o,'rotation_euler',(V(m)*S-o.location).to_track_quat('-Z','Y').to_euler())
VERTI=dict(p0=(-29,-18,6),m0=(-10,-13.6,1.2),f0=(-16,-15,1.6),l0=56,r0=0,p1=(-6,-34,33),m1=(0,-1.5,.2),p2=(-3.4,-36,36),m2=(0,-1.2,.2),f1=(-.4,2,.3),l1=38.5,r1=.03)
for f in quali:
    x=f/(N-1); sc.frame_set(f); e=dolce(0,.80,x); g=dolce(.55,1,x)
    p=mis(mis((-22.5,-21.3,5.2),(-12.4,-21.6,13.0),e),(-7.2,-22.6,16.4),g); m=mis(mis((-10.6,-12.2,1.4),(-1.2,2.2,.3),liscio(.04,.70,x)),(-.1,1.7,.2),g); fu=mis((-14.0,-15.2,1.6),(-.6,2.0,.3),liscio(.18,.60,x))
    cam.data.lens=mis((50,),(40.5,),e)[0]-1.5*g; cam.data.dof.aperture_fstop=mis((5.6,),(3.4,),e)[0]+.8*g; punta(cam,p,m,fu,-.03+.02*e+.012*g)
    if os.environ.get('VERT'):   # verticale per i telefoni: le corde salgono verso chi legge, poi il nome a tutta larghezza
        K=json.loads(os.environ['VERT']) if os.environ['VERT'][0]=='{' else VERTI
        p=mis(mis(K['p0'],K['p1'],e),K['p2'],g); m=mis(mis(K['m0'],K['m1'],liscio(.04,.70,x)),K['m2'],g); fu=mis(K['f0'],K['f1'],liscio(.18,.60,x)); cam.data.lens=mis((K['l0'],),(K['l1'],),e)[0]; cam.data.dof.aperture_fstop=mis((5.0,),(3.6,),e)[0]+.8*g; punta(cam,p,m,fu,mis((K['r0'],),(K['r1'],),e)[0])
    rn.data.energy=float(os.environ.get('RN','.9'))*liscio(.42,.92,x); d_=V(m)-V(p); dn=V((0,2,0))-V(p); q_=V((0,2,0))+V((dn.x,dn.y,-dn.z)).normalized()*62; rn.location=q_*S; mira(rn,(0,2,0))
    ch.data.energy=2.3*(1-.52*liscio(.52,.95,x));
    ch.location=V((-104+72*liscio(.10,1,x),74,40))*S; mira(ch,(0,2,0)); nm.location=V((-34+58*liscio(.52,1,x),60,48))*S; mira(nm,(-14+27*liscio(.52,1,x),2,0)); nm.data.energy=1.5*liscio(.46,.66,x)*(1-.35*liscio(.75,1,x)); lc.data.energy=3.6-1.3*e
    for o,j in VIBRA:
        a=max(0,1-(x-.05-.10*j)/.58)**2 if x>.05+.10*j else 0; kb=o.data.shape_keys.key_blocks['v']
        if kb.id_data.animation_data: kb.keyframe_delete('value')
        for df,v in ((-.5,1),(.5,-1)): kb.value=a*v; kb.keyframe_insert('value',frame=f+df)
    t0=time.time(); resa(w,h,c,dest%f); s_=sc.cycles; s_.max_bounces=4; s_.diffuse_bounces=2; s_.glossy_bounces=3; s_.denoising_quality='BALANCED'; s_.adaptive_threshold=float(os.environ.get('SOGLIA','.03')); sc.render.use_motion_blur=True; bpy.ops.render.render(write_still=True); print('TEMPO',f,round(time.time()-t0,1),flush=True)
