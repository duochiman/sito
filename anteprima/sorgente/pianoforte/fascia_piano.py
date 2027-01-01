# profondita' e macchina da presa dei fotogrammi di «Dentro il pianoforte»: la stessa scena di film_piano2.py, un raggio per pixel, senza sfocature. fondo_piano.py L H cartella [elenco]
import sys,os,json,time,numpy as np
ZL,ZA,ZD=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; elenco=[int(v) for v in sys.argv[4].split(',')] if len(sys.argv)>4 else [*range(0,75,2),75]
src=open('/home/claude/cinema/film_piano2.py').read(); testa,ciclo=src.split("for f in quali:\n"); sys.argv=['x',str(ZL),str(ZA),'1','x','76']; exec(testa)
corpo="def posa(f):\n"+ciclo.split("    t0=time.time(); resa(")[0]; exec(corpo)
sc=bpy.context.scene; resa(ZL,ZA,1,'/tmp/z',False); sc.cycles.use_denoising=False; sc.cycles.use_adaptive_sampling=False; sc.render.use_motion_blur=False; cam.data.dof.use_dof=False; sc.cycles.pixel_filter_type='BOX'; sc.cycles.filter_width=.01; sc.cycles.max_bounces=0; sc.render.use_persistent_data=True
sc.view_layers[0].use_pass_position=True; sc.render.image_settings.media_type='MULTI_LAYER_IMAGE' if hasattr(sc.render.image_settings,'media_type') else sc.render.image_settings.file_format; sc.render.image_settings.file_format='OPEN_EXR_MULTILAYER'; sc.render.image_settings.color_depth='32'
import OpenEXR
# le corde che vibrano nel fotogramma sono una fascia sfumata: la loro profondita' si prende in cinque istanti e si tiene la piu' vicina
def inverso(f,nome):
    M=np.linalg.inv(np.array(cam.matrix_world)); q=OpenEXR.File(nome); c=[p for p in q.parts if any('Position' in n for n in p.channels)][0].channels; P=np.dstack([c[[n for n in c if n.endswith('Position.'+a)][0]].pixels for a in 'XYZ']).astype(np.float64); z=-(P@M[2,:3]+M[2,3]); return np.where(np.abs(P).sum(-1)<1e-9,0,1/np.maximum(z,1e-6))
for f in elenco:
    if f>54: continue
    t=time.time(); posa(f); w=None
    for d in (-.5,-.25,0,.25,.5):
        sc.frame_set(f+(-1 if d<0 else 0),subframe=(1+d if d<0 else d)); sc.render.filepath='/tmp/env_%s.exr'%os.path.basename(ZD); bpy.ops.render.render(write_still=True); q=inverso(f,sc.render.filepath); w=q if w is None else np.maximum(w,q)
    np.save(f'{ZD}/{f:03d}_fascia.npy',w.astype(np.float32)); print('TEMPO',f,round(time.time()-t,1),flush=True)
