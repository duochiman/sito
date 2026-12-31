# Interno di un pianoforte a coda, modellato in centimetri: telaio dorato con il nome del duo in rilievo, corde, feltri, smorzatori.
import bpy,math,random,sys
from mathutils import Vector as V
S=.01
def pulisci():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(nome,base,met=0.,rug=.4,**k):
    m=bpy.data.materials.new(nome); m.use_nodes=True; n=m.node_tree.nodes; b=n['Principled BSDF']
    b.inputs['Base Color'].default_value=(*base,1); b.inputs['Metallic'].default_value=met; b.inputs['Roughness'].default_value=rug
    for a,v in k.items():
        a={'coat':'Coat Weight','coatr':'Coat Roughness','sheen':'Sheen Weight','sheenr':'Sheen Roughness','sheenc':'Sheen Tint','aniso':'Anisotropic','spec':'Specular IOR Level','sss':'Subsurface Weight'}[a]
        b.inputs[a].default_value=v
    return m,m.node_tree,b
def rilievo(t,b,fatt,forza,dist,dett=6.,rug=.55,tipo='oggetto',scala=None,varia=None):
    n=t.nodes; l=t.links; c=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); r=n.new('ShaderNodeTexNoise'); u=n.new('ShaderNodeBump')
    r.inputs['Scale'].default_value=fatt; r.inputs['Detail'].default_value=dett; r.inputs['Roughness'].default_value=rug
    if scala: mp.inputs['Scale'].default_value=scala
    u.inputs['Strength'].default_value=forza; u.inputs['Distance'].default_value=dist
    l.new(c.outputs['Object'],mp.inputs['Vector']); l.new(mp.outputs['Vector'],r.inputs['Vector']); l.new(r.outputs['Fac'],u.inputs['Height']); l.new(u.outputs['Normal'],b.inputs['Normal'])
    if varia:
        q=n.new('ShaderNodeMapRange'); q.inputs['To Min'].default_value,q.inputs['To Max'].default_value=varia; q.inputs['From Min'].default_value=.3; q.inputs['From Max'].default_value=.7
        l.new(r.outputs['Fac'],q.inputs['Value']); l.new(q.outputs['Result'],b.inputs['Roughness'])
    return r,u
def materiali():
    M={}
    m,t,b=mat('telaio',(.44,.25,.058),.95,.28,coat=.25,coatr=.10); rilievo(t,b,300,.10,.0005,3,.6,varia=(.22,.36)); M['oro']=m
    m,t,b=mat('acciaio',(.72,.70,.66),1,.16,aniso=.5); M['acciaio']=m
    m,t,b=mat('rame',(.78,.36,.16),1,.20)
    n=t.nodes; l=t.links; c=n.new('ShaderNodeTexCoord'); w=n.new('ShaderNodeTexWave'); w.wave_type='BANDS'; w.bands_direction='X'; w.inputs['Scale'].default_value=2*math.pi/(20*.085*S)
    u=n.new('ShaderNodeBump'); u.inputs['Strength'].default_value=.9; u.inputs['Distance'].default_value=.0003
    l.new(c.outputs['Object'],w.inputs['Vector']); l.new(w.outputs['Fac'],u.inputs['Height']); l.new(u.outputs['Normal'],b.inputs['Normal']); M['rame']=m
    m,t,b=mat('feltro rosso',(.30,.008,.014),0,1,sheen=.9,sheenr=.45,spec=.1); rilievo(t,b,900,.8,.0012,4,.75); M['rosso']=m
    m,t,b=mat('feltro',(.62,.56,.45),0,1,sheen=.6,sheenr=.5,spec=.1); rilievo(t,b,700,.9,.0015,4,.75); M['feltro']=m
    m,t,b=mat('nero',(.006,.0055,.005),0,.16,coat=1,coatr=.03); M['nero']=m
    m,t,b=mat('ebano',(.010,.008,.007),0,.38,coat=.4,coatr=.2); rilievo(t,b,60,.12,.0006,6,.6,scala=(1,14,1)); M['ebano']=m
    m,t,b=mat('abete',(.42,.20,.065),0,.42,coat=.5,coatr=.18)
    n=t.nodes; l=t.links; c=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(4,160,4); mp.inputs['Rotation'].default_value=(0,0,.5)
    r=n.new('ShaderNodeTexNoise'); r.inputs['Scale'].default_value=2.2; r.inputs['Detail'].default_value=8; ra=n.new('ShaderNodeValToRGB'); ra.color_ramp.elements[0].position=.32; ra.color_ramp.elements[0].color=(.22,.085,.022,1); ra.color_ramp.elements[1].position=.72; ra.color_ramp.elements[1].color=(.55,.28,.10,1)
    l.new(c.outputs['Object'],mp.inputs['Vector']); l.new(mp.outputs['Vector'],r.inputs['Vector']); l.new(r.outputs['Fac'],ra.inputs['Fac']); l.new(ra.outputs['Color'],b.inputs['Base Color']); M['legno']=m
    return M
def aggiungi(o,m=None,liscio=False):
    bpy.context.scene.collection.objects.link(o)
    if m is not None: o.data.materials.append(m)
    return o
def forma2d(nome,fuori,buchi,spess,smusso,m,z=0.,ris=6,cicl=True):
    c=bpy.data.curves.new(nome,'CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=max(0,(spess-2*smusso))/2*S; c.bevel_depth=smusso*S; c.bevel_resolution=ris
    for P in [fuori]+buchi:
        s=c.splines.new('POLY'); s.points.add(len(P)-1); s.use_cyclic_u=cicl
        for p,q in zip(s.points,P): p.co=(q[0]*S,q[1]*S,0,1)
    o=aggiungi(bpy.data.objects.new(nome,c),m); o.location.z=(z-spess/2)*S; return o
def tubo(nome,P,r,m,ris=8,cicl=False,raggi=None):
    c=bpy.data.curves.new(nome,'CURVE'); c.dimensions='3D'; c.bevel_depth=r*S; c.bevel_resolution=ris; c.use_fill_caps=True
    s=c.splines.new('POLY'); s.points.add(len(P)-1); s.use_cyclic_u=cicl; s.use_smooth=True
    for i,(p,q) in enumerate(zip(s.points,P)):
        p.co=(q[0]*S,q[1]*S,q[2]*S,1); p.radius=raggi[i] if raggi else 1
    return aggiungi(bpy.data.objects.new(nome,c),m)
def corda(nome,a,b,r,m,ris=6):
    # cilindro lungo X locale: la spirale di rame segue la corda
    a,b=V(a),V(b); d=b-a; o=tubo(nome,[(0,0,0),(d.length,0,0)],r,m,ris); o.location=a*S; o.rotation_euler=d.to_track_quat('X','Z').to_euler(); return o
def scatola(nome,dim,pos,m,smusso=.08,rot=(0,0,0),seg=3):
    bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.name=nome; o.scale=tuple(d*S for d in dim); bpy.ops.object.transform_apply(scale=True); o.location=tuple(p*S for p in pos); o.rotation_euler=rot
    k=o.modifiers.new('smusso','BEVEL'); k.width=smusso*S; k.segments=seg; k.limit_method='NONE'; o.data.materials.append(m)
    for f in o.data.polygons: f.use_smooth=True
    return o
def cil(nome,r,h,pos,m,vert=40,smusso=.03,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=r*S,depth=h*S,vertices=vert); o=bpy.context.object; o.name=nome; o.location=tuple(p*S for p in pos); o.rotation_euler=rot; o.data.materials.append(m)
    k=o.modifiers.new('smusso','BEVEL'); k.width=smusso*S; k.segments=3; k.angle_limit=.6
    for f in o.data.polygons: f.use_smooth=True
    return o
def cerchio(x,y,r,n=72): return [(x+r*math.cos(2*math.pi*i/n),y+r*math.sin(2*math.pi*i/n)) for i in range(n)]
def testo(t,alt,pos,m,font,spess=.16,smusso=.035,rot=0.,sp=1.12):
    c=bpy.data.curves.new(t,'FONT'); c.body=t; c.font=bpy.data.fonts.load(font); c.size=alt*S; c.extrude=spess*S; c.bevel_depth=smusso*S; c.bevel_resolution=4; c.align_x='CENTER'; c.align_y='CENTER'; c.space_character=sp; c.resolution_u=16
    o=aggiungi(bpy.data.objects.new(t,c),m); o.location=tuple(p*S for p in pos); o.rotation_euler[2]=rot; return o
def luce(nome,pos,mira,dim,watt,colore=(1,1,1),forma='RECTANGLE',spread=math.pi):
    l=bpy.data.lights.new(nome,'AREA'); l.shape=forma; l.size=dim[0]*S; l.size_y=dim[1]*S; l.energy=watt; l.color=colore; l.spread=spread
    o=aggiungi(bpy.data.objects.new(nome,l)); o.location=tuple(p*S for p in pos); o.rotation_euler=(V(mira)-V(pos)).to_track_quat('-Z','Y').to_euler(); return o
def camera(pos,mira,mm,fuoco,f,rollio=0.):
    c=bpy.data.cameras.new('cam'); o=aggiungi(bpy.data.objects.new('cam',c)); c.lens=mm; c.sensor_width=36; c.clip_start=.001; c.clip_end=50; c.dof.use_dof=True; c.dof.aperture_fstop=f; c.dof.aperture_blades=0
    punta(o,pos,mira,fuoco,rollio); bpy.context.scene.camera=o; return o
def punta(o,pos,mira,fuoco,rollio=0.):
    o.location=V(pos)*S; q=(V(mira)-V(pos)).to_track_quat('-Z','Y'); o.rotation_euler=q.to_euler()
    if rollio: o.rotation_euler.rotate_axis('Z',rollio)
    d=(V(mira)-V(pos)).normalized(); o.data.dof.focus_distance=max(.02,(V(fuoco)-V(pos)).dot(d)*S)
def resa(w,h,camp,file,trasp=False):
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=camp; s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=.03; s.cycles.use_denoising=True; s.cycles.denoiser='OPENIMAGEDENOISE'
    s.cycles.max_bounces=5; s.cycles.glossy_bounces=4; s.cycles.diffuse_bounces=2; s.cycles.adaptive_min_samples=8; s.cycles.sample_clamp_indirect=6; s.cycles.caustics_reflective=False; s.cycles.caustics_refractive=False; s.cycles.blur_glossy=.4
    s.render.resolution_x=w; s.render.resolution_y=h; s.render.resolution_percentage=100; s.render.image_settings.file_format='PNG'; s.render.film_transparent=trasp; s.render.filepath=file
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.render.threads_mode='AUTO'; s.render.use_persistent_data=True
    if s.world is None: s.world=bpy.data.worlds.new('mondo')
    w0=s.world; w0.use_nodes=True; b=w0.node_tree.nodes.get('Background'); b.inputs[0].default_value=(.010,.007,.005,1); b.inputs[1].default_value=1
def scena():
    random.seed(4); M=materiali(); G={}
    # telaio con fori tondi e nome fuso
    fuori=[(-46,-7.2),(-20,-7.6),(8,-7.4),(34,-6.4),(60,-4.2),(60,13),(-46,13)]
    def arrot(P,r=1.6,n=8):
        o=[]
        for i,p in enumerate(P):
            a,b,c=V((*P[i-1],0)),V((*p,0)),V((*P[(i+1)%len(P)],0)); u=(a-b).normalized(); w=(c-b).normalized(); s,e=b+u*r,b+w*r
            for k in range(n+1):
                t=k/n; q=(1-t)**2*s+2*t*(1-t)*b+t*t*e; o.append((q.x,q.y))
        return o
    buchi=[cerchio(-22.5,2.6,2.5),cerchio(23.8,3.2,2.5),cerchio(35,3.9,2.0),cerchio(-33,2.4,1.9)]
    forma2d('telaio',arrot(fuori),buchi,1.4,.32,M['oro'])
    for x,y,r in ((-22.5,2.6,2.5),(23.8,3.2,2.5),(35,3.9,2.0),(-33,2.4,1.9)): tubo('bordo',[(px,py,.05) for px,py in cerchio(x,y,r+.42)],.30,M['oro'],6,True)
    testo('DUO CHIMAN',4.1,(0,2.1,.0),M['oro'],'/home/claude/cinema/fusione.ttf',.20,.055,0,1.16)
    # nervature in rilievo
    tubo('nerv1',[(x,11.4+.0*x,.2) for x in range(-46,61,2)],1.05,M['oro'],10)
    tubo('nerv2',[(x,-6.6+.0009*(x+20)**2 if x>-20 else -6.6,.05) for x in range(-46,61,2)],.42,M['oro'],8)
    tubo('sbarra',[(-84,46,3.2),(-41,12.4,2.2),(-36,8.9,1.0)],1.5,M['oro'],10)
    tubo('sbarra2',[(66,54,3.4),(43,14,2.2),(40,9.5,1.0)],1.5,M['oro'],10)
    # tavola armonica sotto le corde
    scatola('tavola',(190,120,1),(6,70,-6.5),M['legno'],.02); scatola('tavola2',(190,60,1),(6,-38,-6.5),M['legno'],.02)
    # corde basse in primo piano: due per nota, acciaio rivestito di rame, in diagonale
    y=-9.6; i=0
    while y>-31:
        r=.15+.0038*(-y-9)
        for k in range(2):
            yy=y-(.52+.25*(r-.15))*k; o=corda('c%d_%d'%(i,k),(-60,yy+9.6,1.45),(64,yy-10.4,1.65),r,M['rame'],10); G.setdefault('davanti',[]).append(o)
        y-=1.62+.012*i; i+=1
    # corde di acciaio dietro la nervatura, tre per nota
    y=15.0; i=0
    while y<54:
        for k in range(3): o=corda('b%d_%d'%(i,k),(-62,y-5+k*.30,1.9),(70,y+8+k*.30,2.2),.055,M['acciaio'],4); G.setdefault('dietro',[]).append(o)
        y+=1.55; i+=1
    # smorzatori
    for i in range(17):
        x=-34+i*2.35; y0=31+.30*i
        scatola('sm%d'%i,(1.55,6.2,1.5),(x,y0,4.35),M['ebano'],.16,(0,0,.12)); scatola('sf%d'%i,(1.35,5.6,.8),(x,y0,3.2),M['feltro'],.12,(0,0,.12))
        cil('sv%d'%i,.17,.5,(x,y0-1.6,5.25),M['acciaio'],24,.05)
    # caviglie e feltro rosso sul fondo
    scatola('feltro_r',(120,5,.7),(8,63,1.2),M['rosso'],.2,(0,0,.1))
    for r in range(3):
        for i in range(46): cil('cv',.33,2.6,(-46+i*2.4+.8*r,70+3.2*r+.1*(i*2.4),2.4),M['acciaio'],20,.06)
    # fianco laccato
    tubo('fianco',[(x,96+.0035*(x-10)**2*-1,7) for x in range(-90,111,4)],7,M['nero'],24)
    return M,G
