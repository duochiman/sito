# Il disco: custodia con la foto del duo e il CD che ne esce, riflessi d'arcobaleno calcolati come fa un reticolo di 1,6 micron
import sys,time,os,math; sys.path.insert(0,'/home/claude/cinema'); from pianoforte import *
w,h,c,dest=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
pulisci(); s=bpy.context.scene; s.world=bpy.data.worlds.new('mondo')
# piano nero lucido
m,t,b=mat('piano',(.004,.0035,.003),0,.09,coat=1,coatr=.05); rilievo(t,b,9,.02,.001,3,.5); bpy.ops.mesh.primitive_plane_add(size=6); bpy.context.object.data.materials.append(m)
# custodia: 14 x 12,6 x 0,7 cm, in piedi, appena girata
def carta(nome,file,rug=.28):
    m,t,b=mat(nome,(1,1,1),0,rug,coat=.35,coatr=.10); n=t.nodes; l=t.links; i=n.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(file); i.interpolation='Cubic'; u=n.new('ShaderNodeUVMap'); l.new(u.outputs['UV'],i.inputs['Vector']); l.new(i.outputs['Color'],b.inputs['Base Color']); return m
A=math.radians(16); L,H,D=13.8,12.6,.75
cop=carta('copertina','/home/claude/cinema/copertina.png'); nero=mat('dorso',(.012,.010,.009),0,.3,coat=.4,coatr=.1)[0]
sc=scatola('custodia',(L,D,H),(0,0,H/2+.02),nero,.05,(0,0,A))
bpy.ops.mesh.primitive_plane_add(size=1); p=bpy.context.object; p.scale=((L-.05)*S,(H-.05)*S,1); p.data.materials.append(cop); p.rotation_euler=(math.pi/2,0,A); p.location=V((math.sin(A)*(D/2+.012),-math.cos(A)*(D/2+.012),H/2+.02))*S
# CD: faccia dei dati verso chi guarda
lp=V((34,-30,44))
def disco_cd(centro,rot):
    m=bpy.data.materials.new('cd'); m.use_nodes=True; t=m.node_tree; n=t.nodes; l=t.links; b=n['Principled BSDF']; b.inputs['Metallic'].default_value=1; b.inputs['Roughness'].default_value=.07; b.inputs['Base Color'].default_value=(.80,.77,.73,1); b.inputs['Coat Weight'].default_value=1; b.inputs['Coat Roughness'].default_value=.02
    g=n.new('ShaderNodeNewGeometry'); o=n.new('ShaderNodeTexCoord')
    vt=n.new('ShaderNodeVectorTransform'); vt.vector_type='VECTOR'; vt.convert_from='OBJECT'; vt.convert_to='WORLD'
    sp=n.new('ShaderNodeSeparateXYZ'); l.new(o.outputs['Object'],sp.inputs[0]); cx=n.new('ShaderNodeCombineXYZ'); l.new(sp.outputs['X'],cx.inputs['X']); l.new(sp.outputs['Y'],cx.inputs['Y']); nr=n.new('ShaderNodeVectorMath'); nr.operation='NORMALIZE'; l.new(cx.outputs[0],nr.inputs[0]); l.new(nr.outputs[0],vt.inputs['Vector'])
    dl=n.new('ShaderNodeVectorMath'); dl.operation='SUBTRACT'; dl.inputs[0].default_value=lp*S; l.new(g.outputs['Position'],dl.inputs[1]); dn=n.new('ShaderNodeVectorMath'); dn.operation='NORMALIZE'; l.new(dl.outputs[0],dn.inputs[0])
    so=n.new('ShaderNodeVectorMath'); so.operation='ADD'; l.new(dn.outputs[0],so.inputs[0]); l.new(g.outputs['Incoming'],so.inputs[1]); dt=n.new('ShaderNodeVectorMath'); dt.operation='DOT_PRODUCT'; l.new(so.outputs[0],dt.inputs[0]); l.new(vt.outputs[0],dt.inputs[1])
    ab=n.new('ShaderNodeMath'); ab.operation='ABSOLUTE'; l.new(dt.outputs['Value'],ab.inputs[0]); tot=None
    for ordine,forza in ((1,1.),(2,.75),(3,.45)):
        mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=1.6/ordine; l.new(ab.outputs[0],mu.inputs[0]); mr=n.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=.38; mr.inputs['From Max'].default_value=.72; mr.clamp=True; l.new(mu.outputs[0],mr.inputs['Value'])
        ra=n.new('ShaderNodeValToRGB'); e=ra.color_ramp.elements; e[0].position=0; e[0].color=(0,0,0,1); e[1].position=1; e[1].color=(0,0,0,1)
        for pos,col in ((.10,(.20,.02,.55,1)),(.26,(.02,.10,1,1)),(.40,(0,.62,.75,1)),(.50,(.04,.85,.12,1)),(.62,(.95,.85,.03,1)),(.74,(1,.32,.01,1)),(.88,(.75,.02,.01,1))): q=e.new(pos); q.color=col
        l.new(mr.outputs['Result'],ra.inputs['Fac']); sca=n.new('ShaderNodeVectorMath'); sca.operation='SCALE'; sca.inputs['Scale'].default_value=forza; l.new(ra.outputs['Color'],sca.inputs[0])
        if tot is None: tot=sca
        else: a=n.new('ShaderNodeVectorMath'); a.operation='ADD'; l.new(tot.outputs[0],a.inputs[0]); l.new(sca.outputs[0],a.inputs[1]); tot=a
    l.new(tot.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=float(os.environ.get('ARCO','.20'))
    anello=[(6.0,-.06),(6.0,.06),(2.3,.06),(2.3,-.06),(6.0,-.06)]; mz=mat('mozzo',(.86,.86,.88),0,.03,coat=1,coatr=.02)[0]; bz=mz.node_tree.nodes['Principled BSDF']; bz.inputs['Transmission Weight'].default_value=.92; bz.inputs['IOR'].default_value=1.55
    par=bpy.data.objects.new('cd',None); bpy.context.scene.collection.objects.link(par)
    def riv(P,m,nome):
        vs=[];fs=[];seg=256;k=len(P)
        for r,z in P:
            for j in range(seg): a=2*math.pi*j/seg; vs.append((r*S*math.cos(a),r*S*math.sin(a),z*S))
        for i in range(k-1):
            for j in range(seg): q=(j+1)%seg; fs.append((i*seg+j,i*seg+q,(i+1)*seg+q,(i+1)*seg+j))
        me=bpy.data.meshes.new(nome); me.from_pydata(vs,[],fs); me.update(); ob=aggiungi(bpy.data.objects.new(nome,me),m); ob.parent=par; return ob
    riv(anello,m,'dati'); riv([(2.3,-.05),(2.3,.05),(.75,.05),(.75,-.05),(2.3,-.05)],mz,'mozzo'); riv([(6.02,-.06),(6.02,.06)],mz,'orlo')
    par.location=V(centro)*S; par.rotation_euler=rot; return par
disco_cd((10.4,-1.7,6.02),(math.radians(90-7),0,math.radians(-13)))
luce('chiave',(-26,-40,40),(-1,0,7),(34,34),4.6,(1,.88,.72)); luce('arco',tuple(lp),(8,0,6),(10,10),1.1,(1,.95,.88)); luce('bordo',(24,38,26),(4,0,7),(40,14),3.0,(1,.72,.44)); luce('taglio',(-44,18,22),(-4,0,7),(10,40),2.2,(1,.74,.46))
cam=camera((-3,-52,13.5),(3.6,0,6.1),68,(0,-1.2,6.3),4.5)
t0=time.time(); resa(w,h,c,dest); s.cycles.adaptive_threshold=float(os.environ.get('SOGLIA','.04')); s.cycles.max_bounces=7; s.cycles.transmission_bounces=5; bpy.ops.render.render(write_still=True); print('TEMPO',round(time.time()-t0,1))
