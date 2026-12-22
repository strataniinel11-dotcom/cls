"""clay preview: python clay.py out az el cx cz span W H [objects...]"""
import bpy,numpy as np,sys,math,os
from mathutils import Vector
W=os.path.dirname(os.path.abspath(__file__))+'/../.work/'
COL={0:(.33,.40,.36),1:(.12,.15,.15),2:(.12,.15,.15),3:(.12,.15,.15),5:(.5,.16,.09),18:(.35,.37,.30)}
def load(n,mir=False):
    q=np.load(W+n+'.npz'); out=[]
    def mk(v,f,nr,pt,tag):
        v=v.copy(); nr=nr.copy(); f=[list(x) for x in f]
        if mir: v[:,0]*=-1; nr[:,0]*=-1; f=[x[::-1] for x in f]
        m=bpy.data.meshes.new(n+tag); m.from_pydata(v.tolist(),[],f); m.shade_smooth(); m.normals_split_custom_set_from_vertices(nr.tolist())
        for p in sorted(set(pt.astype(int))): 
            c=COL.get(p,(.5,.16,.09) if 40<=p<=44 else (.27,.34,.31)); 
            if n=='skull': c=(.8,.77,.68)
            mt=bpy.data.materials.new('c'); mt.use_nodes=True; b=[x for x in mt.node_tree.nodes if x.type=='BSDF_PRINCIPLED'][0]; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=.6; mt.use_backface_culling=True; m.materials.append(mt)
        ix={p:i for i,p in enumerate(sorted(set(pt.astype(int))))}; m.polygons.foreach_set('material_index',[ix[int(pt[x[0]])] for x in f]); o=bpy.data.objects.new(n+tag,m); bpy.context.scene.collection.objects.link(o)
    if len(q['v']): mk(q['v'],q['q'],q['n'],q['pt'],'g')
    if 'rv' in q: ls=q['rls']; lv=q['rlv']; mk(q['rv'],[lv[a:b].tolist() for a,b in zip(ls[:-1],ls[1:])],q['rn'],np.zeros(len(q['rv'])),'r')
if __name__=='__main__':
    a=sys.argv; az,el,cx,cz,span=map(float,a[2:7]); bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
    for n in a[9:] or ['body','skull','shell','legF','legM','legR']:
        load(n); 
        if n.startswith('leg'): load(n,True)
    s.render.engine='CYCLES'; s.cycles.samples=14; s.cycles.use_denoising=True; s.view_settings.view_transform='Standard'; s.render.resolution_x,s.render.resolution_y=int(a[7]),int(a[8])
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; g=[n for n in w.node_tree.nodes if n.type=='BACKGROUND'][0]; g.inputs[0].default_value=(.8,.8,.8,1); g.inputs[1].default_value=.7
    l=bpy.data.lights.new('k','SUN'); l.energy=2.4; l.angle=.2; o=bpy.data.objects.new('k',l); o.rotation_euler=(math.radians(48),0,math.radians(-25)); s.collection.objects.link(o)
    c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=span; c.clip_end=5000; o=bpy.data.objects.new('c',c); s.collection.objects.link(o); s.camera=o; z,e=math.radians(az),math.radians(el); d=Vector((math.sin(z)*math.cos(e),-math.cos(z)*math.cos(e),math.sin(e))); cy=25*(-math.sin(z)*0); o.location=Vector((cx*math.cos(z),cx*math.sin(z),cz))+d*900; o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); s.render.filepath=os.path.abspath(a[1]); bpy.ops.render.render(write_still=True)
