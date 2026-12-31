# aggiorna i fotogrammi di riserva che erano ricavati con il flusso ottico: ora veri (51,81,83,85) o fatti dalla rete
from rife import *; from PIL import Image; import os
A='/home/claude/cinema/f_meta/'; F='/home/claude/sito/sorgente/film/metamorfosi/'; R=Rife(1); I=lambda k:cv2.imread(f'{A}{k:03d}.png'); n=0; t0=sum(os.path.getsize(F+f'{k:03d}.webp') for k in range(88))
for k in list(range(1,16,2))+list(range(27,50,2))+[51,81,83,85]:
    a=I(k) if os.path.exists(f'{A}{k:03d}.png') else R(I(k-1),I(k+1),.5); Image.fromarray(a[...,::-1]).save(F+f'{k:03d}.webp',quality=76,method=6); n+=1
print(n,'rifatti; peso',round(t0/1e6,2),'->',round(sum(os.path.getsize(F+f'{k:03d}.webp') for k in range(88))/1e6,2),'MB')
