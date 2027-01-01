# Sax contralto: campana con il monogramma inciso (la stessa della prova 2), fusto, chiavi con tamponi, perle, colonnine, aste e paracolpi. Centimetri.
import sys,math; sys.path.insert(0,'/home/claude/cinema'); sys.path.insert(0,'/home/claude/cinema/meta')
from pianoforte import *
from mathutils import Matrix
import campana as K
from campana import rivoluzione, ottone
def base(o,dir_): # terna con Z lungo dir_
    z=V(dir_).normalized(); x=V((0,0,1)).cross(z); x=x.normalized() if x.length>1e-3 else V((1,0,0)); y=z.cross(x); M=Matrix((x,y,z)).transposed().to_4x4(); M.translation=V(o)*S; return M
def tornio(nome,P,m,seg=48,M=None,par=None):
    vs=[];fs=[];n=len(P)
    for r,z in P:
        for j in range(seg): a=2*math.pi*j/seg; vs.append((r*S*math.cos(a),r*S*math.sin(a),z*S))
    for i in range(n-1):
        for j in range(seg): k=(j+1)%seg; fs.append((i*seg+j,i*seg+k,(i+1)*seg+k,(i+1)*seg+j))
    me=bpy.data.meshes.new(nome); me.from_pydata(vs,[],fs); me.update()
    for f in me.polygons: f.use_smooth=True
    o=aggiungi(bpy.data.objects.new(nome,me),m); 
    if M is not None: o.matrix_world=M
    if par: o.parent=par
    return o
def barra(nome,P,larg,spess,m,par=None): # leva piatta e rastremata lungo una curva: larg e spess sono liste
    P=[V(p) for p in P]; n=len(P); vs=[];fs=[]; seg=14; su=V((0,0,1))
    for i,p in enumerate(P):
        t=(P[min(n-1,i+1)]-P[max(0,i-1)]).normalized(); l=t.cross(su); l=l.normalized() if l.length>1e-3 else V((1,0,0)); u=l.cross(t)
        w=np.interp(i/(n-1),np.linspace(0,1,len(larg)),larg); s=np.interp(i/(n-1),np.linspace(0,1,len(spess)),spess)
        for j in range(seg): a=2*math.pi*j/seg; ca,sa=math.cos(a),math.sin(a); q=.62; vs.append(tuple((p+l*(w*math.copysign(abs(ca)**q,ca))+u*(s*math.copysign(abs(sa)**q,sa)))*S))
    for i in range(n-1):
        for j in range(seg): k=(j+1)%seg; fs.append((i*seg+j,i*seg+k,(i+1)*seg+k,(i+1)*seg+j))
    fs+= [tuple(range(seg))[::-1],tuple((n-1)*seg+j for j in range(seg))]; me=bpy.data.meshes.new(nome); me.from_pydata(vs,[],fs); me.update()
    for f in me.polygons: f.use_smooth=len(f.vertices)==4
    o=aggiungi(bpy.data.objects.new(nome,me),m); o.parent=par; return o
import numpy as np
def costruisci():
    A={}; ris=[]
    ott=ottone('laccato',dict(file='/home/claude/cinema/incisione.png',w=14.6,h=14.6*2700/3400)); o2=ottone('laccato2',None,.15); o3=ottone('laccato3',None,.10)
    per=mat('madreperla',(.82,.80,.76),0,.12,coat=1,coatr=.03)[0]; b=per.node_tree.nodes['Principled BSDF']; t=per.node_tree; n=t.nodes; c=n.new('ShaderNodeTexCoord'); w=n.new('ShaderNodeTexNoise'); w.inputs['Scale'].default_value=160; w.inputs['Detail'].default_value=3; w.inputs['Distortion'].default_value=1.6; r=n.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.34; e[0].color=(.62,.66,.60,1); e[1].position=.68; e[1].color=(.95,.86,.80,1); q=e.new(.5); q.color=(.86,.88,.88,1); t.links.new(c.outputs['Object'],w.inputs['Vector']); t.links.new(w.outputs['Fac'],r.inputs['Fac']); t.links.new(r.outputs['Color'],b.inputs['Base Color'])
    pel=mat('tampone',(.23,.105,.045),0,.55,coat=.15,coatr=.4)[0]; ac=mat('perni',(.62,.60,.57),1,.16)[0]; fel=mat('feltrino',(.42,.03,.03),0,1,sheen=.6)[0]
    L=26.; prof=lambda s:3.15+.030*s+2.05*math.exp((s-L)/3.9)
    est=[(prof(L*i/170)+.05,L*i/170) for i in range(171)]; inte=[(prof(L*i/170)-.05,L*i/170) for i in range(170,-1,-1)]; R=est[-1][0]; bordo=[(R-.02+.24*math.sin(a),L+.02+.24-.24*math.cos(a)) for a in [math.pi*1.62*k/22 for k in range(1,23)]]
    s_tot=sum(math.hypot(est[i][0]-est[i-1][0],est[i][1]-est[i-1][1]) for i in range(1,171)); camp,_=rivoluzione('campana',est+bordo+inte,ott,360,(4.15,s_tot-7.9)); ris.append(camp); camp.rotation_euler=(0,0,math.radians(-13))
    # fusto dietro a sinistra
    X,Y=-11.4,5.6; raggio=lambda z:2.42+.030*(26-z)*.9
    c0,_=rivoluzione('fusto',[(raggio(z),z) for z in np.linspace(-6,48,60)],o2,128,(1,0)); c0.location=(X*S,Y*S,0); ris.append(c0)
    pf=lambda z,a,d: (X+math.sin(a)*(raggio(z)+d),Y-math.cos(a)*(raggio(z)+d),z)
    ang=-.30 # le chiavi guardano verso chi suona di fronte, un po' a sinistra
    chiavi=[(3.2,2.15,.55),(8.6,2.02,.5),(13.6,1.90,.5),(18.6,1.62,.45),(23.2,1.45,.42),(27.4,1.30,.40),(31.2,1.15,.40)]
    asta_a=ang+1.02
    for i,(z,r,al) in enumerate(chiavi):
        d=(math.sin(ang),-math.cos(ang),0); o=pf(z,ang,0); M=base(o,d)
        ris.append(tornio('camino',[(r-.12,-.3),(r-.12,.42),(r-.06,.47),(r,.42),(r,-.3)],o2,64,M)); h=.42+.30
        ris.append(tornio('tampone',[(0,h),(r-.05,h),(r-.03,h+.06),(r-.03,h+.16)],pel,64,M)); g=h+.12
        ris.append(tornio('coppa',[(r+.02,g-.04),(r+.05,g),(r+.05,g+.26),(r-.02,g+.35),(r-.16,g+.38),(r-.34,g+.36),(r*.55,g+.46),(0,g+.50)],o3,72,M))
        if i in (0,1,2,4,5):
            rp=.80 if i<3 else .74; b0=g+.46
            ris.append(tornio('sede',[(rp*.7,b0-.1),(rp+.02,b0+.02),(rp+.09,b0+.14),(rp+.09,b0+.24),(rp+.03,b0+.29),(rp-.03,b0+.25)],o3,56,M)); ris.append(tornio('perla',[(rp-.01,b0+.20),(rp-.06,b0+.27),(rp*.6,b0+.235),(0,b0+.20)],per,56,M))
        # leva dalla coppa all'asta
        p1=V(pf(z,asta_a,1.05)); P=[]; c1=V(o)+V(d)*(g+.42)
        for k in range(15): t=k/14; q=c1*(1-t)+p1*t; q+=V(d)*(.75*math.sin(math.pi*min(1,t*1.15))*(1-t)+.12*(1-t)); P.append(tuple(q))
        ris.append(barra('leva',P,[.10,.24,.30,.26,.30],[.05,.11,.13,.13,.16],o3))
        for dz in (-.62,.62): pass
        ris.append(tubo('canna',[pf(z-.95,asta_a,1.05),pf(z+.95,asta_a,1.05)],.215,o3,10))
    # aste lunghe con le colonnine a pallina
    for a,dd,rr,mm in ((asta_a,1.05,.115,ac),(asta_a+.42,.95,.19,o3),(asta_a+.74,.85,.17,o3),(ang-1.05,1.0,.19,o3)):
        ris.append(tubo('asta',[pf(z,a,dd) for z in (-5,46)],rr,mm,10))
        for z in (-1.2,6.0,11.2,16.2,21.0,25.4,29.4,34.5,40):
            M=base(pf(z,a,0),(math.sin(a),-math.cos(a),0)); ris.append(tornio('colonnina',[(.42,0),(.42,.05),(.20,.12),(.12,.25),(.12,dd-.34),(.20,dd-.24),(.29,dd-.10),(.315,dd),(.27,dd+.16),(.16,dd+.27),(0,dd+.30)],o3,28,M))
    # si bemolle e si gravi sul fianco della campana, viste quasi di taglio, con il paracolpi
    for z,r in ((15.6,2.45),(9.4,2.35)):
        a=-1.42; Rz=prof(z); d=(math.sin(a),-math.cos(a),0); o=(math.sin(a)*Rz,-math.cos(a)*Rz,z); M=base(o,d)
        ris.append(tornio('caminog',[(r-.12,-.8),(r-.12,.55),(r-.05,.60),(r,.55),(r,-.8)],o2,72,M)); g=.60+.42
        ris.append(tornio('tamponeg',[(0,g-.12),(r-.05,g-.12),(r-.02,g+.04)],pel,72,M)); ris.append(tornio('coppag',[(r+.03,g-.04),(r+.06,g),(r+.06,g+.30),(r-.03,g+.40),(r-.2,g+.42),(r-.42,g+.39),(r*.5,g+.52),(0,g+.56)],o3,88,M))
        ris.append(tornio('feltrino',[(0,g+.56),(.36,g+.56),(.36,g+1.02),(0,g+1.02)],fel,32,M))
    P=[]
    for k in range(60):
        t=k/59; z=4.8+15.4*t; a=-1.42; h=2.55*math.sin(math.pi*min(1,max(0,t)))**.38; Rz=prof(z); P.append(((Rz+h)*math.sin(a),-(Rz+h)*math.cos(a),z))
    for da in (-.20,.20): ris.append(barra('paracolpi',[(p[0]*math.cos(da*.6)-p[1]*math.sin(da*.6),p[0]*math.sin(da*.6)+p[1]*math.cos(da*.6),p[2]) for p in P],[.30,.22,.22,.30],[.10,.10],o3))
    mats=[ott,o2,o3,per,pel,ac,fel]; return ris,mats,L
