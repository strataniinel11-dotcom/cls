"""Build Bellwraith_master.blend and Bellwraith.fbx: meshes, painted materials, skeleton, ink outline for renders. 1 unit = 1 stud."""
import bpy,numpy as np,os,sys,math
from mathutils import Vector
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); D=os.path.abspath(H+'/..')+'/'; W=D+'.work/'
from pack import loops; import geo as G
S=5/115.; A=np.array; SM=G.SM
def coll(n):
    c=bpy.data.collections.get(n) or bpy.data.collections.new(n)
    if c.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(c)
    return c
def mat(n):
    m=bpy.data.materials.get('Bellwraith_'+n)
    if m: return m
    m=bpy.data.materials.new('Bellwraith_'+n); m.use_nodes=True; nt=m.node_tree; b=[x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'][0]; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(D+f'textures/Bellwraith_{n}_Color.png',check_existing=True); t.location=(-400,200); nt.links.new(t.outputs['Color'],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.62; b.inputs['Specular IOR Level'].default_value=.22; m.use_backface_culling=True; return m
def inkmat():
    m=bpy.data.materials.new('Bellwraith_Ink'); m.use_nodes=True; nt=m.node_tree; [nt.nodes.remove(x) for x in list(nt.nodes)]; N=nt.nodes.new; o=N('ShaderNodeOutputMaterial'); e=N('ShaderNodeEmission'); e.inputs[0].default_value=(.0185,.0160,.0300,1); t=N('ShaderNodeBsdfTransparent'); mx=N('ShaderNodeMixShader'); g=N('ShaderNodeNewGeometry'); lp=N('ShaderNodeLightPath'); a=N('ShaderNodeMath'); a.operation='SUBTRACT'; a.inputs[0].default_value=1; b=N('ShaderNodeMath'); b.operation='MULTIPLY'; k=nt.links.new
    k(g.outputs['Backfacing'],a.inputs[1]); k(a.outputs[0],b.inputs[0]); k(lp.outputs['Is Camera Ray'],b.inputs[1]); k(b.outputs[0],mx.inputs[0]); k(t.outputs[0],mx.inputs[1]); k(e.outputs[0],mx.inputs[2]); k(mx.outputs[0],o.inputs[0]); m.use_backface_culling=True; return m
# ---------------------------------------------------------------- skeleton
PAIR=dict(FI='InnerFront',FO='Front',S='Side',BO='Rear',BI='InnerRear')
def bones():
    B=[('Root',None,(0,0,0)),('Body','Root',(0,0,214)),('Bell','Body',(0,0,262)),('Skull','Body',(0,-44,196))]
    for i in range(8): t=i*math.pi/4; B.append((f'BellFlap{i+1}','Bell',(72*math.sin(t),-72*math.cos(t)*G.YS,284)))
    for k in G.KS:
        J,_=G.joints(k)
        for sd,s in(('Left',1),('Right',-1)):
            p='Body'
            for i in range(G.NS[k]): b=f'{sd}{PAIR[k]}{i+1}'; B.append((b,p,tuple(J[i]*[s,1,1]))); p=b
    return B
BONES=bones(); NAMES=[b[0] for b in BONES]
def weights(n,V,PT,AT,side):
    """list of (bone, weight array)"""
    o=np.ones(len(V)); x,y,z=V.T
    if n=='skull': return [('Skull',o)]
    if n in('bell','core'):                                # lobes of the lower bell can beat; bell and underside follow one rule, so they never part
        r,k,u=G.polar(x,y); f=np.round(SM(74,106,r)*SM(318,304,z),3); nb=np.where(u>=0,(k+1)%8,(k-1)%8); h=np.round(.5*SM(.35,1,np.abs(u)),3); L=[]
        for i in range(8): L.append((f'BellFlap{i+1}',f*((k==i)*(1-h)+(nb==i)*h)))
        b=SM(236,258,z) if n=='core' else o; return L+[('Bell',(1-f)*b),('Body',(1-f)*(1-b))]
    k=n[5:]; sd='Left' if side>0 else 'Right'; own=np.floor(AT[:,2]+.01).astype(int); return [(f'{sd}{PAIR[k]}{i+1}',(own==i)*1.) for i in range(G.NS[k])]
def gn(V,F):
    n=np.zeros_like(V)
    for f in F:
        p=V[f]; c=sum(np.cross(p[i]-p[0],p[i+1]-p[0]) for i in range(1,len(f)-1)); n[f]+=c
    _,i=np.unique(np.round(V,2),axis=0,return_inverse=True); i=i.ravel(); a=np.zeros((i.max()+1,3)); np.add.at(a,i,n); return G.nz(a[i])
def build(n,label,tex,side,pick=None,ink=None):
    V,N,AT,PT,F,UV=loops(n.split('_')[0]); V=V.copy(); N=N.copy(); st=np.cumsum([0]+[len(f) for f in F]); fi=range(len(F)) if pick is None else [i for i,f in enumerate(F) if pick(PT[f[0]])]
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
        th=np.full(len(V),1.15 if n=='bell' else 1.05)
        if n=='bell': r=np.hypot(V[:,0],V[:,1]); th=th*SM(G.Lat(27)+1,G.Lat(26),AT[:,0])
        if n=='core': bor=np.minimum(G.eF(V),G.eS(V)); th=th*SM(1.10,1.3,bor); rd=np.min([np.linalg.norm((V-J)-((V-J)@t)[:,None]*t,axis=1)-G.RT[k]+99*(((V-J)@t)<-9) for k in G.KS for s in(1,-1) for J,t in[(G.joints(k)[0][0]*[s,1,1],G.nz((G.joints(k)[0][1]-G.joints(k)[0][0])*[s,1,1]))]],axis=0); th=th*SM(.7,2.3,rd); th=th*SM(263,259,V[:,2])
        if n=='skull':
            import skull as K; ax=np.abs(V[:,0]); d=np.minimum(np.where(ax>5,K.D['rim'](ax,V[:,2]),9),K.D['nose'](V[:,0],V[:,2])); th=np.where(PT==0,1.05*np.clip(d/1.7,0,1),.5)
        g=gn(V,[F[i] for i in fi])[used]; vv=v+g*th[used][:,None]; fnm=lambda q,f:np.cross(q[f[1]]-q[f[0]],q[f[-1]]-q[f[0]]); ok=[th[used][f].max()>.02 and np.dot(fnm(vv,f),fnm(v,f))>0 for f in faces]; h=bpy.data.meshes.new(label+'_Ink'); h.from_pydata(((v+g*th[used][:,None])*S).tolist(),[],[f[::-1] for f,k_ in zip(faces,ok) if k_]); h.shade_smooth(); h.materials.append(ink); ho=bpy.data.objects.new(label+'_Ink',h); coll('INK').objects.link(ho); vg(ho)
    return o
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.unit_settings.system='NONE'; [coll(c) for c in('LOW','INK','RIG','REF','STUDIO')]; im=inkmat()
    build('bell','Bellwraith_Bell','Bell',0,ink=im); build('core','Bellwraith_Body','Body',0,ink=im); build('skull','Bellwraith_Skull','Skull',0,ink=im)
    for q,k in enumerate(G.KS):
        for sd,l in((1,'Left'),(-1,'Right')): build('tent_'+k,f'Bellwraith_{l}{PAIR[k]}Tentacle','Tentacle',sd,lambda p,q=q:p==30+q,im)
    ad=bpy.data.armatures.new('Bellwraith_Rig'); rg=bpy.data.objects.new('Bellwraith_Rig',ad); coll('RIG').objects.link(rg); bpy.context.view_layer.objects.active=rg; bpy.ops.object.mode_set(mode='EDIT')
    for n,p,h in BONES:
        e=ad.edit_bones.new(n); e.head=A(h)*S; e.tail=e.head+Vector((0,0,.3)); e.roll=0; e.use_deform=n!='Root'
        if p: e.parent=ad.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT'); rg.show_in_front=True
    for o in list(coll('LOW').objects)+list(coll('INK').objects): o.parent=rg; m=o.modifiers.new('Rig','ARMATURE'); m.object=rg
    i=bpy.data.images.load(D+'ref/sheet.jpg'); e=bpy.data.objects.new('REF_sheet',None); e.empty_display_type='IMAGE'; e.data=i; e.empty_display_size=1344*S; e.empty_image_offset=(-274.2/1344,-(756-464.4)/1344); e.rotation_euler=(math.pi/2,0,0); e.location=(0,20,0); e.hide_render=True; coll('REF').objects.link(e)
    w=bpy.data.worlds.new('Studio'); s.world=w; w.use_nodes=True; bg=[x for x in w.node_tree.nodes if x.type=='BACKGROUND'][0]; bg.inputs[0].default_value=(1,1,1,1); bg.inputs[1].default_value=.80
    for nme,rot,en,ang in(('Key',(50,0,-30),1.0,.4),('Rim',(60,0,160),.35,.6)): l=bpy.data.lights.new(nme,'SUN'); l.energy=en; l.angle=ang; o=bpy.data.objects.new(nme,l); o.rotation_euler=[math.radians(a) for a in rot]; coll('STUDIO').objects.link(o)
    s.render.engine='CYCLES'; s.cycles.samples=32; s.cycles.use_denoising=True; s.view_settings.view_transform='Standard'; s.cycles.transparent_max_bounces=32; c=bpy.data.cameras.new('Cam'); c.type='ORTHO'; c.ortho_scale=400*S; o=bpy.data.objects.new('Cam',c); o.location=(0,-40,186*S); o.rotation_euler=(math.pi/2,0,0); coll('STUDIO').objects.link(o); s.camera=o
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=D+'Bellwraith_master.blend',compress=True); T=[(o.name,sum(len(p.vertices)-2 for p in o.data.polygons)) for o in coll('LOW').objects]; print(T,'total',sum(t for _,t in T))
    bpy.ops.object.select_all(action='DESELECT'); rg.select_set(True); [o.select_set(True) for o in coll('LOW').objects]
    bpy.ops.export_scene.fbx(filepath=D+'Bellwraith.fbx',use_selection=True,object_types={'ARMATURE','MESH'},global_scale=1.,apply_scale_options='FBX_SCALE_UNITS',axis_forward='Z',axis_up='Y',use_mesh_modifiers=False,mesh_smooth_type='OFF',add_leaf_bones=False,use_armature_deform_only=False,bake_anim=False,path_mode='COPY',embed_textures=True); print('fbx MB',os.path.getsize(D+'Bellwraith.fbx')/1e6)
if __name__=='__main__': main()
