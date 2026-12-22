"""Build Luremaw_master.blend: low meshes, painted materials, smooth custom normals, ink hull, cameras and light. 1 unit = 1 stud."""
import bpy, numpy as np, os, sys, math
from mathutils import Vector
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
D=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/..')+'/'; W=D+'.work/'; S=5/110; GZ=1.5
PIV=dict(Body=(0,0,200),Arm=(84,3,240),Leg=(54,-2,88),Hand=(120,0,148),Foot=(54,10,26),Mask=(0,-60,255),Teeth=(0,-100,222),Eyes=(0,-100,268),Lure=(0,-60,322))
GR=dict(torso='Body',arm='Arm',leg='Leg',hand='Hand',foot='Foot',mask='Mask',teeth='Teeth',eyes='Eyes',lure='Lure')
def coll(n):
    c=bpy.data.collections.get(n) or bpy.data.collections.new(n)
    if c.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(c)
    return c
def mat(n):
    m=bpy.data.materials.get('Luremaw_'+n)
    if m: return m
    m=bpy.data.materials.new('Luremaw_'+n); m.use_nodes=True; nt=m.node_tree; b=[x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'][0]
    t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(D+f'textures/Luremaw_{n}_Color.png',check_existing=True); t.location=(-400,200); nt.links.new(t.outputs['Color'],b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=dict(Eyes=.25,Teeth=.45,Mask=.62).get(n,.88); b.inputs['Specular IOR Level'].default_value=.25 if n in('Eyes','Teeth','Mask') else .08
    if n=='Eyes': nt.links.new(t.outputs['Color'],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=.12
    m.use_backface_culling=True; return m
def ink():
    m=bpy.data.materials.new('Luremaw_Ink'); m.use_nodes=True; nt=m.node_tree; [nt.nodes.remove(x) for x in list(nt.nodes)]; N=nt.nodes.new
    o=N('ShaderNodeOutputMaterial'); e=N('ShaderNodeEmission'); e.inputs[0].default_value=(.0075,.006,.004,1); t=N('ShaderNodeBsdfTransparent'); mx=N('ShaderNodeMixShader'); g=N('ShaderNodeNewGeometry'); lp=N('ShaderNodeLightPath'); a=N('ShaderNodeMath'); a.operation='SUBTRACT'; a.inputs[0].default_value=1
    b=N('ShaderNodeMath'); b.operation='MULTIPLY'; nt.links.new(g.outputs['Backfacing'],a.inputs[1]); nt.links.new(a.outputs[0],b.inputs[0]); nt.links.new(lp.outputs['Is Camera Ray'],b.inputs[1]); nt.links.new(b.outputs[0],mx.inputs[0]); nt.links.new(t.outputs[0],mx.inputs[1]); nt.links.new(e.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o.inputs[0]); m.use_backface_culling=True; return m
def gnorm(v,F):
    n=np.zeros_like(v)
    for f in F:
        p=v[f]; c=np.zeros(3)
        for i in range(1,len(f)-1): c+=np.cross(p[i]-p[0],p[i+1]-p[0])
        n[f]+=c
    _,inv=np.unique(np.round(v,3),axis=0,return_inverse=True); inv=inv.ravel(); a=np.zeros((inv.max()+1,3)); np.add.at(a,inv,n); n=a[inv]; return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
def build(g,side,inkm):
    q=np.load(W+'low_'+g+'.npz'); v=q['v'].copy(); n=q['n'].copy(); lv=q['lv']; ls=q['ls']; uv=q['uv'].copy(); kind=q['kind']; nm=GR[g]
    order=np.arange(len(lv)); F=[list(range(a,b)) for a,b in zip(ls[:-1],ls[1:])]; piv=np.array(PIV[nm],float)
    if side<0: v[:,0]*=-1; n[:,0]*=-1; piv[0]*=-1; F=[f[::-1] for f in F]
    order=np.concatenate(F); lv2=lv[order]; uv=uv[order]; k=0; faces=[]
    for f in F: faces.append(lv2[k:k+len(f)].tolist()); k+=len(f)
    piv+= [0,0,GZ]; v=v+[0,0,GZ]; full='CR_Luremaw_'+nm+({1:'.L',-1:'.R'}[side] if side else '')+'_LOD0'
    m=bpy.data.meshes.new(full); m.from_pydata(((v-piv)*S).tolist(),[],faces); u=m.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',uv.astype('f').ravel()); m.shade_smooth(); m.update()
    # borrowed fur normals may never tip past their own face, or the facet would light black
    fn=np.zeros((len(m.loops),3)); vn=np.array([l.vertex_index for l in m.loops]); 
    for p in m.polygons: fn[p.loop_start:p.loop_start+p.loop_total]=p.normal
    ln=n[vn]; dt=(ln*fn).sum(1); need=np.clip(.45-dt,0,None); ln=ln+fn*need[:,None]*1.25; ln/=np.linalg.norm(ln,axis=1,keepdims=True); m.normals_split_custom_set(ln.tolist()); m.materials.append(mat(nm)); o=bpy.data.objects.new(full,m); o.location=piv*S; coll('LOW').objects.link(o)
    if g!='eyes' and g!='teeth':
        gn=gnorm(v,faces); th=np.full(len(v),1.3)
        if g in('torso','arm','leg'):                       # fur strips: ink only along the free tips
            hv=np.zeros(len(v),bool)
            tv=np.zeros(len(v),bool); [tv.__setitem__(f,True) for i,f in enumerate(faces) if kind[i]==2]
            for i,f in enumerate(faces):
                if kind[i] in(1,2): hv[f]=True
            sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); at=q['att']; th=np.where(hv,-.35+1.05*np.where(tv,1,sm(.12,.5,at[:,1]))*sm(.6,.9,at[:,0]),th); th=np.where(hv&(at[:,0]>1.01)&~tv,.35,th)
        if g=='lure': kv=np.zeros(len(v),int); [kv.__setitem__(f,kind[i]) for i,f in enumerate(faces)]; th=np.where(kv==8,.45,np.where(kv==6,.9,.6))
        if g in('hand','foot'): kv=np.zeros(len(v),int); [kv.__setitem__(f,kind[i]) for i,f in enumerate(faces)]; th=np.where(kv==3,.85,1.2)
        if g=='mask':                                      # no hull inside the lip creases: those lines are painted
            import importlib; MK=importlib.import_module('03_mask'); mm=np.load(W+'mask_maps.npz'); fm=lambda k:MK.fmap(mm[k],v[:,0],v[:,2]-GZ); th=1.2-1.45*np.maximum.reduce([np.exp(-((fm('dL')-.4)/1.7)**4),1/(1+np.exp((fm('dE')-1)*3)),1/(1+np.exp((fm('pit')-1)*3)),1/(1+np.exp((fm('dN')-1)*3)),1/(1+np.exp((fm('dM')-1)*3))])
        h=bpy.data.meshes.new(full.replace('_LOD0','_Ink')); fold=lambda f:q['att'][f,0].max()<1.01 and np.cross(v[f[2]]-v[f[0]],v[f[-1]]-v[f[1]])@n[f].mean(0)<0; hf=[f for i,f in enumerate(faces) if not(g in('torso','arm','leg') and kind[i]==1 and (fold(f) or q['att'][f,1].max()<.30 or q['att'][f,0].min()<.35))]; h.from_pydata(((v+gn*th[:,None]-piv)*S).tolist(),[],[f[::-1] for f in hf]); h.shade_smooth(); h.materials.append(inkm); ho=bpy.data.objects.new(h.name,h); ho.location=o.location; coll('INK').objects.link(ho)
    return o
def light(s):
    w=bpy.data.worlds.new('Studio'); s.world=w; w.use_nodes=True; nt=w.node_tree; bg=[x for x in nt.nodes if x.type=='BACKGROUND'][0]; bg.inputs[0].default_value=(1,1,1,1); bg.inputs[1].default_value=.86
    for nme,rot,en,ang in(('Key',(50,0,-30),.62,.5),('Rim',(60,0,160),.38,.6)):
        l=bpy.data.lights.new(nme,'SUN'); l.energy=en; l.angle=ang; o=bpy.data.objects.new(nme,l); o.rotation_euler=[math.radians(a) for a in rot]; coll('STUDIO').objects.link(o)
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.unit_settings.system='NONE'; [coll(c) for c in('LOW','INK','REF','STUDIO')]; im=ink()
    for g in GR:
        for side in((1,-1) if g in('arm','leg','hand','foot') else (0,)): build(g,side,im)
    # model sheet panels stand behind the figure at true scale
    for n,col,rot,off in(('front',159.5,(90,0,0),(0,260)),('side',179.,(90,0,90),(-260,0))):
        i=bpy.data.images.load(D+f'ref/{n}.png',check_existing=True); w,h=i.size; e=bpy.data.objects.new('REF_'+n,None); e.empty_display_type='IMAGE'; e.data=i; e.empty_display_size=max(w,h)*S; e.empty_image_offset=(-col/ w,-(h-389.5)/h); e.rotation_euler=[math.radians(a) for a in rot]; e.location=(off[0]*S,off[1]*S,GZ*S); e.hide_render=True; coll('REF').objects.link(e)
    light(s); s.render.engine='CYCLES'; s.cycles.samples=48; s.cycles.use_denoising=True; s.view_settings.view_transform='Standard'; s.cycles.transparent_max_bounces=32
    c=bpy.data.cameras.new('Cam'); c.type='ORTHO'; c.ortho_scale=400*S; o=bpy.data.objects.new('Cam',c); o.location=(0,-40,190*S); o.rotation_euler=(math.pi/2,0,0); coll('STUDIO').objects.link(o); s.camera=o
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=D+'Luremaw_master.blend',compress=True)
    print('objects',[(o.name,sum(len(p.vertices)-2 for p in o.data.polygons)) for o in coll('LOW').objects])
if __name__=='__main__': main()
