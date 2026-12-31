# istante vero (nel video intero) del primo fotogramma di ogni tratto: confronto con la copia piccola
import subprocess,numpy as np,json
P=np.load('/tmp/nuee_multi.npy',mmap_mode='r')
R={}
for n,t in dict(a_426=425.5,b_227=227,c_274=273.5,d_329=328.5,e_476=476,f_532=532,g_546=545.5,h_406=406,i_495=495,l_251=250.5,m_174=174.5,n_008=7.5).items():
    p=subprocess.run(['ffmpeg','-v','error','-ignore_editlist','1','-i',f'alti/{n}.mp4','-vf','scale=448:252:flags=area','-frames:v','400','-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    F=np.frombuffer(p,np.uint8).reshape(-1,252,448,3)
    # fotogrammi pari del tratto (30/s) contro quelli della copia (15/s)
    best=None
    for s in range(int((t-2.5)*15),int((t+.7)*15)):
        for q in (0,1):
            k=[10,40,90]; k=[x for x in k if 2*x+q<len(F)]
            e=np.mean([np.abs(F[2*x+q][::3,::3].astype(int)-P[s+x][::3,::3].astype(int)).mean() for x in k])
            if best is None or e<best[0]: best=(e,s,q)
    e,s,q=best; R[n]=round(s/15-q/30,3); print(n,len(F),'inizio',R[n],'errore',round(e,2))
json.dump(R,open('inizi.json','w'))
