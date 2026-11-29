from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pathlib import Path
r=Presentation();r.slide_width=Inches(13.333);r.slide_height=Inches(7.5)
NAVY='13243A';BLUE='1B6593';MUTED='53687B';TEAL='087F77';LIGHT='EAF2F6';WHITE='FFFFFF';DARK='172B3D';ORANGE='A55B13'
def col(h):return RGBColor.from_string(h)
def rect(s,x,y,w,h,fill,outline=None):
 sh=s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x),Inches(y),Inches(w),Inches(h));sh.fill.solid();sh.fill.fore_color.rgb=col(fill);sh.line.fill.background() if not outline else None
 if outline:sh.line.color.rgb=col(outline)
 return sh
def txt(s,x,y,w,h,t,size=20,color=DARK,bold=False):
 sh=s.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h));tf=sh.text_frame;tf.word_wrap=True;tf.margin_left=tf.margin_right=Inches(.04);tf.margin_top=Inches(.03);p=tf.paragraphs[0];p.text=t;p.font.name='Aptos';p.font.size=Pt(size);p.font.bold=bold;p.font.color.rgb=col(color);return sh
def base(title,kicker):
 s=r.slides.add_slide(r.slide_layouts[6]);s.background.fill.solid();s.background.fill.fore_color.rgb=col('F8FAFC');rect(s,0,0,13.333,.15,TEAL);txt(s,.55,.35,12,.35,kicker.upper(),11,TEAL,True);txt(s,.55,.8,12.3,.8,title,32,NAVY,True);rect(s,.55,7.05,12.2,.015,'CCD9E2');txt(s,.55,7.11,11,.24,'ResiSizer  |  IIEST Shibpur  |  IT4191 Part I  |  01 Dec 2026',10,MUTED);txt(s,12.1,7.08,.6,.3,str(len(r.slides)).zfill(2),12,MUTED);return s
def panel(s,x,y,w,h,title,body):
 rect(s,x,y,w,h,LIGHT);txt(s,x+.18,y+.14,w-.36,.55,title,19,BLUE,True);txt(s,x+.18,y+.78,w-.36,h-.84,body,18,DARK)
def line(s,x,y,w,t,sub):
 txt(s,x,y,w,.42,t,20,NAVY,True);txt(s,x,y+.48,w,.72,sub,16,MUTED)
def boxes(s,items,y=2.2):
 w=(12.2-(len(items)-1)*.28)/len(items)
 for i,(t,b) in enumerate(items):
  x=.55+i*(w+.28);rect(s,x,y,w,2.05,LIGHT);txt(s,x+.13,y+.15,w-.26,.7,t,18,BLUE,True);txt(s,x+.13,y+.89,w-.26,1.0,b,15,DARK)
  if i<len(items)-1:txt(s,x+w,y+.75,.28,.5,'→',18,TEAL,True)
# 1
s=r.slides.add_slide(r.slide_layouts[6]);s.background.fill.solid();s.background.fill.fore_color.rgb=col(NAVY);rect(s,.7,.7,.12,5.8,TEAL);txt(s,1.02,.8,11,.5,'FINAL YEAR PROJECT  /  PART I  /  IT4191',15,'86D4D0',True);txt(s,1.02,1.55,11,1.25,'ResiSizer',58,WHITE,True);txt(s,1.05,2.9,11,1.3,'Residual graph learning for adaptive ASIC gate sizing',30,'DBE9F3');txt(s,1.05,4.65,11,.85,'Rishi Raj Mukherjee  •  2023ITB087\nSupervisor: [confirm name]',19,WHITE);txt(s,1.05,6.2,11,.6,'Department of Information Technology  |  IIEST Shibpur  |  01 Dec 2026',15,'A9C4D4');
# 2
s=base('The problem: timing closure under a budget','Problem statement');panel(s,.55,1.85,5.95,3.6,'Gate sizing','Replace a cell with a functionally equivalent drive-strength variant. Stronger drivers may improve delay but increase area and upstream load.');panel(s,6.75,1.85,6.0,3.6,'Research question','Can learned correction of an analytical estimator improve candidate ranking and reduce validation effort without sacrificing timing quality?');txt(s,.6,5.8,12, .7,'Not a replacement for static timing analysis. The EDA engine remains the reference.',20,TEAL,True)
#3
s=base('Three hypotheses, not a predetermined result','Research objectives');panel(s,.55,1.85,3.9,3.8,'H1  /  Residual learning','Does correction of a physical prior improve prediction error and candidate ranking?');panel(s,4.7,1.85,3.9,3.8,'H2  /  Graph context','Does circuit topology outperform tabular features at matched data splits?');panel(s,8.85,1.85,3.9,3.8,'H3  /  Adaptive validation','Does calibrated budget expansion improve timing quality per unit runtime?');txt(s,.6,6,12,.5,'Audit first. If estimator regret is negligible, revise the hypothesis.',18,TEAL,True)
#4
s=base('Research foundation and selective adoption','Literature review');rows=[('RL-Sizer · DAC 2021','Local electrical context; omit RL for a single-move supervised task.'),('HGNN · ICCAD 2022','Directional graph relationships; simplified cell graph in V1.'),('TransSizer · ICCAD 2022','EDA-derived supervision; not its Transformer sizing target.'),('CircuitOps · ICCAD 2023 / VTS 2024','Reuse EDA infrastructure; direct OpenDB adapter in V1.'),('ICCAD 2024 Problem C','Public designs, characterized libraries and reference evaluator.')]
for i,(a,b) in enumerate(rows):
 y=1.75+i*.95;rect(s,.55,y,12.2,.83,LIGHT if i%2==0 else 'F1F5F8');txt(s,.7,y+.12,3.45,.55,a,15,BLUE,True);txt(s,4.18,y+.12,8.35,.6,b,15,DARK)
#5
s=base('Public ASIC benchmark evidence','Benchmark selection');txt(s,.6,1.8,12,.4,'Official ICCAD 2024 published baselines  •  ASAP7 predictive library',18,MUTED)
vals=[('NVDLA partition M',27553,'−0.595','−156.323'),('NVDLA partition P',79919,'−1.519','−6,306.640'),('Ariane136',145776,'−1.298','−10,143.711')]
for i,(name,n,w,t) in enumerate(vals):
 y=2.5+i*1.08;txt(s,.6,y,3.0,.4,name,17,NAVY,True);rect(s,3.7,y+.04,4*n/145776,.32,BLUE);txt(s,3.7,y+.42,3.9,.4,f'{n:,} gates',13,MUTED);txt(s,8.15,y,1.9,.5,w,19,DARK,True);txt(s,10.2,y,2.45,.5,t,19,DARK,True)
txt(s,8.15,2.05,1.8,.35,'WNS (ns)',12,MUTED,True);txt(s,10.2,2.05,2.4,.35,'TNS (ns)',12,MUTED,True);txt(s,.6,6.15,12,.52,'Source: ASU VDA Lab contest repository. Published data, not locally reproduced.',15,ORANGE,True)
#6
s=base('Architecture: keep the native EDA engine','Methodology');boxes(s,[('Real design','Placed ODB, Liberty, SDC, RC'),('OpenROAD','Native extraction and STA audit'),('Predictor','Analytical proxy + direct/residual MPNN'),('Scheduler','Fixed/adaptive validation'),('Output','STA-checked single move; candidate netlist')],2.15);txt(s,.6,4.75,12,.8,'Python orchestrates compiled EDA and PyTorch kernels. No custom C++ or custom STA engine.',21,TEAL,True);txt(s,.6,5.75,12,.65,'OpenDB/STA Tcl adapter is written; full CircuitOps integration and EDA execution are pending.',17,MUTED)
#7
s=base('Generate labels from the EDA tool','Methodology');boxes(s,[('Baseline','Measure TNS and setup/hold slack'),('Apply','Swap a reviewed equivalent cell'),('Measure','Read the resulting global timing'),('Restore','Revert master and verify rollback')],2.05);txt(s,.6,4.55,12,.75,'Target:  ΔTNS = TNS(after) − TNS(before)',27,NAVY,True);txt(s,.6,5.45,12,.85,'A positive label is an improvement. Inputs are extracted before replacement. No synthetic labels enter the training pipeline.',19,MUTED)
#8
s=base('Physical prior + learned correction','Model design');panel(s,.55,1.85,6,3.7,'Analytical estimate','Interpolate characterized cell delay at a common reference slew/load; estimate TNS gain for sampled violating paths. Ignores path switching and upstream loading.');panel(s,6.8,1.85,5.95,3.7,'Residual network','Predict error between proxy and measured global TNS.\n\nPredicted gain = proxy + correction.\nCompare against direct prediction.');txt(s,.6,5.9,12,.65,'The proxy is not OpenROAD’s internal estimator. Native comparison is required.',18,ORANGE,True)
#9
s=base('Directional message passing','Model architecture');boxes(s,[('Node encoder','Slack, area, fan-in, fan-out'),('3 graph layers','Separate incoming/outgoing mean messages'),('Candidate head','Cell embedding + 8 candidate features'),('Regression','Huber loss; direct or residual utility')],2.1);txt(s,.6,4.65,12,.85,'Width 64 is an initial implementation choice, not an experimentally established optimum.',20,TEAL,True);txt(s,.6,5.65,12,.65,'Train-only normalization, validation checkpoint, separate held-out circuit family.',17,MUTED)
#10
s=base('Adaptive search: validate, then decide','Optimisation method');panel(s,.55,1.85,6,3.8,'Candidate scheduling','Rank candidates; start with a small budget. Expand batches if the best measured gain does not exceed remaining predictions plus a validation-error margin.');panel(s,6.8,1.85,5.95,3.8,'Acceptance guard','Require positive TNS gain, no worsening of raw setup/hold worst slack and an area increment limit. Recheck before export.');txt(s,.6,5.95,12,.72,'Single-move prototype. Electrical checks, legalization, power and multi-corner signoff remain pending.',17,ORANGE,True)
#11
s=base('What has been executed — and what has not','Results & observations');panel(s,.55,1.85,6,3.9,'Executed software checks','4 unit tests passed: quoting, MLP/GNN forward/backward, regret calculation, timing guard.\n\nDesktop GUI startup passed.');panel(s,6.8,1.85,5.95,3.9,'Pending scientific results','OpenROAD unavailable in development environment; benchmark downloads blocked.\n\nNo local STA labels, trained ASIC model or measured optimisation speedup.');txt(s,.6,6.0,12,.6,'Published reference data establish scale only. Unit tests are not ASIC evidence.',19,ORANGE,True)
#12
s=base('Desktop demonstration and evaluation protocol','Live demo');panel(s,.55,1.85,6,3.9,'ResiSizer Studio','Published benchmark catalog works offline.\nActual placement/slack map and candidate inspector load EDA audit records.\nStep/play replay and external audit launcher.');panel(s,6.8,1.85,5.95,3.9,'Experimental comparison','Analytical vs direct/residual MLP/GNN.\nFixed vs adaptive budgets.\nReport MAE, top-decile recall, regret, TNS, WNS, area and full runtime.');txt(s,.6,6.0,12,.65,'Do not run a fabricated replay. Use actual audit records if available.',18,TEAL,True)
#13
s=base('Next milestone: prove the opportunity first','Conclusion & future scope');line(s,.6,1.8,12,'01   Reproduce benchmark and native baseline','Pin versions, library corner, clock constraints and RC assumptions.');line(s,.6,3.0,12,'02   Audit real candidate ranking errors','Measure regret and validation cost before committing to model complexity.');line(s,.6,4.2,12,'03   Train, ablate and evaluate on held-out designs','Extend to full physical/electrical evaluation only after single-move integration works.');txt(s,.6,5.75,12,.85,'Publication is a research goal, not a guaranteed outcome. A negative result will be reported.',20,TEAL,True)
r.save(Path(__file__).parent/'ResiSizer_PartI.pptx')
