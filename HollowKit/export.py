"""One 60 FPS animation file per movement, plus a .blend with every movement as an action.
hxpy export.py <Creature folder> <master .blend> <Name>   (reads <folder>/anim/moves.py)"""
import sys,os,runpy,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); D,blend,NAME=sys.argv[1:4]; D=os.path.abspath(D)+'/'; sys.path[:0]=[D+'anim',H]; import moves; from rig import T; from scipy.spatial.transform import Rotation as Q; import bpy
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend)); s=bpy.context.scene; s.render.fps=60; rg=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; rg.hide_set(False); rg.hide_viewport=False; assert abs(np.array(rg.matrix_world)-np.eye(4)).max()<1e-4 and max(np.abs(np.array(rg.data.bones[n].matrix_local.to_3x3())-moves.k.r.rest[i]).max() for i,n in enumerate(moves.k.r.names))<1e-3
for pb in rg.pose.bones: pb.rotation_mode='QUATERNION'
for c in bpy.context.view_layer.layer_collection.children: c.exclude=False
rg.animation_data_clear(); rg.animation_data_create(); os.makedirs(D+'animations',exist_ok=True); r=moves.k.r; M=r.rest; LONG={x['id']:''.join(w[:1].upper()+w[1:] for w in x['name'].replace('-',' ').split()) for x in moves.S}; LONG['rage']='EnragedIdle'
for x in moves.S:
    if x['id']+'_miss' in moves.k.out: LONG[x['id']+'_miss']=LONG[x['id']]+'_Miss'
one=os.environ.get('ONLY'); MV={b for o in moves.k.out.values() for b in range(r.n) if abs(o['t'][:,b]).max()>1e-4}|{0}
for k,o in moves.k.out.items():
    if one and k!=one: continue
    L,t=o['L'],o['t']
    if o['loop']: L,t=np.concatenate([L,L[:1]]),np.concatenate([t,t[:1]])
    n=len(L); act=bpy.data.actions.new(f'{NAME}_{LONG[k]}'); act.use_fake_user=True; rg.animation_data.action=act; q=Q.from_matrix((T(M)@L@M).reshape(-1,3,3)).as_quat().reshape(n,r.n,4)[...,[3,0,1,2]]
    for i in range(1,n): g=(q[i]*q[i-1]).sum(-1)<0; q[i][g]*=-1
    loc=np.einsum('fbi,bij->fbj',t,M)
    for b,nm in enumerate(r.names):
        for path,v in(('location',loc[:,b]),('rotation_quaternion',q[:,b])):
            if path=='location' and b not in MV: continue
            for i in range(v.shape[1]): fc=act.fcurve_ensure_for_datablock(rg,f'pose.bones["{nm}"].{path}',index=i,group_name=nm); fc.keyframe_points.add(n+1); fc.keyframe_points.foreach_set('co',np.c_[np.arange(-1,n),np.r_[1. if path[0]=='r' and i==0 else 0.,v[:,i]]].ravel()); fc.keyframe_points.foreach_set('interpolation',[0]+[1]*n); fc.update()
    s.frame_start=0; s.frame_end=n-1; s.frame_set(-1); bpy.ops.object.select_all(action='DESELECT'); rg.select_set(True); bpy.context.view_layer.objects.active=rg
    bpy.ops.export_scene.fbx(filepath=D+f'animations/{NAME}_{LONG[k]}.fbx',use_selection=True,object_types={'ARMATURE'},global_scale=1.,apply_scale_options='FBX_SCALE_UNITS',axis_forward='Z',axis_up='Y',add_leaf_bones=False,use_armature_deform_only=False,bake_anim=True,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,bake_anim_force_startend_keying=True,bake_anim_step=1,bake_anim_simplify_factor=0)
    f=n//2; s.frame_set(f); bpy.context.view_layer.update(); e=max(np.abs(np.array(rg.pose.bones[nm].matrix)[:3,3]-o['X'][f%len(o['X']),b]).max() for b,nm in enumerate(r.names)); assert e<2e-2,(k,e)
    for fc in list(act.layers[0].strips[0].channelbags[0].fcurves): fc.keyframe_points.remove(fc.keyframe_points[0]); fc.update()
if not one:
    a=bpy.data.actions[f'{NAME}_Idle']; rg.animation_data.action=a; s.frame_start=0; s.frame_end=int(a.frame_range[1]); s.frame_set(0); bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=D+f'{NAME}_animated.blend',compress=True)
    # read two files back the way Studio would and compare bone positions with the plan
    for k in(moves.S[-1]['id'],'walk' if 'walk' in moves.k.out else 'idle'):
        bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=D+f'animations/{NAME}_{LONG[k]}.fbx'); a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; bpy.context.view_layer.objects.active=a; bpy.ops.object.mode_set(mode='EDIT'); [setattr(b,'use_connect',False) for b in a.data.edit_bones]; bpy.ops.object.mode_set(mode='OBJECT'); o=moves.k.out[k]; f=len(o['X'])//3; sc=bpy.context.scene; f0=int(a.animation_data.action.frame_range[0]); fr=(f+0)*sc.render.fps/60
        P=lambda:np.array([(a.matrix_world@a.pose.bones[nm].matrix).translation[:] for nm in r.names]); a.data.pose_position='REST'; bpy.context.view_layer.update(); A=np.c_[P(),np.ones(r.n)]; fit=np.linalg.lstsq(A,r.head,rcond=None)[0]; rest=np.abs(A@fit-r.head).max()   # units and axes from the rest pose
        a.data.pose_position='POSE'; sc.frame_set(int(f0+fr)); bpy.context.view_layer.update(); w=np.abs(np.c_[P(),np.ones(r.n)]@fit-o['X'][f]).max(); assert rest<.01 and w<.05,(k,rest,w)
        print('read back',k,'frame',f,'fps',sc.render.fps,'length',a.animation_data.action.frame_range[:],'bones',len(a.data.bones),'worst joint error %.3f studs'%w)
print(len(os.listdir(D+'animations')),'files',sum(os.path.getsize(D+'animations/'+f) for f in os.listdir(D+'animations'))//1024,'KB')
