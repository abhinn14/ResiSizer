"""Audit the opportunity before investing in ML."""
import argparse,json,math,pathlib,statistics
from engine import writejson

def audit_report(rows):
    n=len(rows);k=max(1,math.ceil(n*.2));truth=sorted(rows,key=lambda r:r['target'],reverse=True);proxy=sorted(rows,key=lambda r:r['proxy'],reverse=True);slack=sorted(rows,key=lambda r:r['slack']);oracle=truth[0]['target'];regret=oracle-max(r['target'] for r in proxy[:k]);errors=[r['target']-r['proxy'] for r in rows]
    return dict(candidates=n,budget=k,oracle_gain=oracle,proxy_best_gain=max(r['target'] for r in proxy[:k]),slack_best_gain=max(r['target'] for r in slack[:k]),proxy_regret=regret,proxy_mae=statistics.mean(map(abs,errors)),positive_candidates=sum(r['target']>0 for r in rows),mean_trial_seconds=statistics.mean(r['seconds'] for r in rows),note='Fixed-state audit; timings exclude extraction, startup, rollback and inference. Not a speedup result.')
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('audit_folder');args=a.parse_args();p=pathlib.Path(args.audit_folder);r=audit_report(json.loads((p/'labeled.json').read_text()));writejson(p/'audit_summary.json',r);print(json.dumps(r,indent=2))
