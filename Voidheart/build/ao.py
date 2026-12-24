"""Ambient occlusion per group with the whole creature present. usage: ao.py group..."""
import bpy, numpy as np, sys, os
W=os.path.dirname(os.path.abspath(__file__))+'/../.work/'; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from groups import *; G=list(NAME)
def load(g,mir=False):
    q=np.load(W+'low_'+g+'.npz'); v=q['v'].copy(); lv=q['lv']; ls=q['ls']; f=[lv[a:b].tolist() for a,b in zip(ls[:-1],ls[1:])]
    if mir: v[:,0]*=-1; f=[a[::-1] for a in f]
    m=bpy.data.meshes.new(g); m.from_pydata(v.tolist(),[],f); m.shade_smooth(); o=bpy.data.objects.new(g+('_R' if mir else ''),m); bpy.context.scene.collection.objects.link(o)
    if not mir: u=m.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',q['uv'].astype('f').ravel()); m.normals_split_custom_set_from_vertices(q['n'].tolist())
    return o
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=24; w=bpy.data.worlds.new('w'); s.world=w; w.light_settings.distance=20; s.render.threads_mode='FIXED'; s.render.threads=2
O={g:load(g) for g in G}; [load(g,True) for g in SYM]
for g in sys.argv[1:]:
    R=1024; o=O[g]; im=bpy.data.images.new(g,R,R,float_buffer=True); m=bpy.data.materials.new(g); m.use_nodes=True; n=m.node_tree.nodes.new('ShaderNodeTexImage'); n.image=im; m.node_tree.nodes.active=n; o.data.materials.append(m)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.bake(type='AO',margin=8); a=np.empty(R*R*4,'f'); im.pixels.foreach_get(a); np.save(W+'ao_'+g+'.npy',a.reshape(R,R,4)[...,0]); print('ao',g,a.reshape(-1,4)[:,0].mean().round(3),flush=True)
