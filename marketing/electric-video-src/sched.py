import json
# source cut points in vo.wav (seconds) and captions
L=[ (0.05,3.64,'hook'),(3.74,9.46,'brand'),(9.46,12.52,'fault'),(12.52,15.70,'outlet'),
    (15.70,18.84,'lights'),(18.84,23.243,'boiler'),(23.243,28.023,'panel'),(28.023,31.30,'net'),
    (31.30,36.40,'area'),(36.40,42.75,'outro')]
WK={'hA':('hook',.082),'hB':('hook',1.082),'hC':('hook',2.322),'brandChip':('brand',5.762),'p0':('area',33.483),'p1':('area',34.563),'p2':('area',35.443),
    'g0':('outro',38.283),'g1':('outro',39.843),'g2':('outro',41.083),'wa':('outro',42.723)}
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
off={v['key']:v['t0']-v['src0'] for v in vo}
K={k:round(x+off[sc_],3) for k,(sc_,x) in WK.items()}
json.dump(dict(k=K,vo=vo,END=END,scenes=scenes,logo_hit=sc['brand'][0]-0.05,outro_hit=sc['outro'][0]-0.1),open('sched.json','w'),indent=1)
print(json.dumps(scenes),END)
