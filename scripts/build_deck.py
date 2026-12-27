"""BTP II presentation in the BTP I visual language: white slides, navy rules, chevrons, dense panels.

One slide description renders to both an editable PPTX and a matching PDF.
"""
from pathlib import Path
import sys,html,json,re
sys.path.insert(0,str(Path(__file__).resolve().parent))
import btp_content as content
import pandas as pd,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.pdfgen import canvas
from PIL import Image as PILImage
from pptx import Presentation
from pptx.util import Inches,Pt,Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
D=content.D;F=content.F;R=content.R;SANS=content.SANS;BOLD=content.BOLD
NAVY='#1f3864';RULE='#2f5597';INK='#1a1a1a';RED='#c00000';BLUE='#a9c4eb';BLUE2='#dae6f5';GREY='#d9d9d9';PANEL='#f2f2f2';TEAL='#1f6e8c';MUTED='#7f7f7f';WHITE='#ffffff';GREEN='#2e7d32';AMBER='#b8860b';PURPLE='#7e57c2'
HEAD='#dae6f5'  # light table header; LIGHT maps an accent to its pale bar
LIGHT={RULE:'#a9c4eb',GREEN:'#b7ddb9',RED:'#f2b8b8',AMBER:'#ebd79b'}
summ=pd.read_csv(R/'robust_summary.csv');full=summ[summ.period=='Full OOS'].set_index('strategy')
ev=json.loads((R/'conviction_evidence.json').read_text());aud=pd.read_csv(R/'conviction_audit.csv');rev=json.loads((R/'robust_evidence.json').read_text())
sens=pd.read_csv(R/'sensitivity.csv');fm=pd.read_csv(R/'forecast_metrics.csv').set_index('model')
g=full.loc['Conviction-gated'];b=full.loc['Robust allocation'];rc=full.loc['Risk-only control']
from reportlab.pdfbase import pdfmetrics
pdfmetrics.registerFontFamily(SANS,normal=SANS,bold=BOLD,italic=SANS,boldItalic=BOLD)
ISSUES=[];rgb=lambda c:RGBColor.from_string(c.lstrip('#'));pc=lambda x:f'{x:.2%}'
TITLE='Neural Alpha Allocation Engine';TOTAL=17

def eq(name,tex,size=17):
    """Render a formula with matplotlib mathtext to a tight transparent PNG."""
    path=F/f'deq_{name}.png'
    fig=plt.figure(figsize=(0.01,0.01));fig.text(0,0,f'${tex}$',fontsize=size,color='#1a1a1a')
    fig.savefig(path,dpi=300,bbox_inches='tight',pad_inches=0.02,transparent=True);plt.close(fig);return path

class Deck:
    def __init__(self):
        self.pdf=canvas.Canvas(str(D/'Krishna_Rai_BTP2_Presentation.pdf'),pagesize=(960,540))
        self.ppt=Presentation();self.ppt.slide_width=Inches(13.333333);self.ppt.slide_height=Inches(7.5);self.number=0
    def _style(self,size,bold,color,align,italic=False):
        return ParagraphStyle('s',fontName=BOLD if bold else SANS,fontSize=size,leading=size*1.25,textColor=colors.HexColor(color),alignment={'left':0,'center':1,'right':2,'justify':4}[align])
    def fit(self,t,w,h,size,bold=False,minsize=8):
        size=min(size*1.45,15)
        while size>minsize:
            if Paragraph(t,self._style(size,bold,INK,'left')).wrap(w,h)[1]<=h:return size
            size-=.5
        return size
    def text(self,t,x,y,w,h,size=12,bold=False,color=INK,align='left',italic=False,auto=False,valign='top'):
        if auto:size=self.fit(t,w,h,size,bold)
        q=Paragraph(t,self._style(size,bold,color,align));_,height=q.wrap(w,h)
        if height>h+1:ISSUES.append(f'Slide {self.number}: overflow "{re.sub("<[^>]+>","",t)[:50]}" ({height:.0f}>{h})')
        dy=(h-height)/2 if valign=='middle' else 0
        q.drawOn(self.pdf,x,540-y-dy-height)
        box=self.slide.shapes.add_textbox(Inches(x/72),Inches((y+dy)/72),Inches(w/72),Inches(max(height,10)/72));tf=box.text_frame;tf.word_wrap=True
        tf.margin_left=tf.margin_right=tf.margin_top=tf.margin_bottom=0
        for i,line in enumerate(re.split(r'<br\s*/?>',t)):
            p=tf.paragraphs[0] if i==0 else tf.add_paragraph();p.alignment={'left':PP_ALIGN.LEFT,'center':PP_ALIGN.CENTER,'right':PP_ALIGN.RIGHT,'justify':PP_ALIGN.JUSTIFY}[align];p.line_spacing=1.05
            for part in re.split(r'(<b>.*?</b>|<i>.*?</i>|<font[^>]*>.*?</font>)',line):
                if not part:continue
                r=p.add_run();r.text=html.unescape(re.sub('<[^>]+>','',part));r.font.name='Segoe UI';r.font.size=Pt(size)
                r.font.bold=bold or part.startswith('<b>');r.font.italic=italic or part.startswith('<i>')
                m=re.match(r'<font color="([^"]+)"',part);r.font.color.rgb=rgb(m.group(1) if m else color)
        return height
    def box(self,x,y,w,h,fill=PANEL,line=None,lw=.8):
        self.pdf.setFillColor(colors.HexColor(fill))
        if line:self.pdf.setStrokeColor(colors.HexColor(line));self.pdf.setLineWidth(lw)
        self.pdf.rect(x,540-y-h,w,h,fill=1,stroke=1 if line else 0)
        s=self.slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,Inches(x/72),Inches(y/72),Inches(w/72),Inches(h/72));s.fill.solid();s.fill.fore_color.rgb=rgb(fill);s.shadow.inherit=False
        if line:s.line.color.rgb=rgb(line);s.line.width=Pt(lw)
        else:s.line.fill.background()
    def chevron(self,x,y,w,h,fill,first=False,tip=16):
        pts=[(x,y),(x+w-tip,y),(x+w,y+h/2),(x+w-tip,y+h),(x,y+h)]+([] if first else [(x+tip,y+h/2)])
        p=self.pdf.beginPath();p.moveTo(pts[0][0],540-pts[0][1])
        for a,c in pts[1:]:p.lineTo(a,540-c)
        p.close();self.pdf.setFillColor(colors.HexColor(fill));self.pdf.drawPath(p,fill=1,stroke=0)
        s=self.slide.shapes.add_shape(MSO_SHAPE.PENTAGON if first else MSO_SHAPE.CHEVRON,Inches(x/72),Inches(y/72),Inches(w/72),Inches(h/72));s.fill.solid();s.fill.fore_color.rgb=rgb(fill);s.line.fill.background();s.shadow.inherit=False
        try:s.adjustments[0]=tip/h
        except Exception:pass
    def dot(self,x,y,r,fill):
        self.pdf.setFillColor(colors.HexColor(fill));self.pdf.circle(x,540-y,r,fill=1,stroke=0)
        s=self.slide.shapes.add_shape(MSO_SHAPE.OVAL,Inches((x-r)/72),Inches((y-r)/72),Inches(2*r/72),Inches(2*r/72));s.fill.solid();s.fill.fore_color.rgb=rgb(fill);s.line.fill.background()
    def line(self,x1,y1,x2,y2,color=MUTED,w=.8,dash=False):
        self.pdf.setStrokeColor(colors.HexColor(color));self.pdf.setLineWidth(w);self.pdf.setDash(2,2) if dash else self.pdf.setDash()
        self.pdf.line(x1,540-y1,x2,540-y2);self.pdf.setDash()
        c=self.slide.shapes.add_connector(1,Inches(x1/72),Inches(y1/72),Inches(x2/72),Inches(y2/72));c.line.color.rgb=rgb(color);c.line.width=Pt(w)
        if dash:c.line.dash_style=4
    def pic(self,src,x,y,w,h,align='center',scale=None):
        path=src if isinstance(src,Path) else F/(src+'.png');im=PILImage.open(path);ratio=min(w/im.width,h/im.height,scale or 99);ww=im.width*ratio;hh=im.height*ratio
        x+=(w-ww)/2 if align=='center' else 0;y+=(h-hh)/2 if align=='center' else 0
        self.pdf.drawImage(str(path),x,540-y-hh,ww,hh,mask='auto')
        self.slide.shapes.add_picture(str(path),Inches(x/72),Inches(y/72),width=Inches(ww/72),height=Inches(hh/72));return ww,hh
    def table(self,x,y,w,headers,rows,colw=None,rh=19,size=9.5,highlight=None):
        colw=colw or [w/len(headers)]*len(headers);cy=y
        for r,row in enumerate([headers]+rows):
            fill=HEAD if r==0 else ('#f8d7da' if highlight is not None and r-1==highlight else (PANEL if r%2 else WHITE))
            self.box(x,cy,w,rh,fill);cx=x
            for c,cell in enumerate(row):
                self.text(f'<b>{cell}</b>' if r==0 or c==0 else str(cell),cx+6,cy+3.5,colw[c]-8,rh-4,size,color=INK);cx+=colw[c]
            cy+=rh
        return cy
    def new(self,title,notes=''):
        if self.number:self.pdf.showPage()
        self.number+=1;self.slide=self.ppt.slides.add_slide(self.ppt.slide_layouts[6])
        if notes:self.slide.notes_slide.notes_text_frame.text=notes
        if title:
            self.text(f'<b>{title}</b>',18,12,900,30,21,color=INK);self.line(14,45,946,45,RULE,1.4)
            self.text(f'{TITLE}  ·  Rai Krishna  ·  23CH3FP03',18,523,600,10,6.5,color=MUTED);self.text(f'{self.number} / {TOTAL}',880,523,62,10,6.5,color=MUTED,align='right')
            self.line(14,517,946,517,'#d0d0d0',.5)
    def heading(self,t,x,y,w,color=RED,size=13):self.text(f'<b>{t}</b>',x,y,w,18,size,color=color)
    def panel(self,x,y,w,h,head,body,size=10.5,fill=PANEL,hcolor=RED,bar=None):
        self.box(x,y,w,h,fill)
        if bar:self.box(x,y,4,h,bar)
        self.heading(head,x+10,y+7,w-20,hcolor,11.5);self.text(body,x+10,y+27,w-20,h-32,size,auto=True)
    def finish(self):
        self.pdf.save();self.ppt.save(D/'Krishna_Rai_BTP2_Presentation.pptx')

def deck():
    d=Deck();lo,hi=ev['hi_minus_lo_ci95_63session_blocks'];blo,bhi=rev['paired_block_95_ci']
    # 1 title -----------------------------------------------------------------
    d.new('',notes='Introduce the project and supervisor.')
    d.text("Bachelor's Thesis Project — II",0,48,960,20,15,align='center')
    d.text('<b>Neural Alpha Allocation Engine</b>',0,82,960,34,27,align='center')
    d.text('Forecast Uncertainty, Conviction-Aware Rebalancing and Matched Portfolio Evidence',0,122,960,20,13.5,color=RULE,align='center')
    d.pic(D/'iitkgp_logo.png',405,160,150,150)
    for i,(k,v) in enumerate([('Under the Guidance of:','Prof. Abhijeet Chandra'),('Submitted by:','Rai Krishna'),('Roll No.:','23CH3FP03')]):
        d.text(k,285,340+i*25,180,18,12.5);d.text(f'<b>{v}</b>',478,340+i*25,300,18,12.5)
    d.text('Indian Institute of Technology Kharagpur, Paschim Medinipur, West Bengal, India – 721302',0,438,960,18,11.5,align='center')
    d.text('Vinod Gupta School of Management  ·  Department of Chemical Engineering  ·  Spring Semester 2026–27',0,460,960,16,10,color=MUTED,align='center')
    # 2 introduction ----------------------------------------------------------
    d.new('INTRODUCTION',notes='Forecasts are not decisions.')
    d.text('Portfolio machine learning usually asks whether a model predicts returns. A portfolio manager must ask a different question: is the forecast strong enough to pay for the risk, the uncertainty and the trading cost of acting on it?',22,60,500,58,11,align='justify')
    d.text('This project connects causal neural forecasts (Ridge, LSTM, Transformer) to a constrained robust optimizer that charges explicitly for forecast uncertainty and for every change in holdings.',22,124,500,44,11,align='justify')
    d.text('<b>The decision solved at every review is:</b>',22,176,500,16,11)
    d.pic(eq('intro',r'\min_{w}\ \frac{\gamma}{2}w^{\top}\Sigma w+\frac{\tau}{2}\Vert w-b\Vert^2-\hat{\mu}^{\top}(w-b)+\kappa\sum_i q_i|w_i-b_i|+12c\sum_i|w_i-w_i^{-}|',15),30,198,490,40)
    d.text('where,',22,248,100,14,10.5)
    for i,(s,t) in enumerate([('w, w⁻','proposed and current drifted weights (11 assets),'),('b','90% inverse-volatility reference portfolio,'),('μ̂','annualized ensemble forecast, clipped to ±30%,'),('q, κ','forecast-error radius and uncertainty penalty,'),('c','one-way trading cost (10 bp).')]):
        d.text(s,40,268+i*21,80,16,11,color=RED,italic=True);d.text(t,125,268+i*21,390,16,10.5)
    d.text('Constraints: 20% per asset, 40% per sector, 98% invested, 12% estimated volatility.',22,380,500,30,10.5,align='justify')
    d.line(540,60,540,505,'#bfbfbf',.8)
    d.heading('The Problem This Project Addresses',556,60,380)
    for i,t in enumerate(['Neural forecasts of daily returns sit near 50% directional accuracy; skill is easy to claim and hard to verify.','A forecast-driven optimizer can trade 8–9× NAV per year, so costs and uncertainty decide the outcome.','Comparing with a fully invested benchmark confuses forecast value with simply taking less risk.']):
        d.text(t,566,84+i*38,370,34,10.5)
    d.heading('What This Project Establishes',556,206,380)
    for i,t in enumerate(['A causal forecast-to-decision engine with a dated, reproducible decision certificate.','Six matched experiments separating uncertainty, alpha, costs and conviction.','A new alpha-hurdle diagnostic and a conviction audit of forecast magnitude.','A six-workspace Streamlit terminal for analysts.']):
        d.text(t,566,230+i*32,370,30,10.5)
    d.box(550,370,396,135,PANEL);d.heading('Central finding',562,378,370,RED,12)
    d.text(f'Uncertainty restraint cuts turnover by 37.7% (κ 0→1). Larger forecasts were <i>less</i> reliable: high-minus-low conviction outcome {ev["hi_minus_lo_mean_21d"]:+.2%} per 21 sessions, 95% interval [{lo:+.2%}, {hi:+.2%}]. Neural alpha versus the matched control is not established.',562,400,372,98,10.5,auto=True)
    # 3 research questions -----------------------------------------------------
    d.new('Research questions driving the investigation',notes='Five questions, each tied to an experiment.')
    qs=[('Forecast Skill','Do causal neural forecasts beat a zero forecast out of sample, and is their reliability measurable before trading?','Addressed in Experiment 1 — Ridge, LSTM and Transformer refitted annually on 3,017 out-of-sample sessions.'),
        ('Uncertainty Restraint','Does charging for forecast uncertainty reduce turnover and drawdown without destroying return?','Addressed in Experiments 2–3 — κ = 0, 0.5, 1 plus a seven-point κ sweep.'),
        ('Incremental Alpha','Do neural tilts add value over the same optimizer with zero expected alpha?','Addressed in Experiment 4 — matched risk-only control and 21-session paired block bootstrap.'),
        ('Conviction (New)','Is a forecast that clears its alpha hurdle more reliable than one that does not?','Addressed in Experiment 6 — conviction audit over 32,296 asset-date forecasts.'),
        ('Gated Decisions (New)','Does trading only high-conviction forecasts improve the cost-adjusted portfolio?','Addressed in Experiment 6 — conviction-gated replay and a seven-point threshold sweep.')]
    for i,(k,q,a) in enumerate(qs):
        y=60+i*89;d.chevron(18,y,215,74,GREY,first=True,tip=18);d.text(f'<b>{k}</b>',22,y,190,74,11.5,align='center',valign='middle')
        d.box(250,y,692,74,BLUE);d.text(f'<b>{q}</b>',262,y+9,668,32,11.5,auto=True);d.line(262,y+44,930,y+44,'#7f9cc8',.6);d.text(f'<i>{a}</i>',262,y+50,668,20,9,color='#3b3b3b',auto=True)
    # 4 literature review -----------------------------------------------------
    d.new('Literature Review',notes='Seven anchors; notes alternate above and below.')
    lit=[('Markowitz\n(1952)','Mean–variance portfolio selection. Defines the risk–return trade-off that the objective here starts from.'),
         ('Hochreiter &\nSchmidhuber (1997)','Long Short-Term Memory. Gated recurrence used for the sequence forecaster.'),
         ('Ben-Tal &\nNemirovski (1998)','Robust convex optimization. Box uncertainty sets give the L1 uncertainty penalty used here.'),
         ('Ledoit &\nWolf (2004)','Shrinkage covariance. Motivates the fixed 70/30 diagonal blend for stable risk.'),
         ('Lobo, Fazel &\nBoyd (2007)','Portfolio optimization with transaction costs as convex L1 terms. Basis of the trading penalty.'),
         ('Vaswani et al.\n(2017)','Self-attention. Used for the four-head Transformer encoder.'),
         ('Gu, Kelly &\nXiu (2020)','Machine learning for asset pricing: gains exist but are small relative to noise. Sets realistic expectations.')]
    n=len(lit);cw=(924)/n
    for i,(name,note) in enumerate(lit):
        x=18+i*cw;d.chevron(x,206,cw+4,62,BLUE2,first=(i==0),tip=16);d.text(f'<b>{name.replace(chr(10),"<br/>")}</b>',x+14,206,cw-22,62,9.5,align='center',valign='middle')
        cx=x+cw/2
        if i%2==0:
            d.line(cx,268,cx,300,'#3fb6c8',.8,True);d.dot(cx,302,4,'#3fb6c8');d.text(note,x+2,312,cw-4,80,9.6,auto=True,align='center',color='#333333')
        else:
            d.line(cx,170,cx,206,PURPLE,.8,True);d.dot(cx,168,4,PURPLE);d.text(note,x+2,86,cw-4,80,9.6,auto=True,align='center',color='#333333')
    d.box(18,398,924,108,PANEL);d.heading('Where this project sits in that literature',30,406,900)
    d.text('Every component is established: mean–variance risk, LSTM and attention forecasters, shrunk covariance, robust box uncertainty and L1 transaction costs. Prior work does not supply (i) a per-asset <b>alpha hurdle</b> derived from the optimizer’s own optimality condition, (ii) an empirical audit of whether forecasts that clear it are more reliable, or (iii) an analyst terminal that exports a dated decision certificate. These are the contributions here; no theorem or methodological priority is claimed. Further: DeMiguel et al. (2009), Garleanu &amp; Pedersen (2013), Boyd et al. (2017), Uziel &amp; El-Yaniv (2020).',30,428,900,74,9.8,align='justify',auto=True)
    # 5 the six experiments ---------------------------------------------------
    d.new('The Methodological Arsenal: 6 Experiments',notes='Same dates, constraints and execution in all.')
    ex=[('Experiment 1','Causal Neural Forecasting','Ridge, 24-state LSTM and 4-head Transformer forecast 11 assets from a 20-session window ending t−2; annual refits on matured labels.','3,017 OOS sessions · seed 42 · training-only scaling'),
        ('Experiment 2','Robust Allocation','Reference-relative convex program with uncertainty and cost penalties; 20% asset, 40% sector, 12% volatility caps.','κ = 0.5 · 10 bp · review every 21 sessions'),
        ('Experiment 3','Uncertainty Ablation','Remove (κ = 0) and double (κ = 1) the uncertainty penalty; sweep κ from 0 to 2.','turnover · drawdown · Sharpe'),
        ('Experiment 4','Matched Control & Costs','Same optimizer with zero expected alpha; re-optimize at 50 bp costs.','paired 21-session block bootstrap'),
        ('Experiment 5','Alpha Hurdle (New)','Derive h = 12c + κq from the optimality condition; conviction CR = |active μ̂| / h.','per asset · per date diagnostic'),
        ('Experiment 6','Conviction Audit & Gate (New)','Test whether CR predicts 21-session outcomes; trade only CR ≥ 1 and sweep the threshold.','32,296 forecasts · 7 thresholds')]
    for i,(e,t,body,foot) in enumerate(ex):
        x=18+(i%3)*311;y=60+(i//3)*225;nov=i>=4
        d.chevron(x,y,300,30,'#f4cccc' if nov else GREY,first=True,tip=14);d.text(f'<b>{e}</b>',x,y,286,30,12,align='center',valign='middle')
        d.box(x,y+36,300,180,'#fbeeee' if nov else BLUE2);d.text(f'<b>{t}</b>',x+10,y+44,280,18,12.5)
        d.text(body,x+10,y+68,280,92,13,auto=True);d.line(x+10,y+168,x+290,y+168,'#7f9cc8',.6);d.text(f'<i>{foot}</i>',x+10,y+176,280,34,9,color='#3b3b3b',auto=True)
    # 6 forecasting method & results -----------------------------------------
    d.new('Experiment 1 — Causal Neural Forecasting: Method and Results',notes='Forecasts barely beat zero; that is why restraint matters.')
    d.text('<b>Hypotheses Tested</b>',30,58,250,18,12.5,align='center');d.line(60,78,250,78,INK,.8)
    d.box(22,86,262,96,BLUE2);d.text('H0: Neural sequence models do not forecast next-session returns better than a zero forecast out of sample.',32,94,242,80,10.5,auto=True)
    d.box(22,190,262,96,BLUE2);d.text('H1: Annually refitted LSTM / Transformer forecasts carry measurable skill that a portfolio can use.',32,198,242,80,10.5,auto=True)
    d.text('<b>Causal Formulation</b>',310,58,630,18,12.5,align='center');d.line(470,78,780,78,INK,.8)
    for i,(nm,tex,cap) in enumerate([('x',r'X_t=[r_{t-21},\dots,r_{t-2}]\in\mathbb{R}^{20\times 11},\quad y_t=r_t','Input ends at t−2; fill at t−1; return t is accounted.'),('lstm',r'c_s=f_s\odot c_{s-1}+i_s\odot\tanh(W_c[h_{s-1},x_s]),\ \ h_s=o_s\odot\tanh(c_s)','LSTM, 24 hidden states; final state projected to 11 forecasts.'),('att',r'\mathrm{Attn}(Q,K,V)=\mathrm{softmax}(QK^{\top}/\sqrt{d_k})\,V','Transformer: one encoder layer, four heads, 24-dim embeddings.'),('ens',r'\hat{\mu}_t=\mathrm{clip}(252\cdot\frac{1}{3}(\hat{y}^{R}+\hat{y}^{L}+\hat{y}^{T}),\pm0.3)','Equal-weight ensemble, annualized and clipped.')]):
        y=86+i*50;d.box(300,y,640,44,PANEL);d.pic(eq('f'+nm,tex,13),308,y+3,620,24,align='left',scale=0.25);d.text(f'<i>{cap}</i>',308,y+30,620,12,8.5,color='#3b3b3b')
    d.heading('Out-of-sample forecast quality (3,017 sessions × 11 assets)',22,300,600)
    rows=[[m,f'{fm.loc[m,"rmse"]:.5f}',f'{fm.loc[m,"rmse"]/fm.loc["Zero forecast","rmse"]-1:+.2%}','—' if pd.isna(fm.loc[m,"directional_accuracy"]) else f'{fm.loc[m,"directional_accuracy"]:.1%}'] for m in fm.index]
    d.table(22,322,520,['Model','RMSE','vs zero forecast','Directional accuracy'],rows,[130,120,140,130],22,10)
    d.box(560,300,382,205,PANEL);d.heading('Interpretation',572,308,360)
    d.text('No model beats the zero forecast by more than a rounding error in RMSE, and the best directional accuracy is 51.8% (LSTM). Trailing reliability ρ = max(0, 1 − MSE<sub>ens</sub>/MSE<sub>zero</sub>) averages about 0.0002.<br/><br/><b>H0 is not rejected.</b> The forecasts are weak, so the portfolio must decide how much of a weak signal is worth trading. That is the job of the robust optimizer and the alpha hurdle.',572,330,360,170,10.5,align='justify',auto=True)
    # 7 robust allocation method ----------------------------------------------
    d.new('Experiments 2–4 — Robust Allocation: Method',notes='Derive the uncertainty penalty from a box set.')
    d.text('<b>Hypotheses Tested</b>',30,58,250,18,12.5,align='center');d.line(60,78,250,78,INK,.8)
    d.box(22,86,262,118,BLUE2);d.text('H0: Charging for forecast uncertainty changes neither turnover nor downside of a forecast-driven portfolio.',32,94,242,100,10.5,auto=True)
    d.box(22,212,262,118,BLUE2);d.text('H1: The uncertainty penalty acts as a trading-intensity control, cutting turnover and drawdown at little cost in return; neural tilts add value over a zero-alpha control.',32,220,242,100,10.5,auto=True)
    d.text('<b>Derivation</b>',310,58,630,18,12.5,align='center');d.line(520,78,730,78,INK,.8)
    for i,(nm,tex,cap) in enumerate([('box',r'\mu\in\mathcal{U}=\{\hat{\mu}+\delta:\ |\delta_i|\leq\kappa q_i\}','Box uncertainty: each forecast may be off by κ × its residual dispersion q.'),('worst',r'\min_{\mu\in\mathcal{U}}\ \mu^{\top}a=\hat{\mu}^{\top}a-\kappa\sum_i q_i|a_i|,\quad a=w-b','Worst case at δᵢ = −κqᵢ·sign(aᵢ): uncertainty becomes an L1 charge on active bets.'),('q',r'q_i=\sqrt{252}\ \mathrm{sd}(r_{i,s}-\hat{\mu}_{i,s}),\quad \Sigma=252\,(0.7S+0.3\,\mathrm{diag}\,S)','Radius from matured errors; shrunk covariance from ~252 sessions.'),('con',r'0\leq w_i\leq0.20,\ \ \mathbf{1}^{\top}w\leq0.98,\ \ Gw\leq0.40,\ \ w^{\top}\Sigma w\leq0.12^2','Mandate; SLSQP with exact gradients; infeasible solves rejected.')]):
        y=86+i*61;d.box(300,y,640,55,PANEL);d.pic(eq('r'+nm,tex,13),308,y+4,620,30,align='left',scale=0.25);d.text(f'<i>{cap}</i>',308,y+38,620,14,8.8,color='#3b3b3b')
    d.box(22,340,918,165,PANEL);d.heading('Experimental design',34,348,880)
    d.table(34,372,894,['Policy','κ','Expected alpha','Cost','Purpose'],[['Robust allocation','0.5','ensemble','10 bp','primary policy'],['No uncertainty','0','ensemble','10 bp','remove restraint'],['High uncertainty','1.0','ensemble','10 bp','double restraint'],['Risk-only control','0.5','zero','10 bp','isolate neural alpha'],['Robust 50bp','0.5','ensemble','50 bp','cost fragility']],[200,90,180,120,304],22,10)
    # 8 robust results -------------------------------------------------------
    d.new('Experiments 2–4 — Robust Allocation: Results',notes='Restraint works; alpha unproven.')
    d.pic('robust_paths',14,54,560,300)
    pol=['Robust allocation','No uncertainty','High uncertainty','Risk-only control','Robust 50bp','Conviction-gated']
    d.table(14,362,560,['Policy','CAGR','Vol.','Sharpe','Max DD','Turnover'],[[p,pc(full.loc[p,'cagr']),pc(full.loc[p,'volatility']),f"{full.loc[p,'sharpe']:.2f}",pc(full.loc[p,'max_drawdown']),f"{full.loc[p,'annual_turnover']:.2f}×"] for p in pol],[150,80,80,70,90,90],20,9.5)
    d.heading('Three Findings',590,56,350)
    for i,(h,t,c) in enumerate([('Restraint controls trading','κ 0 → 1 cuts annual turnover 9.32× → 5.81× (−37.7%) and max drawdown 20.60% → 18.24%, while CAGR moves only 10.75% → 10.67%.',GREEN),('Neural alpha is not established',f'The zero-alpha control earns 11.40% vs 10.57%. Paired 21-session block interval for the annual difference: [{blo:+.2%}, {bhi:+.2%}], which spans zero.',RED),('Costs bite',f'At 50 bp the re-optimized policy trades less (6.72×) but CAGR falls to 7.94%: 2.6 pp that adaptation cannot remove.',RULE)]):
        y=80+i*142;d.box(590,y,352,132,PANEL);d.box(590,y,4,132,LIGHT[c]);d.text(f'<b>{h}</b>',602,y+8,330,18,11.5,color=c);d.text(t,602,y+30,332,96,10.5,auto=True,align='justify')
    d.text('<b>Conclusion:</b> H0 rejected for turnover; neural contribution inconclusive.',590,508-4,352,12,8.5)
    # 9 kappa sensitivity -----------------------------------------------------
    d.new('Experiment 3 — Uncertainty Penalty κ: Ablation and Sweep',notes='Monotone turnover, non-monotone return.')
    d.pic('robust_ablations',14,54,932,190)
    ks=sens[sens.sweep=='kappa'];d.pic(F/'sens_kappa.png',14,250,560,170) if (F/'sens_kappa.png').exists() else None
    d.table(590,254,352,['κ','CAGR','Sharpe','Max DD','Turnover'],[[f'{r.value:.2f}',pc(r.cagr),f'{r.sharpe:.2f}',pc(r.max_drawdown),f'{r.annual_turnover:.2f}×'] for r in ks.itertuples()],[50,75,65,80,82],21,9.5,highlight=4)
    d.box(14,428,928,80,PANEL);d.text('<b><font color="#c00000">Reading the sweep.</font></b> Turnover falls monotonically from 9.32× to 1.55× NAV as κ rises from 0 to 2 — the most robust result of the project. Return and risk are not monotonic: Sharpe peaks at κ = 1 (0.93, drawdown 18.24%), but beyond it the book drifts to the reference and drawdown deepens to 26.92%. A single optimal κ is not identified by one history.',26,436,904,66,10.5,align='justify',auto=True)
    # 10 alpha hurdle -----------------------------------------------------------
    d.new('Experiment 5 — The Alpha Hurdle (New): Method',notes='Derived from the KKT condition at the kink.')
    d.text('<b>Hypotheses Tested</b>',30,58,250,18,12.5,align='center');d.line(60,78,250,78,INK,.8)
    d.box(22,86,262,100,BLUE2);d.text('H0: The size of a forecast relative to its trading and uncertainty charges carries no information about whether the trade will pay.',32,94,242,84,10.5,auto=True)
    d.box(22,194,262,100,BLUE2);d.text('H1: Forecasts that clear their alpha hurdle (CR ≥ 1) are more reliable and deserve capital; weaker ones should not move the book.',32,202,242,84,10.5,auto=True)
    d.text('<b>Derivation</b>',310,58,630,18,12.5,align='center');d.line(520,78,730,78,INK,.8)
    for i,(nm,tex,cap) in enumerate([('g',r'g_i=\gamma(\Sigma w)_i+\tau(w_i-b_i)-\hat{\mu}_i','Gradient of the smooth part of the objective for asset i.'),('kkt',r'w_i=b_i=w_i^{-}\ \mathrm{optimal}\ \Longleftrightarrow\ |g_i|\leq\kappa q_i+12c','At the kink, both L1 subdifferentials add: the asset stays put unless the net benefit beats both charges.'),('h',r'h_i=12c+\kappa q_i,\qquad CR_i=\frac{|\hat{\mu}_i-\bar{\hat{\mu}}|}{h_i}','Alpha hurdle and conviction ratio. CR ignores risk terms, so it is a heuristic — and is therefore tested.')]):
        y=86+i*70;d.box(300,y,640,64,PANEL);d.pic(eq('h'+nm,tex,14),308,y+4,620,36,align='left',scale=0.25);d.text(f'<i>{cap}</i>',308,y+44,620,16,8.8,color='#3b3b3b')
    d.pic('hurdle_map',14,300,560,206)
    d.box(590,300,352,206,PANEL);d.heading('How an analyst uses it',602,308,330)
    d.text(f'Each bar is an asset’s absolute active forecast on the final session; the orange tick is its hurdle. Green bars can pay for their own trade; grey bars cannot move the book.<br/><br/>Across all asset-dates, <b>{ev["share_above_hurdle"]:.0%}</b> of forecasts clear the hurdle at κ = 0.5 and 10 bp. Raising κ or costs lifts every hurdle and shrinks the tradable set — visible live in the Conviction Lab.',602,330,332,170,10.5,align='justify',auto=True)
    # 11 conviction audit ------------------------------------------------------
    d.new('Experiment 6 — Conviction Audit: Results',notes='Inverse relationship; interval below zero.')
    d.pic('conviction_audit',14,54,600,215)
    d.table(14,282,600,['Conviction bucket','Forecasts','Hit rate','Mean signed 21-session return'],[[r.bucket.replace('<','&lt;'),f'{int(r.n):,}',f'{r.hit_rate:.1%}',f'{r.mean_signed_21d:+.3%}'] for r in aud.itertuples()],[140,120,120,220],24,10.5,highlight=3)
    d.text('Excludes 1,122 forecasts with zero conviction (all 11 assets at the same 30% cap); audited total 32,296.',20,402,588,10,7,color='#3b3b3b')
    d.box(14,412,600,94,PANEL);d.text(f'<b><font color="#c00000">Method.</font></b> For every session and asset, CR is computed from information at the decision date, and the realized 21-session return of that asset (demeaned across assets) is signed by the direction of its forecast tilt. High-minus-low uses 63-session blocks because forward windows overlap.',26,420,576,80,10,align='justify',auto=True)
    d.heading('The Central Measurement',630,56,310)
    for i,(v,l) in enumerate([(f'{ev["corr_conviction_vs_signed_return"]:+.3f}','correlation of conviction with outcome'),(f'{ev["hi_minus_lo_mean_21d"]:+.2%}','high − low conviction, per 21 sessions'),(f'[{lo:+.2%}, {hi:+.2%}]','95% block-bootstrap interval')]):
        y=80+i*70;d.box(630,y,312,62,BLUE2);d.text(f'<b>{v}</b>',630,y+6,312,26,19 if len(v)<10 else 15,color=RED,align='center');d.text(l,640,y+38,292,16,9.5,align='center')
    d.box(630,292,312,214,PANEL);d.heading('Interpretation',642,300,290)
    d.text('Larger forecasts were <b>less</b> reliable: the most confident bucket has the lowest hit rate (49.4%) and a negative signed return, and the interval lies entirely below zero.<br/><br/><b>H0 is rejected — in the opposite direction to H1.</b> Forecast magnitude is overconfident, which argues for restraining large tilts, not amplifying them. Retrospective; one seed; 21-session horizon.',642,322,290,180,10.5,align='justify',auto=True)
    # 12 gated policy -----------------------------------------------------------
    d.new('Experiment 6 — Conviction-Gated Policy and Threshold Sweep',notes='Promising, non-monotone, needs forward test.')
    d.pic('gated_paths',14,54,560,210)
    ts=sens[sens.sweep=='threshold']
    if (F/'sens_threshold.png').exists():d.pic(F/'sens_threshold.png',14,272,560,170)
    d.table(590,58,352,['Threshold','CAGR','Sharpe','Max DD','Turnover'],[[f'{r.value:.2f}'+(' (base)' if r.value==0 else ''),pc(r.cagr),f'{r.sharpe:.2f}',pc(r.max_drawdown),f'{r.annual_turnover:.2f}×'] for r in ts.itertuples()],[82,70,60,70,70],21,9.5,highlight=3)
    d.box(590,232,352,90,BLUE2);d.text(f'<b>Mechanism.</b> Set the active forecast of every asset with CR &lt; threshold to the cross-sectional mean, then solve the identical problem. Threshold 1 follows from the hurdle definition — nothing is tuned.',600,240,332,76,10,auto=True,align='justify')
    d.box(590,330,352,112,PANEL);d.box(590,330,4,112,LIGHT[AMBER]);d.text(f'<b><font color="#b8860b">Honest reading.</font></b> At threshold 1: CAGR {pc(g.cagr)} vs {pc(b.cagr)} base, Sharpe {g.sharpe:.2f} vs {b.sharpe:.2f}, turnover {g.annual_turnover:.2f}× vs {b.annual_turnover:.2f}×. The gain is not monotonic in the threshold (11.22% at 1.5, 10.50% at 2), and the zero-alpha control still earns {pc(rc.cagr)}.',602,338,332,100,10,align='justify',auto=True)
    d.box(14,450,928,56,PANEL);d.text('<b>Conclusion:</b> Gating systematically reduces turnover (8.03× → 6.42× across thresholds). The return improvement is suggestive but of the order of single-history noise, so the gated policy is a hypothesis for a sealed forward test, not a proven result.',26,458,904,42,10.5,align='justify',auto=True)
    # 13 risk & inference -----------------------------------------------------
    d.new('Risk Mandate and Statistical Inference',notes='Ex ante vs realized; CIs.')
    d.pic('robust_decisions',14,54,500,270)
    d.pic('bootstrap_ci',530,54,412,232)
    d.box(530,292,412,214,PANEL);d.heading('Validation Under Dependence',542,300,390)
    d.table(542,322,388,['Test','Result','Verdict'],[['Robust − risk-only, annual',f"{rev['annual_active_mean']:+.2%}",'inconclusive'],['95% block CI (21 sessions)',f'[{blo:+.1%}, {bhi:+.1%}]','spans zero'],['High − low conviction',f'{ev["hi_minus_lo_mean_21d"]:+.2%}','negative'],['95% block CI (63 sessions)',f'[{lo:+.2%}, {hi:+.2%}]','excludes zero'],['Replicates','2,000','paired']],[170,120,98],22,9.5)
    d.box(14,332,500,174,PANEL);d.heading('Ex ante versus realized risk',26,340,480)
    d.text('Estimated volatility stays at or below the 12% ceiling at every review (lower panel). Realized volatility is 12.53% for the robust policy and 13.31% for the control: covariance error and drift between reviews mean an ex ante ceiling is not a pathwise guarantee. The terminal therefore shows both numbers side by side.',26,362,480,138,10.5,align='justify',auto=True)
    # 14 terminal -----------------------------------------------------------------
    d.new('The Neural Alpha Research Terminal (Streamlit)',notes='Six workspaces.')
    ws=[('Overview','Verdict, KPI tiles, wealth paths, drawdowns, return–risk map, calendar heatmap.'),('Allocation Desk','Date + mandate in → proposed trades, fees, sector caps, variance contribution, stress losses, objective waterfall, JSON certificate.'),('Conviction Lab','Live alpha-hurdle map with κ and cost sliders, conviction audit, gated policy, restraint frontier.'),('Mathematics','Every equation with its purpose and a definition of every symbol, in six tabs.'),('Models & Architecture','Eight-stage pipeline inspector linked to source files; OOS accuracy, reliability, coverage, training lineage.'),('Evidence & Risk','Experiments, bootstrap intervals, κ and threshold sweeps, cost stress, correlation, downloads.')]
    for i,(h,t) in enumerate(ws):
        x=18+(i%3)*311;y=58+(i//3)*120;d.box(x,y,300,110,BLUE2);d.box(x,y,300,4,LIGHT[RULE]);d.text(f'<b>{h}</b>',x+10,y+12,280,18,12.5,color=NAVY);d.text(t,x+10,y+36,280,68,10.5,auto=True)
    d.box(18,302,456,204,PANEL);d.heading('Decision certificate',30,310,430)
    d.text('Every proposal exports a dated JSON record: return date, information cutoff, proxy-fill date, NAV, mandate (volatility, caps, κ, cost), solver slack, iterations, objective improvement over a feasible anchor, and every position with its trade and fee. Status is fixed to <i>hypothetical historical proposal</i>.',30,332,432,168,10.5,align='justify',auto=True)
    d.box(486,302,456,204,PANEL);d.heading('Industry relevance',498,310,430)
    d.text('<b>Portfolio managers:</b> test a mandate and cost assumption before it is live.<br/><b>Risk & compliance:</b> constraint slack, sector exposure, stress losses with a reproducible record.<br/><b>Quant research:</b> a matched-control harness that shows whether a model adds value beyond risk control.<br/><i>Not provided: live execution, liquidity capacity, broker connectivity.</i>',498,332,432,168,10.5,auto=True)
    # 15 limitations & future ------------------------------------------------------
    d.new('Institutional Limitations and Future Work',notes='Be explicit.')
    lim=[('Universe','Eleven surviving US large caps chosen in hindsight: selection and survivorship bias.','Point-in-time constituent universe with delistings.'),('Design','Retrospective, fixed settings, one neural seed; κ and threshold sweeps on one history.','Repeat seeds; sealed forward test of the gated policy.'),('Horizon','Models predict daily returns; decisions are monthly; audit uses 21 sessions.','Train directly at the 21-session allocation horizon.'),('Uncertainty','Residual-dispersion radius is heuristic, not a coverage guarantee.','Calibrated (adaptive conformal) uncertainty sets.'),('Execution','Adjusted-close proxy fills, proportional costs, no impact or capacity.','Liquidity, impact and capacity constraints; broker-level controls.')]
    d.table(18,58,924,['Area','Limitation in this study','Next experiment'],[[a,b_,c] for a,b_,c in lim],[130,420,374],40,12)
    d.box(18,306,924,200,PANEL);d.heading('What remains true despite these limits',30,314,900)
    d.text('The decision engine is causal (features end t−2, fills t−1), every policy shares dates, constraints and execution, every setting was fixed before replay, and all unfavorable variants are reported. The turnover effect of uncertainty restraint holds across the full κ range; the conviction audit interval excludes zero. What is <b>not</b> supported: a claim of incremental neural alpha, or that the gated policy will outperform out of sample. These limits are why the project frames itself as a research and decision-review tool rather than a trading system.',30,336,900,164,11,align='justify',auto=True)
    # 16 conclusion -------------------------------------------------------------------
    d.new('Conclusions',notes='Three takeaways.')
    for i,(h,t,c) in enumerate([('1 · Restraint works',f'Uncertainty-aware optimization cuts turnover by 37.7% (κ 0→1) and the worst drawdown by 2.4 pp at negligible CAGR cost. From κ = 0 to 2 turnover falls monotonically from 9.32× to 1.55×.',GREEN),('2 · Magnitude misleads',f'Forecasts that clear their alpha hurdle were less reliable, not more (high − low {ev["hi_minus_lo_mean_21d"]:+.2%}, CI [{lo:+.2%}, {hi:+.2%}]). Desks that scale positions by forecast size should be cautious.',RED),('3 · Alpha unproven, tool useful',f'The neural policy does not beat the zero-alpha control (CI [{blo:+.1%}, {bhi:+.1%}]). The gated policy ({pc(g.cagr)}) is promising but non-monotone. The terminal makes every decision inspectable.',RULE)]):
        x=18+i*311;d.box(x,58,300,250,PANEL);d.box(x,58,300,5,LIGHT[c]);d.text(f'<b>{h}</b>',x+12,72,276,20,14,color=c);d.text(t,x+12,100,276,200,11.5,auto=True,align='justify')
    d.box(18,320,924,186,BLUE2);d.heading('Contribution in one paragraph',30,328,900,NAVY,13)
    d.text('A causal forecast-to-decision engine that charges neural forecasts for their uncertainty and trading cost, a new alpha-hurdle diagnostic derived from the optimizer’s own optimality condition, an empirical audit showing forecast magnitude to be overconfident, a conviction-gated policy offered as a testable hypothesis, and a six-workspace analyst terminal whose every proposal is reproducible from dated inputs. Robust optimization, LSTMs and attention are established; the integration, the hurdle audit and the honest decomposition are the work of this project.',30,352,900,146,12,align='justify',auto=True)
    # 17 references ---------------------------------------------------------------------
    d.new('References and Reproducibility',notes='Thank you.')
    refs=['Markowitz, H. (1952). Portfolio Selection. J. Finance 7(1).','Hochreiter, S. &amp; Schmidhuber, J. (1997). Long Short-Term Memory. Neural Computation 9(8).','Ben-Tal, A. &amp; Nemirovski, A. (1998). Robust Convex Optimization. Math. of OR 23(4).','Ledoit, O. &amp; Wolf, M. (2004). A well-conditioned estimator for large covariance matrices. JMVA 88(2).','Lobo, M., Fazel, M. &amp; Boyd, S. (2007). Portfolio optimization with linear and fixed transaction costs. Ann. OR 152.','DeMiguel, V., Garlappi, L. &amp; Uppal, R. (2009). Optimal versus naive diversification. RFS 22(5).','Garleanu, N. &amp; Pedersen, L. H. (2013). Dynamic trading with predictable returns and transaction costs. J. Finance 68.','Vaswani, A. et al. (2017). Attention Is All You Need. NeurIPS.','Boyd, S. et al. (2017). Multi-Period Trading via Convex Optimization. Found. Trends Optim.','Gu, S., Kelly, B. &amp; Xiu, D. (2020). Empirical Asset Pricing via Machine Learning. RFS 33(5).','Künsch, H. R. (1989). The jackknife and the bootstrap for general stationary observations. Ann. Stat. 17(3).']
    d.text('<br/>'.join(f'[{i+1}] {r}' for i,r in enumerate(refs)),18,58,560,440,10,auto=True)
    d.box(596,58,346,300,PANEL);d.heading('Reproduce every number',608,66,320)
    d.text('python research/engine.py<br/>python scripts/run_robust_research.py<br/>python scripts/novelty_research.py<br/>python scripts/sensitivity.py<br/>python scripts/novelty_figures.py<br/>python scripts/build_btp2.py<br/>python -m pytest -q<br/>python -m streamlit run dashboards/app.py',608,90,326,260,10.5,auto=True)
    d.box(596,370,346,136,BLUE2);d.text('<b>Thank you</b>',596,392,346,30,22,color=NAVY,align='center');d.text('Questions and discussion',596,432,346,20,13,align='center');d.text('Rai Krishna · 23CH3FP03 · IIT Kharagpur',596,462,346,16,10,color=MUTED,align='center')
    d.finish();print(chr(10).join(ISSUES) or 'no overflow');print('Presentation PDF and PPTX generated',d.number,'slides')

if __name__=='__main__':deck()
