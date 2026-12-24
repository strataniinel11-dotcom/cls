"""quick clay look: python look.py <creature> out.png W H  az,el,cx,cy,cz,span ...  (one tile per view, sheet pixels). groups=a,b limits it"""
import bpy,sys,math,importlib,warnings; warnings.filterwarnings("ignore"); from lib import *; from mathutils import Vector
c=sys.argv[1]; M=importlib.import_module(c); a=[x for x in sys.argv[2:] if '=' not in x]; kw=dict(x.split('=') for x in sys.argv[2:] if '=' in x); out,Wd,Ht=a[0],int(a[1]),int(a[2]); COL=dict(cloth=(.05,.05,.055),skin=(.05,.05,.055),nose=(.62,.53,.38),bone=(.62,.53,.38),horn=(.62,.53,.38),claw=(.03,.03,.035),tooth=(.75,.68,.52),rib=(.5,.42,.42),dark=(.02,.018,.016),glow=(.7,.03,.02))
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; mt=bpy.data.materials.new('m'); mt.use_nodes=True; n=mt.node_tree; b=[x for x in n.nodes if x.type=='BSDF_PRINCIPLED'][0]; b.inputs['Roughness'].default_value=.6; v_=n.nodes.new('ShaderNodeVertexColor'); v_.layer_name='c'; n.links.new(v_.outputs[0],b.inputs[0])
for g in M.G:
    if 'groups' in kw and g.name not in kw['groups'].split(','): continue
    q=np.load(W+f'{c}_{g.name}.npz'); v,nn,lv,ls=q['rv'],q['rn'],q['rlv'],q['rls']; pid,_,_,C,cu,_=g.ids(v); col=np.array([COL[g.parts[i].mat] for i in pid])
    for j,i in enumerate(cu):
        if g.parts[i].mat!='same': col[C[:,j]<.35]=COL[g.parts[i].mat]
    F=[lv[i:j] for i,j in zip(ls[:-1],ls[1:])]
    for sg in((1,-1) if g.sym else (1,)):
        m=bpy.data.meshes.new('x'); m.from_pydata((v*[sg*.05,.05,.05]).tolist(),[],[f.tolist() if sg>0 else f[::-1].tolist() for f in F]); m.shade_smooth(); 
        if 'flat' in kw: m.shade_flat()
        else: m.normals_split_custom_set_from_vertices((nn*[sg,1,1]).tolist())
        ca=m.color_attributes.new('c','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',np.c_[col,np.ones(len(col))].astype('f').ravel()); m.materials.append(mt); s.collection.objects.link(bpy.data.objects.new('x',m))
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.8,.8,.8,1); w.node_tree.nodes['Background'].inputs[1].default_value=.7
if 'sheet' in kw:                                              # the sheet's own views, model underneath
    a=a[:3]; cr=[]
    for(az,(x0,y0,x1,y1),cx,gz,*mo) in [M.VIEWS[int(i)] for i in kw['sheet'].split(',')]: el,sc=(mo+[0,1])[:2] if len(mo)>1 else (mo+[0])[:1]+[1]; o=((x0+x1)/2-cx)*sc; w_=max(x1-x0,(y1-y0)*Wd/Ht); a.append(f'{az},{el},{o*math.cos(math.radians(az))},{o*math.sin(math.radians(az))},{(gz-(y0+y1)/2)*sc/math.cos(math.radians(el))},{w_*max(1,Ht/Wd)*sc}'); yy=w_*Ht/Wd/2; cr.append(Image.open(H+'/../ref/sheet.jpg').convert('RGB').crop((round((x0+x1)/2-w_/2),round((y0+y1)/2-yy),round((x0+x1)/2+w_/2),round((y0+y1)/2+yy))).resize((Wd,Ht),3))
L=bpy.data.lights.new('l','SUN'); L.energy=2.6; lo=bpy.data.objects.new('l',L); s.collection.objects.link(lo); cd=bpy.data.cameras.new('c'); cd.type='ORTHO'; co=bpy.data.objects.new('c',cd); s.collection.objects.link(co); s.camera=co; s.render.engine='CYCLES'; s.cycles.samples=8; s.cycles.use_denoising=True; s.cycles.max_bounces=2; s.render.resolution_x,s.render.resolution_y=Wd,Ht; s.view_settings.view_transform='Standard'; ims=[]
for i,t in enumerate(a[3:]):
    az,el,cx,cy,cz,sp=map(float,t.split(',')); z,e=math.radians(az),math.radians(el); d=Vector((math.sin(z)*math.cos(e),-math.cos(z)*math.cos(e),math.sin(e))); cd.ortho_scale=sp*.05; co.location=Vector((cx,cy,cz))*.05+d*60; co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); lo.rotation_euler=(math.radians(48),0,math.radians(az-32)); s.render.filepath=f'{out}.{i}.png'; bpy.ops.render.render(write_still=True); ims.append(Image.open(f'{out}.{i}.png').convert('RGB')); os.remove(f'{out}.{i}.png')
if 'sheet' in kw:
    b=Image.new('RGB',(Wd*len(ims)*2,Ht)); [(b.paste(cr[i],(2*Wd*i,0)),b.paste(m,(2*Wd*i+Wd,0))) for i,m in enumerate(ims)]
else: b=Image.new('RGB',(Wd*len(ims),Ht)); [b.paste(m,(Wd*i,0)) for i,m in enumerate(ims)]
b.save(out)
