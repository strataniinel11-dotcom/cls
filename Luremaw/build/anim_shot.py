"""Render key poses. usage: anim_shot.py outdir size samples state[:frame] ..."""
import bpy,sys,os,math,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import rig as r; from anim_data import S as ST; from mathutils import Vector
out,sz,sm=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); os.makedirs(out,exist_ok=True); D=r.D
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(D+'Luremaw_master.blend')); s=bpy.context.scene
KEY={'Body':'torso','Arm':'arm','Leg':'leg','Hand':'hand','Foot':'foot','Mask':'mask','Teeth':'teeth','Eyes':'eyes','Lure':'lure'}; O=[]
for o in list(bpy.data.collections['LOW'].objects)+list(bpy.data.collections['INK'].objects):
    n=o.name.replace('CR_Luremaw_','').rsplit('_',1)[0]; p,_,sd=n.partition('.'); k=KEY[p]+('.'+sd if sd else ''); v=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3)+np.array(o.location); o.location=(0,0,0); O.append((o,v/r.S,r.geo()[k][1]))
def flat(n,c,a=1):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); e=nt.nodes.new('ShaderNodeEmission' if a<1 else 'ShaderNodeBsdfDiffuse'); e.inputs[0].default_value=(*c,1); q=nt.nodes.new('ShaderNodeOutputMaterial')
    if a<1: t=nt.nodes.new('ShaderNodeBsdfTransparent'); x=nt.nodes.new('ShaderNodeAddShader'); t.inputs[0].default_value=(.88,.78,.78,1); e.inputs[1].default_value=a*.6; nt.links.new(t.outputs[0],x.inputs[0]); nt.links.new(e.outputs[0],x.inputs[1]); nt.links.new(x.outputs[0],q.inputs[0])
    else: nt.links.new(e.outputs[0],q.inputs[0])
    return m
grey=flat('dummy',(.36,.38,.40)); red=flat('hit',(.80,.06,.03),.20); gl=flat('ground',(.32,.32,.32))
def box(c,d,m):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c); o=bpy.context.object; o.scale=d; o.data.materials.append(m); return o
def dummy(f,l):                                            # five stud R6 figure, forward f, to its left l
    return [box((l+x,-f,z),d,grey) for x,z,d in((0,3,(2,1,2)),(0,4.55,(1.2,1.2,1.1)),(1.5,3,(1,1,2)),(-1.5,3,(1,1,2)),(.5,1,(1,1,2)),(-.5,1,(1,1,2)))]
def disc(c,r0,r1,h,m,n=96):
    V=[];F=[]
    for i in range(n):
        a=2*math.pi*i/n
        for rr in(r0,r1):
            for z in(0,h): V.append((c[0]+rr*math.cos(a),c[1]+rr*math.sin(a),z+.03))
    for i in range(n):
        a=i*4; b=((i+1)%n)*4; F+=[(a+2,a+3,b+3,b+2),(a+1,a+3,b+3,b+1)]+([(a,a+1,b+1,b)] if r0>0 else [])
    me=bpy.data.meshes.new('d'); me.from_pydata(V,[],F); me.materials.append(m); o=bpy.data.objects.new('d',me); s.collection.objects.link(o); return [o]
g=box((0,0,-.52),(400,400,1),gl);  
s.cycles.samples=sm; s.render.resolution_x,s.render.resolution_y=int(sz*float(os.environ.get('ASP','1.1'))),sz; s.render.threads_mode='FIXED'; s.render.threads=int(os.environ.get('T','4')); s.cycles.use_denoising=True; s.render.film_transparent=True; g.is_shadow_catcher=True; s.render.image_settings.file_format='PNG'
for a in sys.argv[4:]:
    n,_,fr=a.partition(':')
    for k in ST[n]:
        if fr and int(fr)!=k['f']: continue
        p,M=r.solve(k)
        if k.get('air'): M=r.world(dict(p,up=p['up']+k['air']))
        for o,v,w in O: o.data.vertices.foreach_set('co',(r.skin(v,w,M)*r.S).ravel()); o.data.update()
        ex=[]
        if 'NOX' in os.environ: k={a:b for a,b in k.items() if a not in('box','dummy')}
        for h in k.get('box',[]):
            if h[0]=='box': f0,f1,l0,l1,z0,z1=h[1:]; ex.append(box(((l0+l1)/2,-(f0+f1)/2,(z0+z1)/2),(l1-l0,f1-f0,z1-z0),red))
            else: ex+=disc((0,-h[1],0),h[2],h[3],h[4],red)
        if 'dummy' in k: ex+=dummy(*k['dummy'])
        c=s.camera; span,cf,cz=eval(os.environ['CAM']) if 'CAM' in os.environ else k.get('cam',(27.5,4.5,9.6)); az,el=map(math.radians,eval(os.environ['VIEW']) if 'VIEW' in os.environ else k.get('view',(-62,7))); d=Vector((math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el))); c.data.ortho_scale=span*max(1,float(os.environ.get('ASP','1.1'))); c.location=Vector((0,-cf,cz))+d*120; c.data.clip_end=600; c.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
        s.render.filepath=os.path.abspath(f'{out}/{n}_{k["f"]:03d}.png'); bpy.ops.render.render(write_still=True)
        for o in ex: bpy.data.objects.remove(o)
