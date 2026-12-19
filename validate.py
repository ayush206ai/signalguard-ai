"""Run python validate.py path/to/uci.zip with Node 18+ on PATH. No third-party packages."""
import sys, zipfile, json, subprocess
from pathlib import Path
from itertools import groupby

root=Path(__file__).resolve().parent
with zipfile.ZipFile(sys.argv[1]) as z:
    profiles=[tuple(map(int,x.split())) for x in z.read('profile.txt').splitlines()]
    assert len(profiles)==2205
    starts=[]
    for profile,indices in groupby(range(len(profiles)),key=profiles.__getitem__):
        ids=list(indices)
        if profile[-1]==0:
            starts.extend(ids[i] for i in range(0,len(ids)-3,4))
    selected={i+j for i in starts for j in range(4)}
    recordings={}
    for sensor in ['PS1','PS2','FS1','FS2']:
        channel={}
        with z.open(sensor+'.txt') as f:
            for i,line in enumerate(f):
                if i not in selected: continue
                values=list(map(float,line.split()))
                n=len(values)
                assert n==(6000 if sensor.startswith('P') else 600)
                bins=[values[j*n//64:(j+1)*n//64] for j in range(64)]
                channel[i]=[round(sum(b)/len(b),6) for b in bins]
        recordings[sensor]=[[i+1,*[channel[i+j] for j in range(4)]] for i in starts]
source=(root/'index.html').read_text(encoding='utf-8')
model=source[source.index('const $='):source.index('function challenge(')]
test=r"""
const recordings=JSON.parse(require('fs').readFileSync(0,'utf8'))
let state=447
const u=()=>((state=(Math.imul(1664525,state)+1013904223)>>>0)/4294967296)
const init=()=>({n:0,hit:0,unsure:0,selected:0,both:0})
const classes=names.map(init),channels={},controls=init(),recovery=[]
for(const [name,groups] of Object.entries(recordings)){
 const stats=channels[name]=init()
 for(const [row,r,b,c,d] of groups){
  const sigma=rms(r.map(x=>x-avg(r)))
  if(!sigma)throw Error('Constant reference '+row)
  function scan(v){
   const f=features(r,v),p=predict(f)
   return {score:f[0]+f[1]+f[2]+f[3],label:p.reject?-1:p.k}
  }
  const left=scan(b),right=scan(d)
  for(const q of [left,scan(c),right]){
   controls.n++;controls.hit+=Number(q.label===0);controls.unsure+=Number(q.label===-1)
  }
  const median=r.map((x,j)=>[x,b[j],d[j]].sort((a,b)=>a-b)[1])
  recovery.push(rms(c.map((x,j)=>x-median[j]))/sigma)
  for(let k=1;k<=7;k++){
   const a=c.slice(),pos=5+Math.floor(32*u()),amp=sigma*(.3+1.7*u())*(u()>.5?1:-1)
   for(let j=0;j<64;j++){
    if(k===1&&j===pos)a[j]+=amp
    if(k===2)a[j]+=amp*j/63
    if(k===3&&j>=pos&&j<pos+3)a[j]=null
    if(k===4&&j>=pos&&j<pos+12)a[j]=a[pos-1]
    if(k===5)a[j]+=amp*(2*u()-1)
    if(k===6)a[j]+=amp
    if(k===7&&(j+pos)%15<4)a[j]+=amp
   }
   const q=scan(a),top=q.score>left.score&&q.score>=right.score
   for(const v of [classes[k],stats]){
    v.n++;v.hit+=Number(q.label===k);v.unsure+=Number(q.label===-1)
    v.selected+=Number(top);v.both+=Number(top&&q.label===k)
   }
  }
 }
}
const groups=recordings.PS1
console.log(JSON.stringify({groups:groups.length,controls,channels,classes:classes.slice(1),meanNormalizedRMSE:avg(recovery),example:groups[0]}))
"""
result=subprocess.run(['node','-e',model+test],input=json.dumps(recordings),text=True,capture_output=True)
if result.returncode: raise RuntimeError(result.stderr[-1500:])
print(result.stdout.strip())
