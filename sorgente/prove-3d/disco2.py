# «Stolen Voices»: dalla luce sui solchi del CD alla copertina. Cartoncino, disco e tavolo di lacca nera in misure reali (cm).
import sys,time,os,math,random; sys.path.insert(0,'/home/claude/cinema'); from pianoforte import *
import numpy as np
D0='/home/claude/cinema/disco2/'
w,h,c,dest,N=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4],int(sys.argv[5]); quali=[int(x) for x in sys.argv[6].split(',')] if len(sys.argv)>6 else range(N)
liscio=lambda a,b,x:(lambda t:t*t*t*(t*(t*6-15)+10))(max(0,min(1,(x-a)/(b-a)))); mis=lambda a,b,t:tuple(p+(q-p)*t for p,q in zip(a,b))
pulisci(); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.shading_system=True; s.world=bpy.data.worlds.new('mondo'); random.seed(3)
def carica_osl(n):
    # il pacchetto pip di Blender non ha «oslquery»: compilo lo script e creo a mano gli ingressi, con gli stessi nomi dei parametri
    from cycles import osl; ok,_p,_r=osl.update_external_script(lambda a,b: print(a,b),n.filepath,None); assert ok
    for tipo,nome in (('NodeSocketVector','Centro'),('NodeSocketVector','Asse'),('NodeSocketFloat','Passo'),('NodeSocketFloat','Ruvido'),('NodeSocketFloat','Forza')): n.inputs.new(tipo,nome,identifier=nome)
    n.inputs['Passo'].default_value=1.6; n.inputs['Ruvido'].default_value=.22; n.inputs['Forza'].default_value=1; n.outputs.new('NodeSocketShader','BSDF',identifier='BSDF')
def nodo(t,tipo,**k):
    x=t.nodes.new(tipo)
    for a,v in k.items(): setattr(x,a,v)
    return x
def rivol(P,m,nome,seg=384,par=None):
    vs=[];fs=[];k=len(P)
    for r,z in P:
        for j in range(seg): a=2*math.pi*j/seg; vs.append((r*S*math.cos(a),r*S*math.sin(a),z*S))
    for i in range(k-1):
        for j in range(seg): q=(j+1)%seg; fs.append((i*seg+j,i*seg+q,(i+1)*seg+q,(i+1)*seg+j))
    me=bpy.data.meshes.new(nome); me.from_pydata(vs,[],fs); me.update()
    for f in me.polygons: f.use_smooth=True
    o=aggiungi(bpy.data.objects.new(nome,me),m); o.parent=par; return o
# tavolo: lacca nera da pianoforte, con micrograffi e un velo di polvere
m,t,b=mat('lacca',(.0030,.0026,.0024),0,.045,coat=1,coatr=.02); q=rilievo(t,b,2.2,.012,.002,4,.6,varia=(.035,.11)); bpy.ops.mesh.primitive_plane_add(size=5); bpy.context.object.data.materials.append(m)
# fondale di velluto bordeaux, lontano e sfocato
m,t,b=mat('velluto',(.055,.0035,.0060),0,.95,sheen=.55,sheenr=.40,spec=.05); b.inputs['Sheen Tint'].default_value=(.60,.07,.08,1); rilievo(t,b,7,.9,.05,3,.5,scala=(5,1,.35))
nx,nz=900,40; X=np.linspace(-175,175,nx); Z=np.linspace(-2,150,nz); rg=np.random.default_rng(5); y=np.zeros(nx)
for fr,am in ((.055,3.0),(.10,2.2),(.19,1.1),(.33,.45)): y+=am*np.sin(X*fr*2*np.pi/2.2+rg.uniform(0,6.28)+1.3*np.sin(X*fr*.7+rg.uniform(0,6)))
vs=[(X[a]*S+.0*Z[k],(62+y[a]*(.75+.25*Z[k]/150))*S,Z[k]*S) for k in range(nz) for a in range(nx)]; fs=[(k*nx+a,k*nx+a+1,(k+1)*nx+a+1,(k+1)*nx+a) for k in range(nz-1) for a in range(nx-1)]
me=bpy.data.meshes.new('sipario'); me.from_pydata(vs,[],fs); me.update()
for f in me.polygons: f.use_smooth=True
aggiungi(bpy.data.objects.new('sipario',me),m)
# custodia di cartoncino: due facce, costa piegata, anima bianca al taglio
W,H,SP=12.3,12.8,.05; GIRO=math.radians(9)
perno=bpy.data.objects.new('custodia',None); s.collection.objects.link(perno); perno.rotation_euler=(math.radians(-1.2),0,GIRO)
m,t,b=mat('stampa',(1,1,1),0,.30,coat=.55,coatr=.12); i=nodo(t,'ShaderNodeTexImage',image=bpy.data.images.load(D0+'fronte.png'),interpolation='Cubic'); u=nodo(t,'ShaderNodeUVMap'); t.links.new(u.outputs['UV'],i.inputs['Vector']); t.links.new(i.outputs['Color'],b.inputs['Base Color']); rilievo(t,b,1500,.05,.00004,3,.6)
anima=mat('anima',(.78,.74,.67),0,.8)[0]; nero=mat('retro',(.012,.010,.009),0,.32,coat=.5,coatr=.14)[0]
def faccia(nome,y,fronte):
    n=40; P=[];r=.10
    for (cx,cz,a0) in ((W/2-r,H-r,0),(-W/2+r*.4,H-r*.4,90),(-W/2+r*.4,r*.4,180),(W/2-r,r,270)):
        rr=r if cx>0 else r*.4
        for k in range(9): a=math.radians(a0+90*k/8); P.append((cx+rr*math.cos(a),cz+rr*math.sin(a)))
    k=len(P); vs=[(x*S,(y-SP/2)*S,z*S) for x,z in P]+[(x*S,(y+SP/2)*S,z*S) for x,z in P]; fs=[tuple(range(k)),tuple(range(2*k-1,k-1,-1))]+[(j,k+j,k+(j+1)%k,(j+1)%k) for j in range(k)]
    me=bpy.data.meshes.new(nome); me.from_pydata(vs,[],fs); me.update(); uv=me.uv_layers.new(name='UV')
    for f in me.polygons:
        for li in f.loop_indices: v=me.vertices[me.loops[li].vertex_index].co; uv.data[li].uv=((v.x/S+W/2)/W,(v.z/S)/H)
        f.material_index=(0 if f.index==0 else 1) if f.index<2 else 2
    o=bpy.data.objects.new(nome,me); s.collection.objects.link(o)
    for a in ((m if fronte else nero),nero,anima): o.data.materials.append(a)
    o.parent=perno; k=o.modifiers.new('sm','BEVEL'); k.width=.012*S; k.segments=2; k.limit_method='ANGLE'; k.angle_limit=.9; return o
GAP=.20; faccia('davanti',-GAP/2-SP/2,True); faccia('dietro',GAP/2+SP/2,False)
# costa: piega tonda a sinistra
cs=[]; R=GAP/2+SP
for k in range(17): a=math.pi/2+math.pi*k/16; cs.append((-W/2+.04+R*.55*math.cos(a),R*math.sin(a)))
vs=[(x*S,y*S,z*S) for z in (0.03,H-.03) for x,y in cs]; k=len(cs); me=bpy.data.meshes.new('costa'); me.from_pydata(vs,[],[(j,j+1,k+j+1,k+j) for j in range(k-1)]); 
for f in me.polygons: f.use_smooth=True
o=aggiungi(bpy.data.objects.new('costa',me),nero); o.parent=perno
# CD
cdp=bpy.data.objects.new('cd',None); s.collection.objects.link(cdp); cdp.parent=perno
ro=bpy.data.materials.new('dati'); ro.use_nodes=True; t=ro.node_tree; t.nodes.clear(); sc=t.nodes.new('ShaderNodeScript'); sc.mode='EXTERNAL'; sc.filepath=D0+'cd.osl'; carica_osl(sc); out=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(sc.outputs['BSDF'],out.inputs['Surface'])
spec=mat('specchio',(.86,.85,.83),1,.06,coat=1,coatr=.02)[0]
pc,tt,bb=mat('policarbonato',(.95,.96,.97),0,.03); bb.inputs['Transmission Weight'].default_value=1; bb.inputs['IOR'].default_value=1.49
g=.060
rivol([(2.50,-g),(5.93,-g)],ro,'solchi',720,cdp); rivol([(2.18,-g-.0002),(2.50,-g-.0002)],spec,'banda',512,cdp); rivol([(5.93,g),(2.18,g)],nero,'retrocd',360,cdp)
orl=mat('orlo',(.62,.62,.64),.35,.30,coat=.6,coatr=.15)[0]; rivol([(5.93,-g),(5.97,-g),(5.99,-g*.7),(6.0,0),(5.99,g*.7),(5.97,g),(5.93,g)],orl,'orlo',720,cdp)
rivol([(2.18,-g),(1.80,-g),(1.77,-g-.018),(1.73,-g-.018),(1.70,-g),(.78,-g),(.75,-g+.03),(.75,g-.03),(.78,g),(2.18,g)],pc,'mozzo',384,cdp)
# scritta minuta incisa nella banda a specchio, come i codici dei dischi veri
ct=bpy.data.curves.new('mt','CURVE'); ct.dimensions='3D'; sp=ct.splines.new('NURBS'); 
def arco(txt,rag,a0,passo,alt):
    for k,ch in enumerate(txt):
        if ch==' ': continue
        a=a0-passo*k; f=bpy.data.curves.new('l','FONT'); f.body=ch; f.font=bpy.data.fonts.load('/home/claude/cinema/sottile.ttf'); f.size=alt*S; f.align_x='CENTER'; o=bpy.data.objects.new('l',f); s.collection.objects.link(o); f.materials.append(nero); o.parent=cdp; o.location=(rag*math.cos(a)*S,rag*math.sin(a)*S,(-g-.0012)*S); o.rotation_euler=(math.pi,0,a+math.pi/2)
# il disco sta in piedi dentro la custodia: asse del disco = -Y della custodia
cdp.rotation_euler=(math.radians(-90),0,0)
# polvere sul tavolo
me=bpy.data.meshes.new('polvere'); vs=[];fs=[]
for k in range(520):
    x,y,r=random.uniform(-14,20),random.uniform(-16,8),random.choice((.004,.005,.006,.010))*random.uniform(.6,1.3); a=random.uniform(0,6.28); n0=len(vs)
    for j in range(5): q=a+j*1.2566; vs.append(((x+r*math.cos(q))*S,(y+r*math.sin(q)*random.uniform(.5,1))*S,.0012*S)); 
    vs.append((x*S,y*S,r*1.1*S)); fs+= [(n0+j,n0+(j+1)%5,n0+5) for j in range(5)]
me.from_pydata(vs,[],fs); aggiungi(bpy.data.objects.new('polvere',me),mat('grano',(.55,.50,.44),0,.9)[0])
# luci: finestra grande per la copertina, punti stretti per i raggi del disco, controluce caldo, fascio sul velluto
L1=luce('finestra',(-30,-46,40),(0,0,6),(30,44),3.6,(1,.93,.84)); 
# tubi stretti che accendono solo il disco: ognuno apre un ventaglio di colori
soloCD=bpy.data.collections.new('soloCD'); s.collection.children.link(soloCD)
for o in list(s.collection.objects):
    if o.parent==cdp: soloCD.objects.link(o)
sogg=bpy.data.collections.new('soggetto'); s.collection.children.link(sogg)
for o in list(s.collection.objects):
    if o.parent in (cdp,perno): sogg.objects.link(o)
L4_da_fare=True
def tubo_luce(nome,pos,verso,lung,w,sp=1.3):
    l=bpy.data.lights.new(nome,'AREA'); l.shape='RECTANGLE'; l.size=lung*S; l.size_y=sp*S; l.energy=w; l.color=(1,.97,.93); o=aggiungi(bpy.data.objects.new(nome,l)); o.location=V(pos)*S; z=-(V((8,0,6.4))-V(pos)).normalized(); x=V(verso); x=(x-z*x.dot(z)).normalized(); y=z.cross(x); from mathutils import Matrix; o.rotation_euler=Matrix((x,y,z)).transposed().to_euler(); o.light_linking.receiver_collection=soloCD; return o
tubo_luce('t1',(20,-57,21.5),(1,0,0),70,2.6); tubo_luce('t2',(-1,-59,3.4),(0,0,1),60,1.7,.75); tubo_luce('t3',(47,-39,31),(1,0,-1),60,2.6); tubo_luce('t4',(-26,-50,30),(1,0,1),60,2.2)
L4=luce('bordo',(30,34,30),(3,0,8),(12,44),2.6,(1,.74,.46)); L4.light_linking.receiver_collection=sogg; L5=luce('taglio',(-44,20,22),(-4,0,7),(8,40),2.0,(1,.78,.52)); L5.light_linking.receiver_collection=sogg; luce('velluto',(-4,14,58),(2,60,12),(20,20),9.,(1,.66,.52)); 
def pannello(w_,h_,forza,col):
    m=bpy.data.materials.new('pannello'); m.use_nodes=True; t=m.node_tree; n=t.nodes; l=t.links; n.clear(); o=n.new('ShaderNodeOutputMaterial'); e=n.new('ShaderNodeEmission'); c_=n.new('ShaderNodeTexCoord'); g_=n.new('ShaderNodeTexGradient'); g_.gradient_type='SPHERICAL'; mp=n.new('ShaderNodeMapping'); mp.inputs['Location'].default_value=(-1,-1,0); mp.inputs['Scale'].default_value=(2,2,1); r=n.new('ShaderNodeMapRange'); r.interpolation_type='SMOOTHERSTEP'; r.inputs['To Max'].default_value=forza
    l.new(c_.outputs['UV'],mp.inputs['Vector']); l.new(mp.outputs['Vector'],g_.inputs['Vector']); l.new(g_.outputs['Fac'],r.inputs['Value']); l.new(r.outputs['Result'],e.inputs['Strength']); e.inputs['Color'].default_value=(*col,1); l.new(e.outputs[0],o.inputs['Surface'])
    bpy.ops.mesh.primitive_plane_add(size=1); q=bpy.context.object; q.scale=(w_*S,h_*S,1); q.data.materials.append(m); q.visible_camera=False; q.visible_diffuse=False; return q
PAN=pannello(46,70,1.5,(1,.90,.76))
cam=camera((0,-60,8),(0,0,6),68,(0,0,6),4)
s.cycles.shading_system=True
for f in quali:
    x=f/max(1,N-1); e=liscio(0,1,x)
    # il CD esce e gira appena
    fuori=mis((.0,),(6.7,),liscio(.26,.94,x))[0]; cdp.location=(fuori*S,0,(6.02+.38)*S); cdp.rotation_euler=(math.radians(-90),math.radians(-70*liscio(.26,1,x)),0); bpy.context.view_layer.update()
    Mc=cdp.matrix_world; ce=Mc.translation; asse=(Mc.to_3x3()@V((0,0,-1))).normalized(); sc.inputs['Centro'].default_value=ce; sc.inputs['Asse'].default_value=asse
    p=mis((-12.6,-12.4,12.4),(-3.4,-50,8.6),liscio(0,.98,x)**1.15); mi=mis((-2.7,-.15,9.55),(3.0,0,5.55),liscio(.02,.92,x)); fu=mis((-3.6,-.25,9.9),(-.6,-.15,9.),liscio(.10,.60,x))
    cam.data.lens=mis((52,),(62,),e)[0]; cam.data.dof.aperture_fstop=mis((4.6,),(3.6,),e)[0]; punta(cam,p,mi,fu,-.06*(1-e))
    if os.environ.get('VERT'): p=mis((-9.5,-14.5,11.8),(-3.0,-54,9.0),liscio(0,.98,x)**1.15); mi=mis((-2.7,-.15,9.0),(3.1,0,6.0),liscio(.02,.92,x)); fu=mis((-3.2,-.2,9.9),(-.6,-.15,8.),liscio(.10,.60,x)); punta(cam,p,mi,fu,-.05*(1-e)); cam.data.lens=mis((46,),(54,),e)[0]
    if os.environ.get('POSA')=='testa': p,mi,fu=(-9.5,-56,8.4),(-4.6,0,6.1),(-.6,-.15,8.); punta(cam,p,mi,fu); cam.data.lens=57
    if os.environ.get('POSA')=='alta': p,mi,fu=(-3.0,-54,9.0),(3.1,0,6.0),(-.6,-.15,8.); punta(cam,p,mi,fu); cam.data.lens=62
    pp=mis((64,-12,14),(39,-52,26),liscio(-.12,.85,x)); PAN.location=V(pp)*S; PAN.rotation_euler=(V((0,0,7))-V(pp)).to_track_quat('Z','Y').to_euler()
    L1.location=V(mis((14,-46,44),(-34,-44,40),e))*S; L1.rotation_euler=(V((0,0,7))*S-L1.location).to_track_quat('-Z','Y').to_euler()
    L1.data.energy=6.2-2.6*e
    t0=time.time(); resa(w,h,c,dest%f); s.cycles.max_bounces=6; s.cycles.transmission_bounces=5; s.cycles.denoising_quality='BALANCED' if 'POSA' not in os.environ else 'HIGH'; s.cycles.glossy_bounces=4; s.cycles.adaptive_threshold=float(os.environ.get('SOGLIA','.03')); s.cycles.blur_glossy=.2; s.cycles.sample_clamp_indirect=8
    bpy.ops.render.render(write_still=True); print('TEMPO',f,round(time.time()-t0,1),flush=True)
