"""ResiSizer: real OpenSTA/OpenROAD experiments. No synthetic fallback."""
import argparse, csv, json, math, os, pathlib, re, subprocess, time, random
from collections import defaultdict
P=pathlib.Path
ROOT=P(__file__).resolve().parents[1]
def readtsv(p):
    with open(p, newline='',encoding='utf8') as f:return list(csv.DictReader(f,delimiter='\t'))
def writejson(p,x):
    P(p).write_text(json.dumps(x,indent=2,allow_nan=False),encoding='utf8')
def quote(s):
    s=str(s)
    return '"'+s.replace('\\','\\\\').replace('"','\\"').replace('$','\\$').replace('[','\\[').replace(']','\\]')+'"'
def run_eda(cfg,work,body,name):
    work=P(work).resolve();work.mkdir(parents=True,exist_ok=True)
    setup=P(cfg['setup']).resolve(); script=work/(name+'.tcl')
    script.write_text('if {[catch {\nsource '+quote(setup)+'\n'+body+'\n} msg opts]} {puts stderr $msg; puts stderr [dict get $opts -errorinfo]; exit 1}\nexit\n')
    cmd=cfg.get('command',['openroad','-exit','-no_init'])+[str(script)]
    with open(work/(name+'.log'),'w') as log:
        subprocess.run(cmd,cwd=setup.parent,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=cfg.get('timeout',1800))
METRICS='''
proc metrics {} {
 return [list [sta::total_negative_slack -max] [sta::worst_slack -max] [sta::worst_slack -min]]
}
'''
EXTRACT=METRICS+'''
set f [open $out w]
puts $f "instance\tcell\tslack\tx\ty\tarea"
set block [ord::get_db_block]
set dbu [$block getDbUnitsPerMicron]
foreach inst [$block getInsts] {
 set name [$inst getName]
 set master [$inst getMaster]
 set s 1e30
 if {![$inst isPlaced]} {continue}
 foreach it [$inst getITerms] {
  if {[[$it getMTerm] getIoType] ne "OUTPUT"} {continue}
  set pin [get_pins -quiet [list "$name/[[$it getMTerm] getName]"]]
  if {[llength $pin] == 1} {
   foreach prop {slack_max max_rise_slack max_fall_slack} {
    if {![catch {get_property [lindex $pin 0] $prop} v] && [string is double -strict $v] && abs($v)<1e20} {set s [expr {min($s,$v)}]}
   }
  }
 }
 lassign [$inst getLocation] x y
 set area [expr {double([$master getWidth])*[$master getHeight]/($dbu*$dbu)}]
 puts $f "$name\t[$master getName]\t$s\t[expr {double($x)/$dbu}]\t[expr {double($y)/$dbu}]\t$area"
}
close $f
set f [open $edges w]
puts $f "src\tdst"
foreach net [$block getNets] {
 if {[$net getSigType] in {POWER GROUND CLOCK}} {continue}
 set src {}; set dst {}
 foreach it [$net getITerms] {
  set n [[$it getInst] getName]
  switch [[$it getMTerm] getIoType] {OUTPUT {lappend src $n} INPUT {lappend dst $n}}
 }
 foreach a $src {foreach b $dst {if {$a ne $b} {puts $f "$a\t$b"}}}
}
close $f
set f [open $paths w]
puts $f "endpoint\tslack\tinstance"
if {[catch {find_timing_paths -path_delay max -group_path_count $pathlimit -endpoint_path_count 1 -slack_max 0} pathlist]} {
 set pathlist [find_timing_paths -path_delay max -group_count $pathlimit -endpoint_count 1 -slack_max 0]
}
foreach path $pathlist {
 set ep [get_full_name [get_property $path endpoint]]
 set s [get_property $path slack]
 set seen {}
 foreach point [get_property $path points] {
  set pn [get_full_name [get_property $point pin]]
  set i [string last / $pn]
  if {$i<0} {continue}
  set n [string range $pn 0 [expr {$i-1}]]
  if {$n ni $seen} {lappend seen $n; puts $f "$ep\t$s\t$n"}
 }
}
close $f
set f [open $base w]; puts $f [join [metrics] "\t"]; close $f
'''
# Explicit whitelist from library equivalence review. Same pin function is mandatory.
# delay values are reference-point library-derived estimates, in STA reporting units.
def extract(cfg,work):
    w=P(work).resolve();w.mkdir(parents=True,exist_ok=True)
    args={'out':w/'nodes.tsv','edges':w/'edges.tsv','paths':w/'paths.tsv','base':w/'baseline.tsv','pathlimit':cfg.get('path_limit',5000)}
    run_eda(cfg,w,'\n'.join('set '+k+' '+quote(v) for k,v in args.items())+'\n'+EXTRACT,'extract')
    nodes=readtsv(w/'nodes.tsv'); edges=readtsv(w/'edges.tsv'); paths=readtsv(w/'paths.tsv'); pairs=readtsv(cfg['pairs'])
    by=defaultdict(list); incoming=defaultdict(set); outgoing=defaultdict(set); endpoints=defaultdict(dict)
    for p in pairs:by[p['old']].append(p)
    for e in edges:incoming[e['dst']].add(e['src']);outgoing[e['src']].add(e['dst'])
    for p in paths:
        ep=p['endpoint']; n=p['instance']; s=float(p['slack']); endpoints[n][ep]=min(s,endpoints[n].get(ep,0))
    candidates=[]
    for n in nodes:
        name=n['instance']; s=float(n['slack'])
        if not math.isfinite(s) or s>=0 or abs(s)>1e20:continue
        for p in by[n['cell']]:
            # First-order fixed-path proxy: assumes each affected endpoint sees the same local delay delta.
            d=float(p['delay_gain']); proxy=sum(min(0,x+d)-min(0,x) for x in endpoints[name].values())
            candidates.append(dict(instance=name,old=n['cell'],new=p['new'],slack=s,fan_in=len(incoming[name]),fan_out=len(outgoing[name]),area=float(n['area']),area_delta=float(p['area_delta']),delay_gain=d,proxy=proxy,path_count=len(endpoints[name]),x=float(n['x']),y=float(n['y'])))
    if not candidates:raise RuntimeError('No candidates: inspect constraints and reviewed equivalence pairs.')
    random.Random(cfg.get('seed',42)).shuffle(candidates)
    candidates=candidates[:cfg.get('max_candidates',500)]
    writejson(w/'candidates.json',candidates)
    writejson(w/'manifest.json',{k:v for k,v in cfg.items() if k not in ['command']})
    return candidates
AUDIT=METRICS+'''
set f [open $output w]
puts $f "id\ttns_before\twns_before\thold_before\ttns_after\twns_after\thold_after\tseconds"
foreach row $rows {
 lassign $row id name old new
 set i [[ord::get_db_block] findInst $name]
 if {$i eq "NULL" || [[$i getMaster] getName] ne $old} {error "Wrong instance/cell: $name"}
 set before [metrics]
 set t [clock microseconds]
 replace_cell $name $new
 if {[[[[ord::get_db_block] findInst $name] getMaster] getName] ne $new} {error "Cell replacement failed: $name"}
 set after [metrics]
 set elapsed [expr {([clock microseconds]-$t)/1000000.0}]
 replace_cell $name $old
 if {[[[[ord::get_db_block] findInst $name] getMaster] getName] ne $old} {error "Cell rollback failed: $name"}
 set restored [metrics]
 foreach a $before b $restored {if {abs($a-$b)>1e-5*max(1,abs($a))} {error "Rollback mismatch: $name"}}
 puts $f [join [concat [list $id] $before $after [list $elapsed]] "\t"]
 flush $f
}
close $f
'''
def audit(cfg,work,candidates=None):
    w=P(work).resolve();candidates=candidates if candidates is not None else json.loads((w/'candidates.json').read_text())
    rows='[list '+' '.join('[list '+str(i)+' '+ ' '.join(quote(c[k]) for k in ['instance','old','new'])+']' for i,c in enumerate(candidates))+']'
    run_eda(cfg,w,'set output '+quote(w/'labels.tsv')+'\nset rows '+rows+'\n'+AUDIT,'audit')
    labels=readtsv(w/'labels.tsv')
    if len(labels)!=len(candidates):raise RuntimeError('Incomplete audit')
    for l in labels:
        c=candidates[int(l['id'])]; c.update({k:float(v) for k,v in l.items() if k!='id'});c['target']=c['tns_after']-c['tns_before']
        if not all(math.isfinite(c[k]) for k in ['target','wns_after','hold_after']):raise RuntimeError('Non-finite timing')
    writejson(w/'labeled.json',candidates);return candidates

def main():
    p=argparse.ArgumentParser();p.add_argument('config');p.add_argument('work');p.add_argument('--extract-only',action='store_true');a=p.parse_args();cfg=json.loads(P(a.config).read_text());c=extract(cfg,a.work);print('Candidates:',len(c),flush=True)
    if not a.extract_only:audit(cfg,a.work,c);print('Real EDA audit complete',flush=True)
if __name__=='__main__':main()
