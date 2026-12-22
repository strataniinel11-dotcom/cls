"""Exports the rigged model as a compact GLB for the web preview."""
import bpy,sys,os; D=os.path.dirname(os.path.abspath(__file__))+'/../'; bpy.ops.wm.open_mainfile(filepath=os.path.abspath(D+'Luremaw_master.blend')); C=bpy.data.collections
for i in bpy.data.images:
    if i.size[0]>1024: i.scale(1024 if 'Mask' not in i.name else 1536,1024 if 'Mask' not in i.name else 1536)
bpy.ops.object.select_all(action='DESELECT')
for o in [*C['LOW'].objects,*C['RIG'].objects]: o.hide_set(False); o.hide_viewport=False; o.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.abspath(D+'.work/web.glb'),use_selection=True,export_format='GLB',export_animations=False,export_image_format='WEBP',export_image_quality=88,export_yup=True,export_def_bones=False,export_apply=False)
print(os.path.getsize(D+'.work/web.glb')/1e6)
