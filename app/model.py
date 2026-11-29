"""Train on disjoint real-design audit directories. No fallback labels."""
import argparse,json, pathlib, math, random
import numpy as np
import torch
from torch import nn
from engine import readtsv,writejson
P=pathlib.Path
FEATURES=['slack','fan_in','fan_out','area','area_delta','delay_gain','proxy','path_count']
class Network(nn.Module):
    def __init__(self,graph=True,width=64):
        super().__init__();self.graph=graph
        if graph:
            self.enc=nn.Linear(4,width)
            self.layers=nn.ModuleList(nn.Linear(3*width,width) for _ in range(3))
        self.head=nn.Sequential(nn.Linear((width if graph else 0)+8,width),nn.ReLU(),nn.Linear(width,1))
    def forward(self,x,edges,ids,c):
        if not self.graph:return self.head(c).flatten()
        h=self.enc(x).relu();src,dst=edges
        for layer in self.layers:
            def agg(a,b):
                out=torch.zeros_like(h);out.index_add_(0,b,h[a]);counts=torch.zeros(len(h),device=h.device);counts.index_add_(0,b,torch.ones(len(b),device=h.device));return out/counts.clamp(min=1).unsqueeze(1)
            h=h+layer(torch.cat([h,agg(src,dst),agg(dst,src)],dim=1)).relu()
        return self.head(torch.cat([h[ids],c],dim=1)).flatten()
def load(folder, labeled=True):
    p=P(folder);nodes=readtsv(p/'nodes.tsv');edges=readtsv(p/'edges.tsv');c=json.loads((p/('labeled.json' if labeled else 'candidates.json')).read_text());idx={n['instance']:i for i,n in enumerate(nodes)}
    es=sorted(set((idx[e['src']],idx[e['dst']]) for e in edges if e['src'] in idx and e['dst'] in idx)); ei=torch.tensor(es,dtype=torch.long).reshape(-1,2).T
    indeg=np.bincount(ei[1].numpy(),minlength=len(nodes));outdeg=np.bincount(ei[0].numpy(),minlength=len(nodes))
    x=np.array([[float(n['slack']) if abs(float(n['slack']))<1e20 else 0,float(n['area']),indeg[i],outdeg[i]] for i,n in enumerate(nodes)],dtype=np.float32)
    cf=np.array([[v[k] for k in FEATURES] for v in c],dtype=np.float32); y=np.array([v.get('target',0) for v in c],dtype=np.float32);proxy=cf[:,6].copy(); ids=torch.tensor([idx[v['instance']] for v in c]);return x,ei,ids,cf,y,proxy,c

def stats(arr):
    a=np.concatenate(arr);return a.mean(0),a.std(0).clip(1e-8)
def main():
    p=argparse.ArgumentParser();p.add_argument('--train',nargs='+',required=True);p.add_argument('--validation',required=True);p.add_argument('--test',required=True);p.add_argument('--out',required=True);p.add_argument('--epochs',type=int,default=40);a=p.parse_args();torch.set_num_threads(2);torch.manual_seed(42);random.seed(42)
    allp=[P(i).resolve() for i in a.train+[a.validation,a.test]]
    if len(set(allp))!=len(allp):raise ValueError('Design directories must be disjoint')
    # Require explicit family provenance, not merely different directory names.
    families=[json.loads((p/'manifest.json').read_text()).get('family') for p in allp]
    if not all(families):raise ValueError('Each manifest must identify its circuit family')
    if families[-1]==families[-2] or set(families[:-2]).intersection(families[-2:]):raise ValueError('Circuit-family leakage across splits')
    tr=[load(i) for i in a.train];va=load(a.validation);te=load(a.test);xm,xs=stats([d[0] for d in tr]);cm,cs=stats([d[3] for d in tr]);scale=max(1e-8,float(np.std(np.concatenate([d[4] for d in tr]))));out=P(a.out);out.mkdir(parents=True,exist_ok=True)
    def tensors(d):return torch.tensor((d[0]-xm)/xs),d[1],d[2],torch.tensor((d[3]-cm)/cs)
    def target(d,res):return torch.tensor((d[4]-(d[5] if res else 0))/scale)
    def predict(m,d,res):
        m.eval()
        with torch.no_grad():return m(*tensors(d)).numpy()*scale+(d[5] if res else 0)
    pred={'analytical':te[5],'slack':-te[3][:,0]}; models={}
    for graph in [False,True]:
        for residual in [False,True]:
            key=('gnn' if graph else 'mlp')+('_residual' if residual else '_direct');m=Network(graph);op=torch.optim.AdamW(m.parameters(),lr=.001);best=float('inf');beststate=None
            for ep in range(a.epochs):
                m.train()
                for d in tr:
                    op.zero_grad();loss=nn.functional.smooth_l1_loss(m(*tensors(d)),target(d,residual));loss.backward();op.step()
                v=float(np.mean(np.abs(predict(m,va,residual)-va[4])))
                if v<best:best=v;beststate={k:t.detach().clone() for k,t in m.state_dict().items()}
            m.load_state_dict(beststate);pred[key]=predict(m,te,residual);models[key]={'validation_mae':best,'parameters':sum(p.numel() for p in m.parameters())};torch.save(dict(state=beststate,graph=graph,residual=residual,xm=torch.tensor(xm),xs=torch.tensor(xs),cm=torch.tensor(cm),cs=torch.tensor(cs),scale=scale,calibration=float(np.quantile(abs(predict(m,va,residual)-va[4]),.9))),out/(key+'.pt'))
    y=te[4];k=max(1,math.ceil(len(y)*.1));truth=set(np.argsort(-y)[:k]);metrics={}
    for key,v in pred.items():
        order=np.argsort(-v);metrics[key]={'top10_recall':len(truth.intersection(order[:k]))/k,'best_at_20pct':float(max(y[order[:max(1,math.ceil(len(y)*.2))]])),'mae':float(np.mean(abs(v-y))) if key!='slack' else None}
    rows=te[6]
    for i,r in enumerate(rows):r['predictions']={k:float(v[i]) for k,v in pred.items()}
    writejson(out/'ranked.json',rows);writejson(out/'metrics.json',dict(test=str(a.test),models=models,metrics=metrics,notes='Single-state held-out candidate ranking; not closed-loop optimisation.'))
if __name__=='__main__':main()
