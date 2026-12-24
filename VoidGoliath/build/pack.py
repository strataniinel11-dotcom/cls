"""pack the unwrapped islands of each object into one square and bake ambient occlusion. python pack.py uv|ao object"""
import bpy,numpy as np,sys,os,warnings
warnings.filterwarnings('ignore')
W=os.path.dirname(os.path.abspath(__file__))+'/../.work/'
def loops(n):
    """whole object as flat arrays: v, n, attributes, part, face list, loop uv"""
    q=np.load(W+n+'.npz'); V=q['v'];N=q['n'];AT=q['at'];PT=q['pt']; F=[list(map(int,f)) for f in q['q']]; UV=q['uv'][q['q'].ravel()] if len(q['q']) else np.zeros((0,2))
    if 'rv' in q:
        o=len(V); ls,lv=q['rls'],q['rlv']; F=F+[(lv[a:b]+o).tolist() for a,b in zip(ls[:-1],ls[1:])]; r=q['ruv']; UV=np.concatenate([UV,r+[-5000.,0]]); V=np.concatenate([V,q['rv']]); N=np.concatenate([N,q['rn']]); AT=np.concatenate([AT,np.zeros((len(q['rv']),3))]); PT=np.concatenate([PT,np.full(len(q['rv']),q['rpart'])])
    p=W+n+'_uv.npy'
    if os.path.exists(p): UV=np.load(p)
    return V,N,AT,PT.astype(int),F,UV
def mk(n,mir=False,tag=''):
    V,N,AT,PT,F,UV=loops(n); V=V.copy(); 
    if mir: V[:,0]*=-1; F=[f[::-1] for f in F]
    m=bpy.data.meshes.new(n+tag); m.from_pydata(V.tolist(),[],F); m.shade_smooth()
    if not mir: u=m.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',UV.astype('f').ravel())
    o=bpy.data.objects.new(n+tag,m); bpy.context.scene.collection.objects.link(o); return o
def sel(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; mode,n=sys.argv[1:3]
    if mode=='uv':
        if os.path.exists(W+n+'_uv.npy'): os.remove(W+n+'_uv.npy')
        import kit; o=mk(n); u=None
        if n=='void_Cloak':                          # the front, side and back panels get charts of their own, so the two walls of a deep fold never lie side by side on the map
            import void as M; u=np.empty(len(o.data.loops)*2,'f'); o.data.uv_layers.active.data.foreach_get('uv',u); u=u.reshape(-1,2)
            for p in o.data.polygons:
                c=np.array(p.center)[None].astype(float); t=float(M.polar(c)[0][0]); r=60+.55*(200-min(max(c[0,2],30),200)); k=int((t-M.T1)*r>1.5)+int((M.T2-t)*r<1.5) if c[0,2]<205 else 0; u[p.loop_start:p.loop_start+p.loop_total,0]+=20*k
            o.data.uv_layers.active.data.foreach_set('uv',u.ravel())
        for go in range(6):
            sel(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True,scale=True,margin_method='FRACTION',margin=.003,shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
            u=np.empty(len(o.data.loops)*2,'f'); o.data.uv_layers.active.data.foreach_get('uv',u); u=u.reshape(-1,2); np.save(W+n+'_uv.npy',u); a=0; w=0
            for p in o.data.polygons: q=u[p.loop_start:p.loop_start+p.loop_total]; a+=.5*abs(sum(q[i][0]*q[(i+1)%len(q)][1]-q[(i+1)%len(q)][0]*q[i][1] for i in range(len(q)))); w+=p.area
            bad=np.unique(kit.texels(n,2048,True))
            if not len(bad): break
            for c,b in enumerate(bad):              # a folded face leaves its island and gets a chart of its own
                p=o.data.polygons[int(b)]; q=np.array([o.data.vertices[i].co[:] for i in p.vertices]); e=q[1]-q[0]; e/=np.linalg.norm(e); f=np.cross(np.array(p.normal),e); u[p.loop_start:p.loop_start+p.loop_total]=np.stack([(q-q[0])@e,(q-q[0])@f],-1)*np.sqrt(a/w)+[3+c,0]
            o.data.uv_layers.active.data.foreach_set('uv',u.ravel())
        print('texture use %.2f'%a)
    else:                                            # python pack.py ao <creature> : every map of one creature
        import importlib; c=n; M=importlib.import_module(c); s.render.engine='CYCLES'; s.cycles.samples=14; s.render.threads_mode='FIXED'; s.render.threads=1; w=bpy.data.worlds.new('w'); s.world=w; w.light_settings.distance=22; O={}
        for g in M.G:
            O[g.name]=mk(c+'_'+g.name)
            if g.sym: mk(c+'_'+g.name,True,'_R')
        gp=bpy.data.meshes.new('ground'); gp.from_pydata([(-300,-300,0),(300,-300,0),(300,300,0),(-300,300,0)],[],[(0,1,2,3)])
        for k,o in O.items():
            if len(sys.argv)>3 and k not in sys.argv[3:]: continue
            R=1024; im=bpy.data.images.new(k,R,R,float_buffer=True); m=bpy.data.materials.new(k); m.use_nodes=True; t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=im; m.node_tree.nodes.active=t; o.data.materials.append(m); sel(o); bpy.ops.object.bake(type='AO',margin=8); a=np.empty(R*R*4,'f'); im.pixels.foreach_get(a); a=a.reshape(R,R,4)[...,0]; np.save(W+f'ao_{c}_{k}.npy',a); print('ao',c,k,a.mean(),flush=True)
