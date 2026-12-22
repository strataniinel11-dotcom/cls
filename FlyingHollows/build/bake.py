"""raw parts -> packed UVs and baked occlusion.  python bake.py name   writes .work/<name>_low.pkl and .work/ao_<name>_<group>.npy"""
import bpy,sys,os,time,pickle,importlib,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit import *; import look
def world_uv(p):
    """unwrap a sculpted part, scaled to real size"""
    m=bpy.data.meshes.new('u'); m.from_pydata(p['v'].tolist(),[],p['f']); o=bpy.data.objects.new('u',m); bpy.context.scene.collection.objects.link(o); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=np.radians(64),island_margin=0,area_weight=.4); bpy.ops.object.mode_set(mode='OBJECT')
    uv=np.empty(len(m.loops)*2,'f'); m.uv_layers.active.data.foreach_get('uv',uv); uv=uv.reshape(-1,2).astype(float); lv=np.empty(len(m.loops),'i'); m.loops.foreach_get('vertex_index',lv); V=p['v'][lv].reshape(-1,3,3); U=uv.reshape(-1,3,2)
    wa=np.linalg.norm(np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]),axis=1).sum(); e,f=U[:,1]-U[:,0],U[:,2]-U[:,0]; ua=np.abs(e[:,0]*f[:,1]-e[:,1]*f[:,0]).sum(); bpy.data.objects.remove(o); return uv*np.sqrt(wa/ua)
def flat(parts):
    """concatenate parts; keeps per vertex painter inputs"""
    V=[];N=[];P0=[];S_=[];U=[];TG=[];F=[];K=[];B=[];PI_=[];o=0
    for i,p in enumerate(parts):
        V.append(p['v']);N.append(p['n']);P0.append(p['P0']);S_.append(p['s']);U.append(p['u']);TG.append(p['tag']); F+=[[a+o for a in f] for f in p['f']]; K+=[p['kind']]*len(p['f']); B.append(p['bake']); PI_+=[i]*len(p['f']); o+=len(p['v'])
    return dict(v=np.concatenate(V),n=np.concatenate(N),P0=np.concatenate(P0),s=np.concatenate(S_),u=np.concatenate(U),tag=np.concatenate(TG),f=F,kind=K,bake=np.concatenate(B),pi=A(PI_),vols=[p['vol'] for p in parts])
def mk(name,v,f,n=None):
    m=bpy.data.meshes.new(name); m.from_pydata(v.tolist(),[],f); m.shade_smooth(); o=bpy.data.objects.new(name,m); bpy.context.scene.collection.objects.link(o); return o
def run(nm):
    T0=time.time(); G=look.raw(nm); print(round(time.time()-T0,1),'sculpted'); bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=20; w=bpy.data.worlds.new('w'); s.world=w; w.light_settings.distance=30; out={}
    for g,d in G.items():
        solo=d.get('solo',[]); uvs=[p['uv'][np.concatenate(p['f'])]*(1.25 if p['kind'] in('fang','tooth','claw') else 1) if p['uv'] is not None else world_uv(p) for p in d['parts']+solo]
        base=[straight(p) for p in d['parts']]; al=[]
        if d.get('flip'): base=[mirror(p)|dict(mir=False,bake=p['bake']) for p in d['parts']]; uvs=[_flipuv(p,u) for p,u in zip(d['parts'],uvs)]
        uniq=base+solo
        if d.get('unique'): uvs=uvs+[_flipuv(p,u) for p,u in zip(d['parts'],uvs)]; uniq=uniq+[mirror(p)|dict(mir=False,bake=p['bake']) for p in d['parts']]
        q=flat(uniq); lv=np.concatenate(q['f']); part_of_loop=np.repeat(q['pi'],[len(f) for f in q['f']]); UV=np.concatenate(uvs); UV=UV+np.stack([part_of_loop*2000.,np.zeros(len(UV))],-1)
        o=mk('pk',q['v'],q['f']); u=o.data.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',UV.astype('f').ravel()); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True,rotate_method='CARDINAL',scale=True,margin_method='FRACTION',margin=.0035 if d['res']>512 else .006,shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT')
        uv=np.empty(len(o.data.loops)*2,'f'); o.data.uv_layers.active.data.foreach_get('uv',uv); q['uv']=uv.reshape(-1,2).copy(); bpy.data.objects.remove(o); q['nu']=len(q['f'])
        if d.get('mirror') and not d.get('unique'):                                             # second half shares the first half's texture space
            m=flat([mirror(p) for p in d['parts']]); k=len(q['v']); n0=sum(len(p['f']) for p in base); l0=sum(len(f) for f in q['f'][:n0]); first=q['uv'][:l0]; st=0; mu=[]
            for f in q['f'][:n0]: mu.append(first[st:st+len(f)][::-1]); st+=len(f)
            q['uv']=np.concatenate([q['uv']]+mu); q['f']=q['f']+[[a+k for a in f] for f in m['f']]
            for a in('v','n','P0','s','u','tag'): q[a]=np.concatenate([q[a],m[a]])
            q['kind']=q['kind']+m['kind']; q['bake']=np.r_[q['bake'],m['bake']]; q['pi']=np.r_[q['pi'],m['pi']]
        q.update(pair=bool(d.get('pair')),res=d['res']); out[g]=q; span=np.ptp(q['v'],axis=0).max(); print(round(time.time()-T0,1),g,'tris',sum(len(f)-2 for f in q['f']),'verts',len(q['v']),'uv',q['uv'].min().round(3),q['uv'].max().round(3),flush=True)
    # occlusion with the whole creature present
    O={}
    for g,q in out.items():
        fb=[f for f,b in zip(q['f'],q['bake']) if b]; ln=[len(f) for f in q['f']]; sel=np.repeat(q['bake'],ln); O[g]=o=mk(g,q['v'],fb); u=o.data.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',q['uv'][sel].astype('f').ravel())
        ot=[f for f,b in zip(q['f'],q['bake']) if not b]
        if ot: mk(g+'_o',q['v'],ot)
        if q['pair']: mk(g+'_R',q['v']*[-1,1,1],[f[::-1] for f in q['f']])
    for g,q in out.items():
        o=O[g]; R=min(1024,q['res']); im=bpy.data.images.new(g,R,R,float_buffer=True); m=bpy.data.materials.new(g); m.use_nodes=True; t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=im; m.node_tree.nodes.active=t; o.data.materials.append(m)
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.bake(type='AO',margin=8); a=np.empty(R*R*4,'f'); im.pixels.foreach_get(a); np.save(W+f'ao_{nm}_{g}.npy',a.reshape(R,R,4)[...,0].astype(np.float16)); print(round(time.time()-T0,1),'ao',g,round(float(a.reshape(-1,4)[:,0].mean()),3),flush=True)
    pickle.dump(out,open(W+nm+'_low.pkl','wb'))
def _flipuv(p,u):
    """loops of a mirrored face run the other way round"""
    o=[];k=0
    for f in p['f']: o.append(u[k:k+len(f)][::-1]); k+=len(f)
    return np.concatenate(o)
if __name__=='__main__': [run(n) for n in sys.argv[1:]]
