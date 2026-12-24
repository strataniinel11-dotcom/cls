"""Effect meshes for Rootling: a root lance, a wrapping root, an arch and a thorn. Run: hxpy small_hollows/Rootling/rig/roots.py"""
import bpy,math,os,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(n,c): m=bpy.data.materials.new(n); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*c,1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.88; return m
BARK,BONE=mat('Bark',(.115,.095,.058)),mat('Thorn',(.56,.5,.37)); nz=lambda v:v/max(1e-9,np.linalg.norm(v))
def cone(p,d,L,r,V,F,M,n=8):
    d=nz(d); a=nz(np.cross(d,[.3,.5,.81])); b=np.cross(d,a); o=len(V)
    for i in range(5):
        u=i/5; V+=[tuple(p+d*L*u+(a*math.cos(t)+b*math.sin(t))*r*(1-u)) for t in np.arange(n)/n*2*math.pi]
    V.append(tuple(p+d*L)); F+=[(o+i*n+j,o+i*n+(j+1)%n,o+i*n+n+(j+1)%n,o+i*n+n+j) for i in range(4) for j in range(n)]+[(o+4*n+j,o+4*n+(j+1)%n,o+5*n) for j in range(n)]; M+=[1]*(len(F)-len(M))
def root(name,fn,r0,both=False,thorns=5,seed=0,N=36,S=14):
    P=np.array([fn(i/(N-1)) for i in range(N)],float); V,F,M,T=[],[],[],[]; n=np.array([1,.13,0.])
    for i in range(N):
        s=i/(N-1); t=nz(P[min(N-1,i+1)]-P[max(0,i-1)]); n=nz(n-t*(n@t)); m=np.cross(t,n); r=r0*(math.sin(math.pi*(.03+.94*s)) if both else (1-.985*s)**.72)*(1+.1*math.sin(i*.9+seed*3)+.05*math.sin(i*2.1+seed))
        V+=[tuple(P[i]+(n*math.cos(a)+m*math.sin(a))*r*(1+.14*math.sin(a*3+seed*5+i*.16))) for a in np.arange(S)/S*2*math.pi+i*.07]; T.append((t,n,m,r))
    F=[(i*S+j,i*S+(j+1)%S,i*S+S+(j+1)%S,i*S+S+j) for i in range(N-1) for j in range(S)]+[tuple(range(S))[::-1],tuple((N-1)*S+j for j in range(S))]; M=[0]*len(F)
    for q in range(thorns):
        i=int((q+1)/(thorns+1.3)*N); t,n,m,r=T[i]; a=q*2.4+seed*9; d=n*math.cos(a)+m*math.sin(a); cone(P[i]+d*r*.7,d+t*.55,r0*1.5*(1-.4*i/N),r0*.36,V,F,M)
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); [me.materials.append(x) for x in(BARK,BONE)]; me.polygons.foreach_set('material_index',M); me.shade_smooth(); me.update(); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.uv.smart_project(); bpy.ops.object.mode_set(mode='OBJECT'); o.select_set(False); return o
h=2.4; A=root('RootLance',lambda u:(h*(.18*u+.34*u*u)+.1*h*math.sin(u*5)*u,.1*h*math.cos(u*4)*u,-.3+(h+.3)*u),.24)
def wr(u): e=min(1,u*1.5); e=e*e*(3-2*e); a=.3+4*u**1.1; return ((2.9-.85*e)*math.cos(a),(2.4-1.35*e)*math.sin(a),-.35+5*u)
W=root('RootWrap',wr,.3,thorns=7,seed=.9,N=64); R=root('RootArch',lambda u:(1.7*(u-.5),.16*math.sin(u*9),-.34+1.1*math.sin(math.pi*u)),.17,True,3,.7)
V,F,M=[],[],[]; cone(np.zeros(3),np.array([0,0,1.]),1.,.11,V,F,M,12); me=bpy.data.meshes.new('Thorn'); me.from_pydata(V,[],F); me.materials.append(BONE); me.shade_smooth(); me.update(); T=bpy.data.objects.new('Thorn',me); bpy.context.collection.objects.link(T)
def only(o,i,name):
    """a copy of o with only the faces of material i: Roblox takes one material per mesh"""
    me=o.data.copy(); import bmesh; b=bmesh.new(); b.from_mesh(me); bmesh.ops.delete(b,geom=[f for f in b.faces if f.material_index!=i],context='FACES'); [setattr(f,'material_index',0) for f in b.faces]; b.to_mesh(me); b.free(); m=o.data.materials[i]; me.materials.clear(); me.materials.append(m); me.name=name; q=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(q); return q
bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active=T; T.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.edge_face_add() if False else None; bpy.ops.uv.smart_project(); bpy.ops.object.mode_set(mode='OBJECT')
G=[]
for i,o in enumerate((A,W,R)):
    n=o.name; o.name=n+'_src'; G+=[(i,only(o,0,n)),(i,only(o,1,n+'_Thorns'))]; bpy.data.objects.remove(o)
for i,o in G+[(3,T)]: o.location=(i*5,0,0); print(o.name,len(o.data.polygons),[round(x,2) for x in o.dimensions])
bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.fbx(filepath=H+'/../Rootling_roots.fbx',use_selection=True,global_scale=1.,apply_scale_options='FBX_SCALE_UNITS',axis_forward='Z',axis_up='Y',mesh_smooth_type='FACE',add_leaf_bones=False)
