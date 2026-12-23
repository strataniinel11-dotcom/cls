"""Imports the FBX into an empty scene, checks what arrived, poses it through the skeleton and compares with the planned deformation."""
import bpy,sys,os,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import rig as r; from low_names import NAME; from mathutils import Matrix; from scipy.spatial import cKDTree as KD
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=r.D+'CryptEmperor.fbx'); bpy.context.view_layer.update(); rg=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; ms=[o for o in bpy.data.objects if o.type=='MESH']
P=np.concatenate([np.array([o.matrix_world@v.co for v in o.data.vertices]) for o in ms]); up=100. if P[:,2].max()<1 else 1.; P=P*up; tc=[sum(len(p.vertices)-2 for p in o.data.polygons) for o in ms]; print('bones',len(rg.data.bones),'meshes',len(ms),'tris',sum(tc),'largest',max(tc)); print('size studs W D H',(P.max(0)-P.min(0)).round(2),'lowest %.3f'%P[:,2].min())
print('influences max',max(len([g for g in v.groups if g.weight>0]) for o in ms for v in o.data.vertices),'unweighted',sum(not v.groups for o in ms for v in o.data.vertices),'images',len([i for i in bpy.data.images if i.type=='IMAGE' and i.packed_file]),'materials',len(bpy.data.materials),'uv in 0..1',all(0<=x<=1 for o in ms for l in o.data.uv_layers for d in l.data for x in d.uv))
def pose(M):
    A=rg.matrix_world; Ai=A.inverted()
    for n in r.NAMES: m=M[n].copy(); m[:3,3]*=r.S/up; pb=rg.pose.bones[n]; pb.matrix=Ai@Matrix(m.tolist())@A@pb.bone.matrix_local; bpy.context.view_layer.update()
B={o.name:o for o in ms}
for nme in('rest','step','roar'):
    M=r.world(r.TEST.get(nme,{})); pose(M); dg=bpy.context.evaluated_depsgraph_get(); worst=0
    for g,n in NAME.items():
        q=np.load(r.W+f'low_{g}.npz'); o=B['CryptEmperor_'+('Left' if g=='leg' else '')+n]; want=r.pose(q['v'],r.weights(g,q),M)[0]*r.S; got=np.array([o.matrix_world@v.co for v in o.evaluated_get(dg).data.vertices])*up; worst=max(worst,np.abs(KD(want).query(got)[0]).max())
    print(nme,'deformation differs from plan by at most %.4f studs'%worst)
