# un disco d'oro con il labbro arrotolato di una campana di sax, visto di fronte. uso: disco3d.py lato campioni uscita [cavo]
import bpy,sys,math,numpy as np
lato,camp,dest=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; CAVO=float(sys.argv[4]) if len(sys.argv)>4 else .16; ROT=float(sys.argv[5]) if len(sys.argv)>5 else .24
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'
def giro(P,n=512): # superficie di rotazione attorno a z dal profilo (r,z)
    A=np.linspace(0,2*np.pi,n,endpoint=False); V=[(r*math.cos(a),r*math.sin(a),z) for r,z in P for a in A]; m=len(P); Fc=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(m-1) for j in range(n)]; me=bpy.data.meshes.new('d'); me.from_pydata(V,[],Fc); me.update(); o=bpy.data.objects.new('d',me); sc.collection.objects.link(o)
    for p in me.polygons: p.use_smooth=True
    return o
lb=.045; P=[(1-lb+lb*math.cos(t),lb*math.sin(t)) for t in np.linspace(-1.2,math.pi*.93,40)]; r0,z0=P[-1]
P+=[(r0*(1-u),z0-CAVO*(1-(1-u)**2.4)) for u in np.linspace(.015,.999,120)]
o=giro(P); m=bpy.data.materials.new('oro'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(1.,.64,.20,1); b.inputs['Metallic'].default_value=1; b.inputs['Roughness'].default_value=ROT; o.data.materials.append(m)
import os
AN=float(os.environ.get('AN','.85')); GI=float(os.environ.get('GI','0')); t=m.node_tree; g=t.nodes.new('ShaderNodeTangent'); g.direction_type='RADIAL'; g.axis='Z'; t.links.new(g.outputs[0],b.inputs['Tangent']); b.inputs['Anisotropic'].default_value=AN; b.inputs['Anisotropic Rotation'].default_value=GI
def luce(p,verso,dim,forza,col=(1,.95,.86)):
    l=bpy.data.lights.new('l','AREA'); l.shape='DISK'; l.size=dim; l.energy=forza; l.color=col; q=bpy.data.objects.new('l',l); q.location=p; from mathutils import Vector; q.rotation_euler=(Vector(verso)-Vector(p)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(q)
F=float(os.environ.get('F','1'))
luce((-2.6,3.0,3.6),(0,0,0),2.2,120*F); luce((2.8,-2.4,3.4),(0,0,0),2.0,70*F,(1,.86,.64)); luce((0,0,9),(0,0,0),6.0,150*F)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.34,.23,.12,1); w.node_tree.nodes['Background'].inputs[1].default_value=.7*F
c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=float(os.environ.get('INQ','2.0')); co=bpy.data.objects.new('c',c); co.location=(0,0,5); sc.collection.objects.link(co); sc.camera=co
sc.render.resolution_x=sc.render.resolution_y=lato; sc.render.film_transparent=True; sc.cycles.samples=camp; sc.cycles.use_denoising=True; sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'; sc.view_settings.exposure=float(__import__('os').environ.get('ESP','0'))
sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'; sc.render.image_settings.color_depth='16'; sc.render.filepath=dest; bpy.ops.render.render(write_still=True)
