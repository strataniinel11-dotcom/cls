"""One FBX per move at 60 frames a second on the Crypt Emperor skeleton (bones only, the model file is not touched), plus one .blend with every move as an action.
python3 anim_fbx.py            all of it, from .work/anim.pkl (written by anim_check.py)
python3 anim_fbx.py check i n  reads the FBX files back and compares every bone with the plan (part i of n)"""
import bpy,sys,os,pickle,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import rig as r; from mathutils import Matrix,Quaternion
from scipy.spatial.transform import Rotation as Ro
D=os.path.abspath(r.D)+'/'; O=pickle.load(open(r.W+'anim.pkl','rb')); N=list(r.NAMES); PAR={n:r.BONES[n]['parent'] for n in N}; LOOPS=('idle1','glide','idle2','fly')
NM=dict(entrance='Entrance',idle1='P1_Idle',glide='P1_Glide',flick='P1_RoyalFlick',cut='P1_KingsCut',spears='P1_SkySpears',hit1='P1_Hit',change='Change',idle2='P2_Idle',fly='P2_Fly',slam='P2_Headsman',storm='P2_SpearStorm',light='P2_LastLight',hit2='P2_Hit',death='Death')
HB=('Neck','Head','Jaw')
def world(L):
    M={}
    for n in N: M[n]=L[n] if PAR[n] is None else M[PAR[n]]@L[n]
    return M
def frames(k):
    if k in O: return O[k]+([O[k][0]] if k in LOOPS else [])
    from anim_core import eul,T4,H; import anim_moves as mv; b=O['idle'+k[3]][0]; out=[]
    for f in range(17):
        L=dict(b); h=mv.hit(f,k=='hit2')
        for n in HB: m=np.eye(4); m[:3,:3]=eul(h[n]); L[n]=b[n]@T4(eul(h[n]),piv=H[n])
        out.append(L)
    return out
if len(sys.argv)<2:
    bpy.ops.wm.open_mainfile(filepath=D+'CryptEmperor_master.blend'); s=bpy.context.scene; s.render.fps=60; rg=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; rg.hide_set(False); rg.hide_viewport=False; A=np.array(rg.matrix_world); Ai=np.linalg.inv(A); R={b.name:np.array(b.matrix_local) for b in rg.data.bones}
    for pb in rg.pose.bones: pb.rotation_mode='QUATERNION'
    rg.animation_data_create(); os.makedirs(D+'animations',exist_ok=True)
    for k,nm in NM.items():
        F=frames(k); act=bpy.data.actions.new('Ashcrown_'+nm); act.use_fake_user=True
        for pb in rg.pose.bones: pb.matrix_basis=Matrix()
        rg.animation_data.action=act; n=len(F); use=HB if k.startswith('hit') else N; tr={b:np.zeros((n,7)) for b in N}
        for f,L in enumerate(F):
            W=world(L); G={b:Ai@W[b]@A@R[b] for b in N}
            for b in N:
                q=PAR[b]; loc=np.linalg.inv(R[b])@G[b] if q is None else np.linalg.inv(np.linalg.inv(R[q])@R[b])@np.linalg.inv(G[q])@G[b]; l,rot,_=Matrix(loc.tolist()).decompose(); v=np.r_[l,rot]
                if f and (tr[b][f-1,3:]*v[3:]).sum()<0: v[3:]*=-1
                tr[b][f]=v
        for b in use:
            for path,off,c in(('location',0,3),('rotation_quaternion',3,4)):
                if path=='location' and abs(tr[b][:,:3]).max()<1e-4: continue
                for i in range(c): fc=act.fcurve_ensure_for_datablock(rg,f'pose.bones["{b}"].{path}',index=i,group_name=b); fc.keyframe_points.add(n); fc.keyframe_points.foreach_set('co',np.c_[np.arange(n),tr[b][:,off+i]].ravel()); fc.keyframe_points.foreach_set('interpolation',[1]*n); fc.update()
        fcs=[fc for l in act.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]
        for fc in fcs: k0=fc.keyframe_points.insert(-10,1. if fc.data_path.endswith('quaternion') and fc.array_index==0 else 0.); k0.interpolation='CONSTANT'; fc.update()
        s.frame_set(-10); bpy.context.view_layer.update()          # the file then carries the true rest pose of the skeleton as its reference
        s.frame_start=0; s.frame_end=n-1; bpy.ops.object.select_all(action='DESELECT'); rg.select_set(True); bpy.context.view_layer.objects.active=rg
        bpy.ops.export_scene.fbx(filepath=D+f'animations/Ashcrown_{nm}.fbx',use_selection=True,object_types={'ARMATURE'},global_scale=.01,apply_scale_options='FBX_SCALE_UNITS',add_leaf_bones=False,use_armature_deform_only=False,bake_anim=True,bake_anim_use_all_bones=not k.startswith('hit'),bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,bake_anim_force_startend_keying=True,bake_anim_step=1,bake_anim_simplify_factor=.001 if k.startswith('hit') else 0)
        for fc in fcs: fc.keyframe_points.remove(fc.keyframe_points[0]); fc.update()
    rg.animation_data.action=bpy.data.actions['Ashcrown_P1_Idle']; s.frame_end=240; s.frame_set(0); bpy.ops.wm.save_as_mainfile(filepath=D+'CryptEmperor_animated.blend',compress=True); print('saved',len(NM),'moves')
else:
    i,m=int(sys.argv[2]),int(sys.argv[3])
    for k in list(NM)[i::m]:
        bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps=60; bpy.ops.import_scene.fbx(filepath=D+f'animations/Ashcrown_{NM[k]}.fbx'); rg=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; F=frames(k); a,b=rg.animation_data.action.frame_range; worst=(0,''); from anim_core import H as HH; up=100.; use=HB if k.startswith('hit') else N
        for f in sorted({0,len(F)-1,*np.linspace(0,len(F)-1,14).round().astype(int)}):
            bpy.context.scene.frame_set(int(f+a)); bpy.context.view_layer.update(); W=world(F[f])
            B0=world(F[0]) if k.startswith('hit') else None
            for n in use:
                if B0: m=np.array(rg.pose.bones[n].matrix_basis.to_3x3()); g=np.array(rg.data.bones[n].matrix_local.to_3x3()); ax=np.array(rg.matrix_world.to_3x3().normalized())@g; e=np.degrees(np.arccos(np.clip((np.trace((ax@m@ax.T).T@F[f][n][:3,:3])-1)/2,-1,1))); worst=max(worst,(e,f'{n}@{f} (degrees)')); continue
                p=np.array(rg.matrix_world@rg.pose.bones[n].matrix)[:3,3]*up; q=(W[n]@np.r_[HH[n],1])[:3]; e=np.abs(p-q).max(); worst=max(worst,(e,f'{n}@{f}'))
        ks={fc.data_path.split('"')[1] for l in rg.animation_data.action.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves if '"' in fc.data_path}
        rst=max(np.abs(np.array(rg.matrix_world@rg.data.bones[n].matrix_local)[:3,3]*up-HH[n]).max() for n in N)
        print(f'rest pose off by {rst:.4f}  {NM[k]:16s} frames {int(b-a)+1:4d} of {len(F):4d}  bones keyed {len(ks):2d}  furthest from plan {worst[0]:.4f} studs {worst[1]}')
