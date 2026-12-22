"""ambient occlusion per group, all parts present. usage: 06_ao.py group..."""
import bpy, numpy as np, sys, os
D=os.path.dirname(os.path.abspath(__file__))+'/../'; W=D+'.work/'; G=['torso','arm','leg','hand','foot','mask','teeth','eyes','lure']; SYM=('arm','leg','hand','foot')
def load(g,mir=False):
    q=np.load(W+'low_'+g+'.npz'); v=q['v'].copy(); lv=q['lv']; ls=q['ls']; kd=q['kind']; f=[lv[a:b].tolist() for a,b in zip(ls[:-1],ls[1:])]
    keep=~np.isin(kd,(1,2)); f=[a for a,k in zip(f,keep) if k]                       # fur strips take the shade of the body under them
    if mir: v[:,0]*=-1; f=[a[::-1] for a in f]
    m=bpy.data.meshes.new(g); m.from_pydata(v.tolist(),[],f); m.shade_smooth(); o=bpy.data.objects.new(g+('_R' if mir else ''),m); bpy.context.scene.collection.objects.link(o)
    if not mir: u=m.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',q['uv'][np.repeat(keep,np.diff(ls))].astype('f').ravel())
    return o
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=10; w=bpy.data.worlds.new('w'); s.world=w; w.light_settings.distance=26
    O={g:load(g) for g in G}; [load(g,True) for g in SYM]
    for g in sys.argv[1:]:
        o=O[g]; im=bpy.data.images.new(g,1024,1024,float_buffer=True); m=bpy.data.materials.new(g); m.use_nodes=True; n=m.node_tree.nodes.new('ShaderNodeTexImage'); n.image=im; m.node_tree.nodes.active=n; o.data.materials.append(m)
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
        bpy.ops.object.bake(type='AO',margin=6); a=np.empty(1024*1024*4,'f'); im.pixels.foreach_get(a); np.save(W+'ao_'+g+'.npy',a.reshape(1024,1024,4)[...,0]); print('ao',g,a.reshape(-1,4)[:,0].mean())
