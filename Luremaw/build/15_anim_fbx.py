"""One FBX per clip at 60 FPS on the Luremaw skeleton, plus a master .blend with every clip as an action. python3 build/15_anim_fbx.py"""
import bpy,sys,os,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import rig as r, anim_bake as B; from mathutils import Matrix
D=os.path.abspath(r.D)+'/'; bpy.ops.wm.open_mainfile(filepath=D+'Luremaw_master.blend'); s=bpy.context.scene; s.render.fps=60; rg=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; rg.hide_set(False); rg.hide_viewport=False; A=np.array(rg.matrix_world); Ai=np.linalg.inv(A); R={b.name:np.array(b.matrix_local) for b in rg.data.bones}
for pb in rg.pose.bones: pb.rotation_mode='QUATERNION'
rg.animation_data_create(); os.makedirs(D+'animations',exist_ok=True); NM=dict(idle='Idle',walk='Walk',run='Run',flinch='Flinch',stagger='Stagger',death='Death',swipe='HeavyClawSwipe',slam='GroundPoundSlam',whip='LureWhip_Hit',whip_miss='LureWhip_Miss',pounce='PredatorPounce_Hit',pounce_miss='PredatorPounce_Miss',roar='MimicBaitRoar',rage='EnragedIdle')
for k,ps in B.OUT.items():
    if k in('idle','walk','run','rage'): ps=ps+[ps[0]]
    act=bpy.data.actions.new('Luremaw_'+NM[k]); act.use_fake_user=True; rg.animation_data.action=act; n=len(ps); tr={b:np.zeros((n,7)) for b in r.NAMES}
    for f,p in enumerate(ps):
        W=r.world(p); G={}
        for b in r.NAMES:
            m=W[b].copy(); m[:3,3]*=r.S; G[b]=Ai@m@A@R[b]; q=r.BONES[b]['parent']; loc=np.linalg.inv(R[b])@G[b] if q is None else np.linalg.inv(np.linalg.inv(R[q])@R[b])@np.linalg.inv(G[q])@G[b]; l,rot,_=Matrix(loc.tolist()).decompose(); v=np.r_[l,rot]
            if f and (tr[b][f-1,3:]*v[3:]).sum()<0: v[3:]*=-1
            tr[b][f]=v
    for b in r.NAMES:
        for path,off,c in(('location',0,3),('rotation_quaternion',3,4)):
            if path=='location' and abs(tr[b][:,:3]).max()<1e-4: continue
            for i in range(c):
                fc=act.fcurve_ensure_for_datablock(rg,f'pose.bones["{b}"].{path}',index=i,group_name=b); fc.keyframe_points.add(n); fc.keyframe_points.foreach_set('co',np.c_[np.arange(n),tr[b][:,off+i]].ravel()); fc.keyframe_points.foreach_set('interpolation',[1]*n); fc.update()
    s.frame_start=0; s.frame_end=n-1; bpy.ops.object.select_all(action='DESELECT'); rg.select_set(True); bpy.context.view_layer.objects.active=rg
    bpy.ops.export_scene.fbx(filepath=D+f'animations/Luremaw_{NM[k]}.fbx',use_selection=True,object_types={'ARMATURE'},global_scale=1.0,apply_scale_options='FBX_SCALE_UNITS',axis_forward='Z',axis_up='Y',add_leaf_bones=False,use_armature_deform_only=False,bake_anim=True,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,bake_anim_force_startend_keying=True,bake_anim_step=1,bake_anim_simplify_factor=0)
rg.animation_data.action=bpy.data.actions['Luremaw_Idle']; s.frame_end=180; s.frame_set(0); bpy.ops.wm.save_as_mainfile(filepath=D+'Luremaw_animated.blend',compress=True)
