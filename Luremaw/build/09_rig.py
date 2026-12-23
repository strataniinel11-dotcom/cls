"""Adds the skeleton to Luremaw_master.blend and exports Luremaw.fbx for Roblox Studio (1 unit = 1 stud).
Every bone points straight up at rest, so all bones share the same axes: X pitch, Y turn, Z lean."""
import bpy,sys,os,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import rig as r
D=os.path.abspath(r.D)+'/'; bpy.ops.wm.open_mainfile(filepath=D+'Luremaw_master.blend'); C=bpy.data.collections; sc=bpy.context.scene
for o in [o for o in bpy.data.objects if o.type=='ARMATURE']: bpy.data.objects.remove(o)
for c in [c for c in C if c.name=='RIG']: C.remove(c)
ad=bpy.data.armatures.new('Luremaw_Rig'); rg=bpy.data.objects.new('Luremaw_Rig',ad); c=C.new('RIG'); sc.collection.children.link(c); c.objects.link(rg); bpy.context.view_layer.objects.active=rg; bpy.ops.object.mode_set(mode='EDIT')
for n,b in r.BONES.items():
    e=ad.edit_bones.new(n); e.head=b['head']*r.S; e.tail=e.head+__import__('mathutils').Vector((0,0,.6)); e.roll=0; e.use_deform=n!='Root'
    if b['parent']: e.parent=ad.edit_bones[b['parent']]; e.use_connect=False
bpy.ops.object.mode_set(mode='OBJECT'); rg.show_in_front=True
ax=[tuple(np.round(np.array(b.matrix_local)[:3,:3].ravel(),3)) for b in ad.bones]; assert len(set(ax))==1; print('shared bone axes',ax[0])
KEY={'Body':'torso','Arm':'arm','Leg':'leg','Hand':'hand','Foot':'foot','Mask':'mask','Teeth':'teeth','Eyes':'eyes','Lure':'lure'}
for o in list(C['LOW'].objects)+list(C['INK'].objects):
    n=o.name.replace('CR_Luremaw_','').rsplit('_',1)[0]; p,_,sd=n.partition('.'); w=r.geo()[KEY[p]+('.'+sd if sd else '')][1]; assert len(w)==len(o.data.vertices),(o.name,len(w)); o.vertex_groups.clear()
    for i,b in enumerate(r.NAMES):
        q=np.round(w[:,i],2)
        if q.max()<=0: continue
        g=o.vertex_groups.new(name=b)
        for val in np.unique(q[q>0]): g.add(np.nonzero(q==val)[0].tolist(),float(val),'REPLACE')
    for m in [m for m in o.modifiers if m.type=='ARMATURE']: o.modifiers.remove(m)
    m=o.modifiers.new('Rig','ARMATURE'); m.object=rg; o.parent=rg; o.matrix_parent_inverse.identity()
bpy.ops.wm.save_as_mainfile(filepath=D+'Luremaw_master.blend',compress=True)
bpy.ops.object.select_all(action='DESELECT'); rg.select_set(True)
for o in C['LOW'].objects: o.hide_set(False); o.select_set(True)
bpy.ops.export_scene.fbx(filepath=D+'Luremaw.fbx',use_selection=True,object_types={'ARMATURE','MESH'},global_scale=1.0,apply_scale_options='FBX_SCALE_UNITS',axis_forward='Z',axis_up='Y',use_mesh_modifiers=False,mesh_smooth_type='OFF',add_leaf_bones=False,use_armature_deform_only=False,bake_anim=False,path_mode='COPY',embed_textures=True)
print('FBX %.1f MB, blend %.1f MB'%(os.path.getsize(D+'Luremaw.fbx')/1e6,os.path.getsize(D+'Luremaw_master.blend')/1e6))
