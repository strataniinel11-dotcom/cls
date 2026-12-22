"""clay preview of raw sculpt parts: python preview.py out.png az,elev,cx,cz,span[,cy] [parts...]"""
import bpy, numpy as np, sys, math, os
from mathutils import Vector
D=os.path.dirname(os.path.abspath(__file__))+'/../.work/'
def add(n,mir=False):
    q=np.load(D+n+'_hi.npz'); v=q['v'].copy(); f=q['q'] if 'q' in q else q['t']
    if mir: v[:,0]*=-1; f=f[:,::-1]
    m=bpy.data.meshes.new(n); m.from_pydata(v.tolist(),[],f.tolist()) if len(f)<1 else None
    k=f.shape[1]; m.vertices.add(len(v)); m.vertices.foreach_set('co',v.astype('f').ravel()); m.loops.add(f.size); m.loops.foreach_set('vertex_index',f.astype('i').ravel())
    m.polygons.add(len(f)); m.polygons.foreach_set('loop_start',np.arange(0,f.size,k,dtype='i')); m.update(calc_edges=True); m.validate()
    m.shade_smooth(); o=bpy.data.objects.new(n,m); bpy.context.scene.collection.objects.link(o); return o
def addp(k,mir=False):
    import pickle
    v=[];q=[];o=0
    for p in pickle.load(open(D+'parts.pkl','rb'))[k]:
        v.append(p['v']); q.append(p['q']+o); o+=len(p['v'])
    v=np.concatenate(v).copy(); q=np.concatenate(q)
    if mir: v[:,0]*=-1; q=q[:,::-1]
    m=bpy.data.meshes.new(k); m.from_pydata(v.tolist(),[],q.tolist()); m.shade_smooth(); o=bpy.data.objects.new(k,m); bpy.context.scene.collection.objects.link(o); return o
def scene(res=(700,700),samples=12):
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=samples; s.cycles.use_denoising=True; s.render.resolution_x,s.render.resolution_y=res
    s.view_settings.view_transform='Standard'
    w=s.world or bpy.data.worlds.new('w'); s.world=w; bg=[n for n in w.node_tree.nodes if n.type=='BACKGROUND'][0]; bg.inputs[0].default_value=(.75,.77,.8,1); bg.inputs[1].default_value=.55
    l=bpy.data.lights.new('k','SUN'); l.energy=2.6; l.angle=.15; lo=bpy.data.objects.new('k',l); lo.rotation_euler=(math.radians(48),0,math.radians(-28)); s.collection.objects.link(lo)
def shoot(path,az,el,cx,cz,span,cy=0):
    s=bpy.context.scene; c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=span; c.clip_end=5000; o=bpy.data.objects.new('c',c); s.collection.objects.link(o)
    a,e=math.radians(az),math.radians(el); d=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
    t=Vector((cx,cy,cz)); o.location=t+d*900; o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); s.camera=o; s.render.filepath=path; bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); scene()
    out=sys.argv[1]; views=sys.argv[2].split(';'); parts=sys.argv[3:]
    if 'all' in parts:
        for k in('teeth','eyes','lure','torso'): addp(k)
        for k in('arm','leg','claws_hand','claws_foot'): addp(k); addp(k,True)
        parts=['torso','arm','leg','hand','foot','mask']
    for p in parts:
        add(p)
        if p in('arm','leg','hand','foot'): add(p,True)
    for i,vw in enumerate(views):
        a=[float(x) for x in vw.split(',')]; shoot(f'{out}_{i}.png',*a)
