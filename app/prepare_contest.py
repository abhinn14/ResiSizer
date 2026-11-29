"""Generate setup and experiment manifest from the official contest tree.
Does not install OpenROAD or certify legal replacement pairs.
"""
import argparse,json,pathlib,subprocess,shutil
from engine import quote,writejson
P=pathlib.Path
URL='https://github.com/ASU-VDA-Lab/2024_ICCAD_Contest_Gate_Sizing_Benchmark.git'
def main():
    a=argparse.ArgumentParser();a.add_argument('repo');a.add_argument('design');a.add_argument('out');a.add_argument('--pairs',required=True);a.add_argument('--family',required=True);a.add_argument('--openroad',default='openroad');a.add_argument('--max-candidates',type=int,default=500);a.add_argument('--clone',action='store_true');args=a.parse_args();repo=P(args.repo).resolve();out=P(args.out).resolve();out.mkdir(parents=True,exist_ok=True)
    if args.clone and not repo.exists():subprocess.run(['git','clone','--recursive',URL,str(repo)],check=True)
    platform=repo/'platform/ASAP7';d=repo/'design'/args.design;tech=platform/'lef/asap7_tech_1x_201209.lef';libs=sorted((platform/'lib').glob('*.lib'));lefs=sorted((platform/'lef').glob('*.lef'));defp=d/(args.design+'.def');sdc=d/(args.design+'.sdc');rc=platform/'setRC.tcl';pairs=P(args.pairs).resolve()
    for p in [tech,defp,sdc,rc,pairs]:
        if not p.is_file():raise FileNotFoundError(p)
    if not libs or not lefs:raise RuntimeError('Missing ASAP7 technology files')
    # Source upstream helper's documented layout, but use native Tcl. Placement RC is not contest global-route RC.
    setup='\n'.join(['read_liberty '+quote(p) for p in libs]+['read_lef '+quote(tech)]+['read_lef '+quote(p) for p in lefs if p!=tech]+['read_def '+quote(defp),'read_sdc '+quote(sdc),'source '+quote(rc),'estimate_parasitics -placement'])+'\n';(out/'setup.tcl').write_text(setup)
    sha=subprocess.check_output(['git','-C',str(repo),'rev-parse','HEAD'],text=True).strip();cfg=dict(setup=str(out/'setup.tcl'),pairs=str(pairs),command=[args.openroad,'-exit','-no_init'],max_candidates=args.max_candidates,path_limit=5000,seed=42,timeout=1800,design=args.design,family=args.family,benchmark_commit=sha,rc='placement',source=URL)
    writejson(out/'config.json',cfg);print(out/'config.json');print('Use report_units and verify the corner and RC before auditing.');print('Liberty files:',*(str(p) for p in libs),sep='\n')
if __name__=='__main__':main()
