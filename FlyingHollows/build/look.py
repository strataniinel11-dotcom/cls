"""clay or painted check of one creature. python look.py name out.png [az,el,cx,cy,cz,span ...] | ref"""
import sys,os,importlib,pickle,numpy as np; from kit import *; import view; from PIL import Image
def raw(nm,rebuild=True):
    f=W+nm+'_raw.pkl'
    if rebuild:
        import bpy; bpy.ops.wm.read_factory_settings(use_empty=True); G=importlib.import_module(nm).build(); pickle.dump(G,open(f,'wb'))
    return pickle.load(open(f,'rb'))
CLAY=dict(hide=(120,122,135),bone=(228,220,196),claw=(120,112,106),maw=(40,26,24),fang=(240,232,210),slick=(108,98,138),tent=(100,92,130),fin=(92,86,124),limb=(84,118,118),joint=(70,100,102),spur=(70,95,98),sting=(60,70,74),horn=(225,215,188),spike=(110,105,108),skin=(104,108,122),tooth=(240,234,215),rib=(95,98,112),tuft=(100,102,116),chitin=(84,118,118),eye=(70,70,78),glass=(150,155,162),vein=(60,62,68))
def meshes(G):
    M=[]
    for g,d in G.items():
        for p in d['parts']+d.get('solo',[]):
            for q in([mirror(p)] if d.get('flip') else [straight(p),mirror(p)] if (d.get('mirror') or d.get('pair')) and not any(p is s for s in d.get('solo',[])) else [straight(p)]):
                T=A([(f[0],f[i],f[i+1]) for f in q['f'] for i in range(1,len(f)-1)]); M.append(dict(v=q['v'],n=q['n'],t=np.arange(len(T)*3).reshape(-1,3),lv=T.ravel(),clay=CLAY.get(p['kind'],(170,170,170))))
    return M
if __name__=='__main__':
    nm,out=sys.argv[1:3]; m=importlib.import_module(nm); G=raw(nm,'keep' not in sys.argv); M=meshes(G); tot={g:sum(len(f)-2 for p in d['parts'] for f in p['f'])*(2 if d.get('mirror') else 1)+sum(len(f)-2 for p in d.get('solo',[]) for f in p['f']) for g,d in G.items()}; print('tris',tot,sum(v*(2 if G[g].get('pair') else 1) for g,v in tot.items()))
    ims=[]
    for a in sys.argv[3:]:
        if a=='ref':                                                       # same framing as the crop of the sheet, model beside it
            im=Image.open(D+'ref/sheet.jpg'); x,y,k=m.CROP; w,h=m.REFSIZE if hasattr(m,'REFSIZE') else (356,280); s=3; r=im.crop((x,y,x+w,y+h)).resize((w*s,h*s),3); cx=(w*k/2-m.X0)/m.K; cz=(m.Z0-h*k/2)/m.K
            v=view.draw(M,0,0,(cx,0,cz),w,(w*s,h*s),clay=True); b=Image.blend(r,v,.5); ims+=[r,v,b]
        elif a!='keep': az,el,cx,cy,cz,sp=map(float,a.split(',')); ims.append(view.draw(M,az,el,(cx,cy,cz),sp,(800,800),clay=True))
    H=max(i.height for i in ims); c=Image.new('RGB',(sum(i.width for i in ims),H),(222,222,222)); x=0
    for i in ims: c.paste(i,(x,0)); x+=i.width
    c.save(out)
