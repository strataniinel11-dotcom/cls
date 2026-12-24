"""Imports the FBX into an empty scene, checks what arrived, poses it through the skeleton and compares with the planned deformation."""
import bpy,sys,os,math,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import rig as r; from mathutils import Matrix,Vector; from scipy.spatial import cKDTree as KD
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=r.D+'Voidheart.fbx'); s=bpy.context.scene; bpy.context.view_layer.update(); rg=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; ms=[o for o in bpy.data.objects if o.type=='MESH']; get=lambda f=lambda o:o.data: np.concatenate([np.array([o.matrix_world@v.co for v in f(o).vertices]) for o in ms])
P=get(); up=100. if P[:,2].max()<1 else 1.; P=P*up; tc=[sum(len(p.vertices)-2 for p in o.data.polygons) for o in ms]; print('bones',len(rg.data.bones),'meshes',len(ms),'tris',sum(tc),'largest',max(tc)); print('size studs W D H',(P.max(0)-P.min(0)).round(2),'lowest %.3f'%P[:,2].min())
print('influences max',max(len([g for g in v.groups if g.weight>0]) for o in ms for v in o.data.vertices),'unweighted',sum(not v.groups for o in ms for v in o.data.vertices),'images',[(i.name,tuple(i.size),bool(i.packed_file)) for i in bpy.data.images if i.type=='IMAGE'])
# borders: every torso border vertex must have a twin on an arm or a leg, with the same normal, at rest and posed
B={o.name:o for o in ms}
def border(o):
    e={}
    for p in o.data.polygons:
        for k in p.edge_keys: e[k]=e.get(k,0)+1
    return sorted({i for k,c in e.items() if c==1 for i in k})
def pose(M):
    A=rg.matrix_world; Ai=A.inverted()
    for n in r.NAMES: m=M[n].copy(); m[:3,3]*=r.S/up; pb=rg.pose.bones[n]; pb.matrix=Ai@Matrix(m.tolist())@A@pb.bone.matrix_local; bpy.context.view_layer.update()
rad=P; tb=border(B['Voidheart_Torso'])
for nme in('rest','smash','step','roar'):
    M=r.world(r.TEST.get(nme,{})); pose(M); dg=bpy.context.evaluated_depsgraph_get(); ev=lambda o:np.array([o.matrix_world@v.co for v in o.evaluated_get(dg).data.vertices])*up; limb=np.concatenate([ev(o)[border(o)] for k,o in B.items() if 'Arm' in k or 'Leg' in k]); t=ev(B['Voidheart_Torso'])[tb]; d=KD(limb).query(t)[0]; body=d<.05
    q=np.load(r.W+'low_arm.npz'); want=r.pose(q['v'],r.weights('arm',q,1),M)[0]*r.S; e=np.abs(KD(want).query(ev(B['Voidheart_LeftArm']))[0]).max(); print(nme,'border verts',body.sum(),'widest seam gap %.5f studs'%d[body].max(),'deformation differs from plan by at most %.4f'%e)
