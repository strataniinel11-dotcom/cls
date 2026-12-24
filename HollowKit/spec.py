"""hxpy spec.py <Creature folder> <Name> : writes ANIMATION_SPEC.md from the key poses, the hitboxes and the notes"""
import sys,os,json,subprocess; H=os.path.dirname(os.path.abspath(__file__)); D,NAME=os.path.abspath(sys.argv[1])+'/',sys.argv[2]; sys.path[:0]=[D+'anim',H]; import moves as m
I=json.loads(subprocess.run(['node',H+'/info.mjs',D+'preview/moves.js'],capture_output=True,text=True,check=True).stdout); T=m.TITLE; W=lambda *a:out.append(' '.join(a)); out=[]
span=lambda v:f'{v[0]} growing to {v[1]}' if isinstance(v,list) else f'{v:g}'
def hb(a,b,k,*p):
    if k=='box': return f'Box: {span(p[0])} to {span(p[1])} ahead, {p[2]:g} to {p[3]:g} across, {span(p[4])} to {span(p[5])} high'
    if k=='cyl': return f'Cylinder: centre {p[0]:g} ahead, {p[1]:g} to its left, radius {span(p[2])}, height {p[3]:g}'
    if k=='ring': return f'Ring on the ground: centre {p[0]:g} ahead{(", %g to its left"%p[4]) if len(p)>4 and p[4] else ""}, radius {span(p[1])}, {p[2]:g} high. Jump over it'
    if k=='tip': return f'Sphere of radius {p[1]:g} that follows `{m.tips[p[0]][0]}`'
    return 'Sphere that follows the projectile'
CL=dict(s='startup',a='active',l='hold',r='recovery'); L=lambda i:m.k.out[i]['N']
long={x['id']:''.join(w[:1].upper()+w[1:] for w in x['name'].replace('-',' ').split()) for x in m.S}
W(f'# {T} animation and combat moveset\n\n{m.INTRO}\n\n## How to read the numbers\n\n- 60 frames per second. Seconds = frame ÷ 60.\n- Studs are measured from the ground point under the root: ahead, to its left, up. In code, A ahead and U up is `CFrame.new(0, U, -A)`.\n- Left and right are the creature’s own.\n- Damage and cooldowns are starting values for play testing. Reach and timing were measured on the posed model.\n- Travel is on the `Root` bone. Move the character by the same distance when the clip ends, or strip the Root track and move it by script.\n\n## All states\n\n| State | File | Frames | Seconds | Loops | Travel |\n|---|---|---|---|---|---|')
for x in m.S+([dict(id='rage',name='Enraged Idle')] if 'rage' in m.k.out else []):
    o=m.k.out[x['id']]; tr=-o['t'][-1,0,1]; W(f"| {x['name']} | `{NAME}_{long.get(x['id'],'EnragedIdle')}.fbx` | {o['N']} | {o['N']/60:.2f} | {'yes' if o['loop'] else 'no'} | {('%.1f studs/s'%o['speed']) if o['speed'] else ('%+.1f studs'%tr if abs(tr)>.2 else 'none')} |")
    if x['id']+'_miss' in m.k.out: q=m.k.out[x['id']+'_miss']; W(f"| {x['name']}, missed | `{NAME}_{long[x['id']]}_Miss.fbx` | {q['N']} | {q['N']/60:.2f} | no | {-q['t'][-1,0,1]:+.1f} studs |")
W('\nWhen enraged, play every attack at 1.2× speed.')
for x in m.S:
    i=x['id']; n=m.NOTES.get(i,{}); W(f"\n## {x['name']}\n\n{n.get('do','')}\n"); W('| Phase | Kind | Frames | Length |\n|---|---|---|---|'); [W(f'| {a} | {CL[c]} | {s} to {s+l} | {l} |') for a,c,s,l in x['ph']]; W('\n**Key poses**\n'); W('| Frame | Pose |\n|---|---|'); [W(f'| {f} | {t} |') for f,t in x['keys']]
    h=I['hb'].get(i,[]); W('\n**Hitboxes**\n'); W('| Active frames | Shape in studs |\n|---|---|' if h else 'None.'); [W(f'| {q[0]} to {q[1]} | {hb(*q)} |') for q in h]
    if n.get('dmg'): W(f"\n**Starting values:** {n['dmg']}")
    if n.get('vfx'): W('\n**Effects**\n\n| Frame | Effect |\n|---|---|'); [W(f'| {f} | {t} |') for f,t in n['vfx']]
    if n.get('sfx'): W('\n**Sound**\n\n| Frame | Sound |\n|---|---|'); [W(f'| {f} | {t} |') for f,t in n['sfx']]
    st,sh=I['stop'].get(i,[]),I['shake'].get(i,[]); 
    if st or sh: W('\n**Camera:** '+'. '.join([f'freeze {b} frames at frame {a}' for a,b in st]+[f'shake {b:g} studs for {c} frames from frame {a}' for a,b,c in sh]).replace('freeze','Freeze',1)+'.')
open(D+'ANIMATION_SPEC.md','w').write('\n'.join(out)+'\n'); print('spec',len(out),'lines')
