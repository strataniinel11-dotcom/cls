"""Extra parts for the game: the animated tongue, the ground slab, stone plates, the light shaft and the textures. Run: hxpy VoidGoliath/anim/effects.py"""
import sys,os,shutil,math; H=os.path.dirname(os.path.abspath(__file__)); K=H+'/../../HollowKit'; sys.path[:0]=[H,K]; O=H+'/../effects/'; os.makedirs(O,exist_ok=True)
import moves as m,numpy as np,bpy; from mathutils import Matrix,Vector; from PIL import Image; k=m.k
for n in('GargantaOpen_4x4','NegacionShaft_tile','CeroOrb_2x2','CeroBeam_Core_tile','CeroBeam_Skin_tile','GroundCrack','ShockRing','Scorch','DustBurst_8x8','MistWisp_8x8','ImpactBurst','Lightning_1x4'): shutil.copy(K+f'/vfx_textures/{n}.png',O)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a)))); eo=lambda u:1-(1-min(1,max(0,u)))**3; mix=lambda a,b,u:a+(b-a)*u; PZ,HIT=23.,63
def tip(clip,n,f): b,p=k.tips[n]; i=k.r.i[b]; o=k.out[clip]; f=min(f,len(o['W'])-1); q=o['X'][f,i]+o['W'][f,i]@(np.array(p,float)-k.r.head[i]); return np.array([q[0],q[2],-q[1]])   # left, up, ahead
def path(clip,f,hit):
    """the same curve as in the preview"""
    J,M=tip(clip,'maw',f),tip(clip,'mouth',f); d_=(M-J)/np.linalg.norm(M-J); G=np.array([0,2.9 if hit else .1,PZ])
    if f<56 or f>(120 if hit else 118): return [J+d_*.12*u for u in np.linspace(0,1,NB+1)]
    slack=.2
    if f<HIT: E=mix(M,G,((f-56)/(HIT-56))**.8)
    elif hit: u=ss(82,117,f); E=np.array([mix(0,M[0],u),mix(2.9,M[1]-1.3,u)+3.2*math.sin(math.pi*u)+.5*ss(64,80,f)*(1-u),mix(PZ,M[2]+1.7,u)]); slack=.5*math.exp(-(f-HIT)/5)+.1*(1-u)
    else: u=eo((f-108)/9); E=mix(G,M,u)+[0,7*math.sin(math.pi*u),0]; slack=.5 if f<86 else .5*(1-ss(86,96,f))+1.1*u*(1-u)
    d=np.linalg.norm(E-J); P1=J+d_*min(5,d*.36); P2=mix(E,J,.34)+[0,d*.10*(1 if slack>.3 else .35)+(2.2 if f<HIT else 0),0]; R=[]
    for u in np.linspace(0,1,NB+1): v=1-u; q=J*v**3+P1*3*v*v*u+P2*3*v*u*u+E*u**3; s=math.sin(math.pi*u)*slack; R.append(q+[math.sin(u*9-f*.85)*s*2.1,math.cos(u*8-f*.75)*s*1.7,0])
    return R
NB=14; LEN=14.; Y0=np.array([0,-1.5,22.1]); B3=lambda q:np.array([q[0],-q[2],q[1]])
def flesh():
    n=np.asarray(Image.open(K+'/web/tex/noise.webp').convert('RGB').resize((512,512))).astype(float)/255; x,y=np.meshgrid(np.linspace(0,1,512),np.linspace(0,1,512)); a=np.cos((x-.25)*2*math.pi); groove=np.exp(-((x-.25)/.03)**2); c=np.array([.30,.04,.055])*(.75+.35*a+.35*(n[...,1]-.5)+.10*np.sin(y*190+6*n[...,0]))[...,None]*(1-.55*groove)[...,None]+np.array([.10,.03,.035])*np.maximum(0,a)[...,None]**3; im=Image.fromarray((np.clip(c,0,1)**(1/2.2)*255).astype('u1')); im.save(O+'Tongue_Color.png')
flesh()
def mat(n,c=None,img=None):
    q=bpy.data.materials.new(n); q.use_nodes=True; b=q.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.45 if img else .9
    if img: t=q.node_tree.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.abspath(img)); q.node_tree.links.new(t.outputs['Color'],b.inputs['Base Color'])
    else: b.inputs['Base Color'].default_value=(*c,1)
    return q
def mesh(name,V,F,UV,ma,smooth=True):
    """UV: one pair per face corner"""
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,v)) for v in V],[],F); l=me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',np.array(UV,float).ravel()); me.materials.append(ma); me.polygons.foreach_set('use_smooth',[smooth]*len(F)); me.validate(); me.update(); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); return o
def tube(P,rad,S=14,rep=1.):
    P=np.array(P,float); N=len(P); V,F,UV=[],[],[]; n=np.array([0,0,1.])
    for i in range(N):
        t=P[min(N-1,i+1)]-P[max(0,i-1)]; t/=np.linalg.norm(t); n=n-t*(n@t); n/=np.linalg.norm(n); q=np.cross(n,t)
        for j in range(S): a=2*math.pi*j/S; r=rad(i/(N-1)); c=math.sin(a); r*=1-.16*math.exp(-((a-math.pi/2)/.28)**2); V.append(P[i]+(q*math.cos(a)*1.12+n*c*.86)*r)
    for i in range(N-1):
        for j in range(S): F.append((i*S+j,i*S+(j+1)%S,i*S+S+(j+1)%S,i*S+S+j)); u=lambda a,b:(a/S,b/(N-1)*rep); UV+=[u(j,i),u(j+1,i),u(j+1,i+1),u(j,i+1)]
    for e,flip in((0,1),(N-1,0)): V.append(P[e]); c=len(V)-1; [(F.append((c,e*S+(j+1)%S,e*S+j) if flip else (c,e*S+j,e*S+(j+1)%S)),UV.extend([(.5,.5)]*3)) for j in range(S)]
    return V,F,UV
def flipcheck(o):
    import bmesh; b=bmesh.new(); b.from_mesh(o.data); v=b.calc_volume(signed=True)
    if v<0: bmesh.ops.reverse_faces(b,faces=b.faces)
    b.to_mesh(o.data); b.free()
OPT=dict(use_selection=True,global_scale=1.,apply_scale_options='FBX_SCALE_UNITS',axis_forward='Z',axis_up='Y',add_leaf_bones=False,path_mode='COPY',embed_textures=True)
for clip,hit,name in(('devour',1,'Devour'),('devour_miss',0,'Devour_Miss')):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.fps=60; ar=bpy.data.armatures.new('TongueRig'); rg=bpy.data.objects.new('TongueRig',ar); bpy.context.collection.objects.link(rg); bpy.context.view_layer.objects.active=rg; bpy.ops.object.mode_set(mode='EDIT'); e=ar.edit_bones.new('TongueRoot'); e.head,e.tail=(0,0,0),(0,0,1); seg=LEN/NB
    for i in range(NB): b=ar.edit_bones.new(f'Tongue{i+1:02d}'); b.head=Y0-[0,seg*i,0]; b.tail=Y0-[0,seg*(i+1),0]; b.roll=0; b.parent=e
    bpy.ops.object.mode_set(mode='OBJECT'); NR=43; V,F,UV=tube([Y0-[0,LEN*u,0] for u in np.linspace(0,1,NR)],lambda s:max(.02,.80*(1-s*.985)**.72*(1+.05*math.sin(s*40)))); o=mesh('Tongue',V,F,UV,mat('Tongue',img=O+'Tongue_Color.png')); flipcheck(o); o.parent=rg; mo=o.modifiers.new('Rig','ARMATURE'); mo.object=rg; G=[o.vertex_groups.new(name=f'Tongue{i+1:02d}') for i in range(NB)]
    for v in o.data.vertices:
        s=(Y0[1]-v.co.y)/seg-.5; a=int(min(NB-1,max(0,math.floor(s)))); b=min(NB-1,a+1); w=min(1,max(0,s-a)); G[a].add([v.index],1-w if b!=a else 1,'REPLACE')
        if b!=a and w>.001: G[b].add([v.index],w,'REPLACE')
    N=k.out[clip]['N']+1; act=bpy.data.actions.new('Tongue_'+name); rg.animation_data_create(); rg.animation_data.action=act; loc=np.zeros((N,NB,3)); rot=np.zeros((N,NB,4)); want={}
    for pb in rg.pose.bones: pb.rotation_mode='QUATERNION'
    R=[np.array(ar.bones[f'Tongue{i+1:02d}'].matrix_local) for i in range(NB)]
    for f in range(N):
        P=np.array([B3(q) for q in path(clip,f,hit)]); up=np.array([0,0,1.])
        for i in range(NB):
            t=P[i+1]-P[i]; t/=np.linalg.norm(t); z=up-t*(up@t); z/=np.linalg.norm(z); up=z; A=np.eye(4); A[:3,1]=t; rz=R[i][:3,2]; sg=1 if rz[2]>=0 else -1; A[:3,2]=z*sg; A[:3,0]=np.cross(t,z*sg); A[:3,3]=P[i]; Bm=Matrix(np.linalg.inv(R[i])@A); l,q,_=Bm.decompose(); q=np.array(q)
            if f and q@rot[f-1,i]<0: q=-q
            loc[f,i]=l; rot[f,i]=q
        want[f]=P
    for i in range(NB):
        for pa,v in(('location',loc[:,i]),('rotation_quaternion',rot[:,i])):
            for c in range(v.shape[1]): fc=act.fcurve_ensure_for_datablock(rg,f'pose.bones["Tongue{i+1:02d}"].{pa}',index=c,group_name=f'Tongue{i+1:02d}'); fc.keyframe_points.add(N); fc.keyframe_points.foreach_set('co',np.c_[np.arange(N),v[:,c]].ravel()); fc.keyframe_points.foreach_set('interpolation',[1]*N); fc.update()
    er=0
    for f in(60,70,100): sc.frame_set(f); bpy.context.view_layer.update(); er=max(er,max(np.linalg.norm(np.array(rg.pose.bones[f'Tongue{i+1:02d}'].matrix.translation)-want[f][i]) for i in range(NB)))
    assert er<.02,er; sc.frame_start,sc.frame_end=0,N-1; sc.frame_set(0); bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.fbx(filepath=O+f'VoidGoliath_Tongue_{name}.fbx',object_types={'ARMATURE','MESH'},use_armature_deform_only=False,bake_anim=True,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,bake_anim_force_startend_keying=True,bake_anim_step=1,bake_anim_simplify_factor=0,mesh_smooth_type='OFF',**OPT); print('effect tongue',name,N,'frames',len(o.data.polygons),'faces, worst error %.4f'%er)
# ---------- loose meshes
bpy.ops.wm.read_factory_settings(use_empty=True); T=mat('Tongue',img=O+'Tongue_Color.png'); ST=mat('Stone',(.42,.40,.37)); LI=mat('Light',img=O+'NegacionShaft_tile.png'); L=[]
V,F,UV=tube([(math.cos(u*12+1.6)*1.75,-math.sin(u*12+1.6)*1.25,-1.+2.1*u) for u in np.linspace(0,1,64)],lambda s:.36*(1-s*.95)**.6,12,4); o=mesh('TongueCoil',V,F,UV,T); flipcheck(o); L.append(o)
rnd=lambda s:(lambda x:x-math.floor(x))(math.sin(s*127.1+311.7)*43758.5453)
def rock(name,R,h,n,seed):
    V=[(0,0,0)]; rows=7; F=[]
    for j in range(rows+1):
        y=j/rows
        for i in range(n): a=2*math.pi*i/n; e=1+.09*math.sin(a*5+seed)+.06*math.sin(a*11+seed)-.30*y*(.6+.5*math.sin(a*3+y*4+seed)); d=0 if j==0 else -y*h*(1+.35*math.sin(a*4+2+seed))+.05*rnd(i*7+j*3+seed); V.append((math.cos(a)*R*e*(1-.16*y),math.sin(a)*R*e*(1-.16*y),d))
    V.append((0,0,-h*1.5)); I=lambda j,i:1+j*n+i%n; F+=[(0,I(0,i),I(0,i+1)) for i in range(n)]+[(I(j,i),I(j+1,i),I(j+1,i+1),I(j,i+1)) for j in range(rows) for i in range(n)]+[(I(rows,i),len(V)-1,I(rows,i+1)) for i in range(n)]
    UV=[(V[q][0]/R*.5+.5,(V[q][1]+V[q][2])/R*.5+.5) for f in F for q in f]; o=mesh(name,V,F,UV,ST,False); flipcheck(o); return o
L+=[rock('GroundSlab',4.9,3.,30,1.),rock('StoneShard',1.6,1.9,12,4.)]
OUT=[(-.50,0),(-.56,.34),(-.46,.70),(-.21,.84),(-.09,1),(.17,.92),(.29,.69),(.52,.60),(.49,.28),(.43,0)]; n=len(OUT); V=[(x*3,-.17*3,y*4) for x,y in OUT]+[((x*.84+.03*(i%2))*3,(.17+.05*(i%3))*3,y*.93*4) for i,(x,y) in enumerate(OUT)]+[(0,-.69,1.7),(0,.81,1.7)]
F=[g for i in range(n) for j in[(i+1)%n] for g in((2*n,i,j),(2*n+1,n+j,n+i),(i,n+i,n+j,j))]; o=mesh('StonePlate',V,F,[(V[q][0]*.27+.5,V[q][2]*.2+V[q][1]*.2) for f in F for q in f],ST,False); flipcheck(o); L.append(o)
n=48; V=[(math.cos(2*math.pi*i/n)*5.4,math.sin(2*math.pi*i/n)*5.4,z) for z in(0,46) for i in range(n)]; F=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]; UV=[p for i in range(n) for p in((i/n*2,0),((i+1)/n*2,0),((i+1)/n*2,1),(i/n*2,1))]; L.append(mesh('LightShaft',V,F,UV,LI))
for i,o in enumerate(L): o.location=(i*13,0,0); print('effect',o.name,len(o.data.polygons),[round(x,1) for x in o.dimensions])
bpy.context.view_layer.update(); bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.fbx(filepath=O+'VoidGoliath_EffectMeshes.fbx',object_types={'MESH'},mesh_smooth_type='FACE',**OPT); print('effect files',len(os.listdir(O)))
