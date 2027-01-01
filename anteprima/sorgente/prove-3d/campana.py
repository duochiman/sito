# La campana del sax in ottone laccato, con il monogramma inciso. Misure di un contralto: bordo di circa 12 cm.
import sys,time,os,math; sys.path.insert(0,'/home/claude/cinema'); from pianoforte import *
import numpy as np
def rivoluzione(nome,P,m,seg=256,uvv=None):
    # P: lista (raggio, z); la coordinata v segue la lunghezza del profilo in centimetri, u gli stessi centimetri lungo la circonferenza media
    vs=[];fs=[];n=len(P)
    for (r,z) in P:
        for j in range(seg): a=2*math.pi*j/seg-math.pi; vs.append((r*S*math.sin(a),-r*S*math.cos(a),z*S))
    for i in range(n-1):
        for j in range(seg): k=(j+1)%seg; fs.append((i*seg+j,i*seg+k,(i+1)*seg+k,(i+1)*seg+j))
    me=bpy.data.meshes.new(nome); me.from_pydata(vs,[],fs); me.update()
    s=[0.]
    for i in range(1,n): s.append(s[-1]+math.hypot(P[i][0]-P[i-1][0],P[i][1]-P[i-1][1]))
    uv=me.uv_layers.new(name='UV'); 
    for i in range(n-1):
        for j in range(seg):
            q=i*seg+j; ll=me.polygons[q].loop_indices; a0,a1=2*math.pi*j/seg-math.pi,2*math.pi*(j+1)/seg-math.pi
            for li,(a,ii) in zip(ll,((a0,i),(a1,i),(a1,i+1),(a0,i+1))): uv.data[li].uv=(a*uvv[0],s[ii]-uvv[1])
    for f in me.polygons: f.use_smooth=True
    o=aggiungi(bpy.data.objects.new(nome,me),m); return o,s
def ottone(nome,inc=None,rug=.13):
    m,t,b=mat(nome,(.80,.50,.155),1,rug,coat=.6,coatr=.035); n=t.nodes; l=t.links
    r=n.new('ShaderNodeTexNoise'); r.inputs['Scale'].default_value=70; r.inputs['Detail'].default_value=3; c=n.new('ShaderNodeTexCoord'); l.new(c.outputs['Object'],r.inputs['Vector'])
    u=n.new('ShaderNodeBump'); u.inputs['Strength'].default_value=.035; u.inputs['Distance'].default_value=.0006; l.new(r.outputs['Fac'],u.inputs['Height']); ult=u
    if inc:
        img=n.new('ShaderNodeTexImage'); img.image=bpy.data.images.load(inc['file']); img.image.colorspace_settings.name='Non-Color'; img.extension='CLIP'; img.interpolation='Cubic'
        mp=n.new('ShaderNodeMapping'); mp.vector_type='POINT'; mp.inputs['Scale'].default_value=(1/inc['w'],1/inc['h'],1); mp.inputs['Location'].default_value=(.5,.5,0); l.new(c.outputs['UV'],mp.inputs['Vector']); l.new(mp.outputs['Vector'],img.inputs['Vector'])
        v=n.new('ShaderNodeBump'); v.invert=True; v.inputs['Strength'].default_value=.95; v.inputs['Distance'].default_value=.00022; l.new(img.outputs['Color'],v.inputs['Height']); l.new(u.outputs['Normal'],v.inputs['Normal']); ult=v
        x=n.new('ShaderNodeMix'); x.data_type='RGBA'; x.inputs[6].default_value=(.80,.50,.155,1); x.inputs[7].default_value=(.93,.72,.40,1); l.new(img.outputs['Color'],x.inputs[0]); l.new(x.outputs[2],b.inputs['Base Color'])
        q=n.new('ShaderNodeMapRange'); q.inputs['To Min'].default_value=rug; q.inputs['To Max'].default_value=.34; l.new(img.outputs['Color'],q.inputs['Value']); l.new(q.outputs['Result'],b.inputs['Roughness'])
        w=n.new('ShaderNodeMapRange'); w.inputs['To Min'].default_value=.6; w.inputs['To Max'].default_value=.05; l.new(img.outputs['Color'],w.inputs['Value']); l.new(w.outputs['Result'],b.inputs['Coat Weight'])
    l.new(ult.outputs['Normal'],b.inputs['Normal']); return m
def costruisci():
    L=26.; prof=lambda s:3.15+.030*s+2.05*math.exp((s-L)/3.9)
    est=[(prof(L*i/150)+.05,L*i/150) for i in range(151)]; inte=[(prof(L*i/150)-.05,L*i/150) for i in range(150,-1,-1)]
    R=est[-1][0]; bordo=[(R-.02+.24*math.sin(a),L+.02+.24-.24*math.cos(a)) for a in [math.pi*1.62*k/22 for k in range(1,23)]]
    P=est+bordo+inte
    # il disegno sta sul davanti, con il centro 9,2 cm sotto il bordo
    s_tot=0; 
    for i in range(1,151): s_tot+=math.hypot(est[i][0]-est[i-1][0],est[i][1]-est[i-1][1])
    M=ottone('laccato',dict(file='/home/claude/cinema/incisione.png',w=14.6,h=14.6*2700/3400)); o,s=rivoluzione('campana',P,M,320,(4.15,s_tot-7.9))
    M2=ottone('laccato2',None,.16); ma=mat('madreperla',(.80,.78,.74),0,.14,coat=1,coatr=.03)[0]; ac=mat('perni',(.62,.60,.57),1,.2)[0]
    # dietro, fuori fuoco: il corpo dello strumento con chiavi e aste
    corpo=[(2.35+.030*z,z) for z in range(-8,44)]; c,_=rivoluzione('corpo',corpo,M2,96,(1,0)); c.location=((-11.6)*S,(6.4)*S,-3*S)
    for i,(z,r,a) in enumerate(((5,2.3,-.5),(10.6,2.2,-.45),(16,2.05,-.5),(22,1.7,-.5),(26.6,1.55,-.45),(31,1.35,-.5))):
        dx,dy=math.sin(a),-math.cos(a); R0=2.35+.03*z+.95; p=(-11.6+dx*R0,6.4+dy*R0,z-3); q=V((dx,dy,0)).to_track_quat('Z','Y').to_euler()
        cil('coppa%d'%i,r,.42,p,M2,56,.14,q); cil('perla%d'%i,r*.52,.5,(p[0]+dx*.22,p[1]+dy*.22,p[2]),ma,48,.12,q)
    for k,(a,rr) in enumerate(((.55,.26),(.95,.24),(-1.35,.26))): R0=4.35; tubo('asta%d'%k,[(-11.6+math.sin(a)*R0,6.4-math.cos(a)*R0,-8),(-11.6+math.sin(a)*(R0-.2),6.4-math.cos(a)*(R0-.2),38)],rr,ac if k else M2,8)
    return L,R
LUCI={}
def studio(L):
    s=bpy.context.scene; s.world=bpy.data.worlds.new('mondo')
    LUCI['riempi']=luce('riempi',(-50,-30,55),(0,0,L-6),(26,60),1.0,(1,.82,.60)); LUCI['bordo']=luce('bordo',(46,34,40),(0,0,L-4),(14,70),2.4,(1,.74,.46))
def posto(x,L):
    # lama di luce che gira intorno alla campana: x da 0 (sinistra) a 1 (destra)
    a=(-1.45+2.75*x); return (58*math.sin(a),-58*math.cos(a),L-34),(0,0,L-8)
def lama(w=34,h=74,forza=9.5,col=(1,.84,.62)):
    # lama con i bordi sfumati: piano luminoso con sfumatura, cosi' il riflesso non ha uno stacco netto
    m=bpy.data.materials.new('lama'); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; n.clear(); o=n.new('ShaderNodeOutputMaterial'); e=n.new('ShaderNodeEmission'); c=n.new('ShaderNodeTexCoord'); s=n.new('ShaderNodeSeparateXYZ')
    a=n.new('ShaderNodeMath'); a.operation='SUBTRACT'; a.inputs[1].default_value=.5; b=n.new('ShaderNodeMath'); b.operation='ABSOLUTE'; r=n.new('ShaderNodeMapRange'); r.interpolation_type='SMOOTHERSTEP'; r.inputs['From Min'].default_value=.02; r.inputs['From Max'].default_value=.5; r.inputs['To Min'].default_value=1; r.inputs['To Max'].default_value=0
    l.new(c.outputs['UV'],s.inputs[0]); l.new(s.outputs['X'],a.inputs[0]); l.new(a.outputs[0],b.inputs[0]); l.new(b.outputs[0],r.inputs['Value']); f=n.new('ShaderNodeMath'); f.operation='MULTIPLY'; f.inputs[1].default_value=forza; l.new(r.outputs['Result'],f.inputs[0]); l.new(f.outputs[0],e.inputs['Strength']); e.inputs['Color'].default_value=(*col,1); l.new(e.outputs[0],o.inputs['Surface'])
    bpy.ops.mesh.primitive_plane_add(size=1); p=bpy.context.object; p.scale=(w*S,h*S,1); p.data.materials.append(m); p.visible_camera=False; return p
if __name__=='__main__':
    w,h,c,dest,N=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4],int(sys.argv[5]); quali=[int(x) for x in sys.argv[6].split(',')] if len(sys.argv)>6 else range(N)
    pulisci(); L,R=costruisci(); studio(L); k=lama()
    for (w1,h1,fo,co,pp) in ((95,80,.95,(1,.62,.34),(-30,-60,L-48)),(40,90,.75,(1,.55,.28),(64,-36,L-40))): q=lama(w1,h1,fo,co); q.location=V(pp)*S; q.rotation_euler=(V((0,0,L-8))-V(pp)).to_track_quat('Z','Y').to_euler()
    cam=camera((-9.0,-31.5,L+7.5),(-1.5,0,L-6.7),54,(-.6,-4.4,L-6.6),4.0,.08)
    for i in quali:
        x=i/(N-1); p,m=posto(x,L); k.location=V(p)*S; k.rotation_euler=(V(m)-V(p)).to_track_quat('Z','Y').to_euler()
        g=math.radians(-6.5+13*x); rot=lambda v:(v[0]*math.cos(g)-v[1]*math.sin(g),v[0]*math.sin(g)+v[1]*math.cos(g),v[2]); punta(cam,rot((-9.0,-31.5,L+7.5)),(-1.5,0,L-6.7),rot((-.6,-4.4,L-6.6)),.08)
        t0=time.time(); resa(w,h,c,dest%i); bpy.context.scene.cycles.adaptive_threshold=float(os.environ.get('SOGLIA','.04')); bpy.ops.render.render(write_still=True); print('TEMPO',i,round(time.time()-t0,1),flush=True)
