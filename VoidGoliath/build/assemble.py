"""One blend and one FBX per creature: whole meshes, painted maps, skeleton with skin weights, ink outline for renders. 1 unit = 1 stud.
python assemble.py <creature>"""
import bpy,sys,os,math,importlib; from lib import *; from pack import loops; from mathutils import Vector; import rigs
from scipy.sparse import coo_matrix
S=1/17; D=os.path.abspath(H+'/..')+'/'; c=sys.argv[1]; M=importlib.import_module(c); NM=M.NAME; R=rigs.R; ren=R.get('rename',{}); un=getattr(M,'unlean',lambda p:p)
CB=[b[0] for b in R['centre']]; SB={b[0]:b for b in R['side']}; CD={b[0]:b for b in R['centre']}
def coll(n):
    k=bpy.data.collections.get(n) or bpy.data.collections.new(n)
    if k.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(k)
    return k
def mat(g):
    m=bpy.data.materials.new(f'{NM}_{g}'); m.use_nodes=True; nt=m.node_tree; b=[x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'][0]; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(D+f'textures/{NM}_{g}_Color.png',check_existing=True); t.location=(-400,200); nt.links.new(t.outputs['Color'],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.78; b.inputs['Specular IOR Level'].default_value=.18; m.use_backface_culling=True; return m
def inkmat():
    m=bpy.data.materials.new(NM+'_Ink'); m.use_nodes=True; nt=m.node_tree; [nt.nodes.remove(x) for x in list(nt.nodes)]; N=nt.nodes.new; o=N('ShaderNodeOutputMaterial'); e=N('ShaderNodeEmission'); e.inputs[0].default_value=(.0022,.0022,.0028,1); t=N('ShaderNodeBsdfTransparent'); mx=N('ShaderNodeMixShader'); g=N('ShaderNodeNewGeometry'); lp=N('ShaderNodeLightPath'); a=N('ShaderNodeMath'); a.operation='SUBTRACT'; a.inputs[0].default_value=1; b=N('ShaderNodeMath'); b.operation='MULTIPLY'; k=nt.links.new
    k(g.outputs['Backfacing'],a.inputs[1]); k(a.outputs[0],b.inputs[0]); k(lp.outputs['Is Camera Ray'],b.inputs[1]); k(b.outputs[0],mx.inputs[0]); k(t.outputs[0],mx.inputs[1]); k(e.outputs[0],mx.inputs[2]); k(mx.outputs[0],o.inputs[0]); m.use_backface_culling=True; return m
def segd(P,a,b): a=A(un(a),float); b=A(un(b),float); e=b-a; h=np.clip(((P-a)@e)/(e@e),0,1); return np.linalg.norm(P-a-h[:,None]*e,axis=1)
def skin(g,V,F):
    """weights for the creature's left half: bone name -> array"""
    pid=g.ids(V)[0]; nm=A([p.name for p in g.parts])[pid]; one=np.ones(len(V))
    if g.name=='Cloak': W_=rigs.cloak(V)
    elif g.name=='Hood': W_=rigs.hood(V,nm)
    elif g.name in('Spikes','Skull','Jaw'): return [dict(Spikes='Chest',Skull='Head',Jaw='Jaw')[g.name]],one[:,None]
    else:
        W_={}
        for k in np.unique(nm):
            q=np.where(nm==k)[0]; bs=rigs.allowed(k); d=np.stack([segd(V[q],*SB[b][2:]) for b in bs],-1); w=1/np.maximum(d,.5)**5; w/=w.sum(1,keepdims=True)
            for a,b in enumerate(bs): W_.setdefault(b,np.zeros(len(V)))[q]=w[:,a]
    names=list(W_); w=np.stack([W_[b] for b in names],-1); E=np.concatenate([np.stack([f,np.roll(f,-1)],-1) for f in map(np.asarray,F)]); K=coo_matrix((np.ones(len(E)*2),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(len(V),)*2).tocsr(); K.data[:]=1; dg=np.asarray(K.sum(1)).ravel()[:,None]
    for _ in range(dict(Cloak=1,Hood=6).get(g.name,8)): w=.5*w+.5*(K@w)/dg
    return names,w
def top4(w):
    o=np.argsort(-w,1)[:,4:]; np.put_along_axis(w,o,0,1); w[w<.02]=0; w/=w.sum(1,keepdims=True); w=np.round(w,3); i=w.argmax(1); w[np.arange(len(w)),i]+=1-w.sum(1); return w
nice=lambda b,s='':(s+ren.get(b,b)) if b in SB else b
def whole(g):
    V,N,_,_,F,UV=loops(f'{c}_{g.name}'); st=np.cumsum([0]+[len(f) for f in F]); n,w=skin(g,V,F); full=[nice(b,s) for b in n for s in(('Left','Right') if b in SB else ('',))]
    if not g.sym: return V,N,F,UV,n,top4(w)
    seam=np.abs(V[:,0])<1e-6; wl=np.zeros((len(V),len(full))); wr=wl.copy()
    for j,b in enumerate(n):
        if b in SB: a,b_=full.index('Left'+ren.get(b,b)),full.index('Right'+ren.get(b,b)); wl[:,a]+=w[:,j]; wr[:,b_]+=w[:,j]
        else: a=full.index(b); wl[:,a]+=w[:,j]; wr[:,a]+=w[:,j]
    wl[seam]=wr[seam]=(wl[seam]+wr[seam])/2; ix=np.where(seam,np.arange(len(V)),np.cumsum(~seam)-1+len(V)); keep=~seam
    F2=[[int(ix[q]) for q in f[::-1]] for f in F]; UV2=np.concatenate([UV[a:b][::-1] for a,b in zip(st[:-1],st[1:])]); m=A([-1,1,1]); return np.concatenate([V,(V*m)[keep]]),np.concatenate([N,(N*m)[keep]]),F+F2,np.concatenate([UV,UV2]),full,top4(np.concatenate([wl,wr[keep]]))
def build(g,ink):
    V,N,F,UV,names,w=whole(g); label=f'{NM}_{g.name}'; m=bpy.data.meshes.new(label); m.from_pydata((V*S).tolist(),[],F); u=m.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',UV.astype('f').ravel()); m.shade_smooth(); vi=np.empty(len(m.loops),int); m.loops.foreach_get('vertex_index',vi); fn=np.repeat(A([p.normal[:] for p in m.polygons]),[p.loop_total for p in m.polygons],0)
    ln=N[vi]; dt=(ln*fn).sum(1); ln=ln+fn*np.clip(.30-dt,0,None)[:,None]*1.2; m.normals_split_custom_set(nz(ln).tolist()); m.materials.append(mat(g.name)); o=bpy.data.objects.new(label,m); coll('LOW').objects.link(o)
    def vg(ob):
        for j,b in enumerate(names):
            if w[:,j].max()<=0: continue
            q_=ob.vertex_groups.new(name=b); [q_.add(np.nonzero(w[:,j]==q)[0].tolist(),float(q),'REPLACE') for q in np.unique(w[w[:,j]>0,j])]
    vg(o); pid,d,d2,C,cu,_=g.ids(V); mats=A([p.mat for p in g.parts])[pid]; th=np.full(len(V),dict(Cloak=1.25,Hood=1.1,Feet=1.0,Spikes=.8,Skull=.7,Jaw=.7)[g.name]); th[mats=='tooth']=.22; th[np.isin(mats,['dark','glow'])]=0; th[mats=='claw']*=.8
    for j,i in enumerate(cu):
        if g.parts[i].mat=='dark' and g.name!='Cloak': th*=SM(.1,1.3,C[:,j])
    th*=SM(.25,1.5,d2-d)*.85+.15
    for h_ in M.G:                                         # no outline where another piece already covers
        if h_ is not g: b0,b1=h_.bounds(); b0=b0.copy(); b0[0]=-b1[0]; i=np.where(((V>b0-3)&(V<b1+3)).all(1))[0]; th[i]*=SM(-.6,.5,h_.field(V[i])) if len(i) else 1
    if g.floor: th*=SM(.05,1.2,V[:,2])
    g_=np.zeros_like(V); T=[(f[0],f[j],f[j+1]) for f in F for j in range(1,len(f)-1)]; T=A(T); nn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); [np.add.at(g_,T[:,k],nn) for k in range(3)]; g_=nz(g_); vv=V+g_*th[:,None]; n2=np.cross(vv[T[:,1]]-vv[T[:,0]],vv[T[:,2]]-vv[T[:,0]]); ok=((nn*n2).sum(1)>0)&(th[T].max(1)>.03); h=bpy.data.meshes.new(label+'_Ink'); h.from_pydata((vv*S).tolist(),[],T[ok][:,::-1].tolist()); h.shade_smooth(); h.materials.append(ink); ho=bpy.data.objects.new(label+'_Ink',h); coll('INK').objects.link(ho); vg(ho)
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.unit_settings.system='NONE'; [coll(q) for q in('LOW','INK','RIG','REF','STUDIO')]; im=inkmat(); [build(g,im) for g in M.G]
ad=bpy.data.armatures.new(NM+'_Rig'); rg=bpy.data.objects.new(NM+'_Rig',ad); coll('RIG').objects.link(rg); bpy.context.view_layer.objects.active=rg; bpy.ops.object.mode_set(mode='EDIT'); BL=[('Root',None,(0,0,0),(0,0,6))]+[(n,p,un(a),un(b)) for n,p,a,b in R['centre']]+[(nice(n,sd),nice(p,sd),A(un(a))*[k,1,1],A(un(b))*[k,1,1]) for sd,k in(('Left',1),('Right',-1)) for n,p,a,b in R['side']]
for n,p,a,b in BL:
    e=ad.edit_bones.new(n); e.head=A(a,float)*S; e.tail=A(b,float)*S; e.roll=0; e.use_deform=n!='Root'
    if p: e.parent=ad.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT'); rg.show_in_front=True
for o in list(coll('LOW').objects)+list(coll('INK').objects): o.parent=rg; m=o.modifiers.new('Rig','ARMATURE'); m.object=rg
i=bpy.data.images.load(D+'ref/sheet.jpg'); e=bpy.data.objects.new('REF_sheet',None); e.empty_display_type='IMAGE'; e.data=i; e.empty_display_size=1344*S; v=M.VIEWS[0]; e.empty_image_offset=(-v[2]/1344,-(756-v[3])/1344); e.rotation_euler=(math.pi/2,0,0); e.location=(0,16,0); e.hide_render=True; coll('REF').objects.link(e)
w=bpy.data.worlds.new('Studio'); s.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(1,1,1,1); bg.inputs[1].default_value=.86
for nme,rot,en,ang in(('Key',(50,0,-24),.75,.5),('Rim',(60,0,160),.25,.6)): l=bpy.data.lights.new(nme,'SUN'); l.energy=en; l.angle=ang; o=bpy.data.objects.new(nme,l); o.rotation_euler=[math.radians(a) for a in rot]; coll('STUDIO').objects.link(o)
s.render.engine='CYCLES'; s.cycles.samples=32; s.cycles.use_denoising=True; s.view_settings.view_transform='Standard'; s.cycles.transparent_max_bounces=32; q=bpy.data.cameras.new('Cam'); q.type='ORTHO'; q.ortho_scale=500*S; o=bpy.data.objects.new('Cam',q); o.location=(0,-60,220*S); o.rotation_euler=(math.pi/2,0,0); coll('STUDIO').objects.link(o); s.camera=o
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=D+NM+'.blend',compress=True); T=[(o.name,sum(len(p.vertices)-2 for p in o.data.polygons)) for o in coll('LOW').objects]; print(T,'total',sum(t for _,t in T),'bones',len(BL)); assert max(t for _,t in T)<20000
bpy.ops.object.select_all(action='DESELECT'); rg.select_set(True); [o.select_set(True) for o in coll('LOW').objects]
bpy.ops.export_scene.fbx(filepath=D+NM+'.fbx',use_selection=True,object_types={'ARMATURE','MESH'},global_scale=1.,apply_scale_options='FBX_SCALE_UNITS',axis_forward='Z',axis_up='Y',use_mesh_modifiers=False,mesh_smooth_type='OFF',add_leaf_bones=False,use_armature_deform_only=False,bake_anim=False,path_mode='COPY',embed_textures=True); print(NM,'fbx MB',round(os.path.getsize(D+NM+'.fbx')/1e6,1))
