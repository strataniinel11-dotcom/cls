"""Builds VoidGoliath_VFX.fbx: one small sheet for every picture (Tex_<name>) and the solid pieces the effects are made of. Run: hxpy meshes.py"""
import os,math,bpy,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); P=H+'/pictures/'
bpy.ops.wm.read_factory_settings(use_empty=True); rnd=lambda s:(lambda x:x-math.floor(x))(math.sin(s*127.1+311.7)*43758.5453)
def obj(n,V,F,ma,UV=None):
    me=bpy.data.meshes.new(n); me.from_pydata([tuple(map(float,v)) for v in V],[],F); me.materials.append(ma); l=me.uv_layers.new(name='UVMap'); UV=UV or [(V[q][0]*.3+V[q][1]*.2+.5,V[q][2]*.3+.5) for f in F for q in f]; l.data.foreach_set('uv',np.array(UV,float).ravel()); assert not me.validate(); me.update(); o=bpy.data.objects.new(n,me); bpy.context.collection.objects.link(o)
    import bmesh; b=bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b,faces=b.faces); v=b.calc_volume(signed=True); closed=all(e.is_manifold for e in b.edges); assert closed,n
    if v<0: bmesh.ops.reverse_faces(b,faces=b.faces)
    b.to_mesh(me); b.free(); return o
def mat(n,c=(.4,.38,.36),img=None):
    q=bpy.data.materials.new(n); q.use_nodes=True; b=q.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.95
    if img: t=q.node_tree.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(img); q.node_tree.links.new(t.outputs['Color'],b.inputs['Base Color'])
    else: b.inputs['Base Color'].default_value=(*c,1)
    return q
L=[]; box=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
for i,f in enumerate(sorted(os.listdir(P))):
    n=f[:-4]; V=[(x*1.5,y*.05,z*1.5) for x in(-1,1) for y in(-1,1) for z in(-1,1)]; o=obj('Tex_'+n,V,box,mat('Pic_'+n,img=P+f),[((V[q][0]+1.5)/3,(V[q][2]+1.5)/3) for g in box for q in g]); o.location=(i%7*3.5,0,1.6+i//7*3.5); L.append(o)
st=mat('Stone')
# broken slab of ground, foot at the bottom
OUT=[(-.50,0),(-.56,.34),(-.46,.70),(-.21,.84),(-.09,1),(.17,.92),(.29,.69),(.52,.60),(.49,.28),(.43,0)]; n=len(OUT); V=[(x*3,-.5,y*4) for x,y in OUT]+[((x*.84+.03*(i%2))*3,.5+.15*(i%3),y*.93*4) for i,(x,y) in enumerate(OUT)]+[(0,-.69,1.7),(0,.81,1.7)]
L.append(obj('StonePlate',V,[g for i in range(n) for j in[(i+1)%n] for g in((2*n,i,j),(2*n+1,n+j,n+i),(i,n+i,n+j),(i,n+j,j))],st))
# chipped stone: a cut-down block, not a ball
import bmesh; b=bmesh.new(); bmesh.ops.create_cube(b,size=2.)
for i in range(9):
    a,e=rnd(i)*6.283,math.asin(2*rnd(i+20)-1); d=np.array([math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)]); r=bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=d*(.80+.22*rnd(i+40)),plane_no=d,clear_outer=True); bmesh.ops.edgeloop_fill(b,edges=[q for q in r['geom_cut'] if isinstance(q,bmesh.types.BMEdge)])
bmesh.ops.triangulate(b,faces=b.faces); b.verts.index_update(); L.append(obj('StoneShard',[v.co[:] for v in b.verts],[[v.index for v in f.verts] for f in b.faces],st)); b.free()
# round piece of ground with a torn underside, flat on top
def slab(R,h,n,rows=7,sd=1.):
    V=[(0,0,0)]
    for j in range(rows+1):
        y=j/rows
        for i in range(n): a=2*math.pi*i/n; e=1+.09*math.sin(a*5+sd)+.06*math.sin(a*11+sd)-.30*y*(.6+.5*math.sin(a*3+y*4+sd)); V.append((math.cos(a)*R*e*(1-.16*y),math.sin(a)*R*e*(1-.16*y),0 if j==0 else -y*h*(1+.35*math.sin(a*4+2+sd))+.05*rnd(i*7+j*3+sd)))
    V.append((0,0,-h*1.5)); I=lambda j,i:1+j*n+i%n
    return V,[(0,I(0,i),I(0,i+1)) for i in range(n)]+[(I(j,i),I(j+1,i),I(j+1,i+1),I(j,i+1)) for j in range(rows) for i in range(n)]+[(I(rows,i),len(V)-1,I(rows,i+1)) for i in range(n)]
L.append(obj('GroundSlab',*slab(4.9,3.,30),st))
# one slab of a tear: a bar whose two ends are broken off at different depths. 1 stud in every direction
def bar(k):
    m=5; V=[]
    for s in(-1,1):
        for i in range(m+1):
            z=-.5+i/m; r=rnd(i*3+s*7+k); x=s*(.5-(.0 if i==(2 if s>0 else 3) else .012+.075*r))
            for y in(-.5,.5): V.append((x,y,z))
    A=lambda s,i,y:(0 if s<0 else 2*(m+1))+2*i+y; F=[]
    for i in range(m): F+=[(A(-1,i,0),A(-1,i,1),A(-1,i+1,1),A(-1,i+1,0)),(A(1,i,0),A(1,i+1,0),A(1,i+1,1),A(1,i,1)),(A(-1,i,0),A(-1,i+1,0),A(1,i+1,0),A(1,i,0)),(A(-1,i,1),A(1,i,1),A(1,i+1,1),A(-1,i+1,1))]
    return V,F+[(A(-1,0,0),A(1,0,0),A(1,0,1),A(-1,0,1)),(A(-1,m,0),A(-1,m,1),A(1,m,1),A(1,m,0))]
L.append(obj('TearSlab',*bar(3),mat('Black',(.01,.01,.012))))
# the end of the tongue, wrapped 1.9 times round its prey
def tube(Q,rad,S=12):
    Q=np.array(Q,float); N=len(Q); V=[]; n=np.array([0,0,1.])
    for i in range(N):
        t=Q[min(N-1,i+1)]-Q[max(0,i-1)]; t/=np.linalg.norm(t); n=n-t*(n@t); n/=np.linalg.norm(n); q=np.cross(n,t); V+=[Q[i]+(q*math.cos(2*math.pi*j/S)*1.12+n*math.sin(2*math.pi*j/S)*.86)*rad(i/(N-1)) for j in range(S)]
    F=[(i*S+j,i*S+(j+1)%S,i*S+S+(j+1)%S,i*S+S+j) for i in range(N-1) for j in range(S)]
    for e in(0,N-1): V.append(Q[e]); F+=[(len(V)-1,e*S+j,e*S+(j+1)%S) for j in range(S)]
    return V,F
o=obj('TongueCoil',*tube([(math.cos(u*12+1.6)*1.75,-math.sin(u*12+1.6)*1.25,-1.+2.1*u) for u in np.linspace(0,1,64)],lambda s:.40*(1-s*.95)**.6),mat('Flesh',(.30,.04,.055))); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); L.append(o)
for i,o in enumerate(L[-6:] if False else [q for q in L if not q.name.startswith('Tex_')]): o.location=(i*9-8,0,15.5)
for o in L:                                              # exactly around its own middle, so size and place mean the same in Studio
    v=np.array([q.co[:] for q in o.data.vertices]); c=(v.min(0)+v.max(0))/2; o.data.vertices.foreach_set('co',(v-c).ravel()); o.data.update()
bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.fbx(filepath=H+'/VoidGoliath_VFX.fbx',use_selection=True,object_types={'MESH'},global_scale=1.,apply_scale_options='FBX_SCALE_UNITS',axis_forward='Z',axis_up='Y',bake_space_transform=True,mesh_smooth_type='FACE',path_mode='COPY',embed_textures=True)
print([(o.name,[round(x,2) for x in o.dimensions],sum(len(p.vertices)-2 for p in o.data.polygons)) for o in L if o.name[:4]!='Tex_'],len(L)); print(os.path.getsize(H+'/VoidGoliath_VFX.fbx')//1024,'KB')
# pieces for the test viewer
import json; json.dump({o.name:dict(size=list(o.dimensions),v=[round(c,4) for p in o.data.polygons for t in range(len(p.vertices)-2) for q in(p.vertices[0],p.vertices[t+1],p.vertices[t+2]) for c in(lambda w:(-w[0],w[2],w[1]))(o.data.vertices[q].co)]) for o in L if o.name[:4]!='Tex_'},open(os.environ.get('VIEW','/tmp/m.json'),'w'))
