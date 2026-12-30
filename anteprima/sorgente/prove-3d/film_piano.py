# «Dentro il pianoforte»: la camera sfiora le corde, il fuoco passa dalle corde al nome fuso nel telaio, una lama di luce attraversa l'oro
import sys,time,os; sys.path.insert(0,'/home/claude/cinema'); from pianoforte import *
w,h,c,dest,N=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4],int(sys.argv[5]); quali=[int(x) for x in sys.argv[6].split(',')] if len(sys.argv)>6 else range(N)
liscio=lambda a,b,x:(lambda t:t*t*(3-2*t))(max(0,min(1,(x-a)/(b-a)))); mis=lambda a,b,t:tuple(p+(q-p)*t for p,q in zip(a,b))
pulisci(); M,G=scena()
ch=luce('chiave',(-60,74,40),(0,2,0),(56,6),2.4,(1,.78,.50)); la=luce('lama',(46,58,34),(6,0,0),(34,3),.8,(1,.86,.66)); luce('bordo',(80,20,20),(10,20,3),(26,8),1.2,(1,.66,.38)); fr=luce('corde',(120,-34,34),(-6,-14,1),(60,16),2.4,(1,.84,.62)); luce('sotto',(-30,-60,26),(-4,-18,-6),(40,14),.7,(1,.62,.34))
cam=camera((-30,-20,6),(0,0,0),50,(0,0,0),4)
# corde che vibrano: ogni corda pizzicata oscilla fra due estremi dentro il fotogramma, l'ampiezza cala
VIB=G['davanti'][4:6]+G['davanti'][8:10]
for o in VIB:
    k=o.data.splines[0]; L=k.points[1].co[0]; k.points.add(38)
    for i in range(40): k.points[i].co=(L*i/39,0,0,1); k.points[i].radius=1
    o.shape_key_add(name='b'); s=o.shape_key_add(name='v'); 
    for i in range(40): s.data[i].co=V((L*i/39,0,.30*S*math.sin(math.pi*i/39)))
sc=bpy.context.scene; sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=1.0; sc.render.motion_blur_position='CENTER'; sc.frame_start=0; sc.frame_end=N
for f in quali:
    t=f/(N-1); e=liscio(0,1,t); sc.frame_set(f)
    p=mis((-21.5,-21.5,5.6),(-12.4,-21.6,13.0),e); m=mis((-9.5,-11.5,1.4),(-1.2,2.4,.3),liscio(.05,.85,t)); fu=mis((-13.2,-14.8,1.6),(-.5,2.1,.2),liscio(.20,.68,t))
    cam.data.lens=48-8.5*e; cam.data.dof.aperture_fstop=5.6-2.4*e; punta(cam,p,m,fu,-.03+.02*e)
    ch.location=V((-104+75*liscio(.1,1,t),74,40))*S; ch.rotation_euler=(V((0,2,0))*S-ch.location).to_track_quat('-Z','Y').to_euler()
    for j,o in enumerate(VIB):
        a=max(0,1-(t-.06-.12*(j//2))/.62)**2 if t>.06+.12*(j//2) else 0; kb=o.data.shape_keys.key_blocks['v']
        kb.keyframe_delete('value') if kb.id_data.animation_data else None
        for df,v in ((-.5,1),(.5,-1)): kb.value=a*v; kb.keyframe_insert('value',frame=f+df)
    t0=time.time(); resa(w,h,c,dest%f); sc.cycles.max_bounces=4; sc.cycles.diffuse_bounces=2; sc.cycles.glossy_bounces=3; sc.cycles.adaptive_threshold=float(os.environ.get('SOGLIA','.03')); sc.render.use_motion_blur=True; bpy.ops.render.render(write_still=True); print('TEMPO',f,round(time.time()-t0,1),flush=True)
