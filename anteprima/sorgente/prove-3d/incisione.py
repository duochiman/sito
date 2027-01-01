# Disegno dell'incisione sulla campana: monogramma del duo fra tralci e fiori, a tratto come fanno gli incisori
import cairocffi as C, math, random, numpy as np
from PIL import Image
W,H=3400,2700; random.seed(11)
s=C.ImageSurface(C.FORMAT_A8,W,H); c=C.Context(s); c.set_line_cap(C.LINE_CAP_ROUND); c.set_line_join(C.LINE_JOIN_ROUND); c.set_source_rgba(1,1,1,1)
def foglia(x,y,a,L,w,tr=5,pieno=True):
    c.save(); c.translate(x,y); c.rotate(a)
    b=.16*L*(1 if w>0 else -1)   # punta incurvata
    c.move_to(0,0); c.curve_to(.25*L,-w,.65*L,-w*.9,L,b); c.curve_to(.72*L,w*.75,.3*L,w*.95,0,0); c.set_line_width(tr); c.stroke()
    c.move_to(0,0); c.curve_to(.35*L,-.05*w,.7*L,.02*w,L*.94,b*.9); c.set_line_width(tr*.7); c.stroke()
    n=int(abs(L)/13)
    for i in range(2,n):
        t=i/n; k=math.sin(math.pi*min(1,t*1.05))**.8*w; x0=t*L; yc=b*t*t*.9
        if pieno: c.move_to(x0,yc); c.line_to(x0+.10*L,yc+k*.62); c.set_line_width(tr*.42); c.stroke()
        if i%2==0: c.move_to(x0,yc); c.line_to(x0+.08*L,yc-k*.50); c.set_line_width(tr*.36); c.stroke()
    c.restore()
def tralcio(x,y,a,L,giri,verso,tr=8,liv=0,foglie=True):
    # spirale che si stringe, con foglie alterne
    n=150; ds=L/n; P=[]; k0=giri*2*math.pi/L
    for i in range(n+1):
        t=i/n; P.append((x,y,a,t)); a+=verso*k0*ds*(.35+1.9*t**1.7); x+=math.cos(a)*ds; y+=math.sin(a)*ds
    for i in range(n):
        c.move_to(P[i][0],P[i][1]); c.line_to(P[i+1][0],P[i+1][1]); c.set_line_width(tr*(1-.72*P[i][3])+1.2); c.stroke()
    if foglie:
        for j,t in enumerate([.10,.20,.31,.42,.53,.64,.75]):
            i=int(t*n); px,py,pa,_=P[i]; lato=1 if j%2 else -1; g=(1-.55*t); foglia(px,py,pa+lato*.85,(190 if liv==0 else 120)*g,lato*-46*g,4.6-1.6*t)
    px,py,pa,_=P[-1]
    for r in (15,8): c.new_sub_path(); c.arc(px,py,r,0,2*math.pi); c.set_line_width(3.4); c.stroke()
    return P
def fiore(x,y,R,n=6,rot=0.):
    for i in range(n):
        a=rot+i*2*math.pi/n; c.save(); c.translate(x,y); c.rotate(a)
        c.move_to(R*.20,0); c.curve_to(R*.45,-R*.52,R*.98,-R*.42,R*.96,-R*.06); c.curve_to(R*1.02,R*.02,R*1.0,R*.08,R*.95,R*.10); c.curve_to(R*.98,R*.44,R*.45,R*.52,R*.20,0); c.set_line_width(5); c.stroke()
        for k in range(-5,6):
            q=k*.052; c.move_to(R*.25,q*R*.5); c.line_to(R*(.62+.12*random.random()-.03*abs(k)),q*R*1.25); c.set_line_width(2.1); c.stroke()
        c.restore()
    for r in (R*.19,R*.12): c.new_sub_path(); c.arc(x,y,r,0,2*math.pi); c.set_line_width(4); c.stroke()
    for i in range(12): a=i*math.pi/6; c.new_sub_path(); c.arc(x+math.cos(a)*R*.155,y+math.sin(a)*R*.155,3.2,0,2*math.pi); c.fill()
cx,cy=W/2,1240
for v in (1,-1):
    P=tralcio(cx+v*110,cy+640,(0 if v>0 else math.pi)+v*.18,1330,.60,-v,10)
    i=70; tralcio(P[i][0],P[i][1],P[i][2]+v*.95,820,.95,v,7,1)
    i=20; tralcio(P[i][0],P[i][1],P[i][2]+v*.85,640,1.05,v,6,1)
    tralcio(cx+v*250,cy-640,(-.45 if v>0 else math.pi+.45),820,.95,v,7,1)
    foglia(cx+v*150,cy-560,(-1.0 if v>0 else math.pi+1.0),240,v*52,5); foglia(cx+v*96,cy+720,(.75 if v>0 else math.pi-.75),260,v*-56,5)
fiore(cx,cy-690,185,6,math.pi/6); fiore(cx,cy+690,120,6)
buf=np.frombuffer(s.get_data(),np.uint8).reshape(H,s.get_stride())[:,:W].copy()
# monogramma: bordo inciso e campitura a tratti sottili
a=Image.open('/home/claude/regia/logo_champagne_verticale.png').crop((180,0,1080,552)); al=a.split()[3]; w=1480; al=al.resize((w,round(al.height*w/al.width)),Image.LANCZOS); A=np.asarray(al).astype(np.float32)/255
import cv2
yy,xx=np.mgrid[0:A.shape[0],0:A.shape[1]]; dentro=cv2.erode(A,np.ones((9,9),np.uint8)); bordo=np.clip(A-dentro,0,1); tratti=(np.sin((xx*.80+yy)*2*math.pi/15)>.35).astype(np.float32); tratti=cv2.GaussianBlur(tratti,(0,0),.9)
m=np.clip(bordo+dentro*(.30+.55*tratti),0,1); x0=int(cx-w/2); y0=int(cy-A.shape[0]/2-10)
F=buf.astype(np.float32)/255; z=F[y0:y0+A.shape[0],x0:x0+w]; 
alone=cv2.dilate(A,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(61,61))); z*=1-alone; z+=m; F=np.clip(F,0,1)
Image.fromarray((F*255).astype(np.uint8)).save('incisione.png'); Image.fromarray((F*255).astype(np.uint8)).resize((W//3,H//3),Image.LANCZOS).save('/tmp/scelta/incisione.png'); print(F.shape,F.mean())
