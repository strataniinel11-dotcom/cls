"""Skeletons in sheet pixels: (name, parent, head, tail). Side bones are written for the creature's left and mirrored. LIMB says which bones a flesh part may follow."""
import re
def fingers(hand,rows,thumb):
    o=[]
    for i,(a,b,c) in enumerate(rows): o+=[(f'Finger{i+1}A',hand,a,b),(f'Finger{i+1}B',f'Finger{i+1}A',b,c)]
    return o+[('ThumbA',hand,*thumb)]
HUM_ARM=r'(arm|delt|bic|tri|elb|elb2|brach|stud\d|studb\d)$'; HUM_LEG=r'(thigh|quad|quadi|add|ham|shin|calf|calfi|kneec|heel|foot|toe\w*|meta|hock|studt)$'
RIG=dict(
 sentinel=dict(centre=[('Hips','Root',(0,1,96),(0,1,107)),('Spine','Hips',(0,1,108),(0,1,125)),('Chest','Spine',(0,1,126),(0,1,166)),('Neck','Chest',(0,2,168),(0,-2,183)),('Head','Neck',(0,-3,185),(0,-4,214)),('Jaw','Head',(0,-5,178),(0,-26,164))],
  side=[('UpperArm','Chest',(44,1,158),(55,1.5,112)),('Forearm','UpperArm',(55,1.5,112),(62,-2,80)),('Hand','Forearm',(62,-2,80),(65,-4,64))]+fingers('Hand',[((59.6,-4.5,66),(58.8,-6.4,55),(52,-9.5,40)),((65.4,-4.5,66),(65.4,-6.4,55),(58,-9.5,38)),((70.8,-4.5,66),(71.2,-6.4,55),(64,-9.5,41))],((56,-5,71),(47,-10,54)))+
  [('Thigh','Hips',(18,0,92),(28,-2,50)),('Shin','Thigh',(28,-2,50),(27.3,3,15)),('Foot','Shin',(27.3,3,15),(34,-10,6)),('Toes','Foot',(34,-10,6),(38,-26,4))],
  limb=[(HUM_ARM,('Chest','UpperArm','Forearm','Hand')),(HUM_LEG,('Hips','Thigh','Shin','Foot','Toes')),('glut$',('Hips','Thigh')),('.*',('Hips','Spine','Chest','Neck'))]),
 beastmast=dict(centre=[('Hips','Root',(0,48,90),(0,30,97)),('Spine','Hips',(0,28,98),(0,2,106)),('Chest','Spine',(0,0,107),(0,-32,112)),('Neck','Chest',(0,-36,112),(0,-58,115)),('Head','Neck',(0,-62,116),(0,-104,108)),('Jaw','Head',(0,-62,108),(0,-100,88)),('Tail1','Hips',(0,62,88),(0,78,67)),('Tail2','Tail1',(0,78,67),(0,103,48))],
  side=[('UpperArm','Chest',(31,-27,102),(39,-24,58)),('Forearm','UpperArm',(39,-24,58),(38,-37,18)),('Paw','Forearm',(38,-37,17),(37.5,-49,7)),('Toes','Paw',(37.5,-49,7),(37.5,-68,4)),
  ('Thigh','Hips',(17,47,94),(26.5,37,50)),('Shin','Thigh',(26.5,37,50),(25,59,37)),('Meta','Shin',(25,59,37),(25,54,10)),('HindPaw','Meta',(25,54,10),(25,30,5))],
  rename=dict(UpperArm='FrontUpperLeg',Forearm='FrontLowerLeg',Paw='FrontPaw',Toes='FrontToes',Thigh='HindThigh',Shin='HindShin',Meta='HindHock'),
  limb=[(r'(fore|delt|bic|tri|elb)$',('Chest','UpperArm','Forearm','Paw')),(r'(foot|f[tc]\d)$',('Forearm','Paw','Toes')),(r'(hind|quad|ham|hsh|hcalf|hock|hme)$',('Hips','Thigh','Shin','Meta','HindPaw')),(r'(hfoot|h[tc]\d)$',('Meta','HindPaw')),('glut$',('Hips','Thigh')),('tail$',('Hips','Tail1','Tail2')),('.*',('Hips','Spine','Chest','Neck'))]),
 jestermask=dict(centre=[('Hips','Root',(0,6,101),(0,6,112)),('Spine','Hips',(0,4,113),(0,2,132)),('Chest','Spine',(0,1,133),(0,0,164)),('Neck','Chest',(0,0,167),(0,-18,181)),('Head','Neck',(0,-22,184),(0,-28,210))],
  side=[('UpperArm','Chest',(30,-2,161),(43.5,1,121)),('Forearm','UpperArm',(43.5,1,121),(53,-7,87)),('Hand','Forearm',(53,-7,87),(57,-9,70))]+fingers('Hand',[((53,-9,70),(52,-11.5,60),(41.5,-16,43.5)),((56.8,-9,70),(57,-11.5,60),(44.5,-17,38.5)),((60.3,-9,70),(61.3,-11.5,60),(47,-18,35.5))],((49,-9,77),(42,-16,57.5)))+
  [('Thigh','Hips',(12,4,103),(27.5,-10,61)),('Shin','Thigh',(27.5,-10,61),(20.5,11,31.5)),('Meta','Shin',(20.5,11,31.5),(25.5,-1,9)),('Toes','Meta',(25.5,-1,9),(33,-22,5))],
  rename=dict(Meta='Foot'),
  limb=[(HUM_ARM,('Chest','UpperArm','Forearm','Hand')),(HUM_LEG,('Hips','Thigh','Shin','Meta','Toes')),('glut$',('Hips','Thigh')),('(head|headb)$',('Head',)),('.*',('Hips','Spine','Chest','Neck'))]),
 brute=dict(centre=[('Hips','Root',(0,3,84),(0,2,98)),('Spine','Hips',(0,2,99),(0,1,122)),('Chest','Spine',(0,1,123),(0,1,166)),('Neck','Chest',(0,0,168),(0,-16,174)),('Head','Neck',(0,-20,175),(0,-26,204)),('Jaw','Head',(0,-30,164),(0,-48,146))],
  side=[('UpperArm','Chest',(47,2,160),(62,-1,111)),('Forearm','UpperArm',(62,-1,111),(69,-7,76)),('Hand','Forearm',(69,-7,76),(69,-10,50)),('Fingers','Hand',(69,-15,51),(69,-14,37)),('Thumb','Hand',(51.6,-16.5,63),(58,-26,47)),
  ('Thigh','Hips',(19,3,88),(30.5,-4,49)),('Shin','Thigh',(30.5,-4,49),(28,4,15)),('Foot','Shin',(28,4,15),(36,-13,8)),('Toes','Foot',(36,-13,8),(42,-32,5))],
  limb=[(HUM_ARM,('Chest','UpperArm','Forearm','Hand')),(HUM_LEG,('Hips','Thigh','Shin','Foot','Toes')),('glut$',('Hips','Thigh')),('.*',('Hips','Spine','Chest','Neck'))]))
def allowed(c,part):
    for pat,b in RIG[c]['limb']:
        if re.match(pat,part): return b
