"""hxpy model_web.py model.blend out.glb [collection] [tex size] [mask regex] : the model for the browser preview"""
import bpy,sys,re; a=sys.argv[1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); col=a[2] if len(a)>2 else 'LOW'; sz=int(a[3]) if len(a)>3 else 1024; rx=re.compile(a[4] if len(a)>4 else 'mask|skull',re.I)
arm=next(o for o in bpy.data.objects if o.type=='ARMATURE'); C=bpy.data.collections.get(col); M=[o for o in (C.all_objects if C else bpy.data.objects) if o.type=='MESH' and not o.name.endswith('_Ink') and any(m.type=='ARMATURE' for m in o.modifiers)]
for i in bpy.data.images:
    if i.size[0]>0: t=min(i.size[0],int(sz*1.5) if rx.search(i.name) else sz); i.scale(t,int(t*i.size[1]/i.size[0]))
arm.animation_data_clear(); arm.data.pose_position='POSE'
for b in arm.pose.bones: b.matrix_basis.identity()
bpy.ops.object.select_all(action='DESELECT'); arm.hide_set(False); arm.hide_viewport=False; bpy.context.view_layer.objects.active=arm; bpy.ops.object.mode_set(mode='EDIT')     # the preview turns bones in world axes
for b in arm.data.edit_bones: b.use_connect=False
for b in arm.data.edit_bones: b.tail=b.head+__import__('mathutils').Vector((0,0,.4)); b.align_roll((0,-1,0))
bpy.ops.object.mode_set(mode='OBJECT')
for o in M+[arm]: o.hide_set(False); o.hide_viewport=False; o.select_set(True)
bpy.context.view_layer.objects.active=arm
bpy.ops.export_scene.gltf(filepath=a[1],export_format='GLB',use_selection=True,export_animations=False,export_image_format='WEBP',export_image_quality=88,export_yup=True,export_def_bones=False,export_apply=False)
print([(o.name,len(o.data.polygons),[m.name for m in o.data.materials]) for o in M])
