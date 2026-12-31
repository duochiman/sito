# fotogrammi intermedi con la rete RIFE 4.6 (ncnn, solo processore). uso: R=Rife(); R(a,b,t) con immagini BGR uint8
import ncnn,numpy as np,cv2,os
DIR='/home/claude/nihui/rife-ncnn-vulkan/models/rife-v4.6/'
class Warp(ncnn.Layer):
    vivi=[]
    def __init__(s): ncnn.Layer.__init__(s); s.one_blob_only=False; Warp.vivi.append(s)
    def forward(s,giu,su,opt):
        im=np.array(giu[0]); fl=np.array(giu[1]); c,h,w=im.shape; X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32)); mx,my=X+fl[0],Y+fl[1]
        o=np.stack([cv2.remap(np.ascontiguousarray(im[i]),mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE) for i in range(c)]); su[0].clone_from(ncnn.Mat(np.ascontiguousarray(o)),opt.blob_allocator); return 0
def crea(): return Warp()
def togli(l):
    for i in range(len(Warp.vivi)):
        if Warp.vivi[i]==l: del Warp.vivi[i]; break
class Rife:
    def __init__(s,fili=int(os.environ.get("FILI","1"))):
        s.n=ncnn.Net(); s.n.opt.num_threads=fili; s.n.opt.use_vulkan_compute=False; s.n.register_custom_layer('rife.Warp',crea,togli); assert s.n.load_param(DIR+'flownet.param')==0 and s.n.load_model(DIR+'flownet.bin')==0
    def __call__(s,a,b,t):
        h,w=a.shape[:2]; H,W=(h+31)//32*32,(w+31)//32*32; f=lambda q:np.ascontiguousarray(cv2.copyMakeBorder(q,0,H-h,0,W-w,cv2.BORDER_REPLICATE)[...,::-1].transpose(2,0,1).astype(np.float32)/255); e=s.n.create_extractor()
        A_,B_,T_=f(a),f(b),np.full((1,H,W),t,np.float32); m=[ncnn.Mat(q).clone() for q in (A_,B_,T_)]; [e.input('in%d'%i,q) for i,q in enumerate(m)]; r,o=e.extract('out0'); assert r==0; return np.clip(np.array(o).transpose(1,2,0)[:h,:w,::-1]*255+.5,0,255).astype(np.uint8)
