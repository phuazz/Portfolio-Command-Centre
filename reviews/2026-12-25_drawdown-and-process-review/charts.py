import json,os,re,pandas as pd,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
H=os.path.dirname(os.path.abspath(__file__));D=json.load(open(H+'/results/engine_dump.json'));plt.rcParams.update({'font.family':'Arial','font.size':11,'axes.spines.top':False,'axes.spines.right':False})
s=lambda c:(lambda x:x[~x.index.duplicated(keep='last')])(pd.Series(c['cumReturn'],pd.to_datetime(c['dates'])))
P=1+s(D['ecY'])/100;B=1+s(D['bn']['BLEND']['y'])/100
f,a=plt.subplots(figsize=(8.6,3.9))
for x,n,c in((P,'Book',"#1e3a8a"),(B,'50/50 benchmark',"#0891b2")):
    d=((x/x.cummax()-1)*100)['2026-08-01':];a.plot(d,color=c,lw=2,label=n)
    a.annotate(f"{n} {d.iloc[-1]:.1f}%",(d.index[-1],d.iloc[-1]),xytext=(6,-3),textcoords='offset points',color=c,fontweight='bold')
for d,t,y in(('2026-11-05','5-6 Nov\n10 sales',-3.2),('2026-11-19','18-25 Nov\n10 buys',-5.6),('2026-12-08','1-9 Dec\n9 sales',-3.2)):
    a.axvline(pd.Timestamp(d),color='#94a3b8',lw=1,ls=':');a.text(pd.Timestamp(d),y,t,ha='center',fontsize=9.5,color='#334155',backgroundcolor='white')
a.set_ylabel('Drawdown from peak, %');a.set_xlim(right=pd.Timestamp('2027-01-28'));a.grid(axis='y',color='#e2e8f0');f.tight_layout();f.savefig(H+'/charts/drawdown.png',dpi=170)
rows=[];sec=False
for l in open(H+'/results/ladder.txt',encoding='utf8'):
    if '--- from 2010' in l:sec=True;continue
    if '--- own' in l:break
    if sec:
        n=[float(z) for z in re.findall(r'np\.float64\(([-\d.]+)\)',l)]
        rows.append(('Hold','',n[0],n[1]) if l.startswith('HOLD') else (*l.split()[:2],n[0],n[1]))
f,a=plt.subplots(figsize=(8.6,4.2));col={'bounce':'#94a3b8','ma200':'#0891b2','recover':'#1e3a8a'};nm={'bounce':'Re-enter on a 5% bounce','ma200':'Re-enter above the 200-day average','recover':'Re-enter within 3% of the old peak'}
for k in col:
    q=[r for r in rows if r[1]==k];a.scatter([-r[3] for r in q],[r[2] for r in q],color=col[k],s=55,label=nm[k])
h=rows[0];a.scatter([-h[3]],[h[2]],color='#dc2626',s=90,marker='D',label='Stay invested')
a.set_xlabel('Maximum drawdown, % (further left is shallower)');a.set_ylabel('Compound return, % a year');a.grid(color='#e2e8f0');a.legend(frameon=False,fontsize=9.5,loc='lower right');f.tight_layout();f.savefig(H+'/charts/ladder.png',dpi=170);print(len(rows),h)
