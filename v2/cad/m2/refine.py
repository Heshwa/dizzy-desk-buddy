"""Write a bounded numeric trial batch to a running m2_trials world."""
import json,math,random,sys
from pathlib import Path
d=Path(__file__).resolve().parents[2]/'.work'/sys.argv[1]
cycle=int(sys.argv[3])
key=sys.argv[2]
random.seed(key)
a=[]
for f in d.glob('*.out'):
    for line in f.read_text().splitlines():
        p,r=json.loads(line)
        x,y,t,yaw=r[:4]
        if t<28:a.append(((x-abs(y)*.5-abs(yaw)*.75)/(p[-1]-.6),p))
parents=[p for score,p in sorted(a,reverse=True)[:28]]
gen=[]
if cycle==10:gen+=[p[:-1]+[10] for p in parents[:15]]
for k in range(int(sys.argv[4])):
    p=random.choice(parents[:random.choice([6,14,len(parents)])])
    sig=random.choice([.2,.5,1.0])
    def sample(i,sd,lo,hi):
        return round(min(hi,max(lo,random.gauss(p[i],sd*sig))),2)
    off=sample(5,2.5,-5,5)
    bias=sample(6,1.8,-3,3)
    sec=sample(7,1.5,-3,3)
    h=14-abs(bias)-abs(sec)
    gen.append([int(sample(0,10,65,130)),sample(1,2,8,h),sample(2,.48,-1.5,7.8),
                sample(3,3.6,4,18-off),sample(4,4,-5,18+off),off,bias,sec,sample(8,7,0,22),cycle])
(d/(key+'.tmp')).write_text(json.dumps(gen))
(d/(key+'.tmp')).rename(d/(key+'.in'))
