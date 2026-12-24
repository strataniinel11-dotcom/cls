"""Rigged model as a compact GLB for the web preview (textures at half size). The game model itself is not touched."""
import bpy,sys,os; D=os.path.dirname(os.path.abspath(__file__))+'/../'; bpy.ops.wm.open_mainfile(filepath=os.path.abspath(D+'Voidheart_master.blend')); C=bpy.data.collections
for i in bpy.data.images:
    if i.size[0]>1024 and 'sheet' not in i.name: i.scale(1024,1024)
bpy.ops.object.select_all(action='DESELECT')
for o in [*C['LOW'].objects,*C['RIG'].objects]: o.hide_set(False); o.hide_viewport=False; o.select_set(True); print(o.name,[m.name for m in getattr(o.data,'materials',[]) or []],[k.name for k in o.modifiers])
bpy.ops.export_scene.gltf(filepath=os.path.abspath(D+'preview/voidheart.glb'),use_selection=True,export_format='GLB',export_animations=False,export_image_format='WEBP',export_image_quality=86,export_yup=True,export_def_bones=False,export_apply=False)
print(os.path.getsize(D+'preview/voidheart.glb')/1e6)
