"""painted check. python show.py name out.png size (ref | az,el,cx,cy,cz,span) ..."""
import sys; from paint import *
def sheet(nm,out,size,views):
    m,M=painted(nm); ims=[]
    for a in views:
        if a=='ref':
            im=Image.open(D+'ref/sheet.jpg'); x,y,k=m.CROP; w,h=getattr(m,'REFSIZE',(356,280)); s=size/h; r=im.crop((x,y,x+w,y+h)).resize((int(w*s),size),3); ims+=[r,view.draw(M,0,0,((w*k/2-m.X0)/m.K,0,(m.Z0-h*k/2)/m.K),w,(int(w*s),size))]
        else: az,el,cx,cy,cz,sp=map(float,a.split(',')); ims.append(view.draw(M,az,el,(cx,cy,cz),sp,(size,size)))
    c=Image.new('RGB',(sum(i.width for i in ims),size),(222,222,222)); x=0
    for i in ims: c.paste(i,(x,0)); x+=i.width
    c.save(out)
if __name__=='__main__': sheet(sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4:])
