"""Desktop workbench. Real records only; no generated chip pictures or metrics."""
import tkinter as tk
from tkinter import ttk,filedialog,messagebox
import pathlib,json,sys,subprocess,threading,queue,math
from engine import readtsv
ROOT=pathlib.Path(__file__).resolve().parents[1]
class Studio(tk.Tk):
    def __init__(self):
        super().__init__();self.title('ResiSizer Studio | ASIC timing research');self.geometry('1250x780');self.minsize(960,650);self.configure(bg='#101b2c');self.nodes=[];self.rows=[];self.edges=[];self.i=0;self.q=queue.Queue();self.proc=None;self.running=False
        style=ttk.Style(self);style.theme_use('clam');style.configure('.',font=('Segoe UI',10));style.configure('Treeview',rowheight=27);style.configure('Treeview.Heading',font=('Segoe UI',10,'bold'))
        head=tk.Frame(self,bg='#101b2c');head.pack(fill='x',padx=20,pady=14);tk.Label(head,text='RESISIZER  /  STUDIO',bg='#101b2c',fg='white',font=('Segoe UI',21,'bold')).pack(side='left');tk.Label(head,text='RESEARCH WORKBENCH  •  evidence-first',bg='#101b2c',fg='#9fb9d2').pack(side='right')
        bar=ttk.Frame(self,padding=8);bar.pack(fill='x');ttk.Button(bar,text='Open audit folder',command=self.open_folder).pack(side='left',padx=4);ttk.Button(bar,text='Run EDA audit',command=self.run_audit).pack(side='left',padx=4);ttk.Button(bar,text='Load predictions',command=self.load_predictions).pack(side='left',padx=4);ttk.Button(bar,text='Step replay',command=self.step).pack(side='left',padx=4);ttk.Button(bar,text='Play / pause',command=self.play).pack(side='left',padx=4);ttk.Button(bar,text='Reset view',command=self.reset).pack(side='left',padx=4)
        self.status=tk.StringVar(value='PUBLISHED BASELINE • No local EDA run');ttk.Label(self,textvariable=self.status,padding=10,foreground='#334155',background='#e2e8f0').pack(fill='x')
        pane=ttk.Panedwindow(self,orient='horizontal');pane.pack(fill='both',expand=True,padx=12,pady=10);left=ttk.Frame(pane,padding=8);right=ttk.Frame(pane,padding=8);pane.add(left,weight=3);pane.add(right,weight=2)
        self.titlevar=tk.StringVar(value='Official ICCAD 2024 benchmark catalog');ttk.Label(left,textvariable=self.titlevar,font=('Segoe UI',14,'bold')).pack(anchor='w',pady=4)
        self.canvas=tk.Canvas(left,bg='#0d1726',highlightthickness=0);self.canvas.pack(fill='both',expand=True);self.canvas.bind('<Configure>',lambda e:self.draw());self.canvas.bind('<MouseWheel>',self.zoom);self.canvas.bind('<ButtonPress-2>',lambda e:self.canvas.scan_mark(e.x,e.y));self.canvas.bind('<B2-Motion>',lambda e:self.canvas.scan_dragto(e.x,e.y,gain=1));self.canvas.bind('<Button-1>',self.pick)
        self.legend=ttk.Label(left,text='Published counts only • placement not loaded',wraplength=650);self.legend.pack(anchor='w',pady=6)
        self.detail=tk.Canvas(left,height=125,bg='#16283b',highlightthickness=0);self.detail.pack(fill='x',pady=2);self.detail.bind('<Configure>',lambda e:self.draw_detail())
        ttk.Label(right,text='Evidence / candidate inspector',font=('Segoe UI',14,'bold')).pack(anchor='w',pady=4);self.info=tk.Text(right,height=13,wrap='word',font=('Consolas',10),bg='#f1f5f9',relief='flat');self.info.pack(fill='x');self.table=ttk.Treeview(right,columns=('name','a','b'),show='headings',height=10);self.table.pack(fill='both',expand=True,pady=8);self.table.bind('<<TreeviewSelect>>',self.select);self.log=tk.Text(right,height=5,font=('Consolas',9),wrap='word');self.log.pack(fill='x');self.catalog=json.loads((ROOT/'results/published.json').read_text());self.show_catalog();self.after(150,self.poll)
    def say(self,s):self.info.delete('1.0','end');self.info.insert('end',s)
    def show_catalog(self):
        self.table.delete(*self.table.get_children());self.setcols(['Design','WNS ns','TNS ns']);
        for j,d in enumerate(self.catalog['designs']):self.table.insert('', 'end',iid=str(j),values=(d['name'],d['wns_ns'],d['tns_ns']))
        self.say('Official ICCAD 2024 baseline statistics.\nASAP7 predictive technology.\n\nNo local timing results or trained model are bundled.\nLoad an actual audit folder to view placement, candidate timing, and replay.\n\nSource: '+self.catalog['source']);self.draw()
    def setcols(self,names):
        for col,n in zip(('name','a','b'),names):self.table.heading(col,text=n);self.table.column(col,width=120 if col!='name' else 180)
    def draw(self):
        c=self.canvas;c.delete('all');w=max(100,c.winfo_width());h=max(100,c.winfo_height())
        if not self.nodes:
            c.create_text(20,20,anchor='nw',text='Benchmark scale  /  published gate counts',fill='#dce7f4',font=('Segoe UI',12,'bold'))
            for j,d in enumerate(self.catalog['designs']):
                y=70+j*85;c.create_text(20,y,anchor='w',text=d['name'],fill='#dce7f4');c.create_rectangle(20,y+15,20+(w-45)*d['gates']/max(x['gates'] for x in self.catalog['designs']),y+37,fill='#3f8fbf',outline='');c.create_text(24,y+26,anchor='w',text=f"{d['gates']:,}",fill='white')
            return
        xs=[float(n['x']) for n in self.nodes];ys=[float(n['y']) for n in self.nodes];xmin,xmax=min(xs),max(xs);ymin,ymax=min(ys),max(ys);scale=min((w-36)/max(xmax-xmin,1),(h-36)/max(ymax-ymin,1));self.points={};active=self.rows[self.i]['instance'] if self.rows else None
        for n,x,y in zip(self.nodes,xs,ys):
            px=18+(x-xmin)*scale;py=h-18-(y-ymin)*scale;self.points[n['instance']]=(px,py);s=float(n['slack']);col='#ef4444' if s<0 else '#64748b' if abs(s)>1e20 else '#1f9b88';r=3 if len(self.nodes)<5000 else 1;c.create_rectangle(px-r,py-r,px+r,py+r,fill=col,outline='')
        if active in self.points:
            px,py=self.points[active];c.create_oval(px-9,py-9,px+9,py+9,outline='#fbbf24',width=2);c.create_text(px+12,py-10,anchor='w',text=active,fill='#fbbf24')
    def zoom(self,e):
        x,y=self.canvas.canvasx(e.x),self.canvas.canvasy(e.y);z=1.15 if e.delta>0 else 1/1.15;self.canvas.scale('all',x,y,z,z)
        if self.nodes:self.points={n:(x+(a-x)*z,y+(b-y)*z) for n,(a,b) in self.points.items()}
    def pick(self,e):
        if not self.nodes:return
        # nearest original coordinate (reset zoom before picking)
        x,y=self.canvas.canvasx(e.x),self.canvas.canvasy(e.y);n=min(self.nodes,key=lambda n:(self.points[n['instance']][0]-x)**2+(self.points[n['instance']][1]-y)**2);self.say(json.dumps(n,indent=2))
    def reset(self):self.i=0;self.draw();self.inspect();self.draw_detail()
    def draw_detail(self):
        c=self.detail;c.delete('all');w=max(100,c.winfo_width());h=125
        if not self.rows:c.create_text(14,18,anchor='nw',text='Candidate neighbourhood / timing comparison — load an EDA audit',fill='#afc6da');return
        r=self.rows[self.i];n=r['instance'];before=sorted({e['src'] for e in self.edges if e['dst']==n});after=sorted({e['dst'] for e in self.edges if e['src']==n});cx=w*.25;cy=65
        c.create_text(12,10,anchor='nw',text=f'Connectivity: {len(before)} upstream / {len(after)} downstream',fill='#dce7f4',font=('Segoe UI',9,'bold'))
        for seq,x in [(before[:5],30),(after[:5],w*.46)]:
            for j,v in enumerate(seq):
                y=35+j*16;c.create_line(cx,cy,x,y,fill='#7f9eb4');c.create_oval(x-4,y-4,x+4,y+4,fill='#62a8ce',outline='')
        c.create_oval(cx-10,cy-10,cx+10,cy+10,fill='#fbbf24',outline='');c.create_text(cx,cy+20,text='Target',fill='#fbbf24',font=('Segoe UI',8))
        c.create_line(w*.51,12,w*.51,110,fill='#45647b');vals=[('Proxy',r['proxy'],'#62a8ce')]+([('Measured',r['target'],'#40c8a3')] if 'target' in r else [])
        if 'predicted' in r:vals.append(('Prediction',r['predicted'],'#c3a6f8'))
        m=max(1e-12,*[abs(v) for _,v,_ in vals]);origin=w*.76;span=w*.18
        c.create_text(w*.54,10,anchor='nw',text='ΔTNS (STA units)',fill='#dce7f4',font=('Segoe UI',9,'bold'));c.create_line(origin,30,origin,115,fill='#8ca9bf')
        for j,(label,v,color) in enumerate(vals):
            y=38+j*26;c.create_text(w*.54,y,anchor='w',text=label,fill='#dce7f4',font=('Segoe UI',8));c.create_rectangle(min(origin,origin+span*v/m),y+5,max(origin,origin+span*v/m),y+13,fill=color,outline='');c.create_text(w*.98,y,anchor='e',text=f'{v:.3g}',fill=color,font=('Segoe UI',8))
    def open_folder(self):
        p=filedialog.askdirectory();
        if p:self.load(pathlib.Path(p))
    def load(self,p):
        try:
            self.nodes=readtsv(p/'nodes.tsv');self.edges=readtsv(p/'edges.tsv');self.rows=json.loads((p/'labeled.json').read_text()) if (p/'labeled.json').exists() else json.loads((p/'candidates.json').read_text());self.i=0;self.titlevar.set('Actual placement  /  '+p.name);self.status.set('LOCAL EDA AUDIT • '+str(p));self.legend.configure(text='Red: negative slack   Green: non-negative   Gray: unavailable   Yellow: active candidate');self.refresh();self.inspect()
        except Exception as e:messagebox.showerror('Unable to load',str(e))
    def refresh(self):
        self.setcols(['Instance','Proxy','STA ΔTNS']);self.table.delete(*self.table.get_children())
        for j,r in enumerate(self.rows):self.table.insert('','end',iid=str(j),values=(r['instance'],f"{r['proxy']:.5g}",f"{r['target']:.5g}" if 'target' in r else 'Pending'))
        self.draw()
    def load_predictions(self):
        p=filedialog.askopenfilename(filetypes=[('JSON','*.json')]);
        if p:
            try:
                rows=json.loads(pathlib.Path(p).read_text());assert isinstance(rows,list) and rows and 'predictions' in rows[0];
                if self.nodes and not {r['instance'] for r in rows}.issubset({n['instance'] for n in self.nodes}):raise ValueError('Predictions do not match loaded placement')
                self.rows=rows;self.i=0;self.refresh();self.inspect();self.status.set('RECORDED MODEL PREDICTIONS • '+p)
            except Exception as e:messagebox.showerror('Invalid predictions',str(e))
    def inspect(self):
        if not self.rows:return
        r=self.rows[self.i];n=r['instance'];near=[e for e in self.edges if e['src']==n or e['dst']==n];self.say(f"Candidate {self.i+1}/{len(self.rows)}\n{n}\n{r['old']} → {r['new']}\nAnalytical proxy: {r['proxy']:.6g}\nActual STA ΔTNS: {r.get('target','pending')}\nFan-in/out: {r['fan_in']} / {r['fan_out']}\nNeighbour connections: {len(near)}\n"+json.dumps(r.get('predictions',{}),indent=2));self.draw();self.draw_detail()
    def select(self,e):
        if self.rows and self.table.selection():self.i=int(self.table.selection()[0]);self.inspect()
        elif self.table.selection():self.say(json.dumps(self.catalog['designs'][int(self.table.selection()[0])],indent=2)+'\nPublished, not locally measured.')
    def step(self):
        if self.rows:self.i=(self.i+1)%len(self.rows);self.inspect();self.table.selection_set(str(self.i));self.table.see(str(self.i))
    def play(self):self.running=not self.running;self.tick()
    def tick(self):
        if self.running:self.step();self.after(700,self.tick)
    def run_audit(self):
        if self.proc and self.proc.poll() is None:return
        cfg=filedialog.askopenfilename(title='Select real EDA configuration JSON',filetypes=[('JSON','*.json')]);
        if not cfg:return
        dest=filedialog.askdirectory(title='Select output directory');
        if not dest:return
        self.status.set('LIVE EDA AUDIT • waiting for backend');self.log.insert('end','Starting real EDA process...\n')
        def worker():
            try:
                self.proc=subprocess.Popen([sys.executable,str(ROOT/'app/engine.py'),cfg,dest],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
                for line in self.proc.stdout:self.q.put(('log',line))
                rc=self.proc.wait();self.q.put(('done',dest if rc==0 else None))
            except Exception as e:self.q.put(('log',str(e)));self.q.put(('done',None))
        threading.Thread(target=worker,daemon=True).start()
    def poll(self):
        try:
            while True:
                typ,v=self.q.get_nowait()
                if typ=='log':self.log.insert('end',v);self.log.see('end')
                elif v:self.load(pathlib.Path(v))
                else:self.status.set('EDA RUN FAILED • inspect extract.log / audit.log')
        except queue.Empty:pass
        self.after(150,self.poll)
if __name__=='__main__':Studio().mainloop()
