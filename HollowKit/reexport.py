"""Writes the model and animation files of a finished creature again with the size and direction Roblox Studio wants.
hxpy reexport.py <X_animated.blend> <folder with animations/> <model.fbx>...
Studio reads the numbers in the file as studs, so nothing may be scaled down on the way out, and a creature that looks along -Y in Blender has to look along -Z in Studio."""
import sys,os,glob,numpy as np,bpy; B,D=sys.argv[1:3]; MOD=sys.argv[3:]; B=os.path.abspath(B); D=os.path.abspath(D)+'/'
OUT=dict(use_selection=True,global_scale=1.,apply_scale_options='FBX_SCALE_UNITS',axis_forward='Z',axis_up='Y',add_leaf_bones=False)
def look(p):
    """what is in a file: meshes with corners as x, y, z in studs, bones"""
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=p); R={}
    for o in bpy.data.objects:
        if o.type=='MESH': n=len(o.data.vertices); v=np.empty(n*3); o.data.vertices.foreach_get('co',v); w=np.array(o.matrix_world); v=v.reshape(-1,3)@w[:3,:3].T+w[:3,3]; R[o.name]=(v,len(o.data.polygons),[m.name.split('.')[0] for m in o.data.materials if m],len(o.vertex_groups))
    a=[o for o in bpy.data.objects if o.type=='ARMATURE']; H={b.name:np.array(a[0].matrix_world@b.head_local) for b in a[0].data.bones} if a else {}; return R,H
def raw(p):
    d=open(p,'rb').read(); return len(d)
old={p:look(p) for p in MOD}; J=glob.glob(D+'animations/*.fbx'); bpy.ops.wm.open_mainfile(filepath=B); s=bpy.context.scene; rg=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
for c in bpy.context.view_layer.layer_collection.children: c.exclude=False
rg.hide_set(False); rg.hide_viewport=False; act={a.name:a for a in bpy.data.actions}; ad=rg.animation_data
for p in MOD:
    R,H=old[p]; miss=[n for n in R if n not in bpy.data.objects]
    if miss: print('SKIP model',p,'not in the blend:',miss[:5]); continue
    ad.action=None
    for pb in rg.pose.bones: pb.matrix_basis.identity()
    bpy.ops.object.select_all(action='DESELECT'); [(bpy.data.objects[n].hide_set(False),setattr(bpy.data.objects[n],'hide_viewport',False),bpy.data.objects[n].select_set(True)) for n in R]
    if H: rg.select_set(True); bpy.context.view_layer.objects.active=rg
    bpy.ops.export_scene.fbx(filepath=p,object_types={'ARMATURE','MESH'},use_mesh_modifiers=False,mesh_smooth_type='OFF',use_armature_deform_only=False,bake_anim=False,path_mode='COPY',embed_textures=True,**OUT)
n=0
for p in J:
    k=os.path.basename(p)[:-4]; a=act.get(k)
    if not a: print('SKIP clip',k); continue
    ad.action=a
    if a.slots: ad.action_slot=a.slots[0]
    e=int(round(a.frame_range[1])); fcs=a.layers[0].strips[0].channelbags[0].fcurves
    for fc in fcs: q=fc.keyframe_points.insert(-1,1. if fc.data_path.endswith('quaternion') and fc.array_index==0 else 0.,options={'FAST'}); q.interpolation='CONSTANT'; fc.update()
    s.frame_start=0; s.frame_end=e; s.frame_set(-1); bpy.ops.object.select_all(action='DESELECT'); rg.select_set(True); bpy.context.view_layer.objects.active=rg
    bpy.ops.export_scene.fbx(filepath=p,object_types={'ARMATURE'},use_armature_deform_only=False,bake_anim=True,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,bake_anim_force_startend_keying=True,bake_anim_step=1,bake_anim_simplify_factor=0,**OUT); n+=1
for p in MOD:                                            # the same mesh as before, only bigger and turned round
    R,H=old[p]; R2,H2=look(p); assert set(R)==set(R2) and set(H)==set(H2),(set(R)^set(R2)); w=0
    X=np.concatenate([R[k][0] for k in R]); Y=np.concatenate([R2[k][0] for k in R]); assert X.shape==Y.shape; h=np.ptp(Y,axis=0)
    sc=np.ptp(Y[:,2])/np.ptp(X[:,2]); w=min(abs(X*sc*q-Y).max() for q in(np.array([1,1,1]),np.array([-1,-1,1]))); assert w<.01,w; assert all(R[k][1:]==R2[k][1:] for k in R)
    print('model',os.path.basename(p),'height %.2f'%h[2],'grew x%.0f'%sc,'worst point %.4f'%w,len(R),'meshes',len(H2),'bones')
print(os.path.basename(B),n,'of',len(J),'clips')
