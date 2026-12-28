import json
# «Metamorfosi»: il suono delle corde diventa un'onda d'oro sul legno; l'oro si stacca in foglie e lascia la campana del sax.
import sys,time,os,math; sys.path.insert(0,'/home/claude/cinema/meta'); from violino import *; import saxo
from mathutils import Matrix
w,h,camp,dest,N=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4],int(sys.argv[5]); quali=[int(x) for x in sys.argv[6].split(',')] if len(sys.argv)>6 else range(N); COSA=os.environ.get('COSA','tutto')
liscio=lambda a,b,x:(lambda t:t*t*(3-2*t))(max(0,min(1,(x-a)/(b-a)))); dolce=lambda a,b,x:(lambda t:t*t*t*(t*(t*6-15)+10))(max(0,min(1,(x-a)/(b-a)))); mis=lambda a,b,t:tuple(p+(q-p)*t for p,q in zip(a,b)); Wd=lambda p:(p[0],-p[2],p[1])
pulisci(); sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.world=bpy.data.worlds.new('mondo'); np.random.seed(4)
O=(0.,16.,2.); RM=15.
def nd(t,tipo,**k):
    x=t.nodes.new(tipo)
    for a,v in k.items(): setattr(x,a,v)
    return x
def mt(t,op,a,b=None,c=None,cl=False):
    x=nd(t,'ShaderNodeMath',operation=op,use_clamp=cl)
    for i,v in enumerate((a,b,c)):
        if v is None: continue
        if hasattr(v,'links') or hasattr(v,'is_output'): t.links.new(v,x.inputs[i])
        else: x.inputs[i].default_value=v
    return x.outputs[0]
def gruppo(): # quote dell'onda (liscia) e del distacco (a scaglie), uguali per tutti i materiali
    g=bpy.data.node_groups.new('onda','ShaderNodeTree'); 
    for k in ('Liscia','Scaglie'): g.interface.new_socket(k,in_out='OUTPUT',socket_type='NodeSocketFloat')
    o=nd(g,'NodeGroupOutput'); ge=nd(g,'ShaderNodeNewGeometry'); cm=nd(g,'ShaderNodeVectorMath',operation='SCALE'); cm.inputs['Scale'].default_value=1/S; g.links.new(ge.outputs['Position'],cm.inputs[0]); P=cm.outputs[0]
    n1=nd(g,'ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=.30; n1.inputs['Detail'].default_value=4; g.links.new(P,n1.inputs['Vector']); n2=nd(g,'ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=3.2; n2.inputs['Detail'].default_value=2; g.links.new(P,n2.inputs['Vector'])
    di=nd(g,'ShaderNodeVectorMath',operation='DISTANCE'); di.inputs[1].default_value=Wd(O); g.links.new(P,di.inputs[0]); r=mt(g,'DIVIDE',di.outputs['Value'],RM); a=mt(g,'MULTIPLY_ADD',mt(g,'SUBTRACT',n1.outputs['Fac'],.5),.42,r); g.links.new(a,o.inputs['Liscia'])
    sp=nd(g,'ShaderNodeVectorMath',operation='ADD'); q=nd(g,'ShaderNodeVectorMath',operation='SCALE'); q.inputs['Scale'].default_value=.16; g.links.new(n2.outputs['Color'],q.inputs[0]); g.links.new(P,sp.inputs[0]); g.links.new(q.outputs[0],sp.inputs[1])
    v=nd(g,'ShaderNodeTexVoronoi',feature='F1',voronoi_dimensions='3D'); v.inputs['Scale'].default_value=4.6; g.links.new(sp.outputs[0],v.inputs['Vector']); d2=nd(g,'ShaderNodeVectorMath',operation='DISTANCE'); d2.inputs[1].default_value=Wd(O); g.links.new(v.outputs['Position'],d2.inputs[0]); s=nd(g,'ShaderNodeSeparateColor'); g.links.new(v.outputs['Color'],s.inputs[0])
    z=mt(g,'MULTIPLY_ADD',mt(g,'SUBTRACT',n1.outputs['Fac'],.5),.42,mt(g,'DIVIDE',d2.outputs['Value'],RM)); z=mt(g,'MULTIPLY_ADD',mt(g,'SUBTRACT',s.outputs[0],.5),.20,z); g.links.new(z,o.inputs['Scaglie']); return g
ONDA=gruppo(); QUOTE={'G':[],'D':[],'S':[]}
def oro(t):
    b=nd(t,'ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value=(1.,.66,.235,1); b.inputs['Metallic'].default_value=1; b.inputs['Roughness'].default_value=.175; return b
def trasforma(m,sax=False,normale=None,interno=False):
    t=m.node_tree; out=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0]; orig=out.inputs['Surface'].links[0].from_socket; g=nd(t,'ShaderNodeGroup'); g.node_tree=ONDA; liscia,scaglie=g.outputs['Liscia'],g.outputs['Scaglie']; tr=nd(t,'ShaderNodeBsdfTransparent')
    def q(k): v=nd(t,'ShaderNodeValue'); QUOTE[k].append(v); return v.outputs[0]
    if not sax:
        G,D=q('G'),q('D'); pr=[n for n in t.nodes if n.type=='BSDF_PRINCIPLED'][0]; b=oro(t)
        for k in ('Normal',):
            if pr.inputs[k].links: t.links.new(pr.inputs[k].links[0].from_socket,b.inputs[k])
        df=mt(t,'SUBTRACT',G,liscia); do=nd(t,'ShaderNodeMapRange',interpolation_type='SMOOTHSTEP'); do.inputs['From Min'].default_value=-.004; do.inputs['From Max'].default_value=.030; t.links.new(df,do.inputs['Value'])
        mx=nd(t,'ShaderNodeMixShader'); t.links.new(do.outputs['Result'],mx.inputs[0]); t.links.new(orig,mx.inputs[1]); t.links.new(b.outputs[0],mx.inputs[2])
        # il fronte: una riga di luce sottile con una coda calda
        fr=mt(t,'MULTIPLY',mt(t,'EXPONENT',mt(t,'MULTIPLY',mt(t,'POWER',mt(t,'DIVIDE',mt(t,'SUBTRACT',df,.010),.013),2),-1)),2.6); em=nd(t,'ShaderNodeEmission'); em.inputs['Color'].default_value=(1,.62,.22,1); t.links.new(fr,em.inputs['Strength']); ad=nd(t,'ShaderNodeAddShader'); t.links.new(mx.outputs[0],ad.inputs[0]); t.links.new(em.outputs[0],ad.inputs[1])
        dd=mt(t,'SUBTRACT',scaglie,D); vi=mt(t,'GREATER_THAN',dd,0.); bo=nd(t,'ShaderNodeEmission'); bo.inputs['Color'].default_value=(1,.55,.16,1); t.links.new(mt(t,'MULTIPLY',mt(t,'SUBTRACT',1,mt(t,'DIVIDE',dd,.022),cl=True),1.1),bo.inputs['Strength']); a2=nd(t,'ShaderNodeAddShader'); t.links.new(ad.outputs[0],a2.inputs[0]); t.links.new(bo.outputs[0],a2.inputs[1]); fin=nd(t,'ShaderNodeMixShader'); t.links.new(vi,fin.inputs[0]); t.links.new(tr.outputs[0],fin.inputs[1]); t.links.new(a2.outputs[0],fin.inputs[2]); t.links.new(fin.outputs[0],out.inputs['Surface'])
        if interno: t.links.new(orig,a2.inputs[0])   # l'interno della cassa resta legno scuro: l'oro è solo fuori
    else:
        A=q('S'); dd=mt(t,'SUBTRACT',A,scaglie); vi=mt(t,'GREATER_THAN',dd,0.); bo=nd(t,'ShaderNodeEmission'); bo.inputs['Color'].default_value=(1,.55,.16,1); t.links.new(mt(t,'MULTIPLY',mt(t,'SUBTRACT',1,mt(t,'DIVIDE',dd,.045),cl=True),.8),bo.inputs['Strength']); a2=nd(t,'ShaderNodeAddShader'); t.links.new(orig,a2.inputs[0]); t.links.new(bo.outputs[0],a2.inputs[1]); fin=nd(t,'ShaderNodeMixShader'); t.links.new(vi,fin.inputs[0]); t.links.new(tr.outputs[0],fin.inputs[1]); t.links.new(a2.outputs[0],fin.inputs[2]); t.links.new(fin.outputs[0],out.inputs['Surface'])
def immagine(t,file,uv,col='sRGB'): i=nd(t,'ShaderNodeTexImage',interpolation='Cubic'); i.image=bpy.data.images.load(QUI+file); i.image.colorspace_settings.name=col; t.links.new(uv,i.inputs['Vector']); return i
def mat_violino():
    M={}; m,t,b=mat('vernice',(1,1,1),0,.2,coat=.85,coatr=.115); u=nd(t,'ShaderNodeUVMap').outputs['UV']; t.links.new(immagine(t,'t_colore.png',u).outputs['Color'],b.inputs['Base Color']); t.links.new(immagine(t,'t_rug.png',u,'Non-Color').outputs['Color'],b.inputs['Roughness'])
    bu=nd(t,'ShaderNodeBump'); bu.inputs['Strength'].default_value=.55; bu.inputs['Distance'].default_value=.00016; t.links.new(immagine(t,'t_rilievo.png',u,'Non-Color').outputs['Color'],bu.inputs['Height']); t.links.new(bu.outputs['Normal'],b.inputs['Normal']); b2=nd(t,'ShaderNodeBump'); b2.inputs['Strength'].default_value=.18; b2.inputs['Distance'].default_value=.00016; t.links.new(immagine(t,'t_rilievo.png',u,'Non-Color').outputs['Color'],b2.inputs['Height']); t.links.new(b2.outputs['Normal'],b.inputs['Coat Normal']); b.inputs['Coat Tint'].default_value=(1,.80,.55,1); M['vernice']=m
    M['taglio']=mat('taglio',(.085,.030,.010),0,.5,coat=.3,coatr=.3)[0]
    def acero(nome,chiaro,scuro,coat,onde,uvs=True):
        m,t,b=mat(nome,chiaro,0,.36,coat=coat,coatr=.12); c=nd(t,'ShaderNodeUVMap').outputs['UV']; mp=nd(t,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=onde; t.links.new(c,mp.inputs['Vector']); n=nd(t,'ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1; n.inputs['Detail'].default_value=5; n.inputs['Distortion'].default_value=.4; t.links.new(mp.outputs['Vector'],n.inputs['Vector']); r=nd(t,'ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.36; e[0].color=(*scuro,1); e[1].position=.64; e[1].color=(*chiaro,1); t.links.new(n.outputs['Fac'],r.inputs['Fac']); t.links.new(r.outputs['Color'],b.inputs['Base Color']); return m,t,b
    M['acero']=acero('acero',(.40,.135,.030),(.17,.045,.011),.8,(9,1.2,1))[0]
    m,t,b=acero('ponte',(.58,.36,.165),(.43,.235,.095),.0,(34,3,1)); 
    # occhi di specchiatura del ponticello: trattini bruni
    c=nd(t,'ShaderNodeUVMap').outputs['UV']; mp=nd(t,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=(26,95,1); t.links.new(c,mp.inputs['Vector']); v=nd(t,'ShaderNodeTexVoronoi',feature='F1',voronoi_dimensions='2D'); v.inputs['Scale'].default_value=1; t.links.new(mp.outputs['Vector'],v.inputs['Vector']); k=mt(t,'MULTIPLY',mt(t,'LESS_THAN',v.outputs['Distance'],.24),.55); mx=nd(t,'ShaderNodeMix',data_type='RGBA'); src=b.inputs['Base Color'].links[0].from_socket; t.links.new(k,mx.inputs[0]); t.links.new(src,mx.inputs[6]); mx.inputs[7].default_value=(.24,.11,.040,1); t.links.new(mx.outputs[2],b.inputs['Base Color']); rilievo(t,b,900,.18,.0002,4,.6); M['ponte']=m
    m,t,b=mat('ebano',(.012,.0085,.0070),0,.30,coat=.25,coatr=.25); rilievo(t,b,120,.16,.0003,6,.65,scala=(6,.7,6),varia=(.22,.42)); M['ebano']=m
    for nome,col,rug,passo in (('corda_sol',(.74,.72,.68),.20,.016),('corda_re',(.74,.72,.68),.20,.016),('corda_la',(.78,.77,.75),.22,.014),('corda_mi',(.70,.69,.68),.10,0)):
        m,t,b=mat(nome,col,1,rug)
        if passo: ce=nd(t,'ShaderNodeTexCoord'); wv=nd(t,'ShaderNodeTexWave',wave_type='BANDS',bands_direction='Z'); wv.inputs['Scale'].default_value=2*math.pi/(20*passo*S); bu=nd(t,'ShaderNodeBump'); bu.inputs['Strength'].default_value=.35; bu.inputs['Distance'].default_value=.00004; t.links.new(ce.outputs['Object'],wv.inputs['Vector']); t.links.new(wv.outputs['Fac'],bu.inputs['Height']); t.links.new(bu.outputs['Normal'],b.inputs['Normal'])
        M[nome]=m
    for nome,col in (('seta1',(.22,.012,.022)),('seta2',(.50,.27,.03))): m,t,b=mat(nome,col,0,.7,sheen=.6); rilievo(t,b,5000,.6,.0001,2,.5); M[nome]=m
    return M
perno=bpy.data.objects.new('violino',None); sc.collection.objects.link(perno); perno.rotation_euler=(math.pi/2,0,0)
COR={}
if COSA!='sax':
    MV=mat_violino(); cs=Cassa(); tavola(cs,MV['vernice'],MV['taglio'],perno); fasce(cs,MV['acero'],perno); _,z0=ponticello(cs,MV['ponte'],perno); COR,DC=corde(z0,MV,perno); cordiera(MV['ebano'],None,perno); tastiera(MV['ebano'],perno)
    for m in MV.values(): trasforma(m)
    buio=mat('interno',(.030,.013,.006),0,.8)[0]; trasforma(buio,interno=True)
    for o in sc.objects:
        if o.name.startswith('fondo'): o.data.materials.clear(); o.data.materials.append(buio)
    VIBRA=[]
    for nome,amp,rit in (('la',.40,.0),('re',.30,.05)):
        o=COR[nome]; k=o.data.splines[0]; co=np.array([p.co[:3] for p in k.points]); yb,yn=16.*S,48.6*S; u=np.clip((co[:,1]-yb)/(yn-yb),0,1); o.shape_key_add(name='b'); sk=o.shape_key_add(name='v')
        for i in range(len(co)): sk.data[i].co=V(co[i])+V((amp*S*math.sin(math.pi*u[i]),0,0))
        VIBRA.append((o,rit))
if COSA!='violino':
    pezzi,MS,L=saxo.costruisci(); ps=bpy.data.objects.new('sax',None); sc.collection.objects.link(ps); ps.location=V(Wd((4.7,24.6-26,-3.6)))*S
    bpy.context.view_layer.update()
    for o in pezzi: Mw=o.matrix_world.copy(); o.parent=ps; o.matrix_parent_inverse=Matrix(); o.matrix_basis=Mw
    for m in MS: trasforma(m,True)
# foglie d'oro
class Foglie:
    def __init__(s,n1=9000,n2=15000):
        rg=np.random.default_rng(11); n=n1+n2; P=[]
        while len(P)<n:
            q=np.c_[rg.uniform(-10.4,10.4,n),rg.uniform(3,31,n)]; q=q[contains_xy(cs.C.buffer(-1.5),q[:,0]*10,q[:,1]*10)]; P=np.vstack([P,q]) if len(P) else q
        P=P[:n]; s.p0=np.c_[P,cs.a(P*10)/10+.02]; s.nr=cs.norm(P*10); s.d=np.exp(rg.normal(math.log(.105),.50,n)); s.d[n1:]=np.exp(rg.normal(math.log(.020),.35,n2)); s.d=np.clip(s.d,.008,.34)
        r=np.linalg.norm(s.p0-np.array(O),axis=1)/RM; s.q=r+rg.normal(0,.055,n); s.rg=rg; s.n=n; s.v0=rg.gamma(3,.55,n)*np.where(rg.uniform(size=n)<.07,3.2,1); s.vita=rg.uniform(1.1,2.7,n); ax=rg.normal(size=(n,3)); s.ax=ax/np.linalg.norm(ax,axis=1)[:,None]; s.om=rg.normal(0,2.6,n); s.yaw=rg.uniform(0,6.28,n); s.piega=rg.uniform(-.7,.7,n); s.forma=rg.uniform(.55,1.1,(n,6)); s.k=rg.normal(size=(6,3))*.22; s.f=rg.uniform(0,6.28,(6,3)); s.dirz=rg.normal(size=(6,3))
    def curl(s,p,t):
        v=np.zeros_like(p)
        for i in range(6): fa=p@s.k[i]*(1+.35*i)+s.f[i,0]+t*.7; d=np.cross(s.k[i],s.dirz[i]); d/=np.linalg.norm(d)+1e-9; v+=d*np.sin(fa)[:,None]
        return v
    def traccia(s,nas,T,passi=150): # posizioni a ogni passo del film, in secondi
        p=s.p0.copy(); s.pos=np.zeros((passi+1,s.n,3),np.float32); dt=T/passi; s.eta=np.zeros((passi+1,s.n),np.float32); s.passi=passi
        for k in range(passi+1):
            t=k*dt; e=t-nas; s.eta[k]=e; s.pos[k]=p; a=np.clip(e,0,None); sp=(1-np.exp(-a*1.9))[:,None]*(e>0)[:,None]; v=s.nr*(s.v0*np.exp(-a*.55))[:,None]*1.35+s.curl(p,t)*1.5+np.array([.55,1.25,.35]); rx=p-np.array([4.7,p[:,1].mean(),-3.6]); vort=np.c_[rx[:,2],np.zeros(s.n),-rx[:,0]]; vort/=np.linalg.norm(vort,axis=1)[:,None]+1e-6; v+=vort*1.5; p=p+v*sp*dt
    def maglia(s,k):
        e=s.eta[k]; vivo=(e>0)&(e<s.vita); i=np.nonzero(vivo)[0]; n=len(i)
        if n==0: return np.zeros((0,3)),np.zeros((0,3),int)
        a=e[i]; g=np.clip((s.vita[i]-a)/.9,0,1)**.7; d=s.d[i]*g; nr=s.nr[i]; t1=np.cross(nr,[0,1,.01]); t1/=np.linalg.norm(t1,axis=1)[:,None]; t2=np.cross(nr,t1); c,sn=np.cos(s.yaw[i])[:,None],np.sin(s.yaw[i])[:,None]; u=t1*c+t2*sn; w_=np.cross(nr,u)
        an=s.om[i]*np.clip(a-.05,0,None)*(1-np.exp(-a*1.5)); co,si=np.cos(an)[:,None],np.sin(an)[:,None]; A_=s.ax[i]; ro=lambda x: x*co+np.cross(A_,x)*si+A_*(np.sum(A_*x,1)[:,None])*(1-co); u,w_,nn=ro(u),ro(w_),ro(nr); c0=s.pos[k][i]; V_=[]
        pie=(s.piega[i]*np.clip(a*2.5,0,1))[:,None]
        for j,(x,y) in enumerate(((-1,-.55),(0,-.8),(1,-.5),(1,.55),(0,.75),(-1,.6))): f=s.forma[i,j][:,None]; V_.append(c0+d[:,None]*.5*(u*x*f*np.cos(pie)+w_*y*f+nn*abs(x)*np.sin(pie)))
        V_=np.stack(V_,1).reshape(-1,3); b=np.arange(n)[:,None]*6; F=np.concatenate([b+[0,1,4],b+[0,4,5],b+[1,2,3],b+[1,3,4]]); return V_,F
if COSA=='tutto':
    mf=bpy.data.materials.new('foglia'); mf.use_nodes=True; t=mf.node_tree; b=t.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(1.,.66,.235,1); b.inputs['Metallic'].default_value=1; b.inputs['Roughness'].default_value=.24; rilievo(t,b,1400,.35,.0003,3,.6)
    FO=Foglie(); of=bpy.data.objects.new('foglie',bpy.data.meshes.new('foglie')); sc.collection.objects.link(of); of.parent=perno
# luci: finestra alta a sinistra, lame per l'ottone, controluce
K1=luce('finestra',(-34,-26,52),(1,0,15),(26,40),2.7,(1,.90,.78)); K2=luce('radente',(-40,-3,20),(2,-1,16),(8,34),2.2,(1,.80,.58)); K3=luce('bordo',(38,12,34),(3,0,17),(10,46),2.6,(1,.72,.44)); K4=luce('basso',(12,-40,-14),(2,0,14),(30,12),.7,(1,.66,.42))
from campana import lama
la=lama(34,74,7.0,(1,.86,.66)); lb=lama(90,76,.75,(1,.62,.34)); lc=lama(40,90,.7,(1,.55,.28))
def punta_lama(o,p,m): o.location=V(p)*S; o.rotation_euler=(V(m)-V(p)).to_track_quat('Z','Y').to_euler()
BX=(4.7,3.6,16.6); punta_lama(lb,(BX[0]-30,BX[1]-62,BX[2]-28),BX); punta_lama(lc,(BX[0]+64,BX[1]-36,BX[2]-20),BX)
cam=camera((0,-40,16),(0,0,16),50,(0,0,16),3); sc.render.motion_blur_shutter=1.0; sc.render.motion_blur_position='CENTER'; sc.frame_start=0; sc.frame_end=N
T_=6.6 # durata «vera» del film, in secondi: serve alle foglie
qG=lambda t: -.30+1.75*dolce(.05,.46,t); qD=lambda t: -.32+1.62*(lambda u: u*u*(1.6-.6*u) if u<1 else 1+.5*(u-1))(max(0,(t-.385)/.50)); qS=lambda t: qD(t)-.085
if COSA=='tutto':
    tt=np.linspace(0,1,2001); qq=np.array([qD(x) for x in tt]); FO.traccia(np.interp(FO.q,qq,tt,left=.36,right=2)*T_,T_)
if __name__=='__main__':
    VERTI=dict(p0=(8.6,6.6,13.5),p1=(9.5,10.5,31.),p2=(-3.6,30.5,27.6),m0=(.9,16.4,3.6),m1=(2.6,16.2,1.5),m2=(4.5,17.5,-3.2),l=(40,40,39),r=(.10,-.03))
    for f in quali:
        x=f/(N-1)
        for k,fn in (('G',qG),('D',qD),('S',qS)):
            for v in QUOTE[k]: v.outputs[0].default_value=fn(x) if COSA=='tutto' else {'G':-9,'D':-9,'S':99}[k]
        if COSA=='tutto':
            for o in sc.objects:
                if o.parent==perno and o is not of: o.hide_render=qD(x)>1.45
                elif o.parent==ps: o.hide_render=qS(x)<-.34
            V_,F=FO.maglia(int(round(x*FO.passi))); me=bpy.data.meshes.new('f'); 
            if len(V_): me.vertices.add(len(V_)); me.vertices.foreach_set('co',(V_*S).ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,3,dtype=np.int32)); me.update(calc_edges=True); me.materials.append(mf)
            old=of.data; of.data=me; bpy.data.meshes.remove(old)
        # ripresa: da vicino sulle corde, poi si alza e gira mentre l'oro si stacca, infine la campana
        e1=dolce(.0,.50,x); e2=dolce(.34,1.0,x)
        p=mis(mis((8.6,6.6,13.5),(9.5,10.5,31.),e1),(-3.6,30.5,27.6),e2); m=mis(mis((.9,16.4,3.6),(2.6,16.2,1.5),e1),(3.2,17.6,-3.2),e2); fu=mis(mis((1.4,15.6,4.4),(3.0,16.6,1.7),e1),(4.2,16.9,.9),e2); le=mis(mis((50,),(50,),e1),(54,),e2)[0]
        cam.data.lens=le; cam.data.dof.aperture_fstop=mis(mis((3.6,),(4.,),e1),(4.2,),e2)[0]; punta(cam,Wd(p),Wd(m),Wd(fu),mis((.10,),(-.03,),e2)[0])
        if os.environ.get('VERT'):
            K=json.loads(os.environ['VERT']) if os.environ['VERT'][0]=='{' else VERTI
            p=mis(mis(K['p0'],K['p1'],e1),K['p2'],e2); m=mis(mis(K['m0'],K['m1'],e1),K['m2'],e2); cam.data.lens=mis(mis((K['l'][0],),(K['l'][1],),e1),(K['l'][2],),e2)[0]; punta(cam,Wd(p),Wd(m),Wd(fu),mis((K['r'][0],),(K['r'][1],),e2)[0])
        vib=False
        if COSA!='sax':
            sc.frame_set(f)
            for o,rit in VIBRA:
                am=liscio(.015+rit,.05+rit,x)*max(0,1-(x-.05-rit)/.30)**2; kb=o.data.shape_keys.key_blocks['v']; vib|=am>.004
                if kb.id_data.animation_data: kb.keyframe_delete('value')
                for df,v in ((-.5,1),(.5,-1)): kb.value=am*v; kb.keyframe_insert('value',frame=f+df)
        a=(-1.15+1.9*dolce(.45,1.,x)); punta_lama(la,(BX[0]+58*math.sin(a),BX[1]-58*math.cos(a),BX[2]-14),BX); K1.data.energy=2.7*(1-.45*e2); K2.data.energy=2.2*(1-.5*e2)
        t0=time.time(); resa(w,h,camp,dest%f); s_=sc.cycles; s_.transparent_max_bounces=10; s_.max_bounces=4; s_.glossy_bounces=3; s_.denoising_quality='BALANCED'; s_.diffuse_bounces=2; s_.adaptive_threshold=float(os.environ.get('SOGLIA','.03')); s_.blur_glossy=.3; sc.render.use_motion_blur=vib
        bpy.ops.render.render(write_still=True); print('TEMPO',f,round(time.time()-t0,1),flush=True)
