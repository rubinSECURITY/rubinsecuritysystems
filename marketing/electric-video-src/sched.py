import json
# source cut points in vo.wav (seconds) and captions
L=[ (0.05,3.45,'hook'),(3.66,8.262,'brand'),(8.262,10.982,'fault'),(10.982,14.0,'outlet'),
    (14.0,17.48,'lights'),(17.48,21.34,'boiler'),(21.34,25.70,'panel'),(25.70,29.262,'net'),
    (29.262,34.55,'area'),(34.55,40.75,'outro')]
gap_before={'brand':0.75,'outro':0.55}
t=0.35; vo=[]
for a,b,k in L:
    t+=gap_before.get(k,0.22 if k!='hook' else 0)
    vo.append(dict(key=k,src0=a,src1=b,t0=round(t,3),t1=round(t+b-a,3))); t+=b-a
END=round(t+2.8,2)
sc={v['key']:[v['t0'],v['t1']] for v in vo}
# scene boundaries: each scene starts slightly before its line
scenes=[]
keys=[v['key'] for v in vo]
for i,v in enumerate(vo):
    s0=0 if i==0 else round(v['t0']-(0.35 if v['key'] not in ('brand','outro') else 0.9),3)
    scenes.append([v['key'],s0])
for i in range(len(scenes)):
    scenes[i].append(scenes[i+1][1] if i+1<len(scenes) else END)
json.dump(dict(vo=vo,END=END,scenes=scenes,logo_hit=sc['brand'][0]-0.05,outro_hit=sc['outro'][0]-0.1),open('sched.json','w'),indent=1)
print(json.dumps(scenes),END)
