# profondita' e macchina da presa dei fotogrammi di «Dentro il pianoforte»: la stessa scena di film_piano2.py, un raggio per pixel, senza sfocature. fondo_piano.py L H cartella [elenco]
import sys,os,json,time,numpy as np
ZL,ZA,ZD=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; elenco=[int(v) for v in sys.argv[4].split(',')] if len(sys.argv)>4 else [*range(0,75,2),75]
src=open('/home/claude/cinema/film_piano2.py').read(); testa,ciclo=src.split("for f in quali:\n"); sys.argv=['x',str(ZL),str(ZA),'1','x','76']; exec(testa)
corpo="def posa(f):\n"+ciclo.split("    t0=time.time(); resa(")[0]; exec(corpo)
sc=bpy.context.scene; resa(ZL,ZA,1,'/tmp/z',False); sc.cycles.use_denoising=False; sc.cycles.use_adaptive_sampling=False; sc.render.use_motion_blur=False; cam.data.dof.use_dof=False; sc.cycles.pixel_filter_type='BOX'; sc.cycles.filter_width=.01; sc.cycles.max_bounces=0; sc.render.use_persistent_data=True
sc.view_layers[0].use_pass_position=True; sc.render.image_settings.media_type='MULTI_LAYER_IMAGE' if hasattr(sc.render.image_settings,'media_type') else sc.render.image_settings.file_format; sc.render.image_settings.file_format='OPEN_EXR_MULTILAYER'; sc.render.image_settings.color_depth='32'
dati={}
for f in elenco:
    t=time.time(); posa(f); bpy.context.view_layer.update(); M=cam.matrix_world; P=cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=ZL,y=ZA); dati[f]=dict(M=[list(r) for r in M],P=[list(r) for r in P],lens=cam.data.lens); sc.render.filepath=f'{ZD}/{f:03d}.exr'; bpy.ops.render.render(write_still=True); print('TEMPO',f,round(time.time()-t,1),flush=True)
json.dump(dati,open(f'{ZD}/camera.json','w'))
