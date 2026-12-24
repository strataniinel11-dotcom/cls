"""Build Hexcrawler_master.blend and Hexcrawler.fbx: meshes, painted materials, skeleton, ink outline for renders. 1 unit = 1 stud."""
import bpy,numpy as np,os,sys,math
from mathutils import Vector
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); D=os.path.abspath(H+'/..')+'/'; W=D+'.work/'
from pack import loops; import geo as G
S=5/96.; A=np.array; SM=G.SM
def coll(n):
    c=bpy.data.collections.get(n) or bpy.data.collections.new(n)
    if c.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(c)
    return c
def mat(n):
    m=bpy.data.materials.get('Hexcrawler_'+n)
    if m: return m
    m=bpy.data.materials.new('Hexcrawler_'+n); m.use_nodes=True; nt=m.node_tree; b=[x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'][0]; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(D+f'textures/Hexcrawler_{n}_Color.png',check_existing=True); t.location=(-400,200); nt.links.new(t.outputs['Color'],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.62; b.inputs['Specular IOR Level'].default_value=.22; m.use_backface_culling=True; return m
def inkmat():
    m=bpy.data.materials.new('Hexcrawler_Ink'); m.use_nodes=True; nt=m.node_tree; [nt.nodes.remove(x) for x in list(nt.nodes)]; N=nt.nodes.new; o=N('ShaderNodeOutputMaterial'); e=N('ShaderNodeEmission'); e.inputs[0].default_value=(.0055,.0065,.0065,1); t=N('ShaderNodeBsdfTransparent'); mx=N('ShaderNodeMixShader'); g=N('ShaderNodeNewGeometry'); lp=N('ShaderNodeLightPath'); a=N('ShaderNodeMath'); a.operation='SUBTRACT'; a.inputs[0].default_value=1; b=N('ShaderNodeMath'); b.operation='MULTIPLY'; k=nt.links.new
    k(g.outputs['Backfacing'],a.inputs[1]); k(a.outputs[0],b.inputs[0]); k(lp.outputs['Is Camera Ray'],b.inputs[1]); k(b.outputs[0],mx.inputs[0]); k(t.outputs[0],mx.inputs[1]); k(e.outputs[0],mx.inputs[2]); k(mx.outputs[0],o.inputs[0]); m.use_backface_culling=True; return m
# ---------------------------------------------------------------- skeleton
def bones():
    B=[('Root',None,(0,0,0)),('Thorax','Root',(0,0,88)),('Neck','Thorax',(0,-42,110)),('Head','Neck',(0,-55,117)),('Abdomen1','Thorax',(0,38,112)),('Abdomen2','Abdomen1',(0,90,116)),('Abdomen3','Abdomen2',(0,122,110))]
    for n,k in(('Front','F'),('Mid','M'),('Rear','R')):
        for sd,s in(('Left',1),('Right',-1)):
            p='Thorax'
            for i,g in enumerate(('Coxa','Femur','Tibia','Metatarsus','Foot')): h=A(G.J[k][i],float)*[s,1,1]; b=sd+n+g; B.append((b,p,tuple(h))); p=b
    return B
BONES=bones(); NAMES=[b[0] for b in BONES]
def weights(n,V,PT,AT,side):
    """list of (bone, weight array)"""
    o=np.ones(len(V)); y=V[:,1]
    if n=='skull': return [('Head',o)]
    if n=='body': k=np.where(PT==1,SM(1.05,-.1,AT[:,0])*.85+.15,np.where(PT==2,SM(1.05,-.1,AT[:,0])*.15+0,0)); kn=np.where((PT>=1)&(PT<=2),1-k,0)*np.where(PT==2,SM(1.1,.2,AT[:,0]),1); kh=k; return [('Head',kh*.6),('Neck',kn+kh*.4),('Thorax',1-kh-kn)]
    if n=='shell':
        a2=SM(80,100,y); a3=SM(113,131,y); a1=SM(34,54,y); k=np.where(PT>=20,PT-10,PT); R=(PT!=18); g=np.zeros((4,len(V))); g[0]=1-a1; g[1]=a1*(1-a2); g[2]=a1*a2*(1-a3); g[3]=a1*a2*a3
        own={10:0,11:0,12:1,13:1,14:2,15:2,16:3,17:3}
        for q,b in own.items(): m=R&(k==q); g[:,m]=0; g[b,m]=1
        return list(zip(('Thorax','Abdomen1','Abdomen2','Abdomen3'),g))
    sd='Left' if side>0 else 'Right'; nm=dict(F='Front',M='Mid',R='Rear')[n[-1]]; b=lambda g:sd+nm+g; sg=('Coxa','Femur','Tibia','Metatarsus','Foot'); own=np.where(PT>=44,4,np.where(PT>=40,PT-39,PT-30)); return [(b(g),(own==i)*1.) for i,g in enumerate(sg)]
def gn(V,F):
    n=np.zeros_like(V)
    for f in F:
        p=V[f]; c=sum(np.cross(p[i]-p[0],p[i+1]-p[0]) for i in range(1,len(f)-1)); n[f]+=c
    _,i=np.unique(np.round(V,2),axis=0,return_inverse=True); i=i.ravel(); a=np.zeros((i.max()+1,3)); np.add.at(a,i,n); return G.nz(a[i])
def build(n,label,tex,side,pick=None,ink=None):
    V,N,AT,PT,F,UV=loops(n); V=V.copy(); N=N.copy(); st=np.cumsum([0]+[len(f) for f in F]); fi=range(len(F)) if pick is None else [i for i,f in enumerate(F) if pick(PT[f[0]])]
    W_=weights(n,V,PT,AT,side); 
    if side<0: V[:,0]*=-1; N[:,0]*=-1
    used=np.zeros(len(V),bool); [used.__setitem__(F[i],True) for i in fi]; ix=np.cumsum(used)-1; faces=[];uv=[]
    for i in fi:
        f=F[i]; u=UV[st[i]:st[i+1]]
        if side<0: f=f[::-1]; u=u[::-1]
        faces.append([int(ix[j]) for j in f]); uv.append(u)
    v=V[used]; nr=N[used]; uv=np.concatenate(uv); m=bpy.data.meshes.new(label); m.from_pydata((v*S).tolist(),[],faces); u=m.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',uv.astype('f').ravel()); m.shade_smooth(); vi=np.empty(len(m.loops),int); m.loops.foreach_get('vertex_index',vi)
    fn=np.zeros((len(m.loops),3)); 
    for p in m.polygons: fn[p.loop_start:p.loop_start+p.loop_total]=p.normal
    ln=nr[vi]; dt=(ln*fn).sum(1); ln=ln+fn*np.clip(.30-dt,0,None)[:,None]*1.2; m.normals_split_custom_set(G.nz(ln).tolist()); m.materials.append(mat(tex)); o=bpy.data.objects.new(label,m); coll('LOW').objects.link(o)
    def vg(ob):
        for b,w in W_:
            w=np.round(w[used],3)
            if w.max()<=0: continue
            g=ob.vertex_groups.new(name=b); [g.add(np.nonzero(w==q)[0].tolist(),float(q),'REPLACE') for q in np.unique(w[w>0])]
    vg(o)
    if ink:
        th=np.full(len(V),.62); th=np.where(PT>=30,.5,th) if n.startswith('leg') else th
        if n=='body': r1=np.hypot(V[:,0],V[:,2]-60); th=np.where((PT==0)&(r1<G.rf(V[:,1])+.35),0,th); th=np.where((PT>=1)&(PT<=3),.35,th); th=np.where(PT==5,.4,th)
        if n=='skull':
            import skull as K; ax=np.abs(V[:,0]); e=np.minimum(K.D['eye'](-ax,V[:,2]),np.where(ax>13,K.ORB(V[:,1],V[:,2]),9)); c=K.D['cheek'](V[:,1],V[:,2]); c2=K.D['cheek2'](V[:,1],V[:,2]); th=.55*np.clip(np.minimum.reduce([np.where(V[:,1]<-66,e,9),np.where(ax>9,c,9),np.where(ax>14,c2,9)])/1.2,0,1); dq=np.where(V[:,1]<-80,np.minimum(K.D['nose'](V[:,0],V[:,2]),K.D['lip'](V[:,0],V[:,2])),9); th=th*np.clip(dq/1.5,0.0,1); th=np.where(PT==1,.5,th)
        if n=='shell': th=np.where(PT>=20,.0,np.where(PT==18,.45,.6))
        g=gn(V,[F[i] for i in fi])[used]; h=bpy.data.meshes.new(label+'_Ink'); h.from_pydata(((v+g*th[used][:,None])*S).tolist(),[],[f[::-1] for f in faces if th[used][f].max()>.02]); h.shade_smooth(); h.materials.append(ink); ho=bpy.data.objects.new(label+'_Ink',h); coll('INK').objects.link(ho); vg(ho)
    return o
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.unit_settings.system='NONE'; [coll(c) for c in('LOW','INK','RIG','REF','STUDIO')]; im=inkmat()
    build('skull','Hexcrawler_Skull','Skull',0,ink=im); build('body','Hexcrawler_Body','Body',0,ink=im); build('shell','Hexcrawler_Shell','Shell',0,lambda p:p!=18,im); build('shell','Hexcrawler_Belly','Shell',0,lambda p:p==18,im)
    for k,n in(('F','Front'),('M','Mid'),('R','Rear')):
        for sd,l in((1,'Left'),(-1,'Right')): build('leg'+k,f'Hexcrawler_{l}{n}Leg','Leg',sd,ink=im)
    ad=bpy.data.armatures.new('Hexcrawler_Rig'); rg=bpy.data.objects.new('Hexcrawler_Rig',ad); coll('RIG').objects.link(rg); bpy.context.view_layer.objects.active=rg; bpy.ops.object.mode_set(mode='EDIT')
    for n,p,h in BONES:
        e=ad.edit_bones.new(n); e.head=A(h)*S; e.tail=e.head+Vector((0,0,.5)); e.roll=0; e.use_deform=n!='Root'
        if p: e.parent=ad.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT'); rg.show_in_front=True
    for o in list(coll('LOW').objects)+list(coll('INK').objects): o.parent=rg; m=o.modifiers.new('Rig','ARMATURE'); m.object=rg
    i=bpy.data.images.load(D+'ref/sheet.jpg'); e=bpy.data.objects.new('REF_sheet',None); e.empty_display_type='IMAGE'; e.data=i; e.empty_display_size=1344*S; e.empty_image_offset=(-261/1344,-(756-378)/756); e.rotation_euler=(math.pi/2,0,0); e.location=(0,20,0); e.hide_render=True; coll('REF').objects.link(e)
    w=bpy.data.worlds.new('Studio'); s.world=w; w.use_nodes=True; bg=[x for x in w.node_tree.nodes if x.type=='BACKGROUND'][0]; bg.inputs[0].default_value=(1,1,1,1); bg.inputs[1].default_value=.80
    for nme,rot,en,ang in(('Key',(50,0,-30),1.0,.4),('Rim',(60,0,160),.35,.6)): l=bpy.data.lights.new(nme,'SUN'); l.energy=en; l.angle=ang; o=bpy.data.objects.new(nme,l); o.rotation_euler=[math.radians(a) for a in rot]; coll('STUDIO').objects.link(o)
    s.render.engine='CYCLES'; s.cycles.samples=32; s.cycles.use_denoising=True; s.view_settings.view_transform='Standard'; s.cycles.transparent_max_bounces=32; c=bpy.data.cameras.new('Cam'); c.type='ORTHO'; c.ortho_scale=320*S; o=bpy.data.objects.new('Cam',c); o.location=(0,-40,85*S); o.rotation_euler=(math.pi/2,0,0); coll('STUDIO').objects.link(o); s.camera=o
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=D+'Hexcrawler_master.blend',compress=True); T=[(o.name,sum(len(p.vertices)-2 for p in o.data.polygons)) for o in coll('LOW').objects]; print(T,'total',sum(t for _,t in T))
    bpy.ops.object.select_all(action='DESELECT'); rg.select_set(True); [o.select_set(True) for o in coll('LOW').objects]
    bpy.ops.export_scene.fbx(filepath=D+'Hexcrawler.fbx',use_selection=True,object_types={'ARMATURE','MESH'},global_scale=1.,apply_scale_options='FBX_SCALE_UNITS',axis_forward='Z',axis_up='Y',use_mesh_modifiers=False,mesh_smooth_type='OFF',add_leaf_bones=False,use_armature_deform_only=False,bake_anim=False,path_mode='COPY',embed_textures=True); print('fbx MB',os.path.getsize(D+'Hexcrawler.fbx')/1e6)
if __name__=='__main__': main()
