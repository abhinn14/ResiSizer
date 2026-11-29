"""Conservative single-move research optimisation. Not signoff or physical legality."""
import argparse,json,pathlib,time,math
import numpy as np
import torch
from engine import extract,audit,run_eda,quote,METRICS,writejson
from model import load,Network
P=pathlib.Path

def score(work,mode,checkpoint):
    d=load(work,labeled=False)
    if mode=='analytical':return d[5],0.
    if mode=='slack':return -d[3][:,0],0.
    if not checkpoint:raise ValueError('A trained checkpoint is required for ML modes')
    ck=torch.load(checkpoint,map_location='cpu',weights_only=True);m=Network(ck['graph']);m.load_state_dict(ck['state']);m.eval()
    with torch.no_grad():
        v=m((torch.tensor(d[0])-ck['xm'])/ck['xs'],d[1],d[2],(torch.tensor(d[3])-ck['cm'])/ck['cs']).numpy()*ck['scale']
    if ck['residual']:v=v+d[5]
    return v,ck['calibration']
def feasible(r,area_cap):
    return r['target']>0 and r['wns_after']>=r['wns_before']-1e-9 and r['hold_after']>=r['hold_before']-1e-9 and r['area_delta']<=area_cap

def run(cfg,out,mode,checkpoint,fraction,maxfraction,area_cap):
    start=time.perf_counter();out=P(out).resolve();out.mkdir(parents=True,exist_ok=True);c=extract(cfg,out);v,err=score(out,mode,checkpoint);rank=np.argsort(-v,kind='stable');n=len(c);k=max(1,math.ceil(n*fraction));cap=max(k,math.ceil(n*maxfraction)) if mode=='adaptive' else k;seen=[]
    for i in range(0,cap,k):
        selected=[dict(c[j],predicted=float(v[j])) for j in rank[i:min(cap,i+k)]];trial=out/f'batch_{i//k:03}';trial.mkdir(exist_ok=True);seen+=audit(cfg,trial,selected)
        valid=[r for r in seen if feasible(r,area_cap)];best=max(valid,key=lambda r:r['target'],default=None)
        nexti=min(cap,i+k)
        # Calibrated heuristic bound, not a statistical guarantee under distribution shift.
        if best and (mode!='adaptive' or nexti>=cap or best['target']>=float(v[rank[nexti]])+err):break
    report=dict(mode=mode,total_candidates=n,evaluated=len(seen),accepted=None,calibration_error=err,elapsed_seconds=None,scope='One verified timing move only; physical/electrical signoff not performed')
    writejson(out/'evaluated.json',seen)
    if best:
        body=METRICS+'\nset name '+quote(best['instance'])+'\nset old '+quote(best['old'])+'\nset new '+quote(best['new'])+'\n'+'''set b [metrics]
replace_cell $name $new
if {[[[[ord::get_db_block] findInst $name] getMaster] getName] ne $new} {error "Replacement failed"}
set a [metrics]
lassign $b bt bw bh
lassign $a at aw ah
if {$at<=$bt || $aw<$bw-1e-9 || $ah<$bh-1e-9} {error "Commit verification failed"}
'''+ '\nwrite_db '+quote(out/'candidate.odb')+'\nwrite_verilog '+quote(out/'candidate.v')+'\nset f [open '+quote(out/'commit.tsv')+' w]; puts $f [join [concat $b $a] "\\t"]; close $f'
        run_eda(cfg,out,body,'commit');report['accepted']=best
    report['elapsed_seconds']=time.perf_counter()-start;writejson(out/'optimization.json',report);print(json.dumps(report,indent=2));return report
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('config');p.add_argument('out');p.add_argument('--mode',choices=['analytical','slack','fixed','adaptive'],default='analytical');p.add_argument('--checkpoint');p.add_argument('--fraction',type=float,default=.2);p.add_argument('--max-fraction',type=float,default=.6);p.add_argument('--area-cap',type=float,required=True,help='Allowed single-cell Liberty area increase');a=p.parse_args();assert 0<a.fraction<=a.max_fraction<=1;run(json.loads(P(a.config).read_text()),a.out,a.mode,a.checkpoint,a.fraction,a.max_fraction,a.area_cap)
