"""Game meshes: gathers the parts of each group, unwraps the bones, packs the charts and builds tangents. usage: low.py <group>... -> .work/low_<group>.npz
kind = index of the part inside the group (names are stored too). The right leg is the left one mirrored and shares its texture."""
import bpy, numpy as np, sys, os, pickle
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit import *
from scipy.spatial import cKDTree as KD
B=lambda *n:[pickle.load(open(W+f'b_{x}.pkl','rb')) for x in n]
def P_(f,*names): M=pickle.load(open(W+f+'.pkl','rb')); return [p for x in names for p in M if p['name']==x]
G=dict(skull=lambda:B('skull'),jaw=lambda:B('jaw'),ribs=lambda:B('ribs'),armL=lambda:B('armL'),armR=lambda:B('armR'),leg=lambda:B('leg'),
 crown=lambda:P_('hard','crown','crownrim','stud'),gold=lambda:P_('hard','star','medal','clasp','link','hook'),axe=lambda:P_('hard','pommel','grip','shaft','bladeU','bladeL'),
 collar=lambda:P_('fur','collar'),mantle=lambda:P_('cloth','mantle')+P_('fur','mantlefur'),coat=lambda:P_('cloth','coat','sleeveL','sleeveR'),robe=lambda:P_('cloth','skirt','cowl','wrapA','wrapB'),sash=lambda:P_('cloth','belt','tail','knot','sidetail'))
from low_names import NAME
def mk(v,F):
    m=bpy.data.meshes.new('m'); m.from_pydata(A(v,float).tolist(),[],A(F).tolist()); m.update(); o=bpy.data.objects.new('m',m); bpy.context.scene.collection.objects.link(o); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; return o
def getuv(o): u=np.empty(len(o.data.loops)*2,'f'); o.data.uv_layers.active.data.foreach_get('uv',u); return u.reshape(-1,2).astype(float)
def area3(v,f): return .5*np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)
def areauv(q): q=q.reshape(-1,3,2); return .5*np.abs(cross2(q[:,1]-q[:,0],q[:,2]-q[:,0]))
def unwrap(v,f,angle=62):
    o=mk(v,f); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=np.radians(angle),island_margin=0.,area_weight=.7,correct_aspect=True); bpy.ops.object.mode_set(mode='OBJECT'); uv=getuv(o); return uv*np.sqrt(area3(v,f).sum()/areauv(uv).sum())
def main(g):
    bpy.ops.wm.read_factory_settings(use_empty=True); L=G[g](); V=[];N=[];UV=[];F=[];K=[];AT=[];o=0; names=[]; off=0
    for i,p in enumerate(L):
        v,f,n,at=p['v'],p['f'],p['n'],p['att']; uv=unwrap(v,f) if p['uv'] is None else p['uv'].copy()
        fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); ok=np.linalg.norm(fn,axis=1)>1e-6; f=f[ok]; uv=uv.reshape(-1,3,2)[ok]; cloth_=p['name'] in('coat','sleeveL','sleeveR','skirt','cowl','wrapA','wrapB','belt','tail','knot','sidetail','mantle','bladeU','bladeL','star','crown'); sd=at[f][:,:,3]
        if cloth_:
            inn=(sd==1).all(1); rim=(sd==2).any(1); k=dict(coat=.62,sleeveL=.62,sleeveR=.62,skirt=.5,cowl=.4,wrapA=.3,wrapB=.3,belt=.25,mantle=.3,tail=.6,knot=.4,sidetail=1.,bladeU=1.,bladeL=1.,star=.3,crown=.8)[p['name']]; uv[inn]*=k
            u0=np.full((len(v),2),np.nan); fr=~inn&~rim; u0[f[fr].ravel()]=uv[fr].reshape(-1,2); 
        else: rim=np.zeros(len(f),bool)
        if g in('collar','mantle') and not cloth_: und=(sd==8).all(1)&(at[f][:,:,2].max(1)!=9); uv[und]*=.35
        if p['name']=='collar': skin=(sd==8).all(1)&(at[f][:,:,2]==9).all(1); uv[skin]*=.3
        V.append(v);N.append(n);UV.append(uv.reshape(-1,2));F.append(f+o);K.append(np.where(rim,-1-i,i));AT.append(np.c_[at,np.full(len(v),float(i))]);names.append(p['name']);o+=len(v)
    V,N,UV,F,K,AT=map(np.concatenate,(V,N,UV,F,K,AT)); rim=K<0; kind=np.where(rim,-1-K,K); f1=F[~rim]; u1=UV.reshape(-1,3,2)[~rim]; ob=mk(V,f1); l=ob.data.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',(u1*.001).astype('f').ravel()); assert len(ob.data.loops)==u1.size//2
    ni=len(f1); big=g in('collar','mantle','gold','crown')
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True,scale=True,margin_method='FRACTION',margin=.0022 if big else .0035,shape_method='AABB' if big else 'CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT'); q=getuv(ob).reshape(-1,3,2); uv=np.zeros((len(F),3,2)); uv[~rim]=q; sc=np.sqrt(np.median(areauv(q)/np.maximum(area3(V,f1),1e-9)))
    if rim.any():
        # rims sample the edge of the front chart
        side=AT[:,3]; vu=np.full((len(V),2),np.nan); fr=(side[F]==0).all(1)&~rim; vu[F[fr].ravel()]=uv[fr].reshape(-1,2); fe=F[fr]; e=np.concatenate([fe[:,[0,1]],fe[:,[1,2]],fe[:,[2,0]]]); _,iv,c=np.unique(np.sort(e,1),axis=0,return_inverse=True,return_counts=True); be=e[c[iv.ravel()]==1]; t=vu[be[:,1]]-vu[be[:,0]]; s0=np.tile(np.sign(cross2(uv[fr][:,1]-uv[fr][:,0],uv[fr][:,2]-uv[fr][:,0])),3)[c[iv.ravel()]==1]; inw=nrm(np.stack([-t[:,1],t[:,0]],-1))*s0[:,None]; vi=np.zeros((len(V),2)); np.add.at(vi,be[:,0],inw); np.add.at(vi,be[:,1],inw); vi=nrm(vi)
        for i in np.unique(kind[rim]):
            fv=np.unique(F[fr&(kind==i)]); rf=np.where(rim&(kind==i))[0]; rv=np.unique(F[rf]); d,j=KD(AT[fv,:2]).query(AT[rv,:2]); assert d.max()<1e-6; m=np.zeros(len(V),int); m[rv]=fv[j]; cnt=len(rv)//2; low=np.zeros(len(V)); low[rv[cnt:]]=1.; x=F[rf]; uv[rf]=vu[m[x]]+vi[m[x]]*sc*(.25+.9*low[x])[...,None]
    bpy.data.objects.remove(ob); ob=mk(V,F); me=ob.data; l=me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',uv.astype('f').ravel()); me.normals_split_custom_set_from_vertices(N.tolist()); me.calc_tangents(uvmap='UVMap'); tg=np.empty(len(me.loops)*3,'f'); me.loops.foreach_get('tangent',tg); sg=np.empty(len(me.loops),'f'); me.loops.foreach_get('bitangent_sign',sg)
    np.savez(W+f'low_{g}.npz',v=V,n=N,f=F,uv=uv.reshape(-1,2),att=AT,kind=kind,rim=rim,tan=tg.reshape(-1,3),sgn=sg,names=np.array(names),mat=np.array([p['kind'] for p in L])); print(g,'verts',len(V),'tris',len(F),'uv used %.2f'%areauv(uv).sum(),'texel/px at 2048 %.1f'%(sc*2048),'range',uv.min().round(3),uv.max().round(3),flush=True)
if __name__=='__main__': [main(g) for g in sys.argv[1:]]
