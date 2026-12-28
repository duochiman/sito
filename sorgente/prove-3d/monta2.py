import monta,subprocess,glob,time
n=len(glob.glob('finale/*.f32')); t=time.time(); p=monta.ff('apre.mp4',monta.H*2,24)
for i in range(n-214): p.stdin.write(monta.apre(i))
p.stdin.close(); p.wait(); print('fatto',round(time.time()-t),'s',n-214)
