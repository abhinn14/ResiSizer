"""Generate REVIEW candidates from characterized Liberty tables. Human signoff required.
Use one library corner and consistent units; exclude sequential/clock/special cells.
"""
import argparse,csv,gzip,re
from pathlib import Path
import numpy as np
from liberty.parser import parse_liberty

def val(g,k,default=None):
    try:return g[k]
    except KeyError:return default

def clean(v):return str(v).strip('"').replace(' ','')
def interp(table,slew,load):
    x=table.get_array('index_1').flatten();y=table.get_array('index_2').flatten();z=table.get_array('values')
    if z.shape!=(len(x),len(y)) or not x[0]<=slew<=x[-1] or not y[0]<=load<=y[-1]:raise ValueError('reference outside table')
    return float(np.interp(slew,x,[np.interp(load,y,row) for row in z]))
def main():
    ap=argparse.ArgumentParser();ap.add_argument('libs',nargs='+');ap.add_argument('--slew',type=float,required=True);ap.add_argument('--load',type=float,required=True);ap.add_argument('--time-scale',type=float,default=1,help='convert Liberty table times to STA report units');ap.add_argument('--out',required=True);a=ap.parse_args();cells={}
    for path in a.libs:
        txt=gzip.open(path,'rt').read() if path.endswith('.gz') else Path(path).read_text();lib=parse_liberty(txt)
        templates={clean(g.args[0]):g for g in lib.get_groups('lu_table_template')}
        for c in lib.get_groups('cell'):
            name=clean(c.args[0]); pins=c.get_groups('pin');
            if any(c.get_groups(g) for g in ['ff','latch','statetable','ff_bank','latch_bank']) or val(c,'clock_gating_integrated_cell') is not None or clean(val(c,'dont_use','false'))=='true':continue
            if re.search(r'CLK|TIE|FILL|TAP|DECAP|ANTENNA',name,re.I):continue
            ins=[p for p in pins if clean(val(p,'direction'))=='input'];outs=[p for p in pins if clean(val(p,'direction'))=='output']
            if not ins or len(outs)!=1 or len(ins)+len(outs)!=len(pins):continue
            o=outs[0];fn=val(o,'function');
            if fn is None or val(o,'three_state') is not None:continue
            sig=(tuple(clean(p.args[0]) for p in pins),tuple(clean(p.args[0]) for p in ins),clean(o.args[0]),clean(fn)); ds=[]
            try:
                for t in o.get_groups('timing'):
                    for typ in ['cell_rise','cell_fall']:
                        for table in t.get_groups(typ):
                            temp=templates[clean(table.args[0])]
                            if clean(val(temp,'variable_1'))!='input_net_transition' or clean(val(temp,'variable_2'))!='total_output_net_capacitance':raise ValueError('unsupported axes')
                            ds.append(interp(table,a.slew,a.load))
                if ds:cells[name]=(sig,float(c['area']),max(ds)*a.time_scale)
            except (ValueError,KeyError,TypeError,IndexError):continue
    rows=[]
    for old,(sig,area,delay) in cells.items():
        for new,(s,b,d) in cells.items():
            if old!=new and sig==s and b>area and d<delay:rows.append((old,new,delay-d,b-area))
    with open(a.out,'w',newline='') as f:
        w=csv.writer(f,delimiter='\t');w.writerow(['old','new','delay_gain','area_delta']);w.writerows(rows)
    print(f'{len(rows)} proposed pairs. Review functional equivalence, Vt, footprint, dont_use and clock restrictions before use.')
if __name__=='__main__':main()
