"""Voidheart_VFX.fbx: the meshes and pictures the Roblox effects use. One import in Studio brings in all of them.   python3 rbx_fbx.py   (after rbx_tex.py)"""
import bpy,os,sys,re,math,numpy as np,bmesh; from PIL import Image; from mathutils import Vector
D=os.path.abspath(os.path.dirname(__file__)+'/..')+'/'; X=D+'roblox/textures/'
js=open(D+'preview/app.js').read(); JAG=np.array(eval(re.search(r'JAG = (\[\[.*?\]\])',js)[1])); BR=np.array(eval(re.search(r'BR = (\[\[.*?\]\]);',js)[1])); jx=lambda y:np.interp(y,JAG[::-1,1],JAG[::-1,0])
bpy.ops.wm.open_mainfile(filepath=D+'Voidheart_master.blend'); mo=bpy.data.objects['Voidheart_Mask']; me=mo.data; Mw=np.array(mo.matrix_world); me.calc_loop_triangles(); nl=len(me.loops)
P=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',P); P=P.reshape(-1,3)@Mw[:3,:3].T+Mw[:3,3]; vi=np.zeros(nl,int); me.loops.foreach_get('vertex_index',vi); uv=np.zeros(nl*2); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2); no=np.array([c.vector[:] for c in me.corner_normals]); T=np.array([t.loops[:] for t in me.loop_triangles])
L=np.c_[P[vi],no,uv]                                                     # x, y, z, normal, uv for every corner
# ---------- the cracks, painted on the mask picture in three stages
def seg(p,a,b,w0,w1): q=b-a; h=np.clip(((p-a)@q)/(q@q),0,1); return np.hypot(*(p-a-q*h[...,None]).transpose(-1,*range(p.ndim-1)))-(w0+(w1-w0)*h)
N=1024; pos=np.full((N,N,3),np.nan)
for t in T:
    a=L[t,6:8]*[N,N]; a=np.c_[a[:,0],N-a[:,1]]-.5; lo=np.maximum(np.floor(a.min(0)-1.5).astype(int),0); hi=np.minimum(np.ceil(a.max(0)+1.5).astype(int),N-1); d=(a[1,1]-a[2,1])*(a[0,0]-a[2,0])+(a[2,0]-a[1,0])*(a[0,1]-a[2,1])
    if abs(d)<1e-9 or (hi<lo).any(): continue
    x,y=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(lo[1],hi[1]+1)); u=((a[1,1]-a[2,1])*(x-a[2,0])+(a[2,0]-a[1,0])*(y-a[2,1]))/d; v=((a[2,1]-a[0,1])*(x-a[2,0])+(a[0,0]-a[2,0])*(y-a[2,1]))/d; w=1-u-v; k=(u>-.12)&(v>-.12)&(w>-.12); pos[y[k],x[k]]=(u[k,None]*L[t[0],:3]+v[k,None]*L[t[1],:3]+w[k,None]*L[t[2],:3])
base=np.asarray(Image.open(D+'textures/Voidheart_Mask_Color.png').convert('RGB').resize((N,N),Image.LANCZOS)).astype('f')/255; q=pos[...,[0,2]]; front=(pos[...,1]<-2)&~np.isnan(pos[...,0]); rng=np.random.default_rng(3)
from scipy.ndimage import gaussian_filter as G
jit=np.stack([G(rng.normal(size=(N,N)),5),G(rng.normal(size=(N,N)),5)],-1); jit*=.016/jit.std(); q=np.nan_to_num(q)+jit
for g in(1,2,3):
    lo=[17,15.05,14.2,12.8][g]; d=np.where(q[...,1]>lo,np.abs(q[...,0]-jx(q[...,1]))*.72-.034*np.clip((q[...,1]-lo)*2.5,0,1),9.)
    for a,b,c,e,s in BR:
        if g>s+.5: d=np.minimum(d,seg(q,np.array([a,b]),np.array([c,e]),.026,.004))
    d=np.where(front,d,9.); sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); im=base*(1-.42*sm(.12,0,d))[...,None]; im=im*(1-sm(.014,-.012,d))[...,None]+.05*sm(.014,-.012,d)[...,None]; Image.fromarray((np.clip(im,0,1)*255).astype('u1')).save(X+f'MaskCrack{g}.png',optimize=True)
# ---------- the two halves, cut along the same line
def cut(sd):
    V=[]
    for t in T:
        c=L[t]; s=(c[:,0]-jx(c[:,2]))*sd; out=[]
        for i in range(3):
            j=(i+1)%3
            if s[i]>=0: out.append(c[i])
            if (s[i]>=0)!=(s[j]>=0): out.append(c[i]+(c[j]-c[i])*s[i]/(s[i]-s[j]))
        for i in range(1,len(out)-1): V.append([out[0],out[i],out[i+1]])
    return np.array(V)
def subdivide(near,n):                                                    # finer triangles along the line, so the cut follows it
    global T,L
    for _ in range(n):
        c=L[T]; s=c[...,0]-jx(c[...,2]); e=np.linalg.norm(c[:,:,:3]-np.roll(c[:,:,:3],1,1),axis=2).max(1); k=(np.abs(s).min(1)<.10)&(e>near); m=c[k]; a,b,d=m[:,0],m[:,1],m[:,2]; ab,bd,da=(a+b)/2,(b+d)/2,(d+a)/2; new=np.concatenate([np.stack(z,1) for z in((a,ab,da),(ab,b,bd),(da,bd,d),(ab,bd,da))]); al=np.concatenate([c[~k],new]); L=al.reshape(-1,8); T=np.arange(len(L)).reshape(-1,3)
subdivide(.10,3); keep=set()
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
def mat(n,pic):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; b=[x for x in t.nodes if x.type=='BSDF_PRINCIPLED'][0]; i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(X+pic+'.png'); t.links.new(i.outputs['Color'],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.9; return m
def add(n,pts,faces,uvs,m,nor=None,at=None):
    h=bpy.data.meshes.new(n); h.from_pydata([list(map(float,p)) for p in pts],[],faces); u=h.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',np.asarray(uvs,'f').ravel()); h.materials.append(m)
    if nor is not None: h.shade_smooth(); h.normals_split_custom_set([tuple(map(float,x)) for x in nor])
    o=bpy.data.objects.new(n,h); bpy.context.scene.collection.objects.link(o); o.location=at or (0,0,0); return o
mk=mat('MaskCracked','MaskCrack3')
from scipy.spatial import cKDTree
for sd,nm in((1,'MaskLeft'),(-1,'MaskRight')):
    V=cut(sd); k=len(V); F=V.reshape(-1,8); key=np.round(F[:,:3],4); _,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); tri=inv.reshape(-1,3); ok=(tri[:,0]!=tri[:,1])&(tri[:,1]!=tri[:,2])&(tri[:,0]!=tri[:,2]); tri=tri[ok]; C=V[ok].reshape(-1,8)
    nrm=C[:,3:6]/np.maximum(np.linalg.norm(C[:,3:6],axis=1,keepdims=True),1e-6); add(nm,F[ix][:,:3],tri.tolist(),C[:,6:8],mk,nrm); print(nm,len(tri),'triangles')
# the inside of each half: a black lining, a hair behind the outside
blk=bpy.data.materials.new('Lining'); blk.use_nodes=True; [x for x in blk.node_tree.nodes if x.type=='BSDF_PRINCIPLED'][0].inputs['Base Color'].default_value=(.012,.010,.013,1)
for nm in('MaskLeft','MaskRight'):
    o=bpy.data.objects[nm]; h=o.data; pts=np.array([v.co[:] for v in h.vertices]); vn=np.array([v.normal[:] for v in h.vertices]); tri=np.array([p.vertices[:] for p in h.polygons]); q=add(nm+'Inside',pts-.02*vn,tri.tolist(),np.zeros((len(tri)*3,2)),blk); b=bmesh.new(); b.from_mesh(q.data); bmesh.ops.reverse_faces(b,faces=b.faces); b.to_mesh(q.data); q.data.shade_smooth(); m=q.modifiers.new('d','DECIMATE'); m.ratio=.4
# ---------- stones and slabs of ground
st=mat('Stone','Stone')
def solid(n,seed,slab,at):
    r=np.random.default_rng(seed); b=bmesh.new()
    if slab:
        k=7; a=(np.arange(k)+r.uniform(-.25,.25,k))/k*6.283; R=r.uniform(.42,.60,k); lo=np.c_[np.cos(a)*R*1.12,np.sin(a)*R*1.12,np.zeros(k)]; hi=np.c_[np.cos(a)*R*.9,np.sin(a)*R*.9,1+.22*np.cos(a+seed)+r.uniform(-.10,.10,k)]; mid=np.c_[np.cos(a)*R*(1.02+r.uniform(-.07,.07,k)),np.sin(a)*R*(1.02+r.uniform(-.07,.07,k)),r.uniform(.45,.65,k)]; pts=np.r_[lo,mid,hi]
    else: p=r.normal(size=(26,3)); pts=p/np.linalg.norm(p,axis=1,keepdims=True)*r.uniform(.8,1.0,(26,1))*[1,.86,.72]
    vs=[b.verts.new(p) for p in pts]; h=bmesh.ops.convex_hull(b,input=vs); bmesh.ops.delete(b,geom=[v for v in b.verts if not v.link_faces],context='VERTS'); bmesh.ops.dissolve_limit(b,angle_limit=.30,verts=b.verts,edges=b.edges); bmesh.ops.bevel(b,geom=list(b.edges),offset=.045,segments=2,profile=.6,affect='EDGES'); bmesh.ops.triangulate(b,faces=b.faces); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.verts.index_update(); pts=np.array([v.co[:] for v in b.verts]); F=[[v.index for v in f.verts] for f in b.faces]; U=[]
    for f in b.faces: ax=int(np.argmax(np.abs(f.normal))); q=[i for i in range(3) if i!=ax]; U+=[(v.co[q[0]]*.45+.5+seed*.13,v.co[q[1]]*.45+.5) for v in f.verts]
    o=add(n,pts,F,U,st,None,at); o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=.9); mod=o.modifiers.new('w','WEIGHTED_NORMAL'); mod.keep_sharp=True; print(n,len(F),'triangles')
for i in range(3): solid(f'Rock{i+1}',11+i,False,(-6+i*3,14,1)); solid(f'Slab{i+1}',21+i,True,(3+i*3,14,.2))
# ---------- three small marks that tell the script where up, left and front are, and one card for every picture
c=[(x,y,z) for x in(-.1,.1) for y in(-.1,.1) for z in(-.1,.1)]; cf=[[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]]
for n,p in(('RefO',(0,0,0)),('RefX',(8,0,0)),('RefZ',(0,-8,0))): add(n,c,cf,[(0,0)]*24,st,None,p)
A=sorted(f[:-4] for f in os.listdir(X) if f.endswith('.png') and f!='Stone.png')
for i,n in enumerate(A): add('Tex_'+n,[(-1,0,-1),(1,0,-1),(1,0,1),(-1,0,1)],[[0,1,2,3]],[(0,0),(1,0),(1,1),(0,1)],mat(n,n),None,(-9+(i%7)*3,18,2+(i//7)*3))
bpy.ops.object.select_all(action='SELECT'); f=D+'roblox/Voidheart_VFX.fbx'
bpy.ops.export_scene.fbx(filepath=f,use_selection=True,object_types={'MESH'},global_scale=.01,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=True,mesh_smooth_type='OFF',path_mode='COPY',embed_textures=True,bake_anim=False); bpy.ops.wm.save_as_mainfile(filepath=D+'.work/vfx.blend')
# read it back
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f); O=[o for o in bpy.data.objects if o.type=='MESH']; print('%.1f MB'%(os.path.getsize(f)/1e6),len(O),'meshes',len(bpy.data.images),'pictures, all inside:',all(i.packed_file for i in bpy.data.images))
for n in('RefX','RefZ','MaskLeft','MaskRight','MaskLeftInside','MaskRightInside'): o=bpy.data.objects[n]; print(len(o.data.polygons),end=' '); w=np.array([o.matrix_world@v.co for v in o.data.vertices])*100; print(n,((w.max(0)+w.min(0))/2).round(3),(w.max(0)-w.min(0)).round(2))
