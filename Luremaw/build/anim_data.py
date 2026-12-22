"""Key poses for every state. Angles in degrees, distances in studs, frames at 60 FPS.
T/H = torso/mask (pitch forward, turn to its left, lean to its left); J jaw open; U lure bend per bone (+ forward/down, - back); Us lure side sway;
LA/RA = arm (raise forward, raise outward, swing across chest); LH/RH wrist curl forward; LC/RC claws closing; LL/RL leg (forward, outward); LF/RF heel lift (feet stay level otherwise).
on = parts that touch the ground (L R feet, l r hands, b body). air = height added when airborne. box = hitboxes drawn in the picture."""
S={}
def st(k,*keys): S[k]=[dict(f=f,phase=ph,label=lb,**p) for f,ph,lb,p in keys]
B=lambda *a: ('box',)+a                                   # front from, to, side from, to, height from, to
st('idle',
 (0,'loop','Exhale, weight low',dict(dummy=(9,0),T=(7,0,0),H=(4,0,0),U=(4,3,3,-8,-4),LA=(4,1,0),RA=(4,1,0),up=0)),
 (44,'loop','Breath rising',dict(T=(3,0,1.5),H=(2,2,0),U=(0,-2,-3,0,2),Us=4,LA=(2,4,0),RA=(2,4,0))),
 (90,'loop','Inhale top, shoulders up',dict(T=(-3,0,0),H=(-2,0,0),U=(-4,-5,-5,8,5),Us=0,LA=(-2,7,0),RA=(-2,7,0),LC=6,RC=6)),
 (132,'loop','Jaw twitch on the way down',dict(T=(3,0,-1.5),H=(3,-3,2),J=9,U=(2,2,3,-4,-6),Us=-5,LA=(2,4,0),RA=(2,4,0))))
W=dict(T=(30,0,0),H=(-14,0,0))
st('walk',
 (0,'loop','Left foot plants, right hand low',dict(RF=8,T=(28,-7,3),H=(-13,5,0),U=(8,6,5,-22,-12),LA=(6,6,0),RA=(46,6,0),LH=8,RH=6,LL=(27,2),RL=(-27,2))),
 (14,'loop','Weight passes over left leg',dict(T=(32,0,6),H=(-15,0,-3),U=(-6,-6,-6,-4,-8),LA=(26,7,0),RA=(26,10,0),LL=(0,2),RL=(-4,27),on='L')),
 (28,'loop','Right foot plants, left hand low',dict(LF=8,T=(28,7,-3),H=(-13,-5,0),U=(8,6,5,-22,-12),LA=(46,6,0),RA=(6,6,0),LH=6,RH=8,LL=(-27,2),RL=(27,2))),
 (42,'loop','Weight passes over right leg',dict(T=(32,0,-6),H=(-15,0,3),U=(-6,-6,-6,-4,-8),LA=(26,10,0),RA=(26,7,0),RL=(0,2),LL=(-4,27),on='R')))
st('run',
 (0,'loop','Knuckles hit',dict(LF=40,RF=40,T=(50,0,0),H=(-24,0,0),J=10,U=(-26,-20,-16,-26,-18),LA=(66,8,0),RA=(60,8,0),LH=-14,RH=-14,LC=30,RC=30,LL=(-30,4),RL=(-24,4),on='LRlr')),
 (10,'loop','Hind legs swing through',dict(LF=-10,RF=-10,T=(38,0,0),H=(-18,0,0),J=6,U=(-14,-10,-8,-40,-24),LA=(22,12,0),RA=(16,12,0),LH=10,RH=10,LC=30,RC=30,LL=(38,8),RL=(30,8),on='LR')),
 (18,'loop','Hind legs drive',dict(LF=34,RF=34,T=(26,0,0),H=(-10,0,0),J=14,U=(-30,-24,-18,-36,-24),LA=(40,10,0),RA=(34,10,0),LL=(-34,4),RL=(-28,4),on='LR')),
 (28,'loop','Flight, claws reaching',dict(LF=60,RF=60,T=(34,0,0),H=(-14,0,0),J=20,U=(-36,-28,-22,-30,-20),LA=(98,8,0),RA=(90,8,0),LH=-10,RH=-10,LL=(-52,6),RL=(-46,6),on='LR',air=1.6)))
st('flinch',
 (0,'startup','Impact, mask flash',dict(T=(-10,8,-4),H=(-12,14,-10),J=12,U=(18,16,14,20,10),LA=(8,16,0),RA=(-6,20,0),LL=(6,4),RL=(-8,4))),
 (6,'startup','Head reels',dict(RF=16,T=(-16,14,-8),H=(-12,20,-14),J=16,U=(-20,-22,-20,-16,-10),LA=(24,22,0),RA=(-14,28,0),LL=(14,5),RL=(-16,5))),
 (24,'recovery','Settled',dict(T=(5,0,0),H=(3,0,0),U=(2,2,2,-4,-4))))
st('stagger',
 (0,'startup','Impact, mask flash',dict(T=(-12,0,0),H=(-12,0,8),J=20,U=(20,18,16,24,12),LA=(20,14,0),RA=(14,14,0),LL=(8,4),RL=(-8,4))),
 (14,'startup','Thrown back',dict(RF=0,T=(-24,0,4),H=(-12,-8,12),J=26,U=(-18,-20,-18,-20,-10),LA=(36,34,0),RA=(30,40,0),LL=(24,5),RL=(-14,5))),
 (34,'recovery','Folds over the chest hole',dict(T=(30,-6,-4),H=(4,0,-6),J=8,U=(14,12,10,-24,-14),LA=(2,36,116),RA=(26,16,0),LH=4,LC=40,LL=(12,8),RL=(-14,8))),
 (60,'recovery','Holds the hole, sways',dict(T=(24,4,4),H=(4,6,4),J=4,U=(8,6,6,-18,-10),LA=(0,34,116),RA=(20,12,0),LH=4,LC=40,LL=(10,6),RL=(-10,6))),
 (84,'recovery','Idle',dict(T=(7,0,0),H=(4,0,0),U=(4,3,3,-8,-4),LA=(4,1,0),RA=(4,1,0))))
st('death',
 (10,'startup','Final hit, rocks back',dict(T=(-20,0,4),H=(-12,0,10),J=24,U=(20,18,16,24,10),LA=(24,34,0),RA=(18,34,0),LL=(16,5),RL=(-14,5))),
 (36,'active','Knee hits the floor',dict(RF=84,T=(24,0,-5),H=(4,0,-4),J=10,U=(18,16,12,-26,-10),LA=(34, 20, 0),RA=(18, 34, 0),LL=(72, 14),RL=(-94, 8),on='LRk')),
 (72,'active','Reaches out with one claw',dict(RF=84,T=(18,14,-6),H=(-10,0,0),J=16,U=(8,6,6,-20,-8),LA=(34, 22, 0),RA=(98,4,6),RH=-24,RC=-14,LL=(72, 14),RL=(-94, 8),on='LRk')),
 (118,'active','Lure goes limp, arm drops',dict(RF=84,T=(34,6,-6),H=(4,0,-6),J=8,U=(34,34,26,-34,-28),LA=(40, 22, 0),RA=(46, 24, 0),LL=(72, 14),RL=(-94, 8),on='LRk')),
 (150,'active','Falls on its front, mask cracks',dict(LF=76,RF=76,T=(68,0,0),H=(-16,0,4),J=12,U=(10,20,30,10,0),LA=(105,26,0),RA=(109,22,0),LH=-10,RH=-10,LL=(-74,8),RL=(-78,8),on='LRm')))
st('swipe',
 (0,'startup','Reads the target',dict(dummy=(10,0),T=(12,0,0),H=(-4,0,0),LA=(10,8,0),RA=(10,8,0))),
 (20,'startup','Left claw wound back',dict(T=(8,40,-6),H=(-6,-20,0),J=8,U=(-10,-8,-6,-10,-8),Us=-14,LA=(20,82,0),RA=(26,4,0),LH=-16,LC=-14,LL=(-20,5),RL=(22,5))),
 (28,'active','First slash, mid arc',dict(dummy=(9,1),box=[B(2,12,-7,7,0,7)],T=(40,-10,4),H=(-14,8,0),J=18,U=(-6,-8,-8,-14,-10),Us=16,LA=(80,18,10),RA=(-8,20,0),LH=6,LC=-10,LL=(24,5),RL=(-22,5))),
 (42,'startup','Right claw loaded by the follow-through',dict(T=(22,-46,4),H=(-10,24,0),J=6,U=(-8,-8,-6,-10,-8),Us=16,LA=(40,0,42),RA=(20,84,0),RH=-16,RC=-14,LL=(20,5),RL=(-20,5))),
 (50,'active','Second slash, mid arc',dict(dummy=(9.5,-1),box=[B(2,12,-7,7,0,7)],T=(40,10,-4),H=(-14,-8,0),J=22,U=(-6,-8,-8,-14,-10),Us=-16,RA=(80,18,10),LA=(-8,20,0),RH=6,RC=-10,LL=(-22,5),RL=(26,5))),
 (64,'recovery','Overswing, open side showing',dict(T=(28,38,-6),H=(-10,-18,0),J=4,U=(4,2,2,-18,-10),Us=-10,RA=(44,0,40),LA=(4,14,0),LL=(-16,5),RL=(20,5))),
 (86,'recovery','Idle',dict(T=(7,0,0),H=(4,0,0),U=(4,3,3,-8,-4),LA=(4,1,0),RA=(4,1,0))))
st('slam',
 (12,'startup','Gathers low',dict(T=(30,0,0),H=(-8,0,0),U=(6,6,6,-20,-10),LA=(20,12,0),RA=(20,12,0),LL=(20,16),RL=(-16,16))),
 (30,'startup','Rears up tall',dict(T=(-20,0,0),H=(-4,0,0),J=12,U=(-10,-10,-8,10,6),LA=(168,12,0),RA=(168,12,0),LH=12,RH=12,LC=56,RC=56,LL=(10,6),RL=(-8,6))),
 (46,'startup','Held at the top',dict(LF=20,RF=20,T=(-25,0,0),H=(-6,0,0),J=24,U=(-16,-14,-12,8,6),LA=(178,8,0),RA=(178,8,0),LH=18,RH=18,LC=60,RC=60,LL=(12,6),RL=(-6,6))),
 (54,'active','Fists hit the floor',dict(dummy=(11,2),box=[('disc',7.5,0,6,3)],T=(56,0,0),H=(-24,0,0),J=6,U=(26,24,18,-10,0),LA=(62,4,8),RA=(62,4,8),LH=-6,RH=-6,LC=60,RC=60,LL=(18,20),RL=(-14,20),on='LRlr')),
 (70,'active','Ring runs out, fists stuck',dict(box=[('disc',7.5,11.6,14.6,2.5)],cam=(40,5,9),T=(55,0,0),H=(-20,0,0),J=2,U=(10,8,6,-26,-12),LA=(60,4,8),RA=(60,4,8),LH=-6,RH=-6,LC=60,RC=60,LL=(18,20),RL=(-14,20),on='LRlr')),
 (132,'recovery','Idle',dict(T=(7,0,0),H=(4,0,0),U=(4,3,3,-8,-4),LA=(4,1,0),RA=(4,1,0))))
st('whip',
 (18,'startup','Leans away, lure winds back',dict(T=(-14,0,0),H=(-8,0,0),U=(-34,-34,-30,-30,-20),LA=(-8,16,0),RA=(-8,16,0),LL=(12,5),RL=(-10,5))),
 (36,'startup','Cocked, jaw clenched',dict(T=(-22,0,0),H=(-10,0,0),U=(-46,-46,-40,-34,-24),LA=(-16,26,0),RA=(-16,26,0),LC=20,RC=20,LL=(16,5),RL=(-10,5))),
 (46,'active','Full cast, stalk straight',dict(dummy=(16.5,0),box=[B(6,18,-2,2,0,8)],RF=26,T=(46,0,0),H=(4,0,0),J=6,U=(33,-16,-55,-60,2),LA=(-20,26,0),RA=(-20,26,0),LL=(28,5),RL=(-30,5))),
 (62,'active','On hit: reels the target in',dict(dummy=(11,0),T=(18,0,0),H=(-8,0,0),J=34,U=(2,4,6,-30,-10),LA=(34,26,0),RA=(34,26,0),LC=-14,RC=-14,LL=(20,8),RL=(-16,8))),
 (74,'active','Snap bite',dict(dummy=(8.5,0),box=[B(4,11,-3.5,3.5,0,8)],RF=26,T=(60,0,0),H=(4,0,0),J=2,U=(-24,-22,-18,-30,-16),LA=(52,12,14),RA=(52,12,14),LC=40,RC=40,LL=(26,8),RL=(-28,8),on='LRlr')),
 (96,'recovery','Shakes its head, chews',dict(T=(36,0,6),H=(4,14,8),J=10,U=(0,0,0,-24,-12),Us=12,LA=(24,10,0),RA=(24,10,0),LL=(16,6),RL=(-14,6))),
 (126,'recovery','Idle',dict(T=(7,0,0),H=(4,0,0),U=(4,3,3,-8,-4),LA=(4,1,0),RA=(4,1,0))))
st('pounce',
 (20,'startup','Drops to all fours',dict(T=(48,0,0),H=(-26,0,0),U=(-20,-16,-12,-30,-16),LA=(48,16,0),RA=(48,16,0),LC=-8,RC=-8,LL=(24,30),RL=(-30,30),on='LRlr')),
 (32,'startup','Eye glint, wound tight',dict(RF=24,T=(56,0,0),H=(-30,0,0),J=6,U=(-34,-28,-22,-34,-20),LA=(40,20,0),RA=(40,20,0),LC=-12,RC=-12,LL=(30,34),RL=(-36,34),on='LRlr')),
 (52,'active','Launch, body stretched',dict(LF=60,RF=60,T=(44,0,0),H=(-20,0,0),J=20,U=(-40,-32,-26,-30,-18),LA=(118,14,0),RA=(118,14,0),LC=-14,RC=-14,LL=(-46,6),RL=(-54,6),on='LR',air=3.3)),
 (66,'active','Top of the dive, claws forward',dict(box=[B(4,13,-7,7,4.6,14.6)],LF=20,RF=20,T=(52,0,0),H=(-20,0,0),J=30,U=(-30,-26,-22,-20,-10),LA=(112,16,0),RA=(112,16,0),LH=14,RH=14,LC=-14,RC=-14,LL=(24,14),RL=(10,14),on='LR',air=4.6)),
 (80,'active','Lands, both claws crush',dict(dummy=(9,0),box=[('disc',8,0,8,3)],T=(54,0,0),H=(-10,0,0),J=26,U=(24,20,16,-6,0),LA=(74,8,10),RA=(74,8,10),LH=-8,RH=-8,LC=22,RC=22,LL=(26,24),RL=(-22,24),on='LRlr')),
 (100,'active','On hit: pins and leans in',dict(T=(58,0,4),H=(2,0,6),J=18,U=(10,10,8,-20,-10),LA=(72,8,10),RA=(72,8,10),LH=-8,RH=-8,LC=34,RC=34,LL=(26,26),RL=(-22,26),on='LRlr')),
 (158,'recovery','Idle',dict(T=(7,0,0),H=(4,0,0),U=(4,3,3,-8,-4),LA=(4,1,0),RA=(4,1,0))))
st('roar',
 (36,'startup','Stops dead, head tilts',dict(T=(26,0,0),H=(4,0,12),U=(20,18,14,-30,-20),LA=(8,2,0),RA=(8,2,0))),
 (84,'active','Lure swings and glows',dict(dummy=(14,0),box=[('disc',9,11.6,12,.3)],cam=(40,5,9),T=(28,0,3),H=(4,0,14),J=4,U=(24,20,16,-34,-20),Us=16,LA=(10,2,0),RA=(10,2,0))),
 (144,'startup','Inhales, everything pulls back',dict(T=(-20,0,0),H=(-12,0,0),J=4,U=(-30,-28,-24,-10,0),LA=(-18,44,0),RA=(-18,44,0),LC=-10,RC=-10,LL=(14,8),RL=(-10,8))),
 (158,'active','Roar, shockwave leaves the jaws',dict(dummy=(15,1),box=[('disc',0,8,11,12)],cam=(34,3,9),T=(38,0,0),H=(-22,0,0),J=42,U=(-40,-34,-28,-34,-20),LA=(-8,62,0),RA=(-8,62,0),LH=-14,RH=-14,LC=-16,RC=-16,LL=(22,18),RL=(-22,18))),
 (252,'recovery','Enraged idle',dict(T=(16,0,0),H=(-6,0,0),J=10,U=(-10,-8,-6,-14,-8),LA=(12,14,0),RA=(12,14,0),LC=-10,RC=-10,LL=(8,8),RL=(-8,8))))
